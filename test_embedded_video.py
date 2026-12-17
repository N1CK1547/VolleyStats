"""Integration checks for in-workspace playback and scoring, without a camera."""
from pathlib import Path
import tempfile
import subprocess
import time
import unittest
from capture_streaming import CaptureConfig, ffmpeg_executable
from volley_scout_improved import VolleyStatsApp
from test_capture_streaming import free_port


class EmbeddedVideoTests(unittest.TestCase):
    def test_play_pause_seek_score_and_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder) / "fixture.mp4"
            subprocess.run([ffmpeg_executable(), "-hide_banner", "-loglevel", "error",
                            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25",
                            "-t", "20", "-c:v", "libx264", "-preset", "ultrafast",
                            "-movflags", "+faststart", str(video)], check=True, capture_output=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            app = VolleyStatsApp()
            try:
                app.start_demo_match()
                app.video_session.start(CaptureConfig(str(video), folder,
                                                       source_kind="file", port=free_port(), quality="480p", stream=False))

                def pump(predicate, timeout=12):
                    until = time.monotonic() + timeout
                    while time.monotonic() < until:
                        app.update()
                        if predicate():
                            return
                        time.sleep(.015)
                    self.fail("Timed out waiting for embedded video")

                panel = app.embedded_video
                pump(lambda: panel.position > 3 and panel.last_image is not None)
                self.assertEqual(panel.last_image.size, (640, 360))
                panel.toggle_pause()
                frozen = panel.position
                deadline = time.monotonic() + .6
                while time.monotonic() < deadline:
                    app.update()
                    time.sleep(.02)
                self.assertEqual(panel.position, frozen)
                team = next(iter(app.teams))
                score = app.teams[team]["score"]
                app.quick_point(team)
                self.assertEqual(app.teams[team]["score"], score + 1)
                self.assertTrue(app.video_session.busy)
                app.undo_last_action()
                self.assertEqual(app.teams[team]["score"], score)
                self.assertFalse(panel.decoder.worker.is_alive())
                panel = app.embedded_video
                pump(lambda: panel.last_image is not None)
                self.assertTrue(panel.paused)
                self.assertAlmostEqual(panel.position, frozen, delta=.1)
                panel.seek(0)
                pump(lambda: panel.position < 1 and panel.last_image is not None)
                self.assertFalse(panel.paused)
                app.open_manual_entry()
                app.update()
                app.submit_quick_action("S", "#")
                app.update()
                self.assertTrue(app.video_session.busy)
                panel.go_live()
                pump(lambda: panel.position >= 2)
                for size in ("960x640", "1366x768"):
                    app.geometry(size)
                    app.update()
                    self.assertGreater(panel.canvas.winfo_height(), 60)
                    self.assertGreater(app.court_canvas.winfo_width(), 250)
                app.show_main_menu()
                app.update()
                self.assertFalse(panel.decoder.worker.is_alive())
                self.assertTrue(app.video_session.busy)
            finally:
                app.video_session.shutdown()
                app.destroy()


if __name__ == "__main__":
    unittest.main()
