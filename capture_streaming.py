"""IP camera capture and LAN HLS streaming, independent of the Tk UI."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
import math
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time


ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "video_assets"
QUALITIES = {"480p": (854, 480, "1200k"), "720p": (1280, 720, "2500k"),
             "1080p": (1920, 1080, "5000k")}


def ffmpeg_executable():
    local = Path(sys.executable if getattr(sys, "frozen", False) else __file__).parent / "ffmpeg.exe"
    if local.is_file():
        return str(local)
    installed = shutil.which("ffmpeg")
    if installed:
        return installed
    if os.name == "nt":
        links = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links"
        candidate = links / "ffmpeg.exe"
        if candidate.is_file():
            return str(candidate)
        packages = links.parent / "Packages"
        for candidate in packages.glob("Gyan.FFmpeg.Essentials_*/**/bin/ffmpeg.exe"):
            if candidate.is_file():
                return str(candidate)
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError) as exc:
        raise ValueError("Не найден FFmpeg. Установите FFmpeg или добавьте ffmpeg.exe рядом с приложением.") from exc


def list_video_devices():
    """Enumerate Windows cameras, including OBS Virtual Camera, via FFmpeg/dshow."""
    cmd = [ffmpeg_executable(), "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Поиск видеокамер занял слишком много времени.") from exc
    except OSError as exc:
        raise ValueError("FFmpeg не смог перечислить видеоустройства Windows.") from exc
    diagnostic = result.stderr or result.stdout
    if "Unknown input format: 'dshow'" in diagnostic or "Unknown input format: dshow" in diagnostic:
        raise ValueError("В этой сборке FFmpeg отсутствует захват камер Windows (DirectShow).")
    devices = re.findall(r'^\s*\[dshow[^\]]*\]\s+"((?:[^"\\]|\\.)+)"\s+\(video\)', diagnostic, re.M | re.I)
    devices = list(dict.fromkeys(device.replace('\\"', '"') for device in devices))
    if not devices:
        raise ValueError("Камеры не найдены. Запустите OBS Virtual Camera в OBS и нажмите «Обновить камеры».")
    return devices


@dataclass(frozen=True)
class CaptureConfig:
    source: str
    folder: str
    quality: str = "720p"
    record: bool = True
    stream: bool = False
    port: int = 8765
    duration: float = 0  # seconds; zero means until Stop
    start_delay: float = 0
    short_delay: bool = True
    transport: str = "tcp"
    source_kind: str = "camera"

    def validate(self):
        if self.source_kind == "camera":
            try:
                parsed = urlsplit(self.source)
                valid = parsed.scheme.lower() in ("rtsp", "http", "https") and parsed.hostname
                _ = parsed.port
            except ValueError:
                valid = False
            if not valid or any(c in self.source for c in "\r\n\x00"):
                raise ValueError("Укажите прямой адрес видеопотока rtsp://, http:// или https://.")
        elif self.source_kind == "file":
            if not Path(self.source).is_file():
                raise ValueError("Видеофайл не найден.")
        elif self.source_kind == "device":
            if not self.source.strip() or any(c in self.source for c in "\r\n\x00"):
                raise ValueError("Выберите камеру или OBS Virtual Camera.")
        elif self.source_kind == "obs":
            try:
                parsed = urlsplit(self.source)
                valid = (parsed.scheme == "rtmp" and parsed.hostname and parsed.port
                         and 1024 <= parsed.port <= 65535 and parsed.port != self.port
                         and len(parsed.path.strip("/").split("/")) == 2
                         and not parsed.username and not parsed.query)
            except ValueError:
                valid = False
            if not valid:
                raise ValueError("Адрес приёма OBS: rtmp://127.0.0.1:1935/live/volleystats. Порты OBS и просмотра должны различаться.")
        else:
            raise ValueError("Неизвестный источник видео.")
        if not self.record and not self.stream:
            raise ValueError("Включите запись или трансляцию.")
        if self.quality not in QUALITIES or self.transport not in ("tcp", "udp"):
            raise ValueError("Неверные параметры видео.")
        if not 1024 <= self.port <= 65535:
            raise ValueError("Порт должен быть от 1024 до 65535.")
        if not all(math.isfinite(x) and x >= 0 for x in (self.duration, self.start_delay)):
            raise ValueError("Время должно быть конечным неотрицательным числом.")
        if not self.folder.strip():
            raise ValueError("Выберите папку записи.")


def build_command(config, executable):
    """One encoder feeds both outputs; cwd is a unique session directory."""
    width, height, bitrate = QUALITIES[config.quality]
    cmd = [executable, "-hide_banner", "-loglevel", "warning", "-y",
           "-progress", "pipe:1", "-stats_period", "0.5"]
    if config.source_kind == "file":
        cmd += ["-re"]
    elif config.source_kind == "device":
        # DirectShow can read OBS Virtual Camera while OBS continues streaming to YouTube.
        cmd += ["-thread_queue_size", "512", "-f", "dshow", "-rtbufsize", "256M",
                "-framerate", "30", "-video_size", "1280x720", "-i", f"video={config.source}"]
    elif config.source_kind == "obs":
        cmd += ["-listen", "1", "-timeout", "120", "-rw_timeout", "10000000"]
    elif urlsplit(config.source).scheme.lower() == "rtsp":
        cmd += ["-rtsp_transport", config.transport, "-timeout", "10000000"]
    else:
        cmd += ["-rw_timeout", "10000000"]
    if config.source_kind != "device":
        cmd += ["-i", config.source]
    cmd += ["-map", "0:v:0", "-map", "0:a:0?",
            "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
            "-r", "25", "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p", "-b:v", bitrate, "-maxrate", bitrate,
            "-bufsize", str(int(bitrate[:-1]) * 2) + "k", "-g", "50", "-keyint_min", "50",
            "-sc_threshold", "0", "-flags", "+global_header", "-c:a", "aac", "-b:a", "128k",
            "-ar", "48000", "-af", "aresample=async=1:first_pts=0"]
    if config.duration:
        cmd += ["-t", str(config.duration)]
    outputs = ["[f=hls:hls_time=2:hls_list_size=180:hls_delete_threshold=5:"
               "hls_flags=delete_segments+temp_file+independent_segments]live/index.m3u8"]
    if config.record:
        # Fragmented MP4 remains readable if the camera disconnects or power is lost.
        outputs.append("[f=mp4:movflags=+frag_keyframe+empty_moov+default_base_moof]recording.mp4")
    cmd += ["-f", "tee", "|".join(outputs)]
    return cmd


class _VideoServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class CaptureSession:
    def __init__(self):
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.worker = None
        self.process = None
        self.server = None
        self.config = None
        self.directory = None
        self.token = ""
        self.state = "idle"
        self.error = ""
        self.elapsed = 0.0
        self.markers = []
        self.marker_serial = 0
        self.session_id = ""
        self.scheduled_for = 0.0
        self.last_progress = 0.0

    @property
    def busy(self):
        return self.worker is not None and self.worker.is_alive()

    def start(self, config):
        if self.busy:
            raise ValueError("Сначала остановите текущую сессию.")
        config.validate()
        executable = ffmpeg_executable()
        if not (ASSETS / "hls.min.js").is_file():
            raise ValueError("Не найден video_assets/hls.min.js. Переустановите комплект приложения.")
        self.close_server()
        folder = Path(config.folder).expanduser().resolve()
        folder.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(folder).free < 512 * 1024 * 1024:
            raise ValueError("В папке записи осталось меньше 512 МБ свободного места.")
        directory = folder / (datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_" + secrets.token_hex(3))
        (directory / "live").mkdir(parents=True)
        with self.lock:
            self.config = config
            self.directory = directory
            self.session_id = directory.name
            self.token = secrets.token_urlsafe(24)
            self.elapsed = 0.0
            self.markers = []
            self.marker_serial = 0
            self.error = ""
            self.stop_event.clear()
            self.state = "scheduled" if config.start_delay else "connecting"
            self.scheduled_for = time.monotonic() + config.start_delay
        try:
            self.server = _VideoServer(("0.0.0.0" if config.stream else "127.0.0.1", config.port), self._handler())
        except OSError as exc:
            self.state = "error"
            self.error = "Не удалось открыть порт. Выберите другой порт или закройте другую трансляцию."
            raise ValueError(self.error) from exc
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.worker = threading.Thread(target=self._run, args=(executable,), daemon=True)
        self.worker.start()

    def _read_progress(self, process):
        for line in process.stdout:
            if line.startswith("out_time_us="):
                try:
                    elapsed = max(0.0, int(line.strip().split("=", 1)[1]) / 1_000_000)
                except ValueError:
                    continue
                with self.lock:
                    if elapsed > self.elapsed:
                        self.elapsed = elapsed
                        self.last_progress = time.monotonic()
                        if self.state == "connecting":
                            self.state = "running"

    def _read_errors(self, process):
        # URLs may contain camera credentials, so redact all URLs, including query strings.
        with (self.directory / "capture.log").open("w", encoding="utf-8") as log:
            written = 0
            for line in process.stderr:
                safe = line.replace(self.config.source, "[camera]")
                safe = re.sub(r"(?:rtmp|rtsp|https?)://\S+", "[source]", safe, flags=re.I)
                if written < 1_000_000:
                    log.write(safe)
                    log.flush()
                    written += len(safe)

    def _run(self, executable):
        readers = []
        try:
            if self.stop_event.wait(self.config.start_delay):
                self.state = "stopped"
                return
            self.state = "connecting"
            self.last_progress = time.monotonic()
            process = subprocess.Popen(build_command(self.config, executable), cwd=self.directory,
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       text=True, encoding="utf-8", errors="replace", bufsize=1,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self.process = process
            for target in (self._read_progress, self._read_errors):
                reader = threading.Thread(target=target, args=(process,), daemon=True)
                reader.start()
                readers.append(reader)
            disk_check = time.monotonic()
            while process.poll() is None:
                if self.stop_event.wait(0.2):
                    break
                timeout = 125 if self.config.source_kind == "obs" and not self.elapsed else 30
                if time.monotonic() - self.last_progress > timeout:
                    self.error = "Источник не передаёт видео. Проверьте адрес и сеть; для OBS запустите трансляцию."
                    break
                if time.monotonic() - disk_check > 5:
                    disk_check = time.monotonic()
                    if shutil.disk_usage(self.directory).free < 256 * 1024 * 1024:
                        self.error = "Запись остановлена: на диске осталось меньше 256 МБ."
                        break
            if process.poll() is None:
                self.state = "stopping"
                if not self.elapsed and self.stop_event.is_set():
                    process.kill()  # A listener blocked in accept() cannot read q from stdin.
                    process.wait(timeout=5)
                try:
                    if process.poll() is None:
                        process.stdin.write("q\n")
                        process.stdin.flush()
                except (OSError, ValueError):
                    pass
                try:
                    process.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
                    self.error = self.error or "Источник не ответил на остановку. Проверьте сохранённый MP4."
            for reader in readers:
                reader.join(timeout=3)
            if process.returncode and not self.error and not self.stop_event.is_set():
                self.error = "Не удалось получить видео. Проверьте источник и параметры; подробности в capture.log."
            if not self.elapsed and not self.stop_event.is_set() and not self.error:
                self.error = "Источник не содержит доступного видеопотока."
            self.state = "error" if self.error else "stopped"
        except Exception as exc:
            # Do not expose raw exception text that could include the source URL.
            self.error = f"Ошибка видеосессии ({type(exc).__name__}). Проверьте источник и папку записи."
            self.state = "error"
        finally:
            if self.process:
                if self.process.poll() is None:
                    self.process.kill()
                    self.process.wait(timeout=5)
                for pipe in (self.process.stdin, self.process.stdout, self.process.stderr):
                    if pipe:
                        try:
                            pipe.close()
                        except OSError:
                            pass  # A terminated publisher may already have closed its pipe.
            self._save_markers()

    def stop(self):
        self.stop_event.set()
        if self.busy:
            self.state = "stopping"

    def close_server(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def shutdown(self):
        self.stop()
        if self.worker:
            self.worker.join(timeout=20)
        self.close_server()

    def _save_markers(self):
        if self.directory:
            try:
                with self.lock:
                    data = {"session": self.session_id, "markers": list(self.markers)}
                    path = self.directory / "markers.json"
                    temp = path.with_suffix(".tmp")
                    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                    temp.replace(path)
            except OSError:
                pass

    def mark_point(self, label):
        with self.lock:
            if self.state != "running":
                return
            self.marker_serial += 1
            point_time = round(self.elapsed, 3)
            self.markers.append({"id": self.marker_serial, "time": point_time,
                                 "end_time": round(point_time + 1.5, 3), "label": label})
        self._save_markers()

    def marker_checkpoint(self):
        with self.lock:
            return {"session": self.session_id, "count": len(self.markers)}

    def restore_markers(self, checkpoint):
        with self.lock:
            if checkpoint and checkpoint.get("session") == self.session_id:
                self.markers = self.markers[:checkpoint["count"]]
        self._save_markers()

    def status(self):
        with self.lock:
            return {"state": self.state, "elapsed": self.elapsed, "error": self.error,
                    "markers": list(self.markers[-4:]),
                    "delay": 6 if not self.config or self.config.short_delay else 12,
                    "scheduled_in": max(0, self.scheduled_for - time.monotonic()),
                    "record": bool(self.config and self.config.record)}

    def local_url(self):
        return f"http://127.0.0.1:{self.config.port}/{self.token}/" if self.server else ""

    def lan_urls(self):
        if not self.server or not self.config.stream:
            return []
        try:
            addresses = sorted({entry[4][0] for entry in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
                                if not entry[4][0].startswith("127.")})
        except OSError:
            addresses = []
        return [f"http://{address}:{self.config.port}/{self.token}/" for address in addresses]

    def _handler(self):
        session = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args):
                pass

            def do_GET(self):
                prefix = f"/{session.token}/"
                path = urlsplit(self.path).path
                if not path.startswith(prefix):
                    self.send_error(404)
                    return
                resource = path[len(prefix):]
                try:
                    if resource == "status.json":
                        data = json.dumps(session.status(), ensure_ascii=False).encode("utf-8")
                        mime = "application/json; charset=utf-8"
                    elif resource in ("", "hls.min.js"):
                        file = ASSETS / ("player.html" if not resource else resource)
                        data = file.read_bytes()
                        mime = "text/html; charset=utf-8" if not resource else "application/javascript"
                    elif resource == "live/index.m3u8" or re.fullmatch(r"live/index\d+\.ts", resource):
                        file = session.directory / resource
                        data = file.read_bytes()
                        mime = "application/vnd.apple.mpegurl" if resource.endswith(".m3u8") else "video/mp2t"
                    else:
                        self.send_error(404)
                        return
                    self.send_response(200)
                    self.send_header("Content-Type", mime)
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Referrer-Policy", "no-referrer")
                    self.send_header("X-Content-Type-Options", "nosniff")
                    self.end_headers()
                    self.wfile.write(data)
                except FileNotFoundError:
                    self.send_error(404)
                except (ConnectionError, OSError):
                    pass

        return Handler
