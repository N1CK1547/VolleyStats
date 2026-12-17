"""Run: python -m unittest -v test_capture_streaming

Integration tests use real FFmpeg and generated video, never a physical camera.
"""
from dataclasses import replace
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
import json
import socket
import subprocess
import tempfile
import threading
import time
import unittest

from capture_streaming import CaptureConfig, CaptureSession, build_command, ffmpeg_executable


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for(predicate, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.1)
    raise AssertionError("Timed out waiting for video state")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except ConnectionError:
            pass  # FFmpeg stops reading after the requested duration.


class CaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="volley_video_test_")
        cls.folder = Path(cls.tmp.name)
        cls.ffmpeg = ffmpeg_executable()
        cls.video = cls.folder / "fixture.mp4"
        subprocess.run([cls.ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=320x180:rate=25", "-f", "lavfi", "-i", "sine=frequency=440",
                        "-t", "20", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
                        "-movflags", "+faststart", str(cls.video)], check=True, capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.session = CaptureSession()
        self.config = CaptureConfig(str(self.video), str(self.folder), source_kind="file",
                                    port=free_port(), quality="480p", stream=True)

    def tearDown(self):
        self.session.shutdown()

    def test_validation_and_rtsp_command(self):
        for config in [replace(self.config, duration=float("nan")), replace(self.config, start_delay=-1),
                       replace(self.config, record=False, stream=False), replace(self.config, port=80),
                       replace(self.config, source_kind="camera", source="file:///private"),
                       replace(self.config, source_kind="camera", source="http://camera:bad/stream")]:
            with self.assertRaises(ValueError):
                config.validate()
        config = replace(self.config, source_kind="camera", source="rtsp://user:secret@192.168.1.10/live")
        config.validate()
        command = build_command(config, "ffmpeg")
        self.assertIn("-rtsp_transport", command)
        self.assertEqual(command[command.index("-i")+1], config.source)
        self.assertEqual(command.count("libx264"), 1)

    def test_record_stream_markers_and_stop(self):
        self.session.start(self.config)
        wait_for(lambda: (self.session.directory / "live/index.m3u8").exists())
        self.assertEqual(self.session.state, "running")
        url = self.session.local_url()
        with urlopen(url) as response:
            self.assertIn(b"<video", response.read())
        with urlopen(url + "live/index.m3u8") as response:
            manifest = response.read().decode()
        segment = next(line for line in manifest.splitlines() if line.endswith(".ts"))
        with urlopen(url + "live/" + segment) as response:
            self.assertGreater(len(response.read()), 1000)
        self.session.mark_point("Сет 1 · 1 : 0")
        checkpoint = self.session.marker_checkpoint()
        self.session.mark_point("Сет 1 · 2 : 0")
        self.session.restore_markers(checkpoint)
        with urlopen(url + "status.json") as response:
            data = json.load(response)
        self.assertEqual(len(data["markers"]), 1)
        self.assertNotIn("source", data)
        for forbidden in [url.replace(self.session.token, "wrong"), url + "../recording.mp4",
                          url + "capture.log", url + "live/../../recording.mp4"]:
            with self.assertRaises(HTTPError) as context:
                urlopen(forbidden)
            self.assertEqual(context.exception.code, 404)
        self.session.stop()
        wait_for(lambda: not self.session.busy)
        self.assertEqual(self.session.state, "stopped", self.session.error)
        result = subprocess.run([self.ffmpeg, "-v", "error", "-i", str(self.session.directory / "recording.mp4"),
                                 "-f", "null", "-"], capture_output=True, timeout=15,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
        saved = json.loads((self.session.directory / "markers.json").read_text(encoding="utf-8"))
        self.assertEqual(len(saved["markers"]), 1)

    def test_http_camera_stream_only_and_duration(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(self.folder)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            source = f"http://127.0.0.1:{server.server_port}/fixture.mp4?password=test-secret"
            self.session.start(replace(self.config, source=source, source_kind="camera", record=False, duration=5))
            wait_for(lambda: not self.session.busy, timeout=20)
            self.assertEqual(self.session.state, "stopped", self.session.error)
            self.assertTrue((self.session.directory / "live/index.m3u8").exists())
            self.assertFalse((self.session.directory / "recording.mp4").exists())
            self.assertNotIn("test-secret", (self.session.directory / "capture.log").read_text())
        finally:
            server.shutdown()
            server.server_close()

    def test_scheduled_cancel_and_restart(self):
        self.session.start(replace(self.config, start_delay=60))
        self.assertEqual(self.session.state, "scheduled")
        self.session.stop()
        wait_for(lambda: not self.session.busy)
        self.assertFalse((self.session.directory / "recording.mp4").exists())
        self.session.start(replace(self.config, stream=False, duration=3))
        self.assertEqual(self.session.server.server_address[0], "127.0.0.1")
        self.assertFalse(self.session.lan_urls())
        wait_for(lambda: not self.session.busy)
        self.assertEqual(self.session.state, "stopped", self.session.error)

    def test_bad_source_does_not_hang_or_expose_credentials(self):
        source = f"http://user:secret@127.0.0.1:{free_port()}/bad?token=private"
        self.session.start(replace(self.config, source=source, source_kind="camera"))
        wait_for(lambda: not self.session.busy)
        self.assertEqual(self.session.state, "error")
        log = (self.session.directory / "capture.log").read_text()
        self.assertNotIn("secret", log)
        self.assertNotIn("private", log)

    def test_obs_rtmp_receiver(self):
        source = f"rtmp://127.0.0.1:{free_port()}/live/test"
        self.session.start(replace(self.config, source=source, source_kind="obs", duration=6))
        wait_for(lambda: self.session.process is not None)
        # TCP readiness is deliberately not probed: the RTMP receiver accepts one publisher.
        time.sleep(.5)
        publisher = subprocess.Popen([self.ffmpeg, "-hide_banner", "-loglevel", "error", "-re", "-i", str(self.video),
                                      "-t", "8", "-c", "copy", "-f", "flv", source],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            wait_for(lambda: (self.session.directory / "live/index.m3u8").exists(), timeout=20)
            wait_for(lambda: not self.session.busy, timeout=20)
            self.assertEqual(self.session.state, "stopped", self.session.error)
            self.assertGreater((self.session.directory / "recording.mp4").stat().st_size, 1000)
        finally:
            if publisher.poll() is None:
                publisher.kill()
            publisher.communicate(timeout=5)

    def test_obs_wait_can_be_cancelled(self):
        source = f"rtmp://127.0.0.1:{free_port()}/live/test"
        self.session.start(replace(self.config, source=source, source_kind="obs"))
        wait_for(lambda: self.session.process is not None)
        self.session.stop()
        wait_for(lambda: not self.session.busy, timeout=8)
        self.assertEqual(self.session.state, "stopped", self.session.error)

    def test_video_without_audio(self):
        silent = self.folder / "silent.mp4"
        subprocess.run([self.ffmpeg, "-v", "error", "-y", "-i", str(self.video), "-t", "3", "-an", "-c:v", "copy", str(silent)],
                       check=True, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.session.start(replace(self.config, source=str(silent)))
        wait_for(lambda: not self.session.busy)
        self.assertEqual(self.session.state, "stopped", self.session.error)


if __name__ == "__main__":
    unittest.main()
