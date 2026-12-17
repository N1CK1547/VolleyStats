"""Bounded-memory video preview of the capture buffer, rendered inside Tk."""
from pathlib import Path
import queue
import subprocess
import threading
import time
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
from capture_streaming import ffmpeg_executable


def read_segments(directory):
    """Return (path, media start, duration); capture uses fixed two-second GOPs."""
    if directory is None:
        return []
    try:
        lines = (Path(directory) / "live/index.m3u8").read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    start, duration, result = 0.0, 0.0, []
    for line in lines:
        if line.startswith("#EXT-X-MEDIA-SEQUENCE:"):
            start = int(line.split(":", 1)[1]) * 2.0
        elif line.startswith("#EXTINF:"):
            duration = float(line.split(":", 1)[1].split(",")[0])
        elif line and not line.startswith("#"):
            result.append((Path(directory) / "live" / line, start, duration))
            start += duration
    return result


class SegmentDecoder:
    """Decode locally completed segments. Only eight RGB frames are queued."""
    width, height, fps = 640, 360, 25

    def __init__(self):
        self.frames = queue.Queue(maxsize=8)
        self.closed = threading.Event()
        self.lock = threading.Lock()
        self.request = None
        self.generation = 0
        self.process = None
        self.error = ""
        self.worker = threading.Thread(target=self._run, daemon=True)
        self.worker.start()

    def seek(self, directory, position):
        with self.lock:
            self.generation += 1
            self.request = (Path(directory), max(0, position), self.generation)
            self.error = ""
        while True:
            try:
                self.frames.get_nowait()
            except queue.Empty:
                break
        return self.generation

    def _current(self, generation):
        return not self.closed.is_set() and generation == self.generation

    def _run(self):
        handled = 0
        while not self.closed.wait(.03):
            with self.lock:
                request = self.request
            if not request or request[2] == handled:
                continue
            directory, position, generation = request
            handled = generation
            while self._current(generation):
                segments = read_segments(directory)
                candidates = [s for s in segments if s[1] + s[2] > position + .001]
                if not candidates:
                    self.closed.wait(.15)
                    continue
                path, start, duration = candidates[0]
                if not path.is_file():
                    position = start + duration
                    continue
                offset = max(0, position - start)
                cmd = [ffmpeg_executable(), "-v", "error", "-nostdin", "-i", str(path),
                       "-ss", str(offset), "-an", "-vf",
                       "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,fps=25",
                       "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
                try:
                    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    self.process = process
                    frame_size, count = self.width * self.height * 3, 0
                    while self._current(generation):
                        raw = process.stdout.read(frame_size)
                        if len(raw) != frame_size:
                            break
                        item = (generation, start + offset + count / self.fps, raw)
                        count += 1
                        while self._current(generation):
                            try:
                                self.frames.put(item, timeout=.1)
                                break
                            except queue.Full:
                                continue
                    if self._current(generation) and count == 0:
                        self.error = "Не удалось прочитать кадры. Проверьте источник видео."
                except (OSError, ValueError):
                    self.error = "Не удалось открыть встроенный просмотр. Проверьте FFmpeg."
                finally:
                    if self.process:
                        if self.process.poll() is None:
                            self.process.kill()
                        self.process.wait(timeout=5)
                        self.process.stdout.close()
                        self.process = None
                position = start + duration

    def close(self):
        self.closed.set()
        process = self.process
        if process and process.poll() is None:
            try:
                process.kill()
            except OSError:
                pass
        self.worker.join(timeout=2)


class EmbeddedVideoPanel(ctk.CTkFrame):
    def __init__(self, parent, session, open_settings, view_state):
        super().__init__(parent, fg_color="#111827", corner_radius=12)
        self.session, self.view_state = session, view_state
        self.decoder = SegmentDecoder()
        self.generation = 0
        self.session_id = None
        self.position = 0.0
        self.paused = False
        self.speed = 1.0
        self.replay_end = None
        self.last_image = None
        self.photo = None
        self.last_status = 0
        self.pending_seek = None
        self.closed = False
        self.marker_signature = None
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=(8, 4))
        ctk.CTkLabel(header, text="ВИДЕО МАТЧА", text_color="#f8fafc", font=("Segoe UI", 12, "bold")).pack(side="left")
        ctk.CTkButton(header, text="Источник…", width=85, height=26, command=open_settings,
                      fg_color="#334155", hover_color="#475569").pack(side="right")
        self.canvas = tk.Canvas(self, bg="#060b13", highlightthickness=0, height=160)
        self.canvas.pack(fill="both", expand=True, padx=8)
        self.image_id = self.canvas.create_image(0, 0, anchor="center")
        self.message_id = self.canvas.create_text(0, 0, text="Подключите камеру или OBS\nчерез кнопку «Источник…»",
                                                 fill="#94a3b8", font=("Segoe UI", 12), justify="center")
        self.canvas.bind("<Configure>", self._resize)
        self.status_label = ctk.CTkLabel(self, text="Нет источника · просмотр без звука", text_color="#94a3b8", height=22,
                                        font=("Segoe UI", 10), anchor="w")
        self.status_label.pack(fill="x", padx=12)
        self.slider = ctk.CTkSlider(self, from_=0, to=1, command=self._scrub, height=14)
        self.slider.set(0)
        self.slider.pack(fill="x", padx=12, pady=2)
        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=8, pady=(4, 5))
        self.pause_button = ctk.CTkButton(controls, text="Пауза", width=68, height=27, command=self.toggle_pause)
        self.pause_button.pack(side="left", padx=2)
        ctk.CTkButton(controls, text="−10 с", width=60, height=27, command=lambda: self.seek(self.position - 10)).pack(side="left", padx=2)
        ctk.CTkButton(controls, text="В эфир", width=65, height=27, fg_color="#be123c", hover_color="#9f1239", command=self.go_live).pack(side="left", padx=2)
        self.speed_menu = ctk.CTkOptionMenu(controls, values=["1×", "0.5×", "0.25×"], width=76, height=27,
                                           command=lambda value: setattr(self, "speed", float(value[:-1])))
        self.speed_menu.pack(side="right", padx=2)
        self.marker_row = ctk.CTkFrame(self, fg_color="transparent")
        self.marker_row.pack(fill="x", padx=8, pady=(0, 8))
        self.marker_row.grid_columnconfigure((0, 1), weight=1)
        self.marker_buttons = []
        for i in range(4):
            button = ctk.CTkButton(self.marker_row, text="—", height=24, width=80, state="disabled",
                                   font=("Segoe UI", 10), fg_color="#263449", hover_color="#475569")
            button.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
            self.marker_buttons.append(button)
        self.timer = self.after(40, self._tick)

    def _resize(self, _event=None):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.coords(self.image_id, w / 2, h / 2)
        self.canvas.coords(self.message_id, w / 2, h / 2)
        self.canvas.itemconfigure(self.message_id, width=max(100, w - 24))
        if self.last_image is not None:
            size = min(w / 640, h / 360)
            image = self.last_image.resize((max(1, int(640 * size)), max(1, int(360 * size))), Image.Resampling.BILINEAR)
            self.photo = ImageTk.PhotoImage(image, master=self.canvas)
            self.canvas.itemconfigure(self.image_id, image=self.photo)

    def seek(self, position, *, resume=True):
        segments = read_segments(self.session.directory)
        if not segments:
            return
        end = segments[-1][1] + segments[-1][2]
        self.position = max(segments[0][1], min(position, end - .08))
        self.generation = self.decoder.seek(self.session.directory, self.position)
        if resume:
            self.paused = False
        self.pause_button.configure(text="Смотреть" if self.paused else "Пауза")
        self.replay_end = None

    def go_live(self):
        segments = read_segments(self.session.directory)
        if segments:
            self.speed = 1.0
            self.speed_menu.set("1×")
            self.seek(segments[-1][1] + segments[-1][2] - 2)

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.configure(text="Смотреть" if self.paused else "Пауза")

    def _scrub(self, value):
        if self.pending_seek:
            self.after_cancel(self.pending_seek)
        self.pending_seek = self.after(150, lambda: self._finish_scrub(value))

    def _finish_scrub(self, value):
        self.pending_seek = None
        self.seek(value)

    def replay(self, marker):
        self.seek(marker["time"] - 15)
        clip_end = marker.get("end_time", marker["time"] + 1.5)
        if self.session.state in ("stopped", "error"):
            segments = read_segments(self.session.directory)
            if segments:
                clip_end = min(clip_end, segments[-1][1] + segments[-1][2])
        self.replay_end = clip_end

    def _tick(self):
        if self.closed:
            return
        session_id = self.session.session_id
        if session_id != self.session_id:
            self.session_id = session_id
            self.generation = 0
            self.last_image = None
            self.canvas.itemconfigure(self.image_id, image="")
        segments = read_segments(self.session.directory)
        if segments and not self.generation:
            saved = self.view_state
            if saved.get("session") == session_id:
                self.seek(saved["position"])
                self.paused = saved.get("paused", False)
                self.speed = saved.get("speed", 1.0)
                self.speed_menu.set(f"{self.speed:g}×")
            else:
                self.go_live()
        if not self.paused or self.last_image is None:
            try:
                generation, position, raw = self.decoder.frames.get_nowait()
                if generation == self.generation:
                    self.position = position
                    self.last_image = Image.frombytes("RGB", (640, 360), raw)
                    self._resize()
                    self.canvas.itemconfigure(self.message_id, text="")
                    if self.replay_end is not None and position >= self.replay_end:
                        self.paused = True
                        self.replay_end = None
            except queue.Empty:
                pass
        if time.monotonic() - self.last_status > .4:
            self.last_status = time.monotonic()
            status = self.session.status()
            labels = {"idle": "Нет источника", "scheduled": "Ожидание запуска", "connecting": "Подключение…",
                      "running": "Эфир", "stopping": "Завершение записи…", "stopped": "Запись завершена", "error": "Ошибка источника"}
            mode = "Пауза" if self.paused else labels[status["state"]]
            self.status_label.configure(text=f"{mode} · {int(self.position)//60:02}:{int(self.position)%60:02} · без звука")
            self.pause_button.configure(text="Смотреть" if self.paused else "Пауза")
            if self.last_image is None:
                text = status["error"] or self.decoder.error or ("Ожидание видео…" if status["state"] != "idle" else
                       "Подключите камеру или OBS\nчерез кнопку «Источник…»")
                self.canvas.itemconfigure(self.message_id, text=text)
            if segments:
                begin, end = segments[0][1], segments[-1][1] + segments[-1][2]
                self.slider.configure(from_=begin, to=max(begin + .1, end), state="normal")
                if not self.pending_seek:
                    self.slider.set(self.position)
            else:
                begin, end = 0, 0
                self.slider.configure(state="disabled")
            for index, button in enumerate(self.marker_buttons):
                markers = list(reversed(status["markers"]))
                if index < len(markers):
                    marker = markers[index]
                    available = begin < marker["time"] <= end
                    button.configure(text="↶ " + marker["label"], state="normal" if available else "disabled",
                                     command=lambda m=marker: self.replay(m))
                else:
                    button.configure(text="—", state="disabled")
        self.timer = self.after(max(10, int(1000 / 25 / self.speed)), self._tick)

    def destroy(self):
        if not self.closed:
            self.closed = True
            self.view_state.update(session=self.session_id, position=self.position, paused=self.paused, speed=self.speed)
            self.after_cancel(self.timer)
            if self.pending_seek:
                self.after_cancel(self.pending_seek)
            self.decoder.close()
        super().destroy()
