"""Localized non-modal Capture / Streaming controls."""
from pathlib import Path
from tkinter import filedialog, messagebox
import sys
import customtkinter as ctk
from capture_streaming import CaptureConfig, list_video_devices

TEXT = {
    "RU": {
        "title": "VolleyStats · Capture — Streaming", "heading": "Capture — Streaming",
        "subtitle": "Камера или OBS → запись матча → видео для тренера",
        "sources": {"device": "Камера / OBS Virtual Camera", "camera": "IP-камера (RTSP / HTTP)", "obs": "OBS (приём RTMP)", "file": "Видеофайл (проверка)"},
        "url": "Адрес потока камеры / путь к видео", "show_url": "Показать адрес", "choose_video": "Выбрать видео…",
        "refresh": "Обновить камеры", "search": "Поиск…", "device_empty": "Нажмите «Обновить камеры»",
        "hint_camera": "Нужен прямой адрес видеопотока, а не страница камеры или YouTube.",
        "hint_device": "Выберите OBS Virtual Camera, чтобы одновременно продолжать эфир в YouTube.\nВ OBS нажмите «Запустить виртуальную камеру», затем «Обновить камеры» здесь.",
        "hint_obs": "OBS на этом компьютере: Настройки → Трансляция → Настраиваемый.\nСервер: rtmp://127.0.0.1:1935/live · Ключ: volleystats\nСначала нажмите «Начать» здесь, затем запустите трансляцию в OBS (в течение 2 минут).",
        "hint_file": "Выберите видео для проверки.", "found": "Найдено камер: {count}. Выберите нужную из списка.",
        "folder": "Папка для записей и буфера трансляции", "choose_folder": "Выбрать папку…",
        "record": "Запись в MP4", "stream": "Трансляция в локальную сеть", "quality": "Качество", "transport": "Транспорт RTSP",
        "short_delay": "Короткая задержка (~6 с; иначе ~12 с, зависит от сети)", "duration": "Длительность, мин (0 = ∞)",
        "start_delay": "Старт через, мин", "port": "Порт", "start": "Начать", "stop": "Остановить", "preview": "Видео в матче",
        "live_buffer": "live (буфер трансляции)", "ready": "Готово к подключению", "scheduled": "Ожидание запуска", "connecting": "Подключение к источнику…",
        "running": "Видео поступает", "stopping": "Завершение записи…", "stopped": "Сессия завершена", "error": "Ошибка",
        "wait_obs": "Ожидание OBS… Запустите трансляцию в OBS.", "start_in": "старт через {seconds} с",
        "links_title": "Ссылки для тренера (устройства должны быть в одной сети)", "copy_links": "Скопировать ссылки",
        "no_links": "Трансляция ещё не запущена или доступна только на этом компьютере.",
        "privacy": "Закрытие этого окна не останавливает запись. Адрес камеры не сохраняется.\nЕсли Windows запросит доступ к сети, разрешите его для частной сети.",
        "video_files": "Видео", "all_files": "Все файлы", "devices_title": "Видеоустройства", "error_title": "Capture — Streaming",
        "err_camera": "Укажите прямой адрес видеопотока rtsp://, http:// или https://.", "err_file": "Видеофайл не найден.",
        "err_device": "Выберите камеру или OBS Virtual Camera.", "err_obs": "Адрес приёма OBS должен иметь вид rtmp://127.0.0.1:1935/live/volleystats. Порты OBS и просмотра должны различаться.",
        "err_record_stream": "Включите запись или трансляцию.", "err_params": "Неверные параметры видео.", "err_port": "Порт должен быть от 1024 до 65535.",
        "err_time": "Время должно быть конечным неотрицательным числом.", "err_folder": "Выберите папку записи.",
        "err_no_devices": "Камеры не найдены. Запустите OBS Virtual Camera в OBS и нажмите «Обновить камеры».",
        "err_no_dshow": "В этой сборке FFmpeg отсутствует захват камер Windows (DirectShow).",
        "err_unknown": "Неизвестный источник видео.",
    },
    "EN": {
        "title": "VolleyStats · Capture — Streaming", "heading": "Capture — Streaming",
        "subtitle": "Camera or OBS → match recording → coach video",
        "sources": {"device": "Camera / OBS Virtual Camera", "camera": "IP camera (RTSP / HTTP)", "obs": "OBS (RTMP ingest)", "file": "Video file (test)"},
        "url": "Camera stream address / video path", "show_url": "Show address", "choose_video": "Choose video…",
        "refresh": "Refresh cameras", "search": "Searching…", "device_empty": "Select Refresh cameras",
        "hint_camera": "Use a direct video stream address, not a camera webpage or a YouTube page.",
        "hint_device": "Choose OBS Virtual Camera to keep the YouTube stream running at the same time.\nIn OBS, start Virtual Camera, then select Refresh cameras here.",
        "hint_obs": "OBS on this computer: Settings → Stream → Custom.\nServer: rtmp://127.0.0.1:1935/live · Key: volleystats\nClick Start here first, then start streaming in OBS (within 2 minutes).",
        "hint_file": "Choose a video file for a test.", "found": "Cameras found: {count}. Choose one from the list.",
        "folder": "Folder for recordings and stream buffer", "choose_folder": "Choose folder…",
        "record": "Record to MP4", "stream": "Stream on local network", "quality": "Quality", "transport": "RTSP transport",
        "short_delay": "Low delay (~6 s; otherwise ~12 s, network dependent)", "duration": "Duration, min (0 = ∞)",
        "start_delay": "Start after, min", "port": "Port", "start": "Start", "stop": "Stop", "preview": "Show in match",
        "live_buffer": "live (stream buffer)", "ready": "Ready to connect", "scheduled": "Waiting to start", "connecting": "Connecting to source…",
        "running": "Video is live", "stopping": "Finishing recording…", "stopped": "Session finished", "error": "Error",
        "wait_obs": "Waiting for OBS… Start streaming in OBS.", "start_in": "starts in {seconds} s",
        "links_title": "Coach links (devices must be on the same network)", "copy_links": "Copy links",
        "no_links": "Streaming has not started or is only available on this computer.",
        "privacy": "Closing this window does not stop recording. The camera address is not saved.\nIf Windows asks for network access, allow it on private networks.",
        "video_files": "Video files", "all_files": "All files", "devices_title": "Video devices", "error_title": "Capture — Streaming",
        "err_camera": "Enter a direct video stream address starting with rtsp://, http:// or https://.", "err_file": "Video file was not found.",
        "err_device": "Choose a camera or OBS Virtual Camera.", "err_obs": "OBS ingest address must look like rtmp://127.0.0.1:1935/live/volleystats. OBS and viewer ports must differ.",
        "err_record_stream": "Enable recording or streaming.", "err_params": "Invalid video settings.", "err_port": "Port must be between 1024 and 65535.",
        "err_time": "Time must be a finite, non-negative number.", "err_folder": "Choose a recording folder.",
        "err_no_devices": "No cameras found. Start OBS Virtual Camera in OBS and click Refresh cameras.",
        "err_no_dshow": "This FFmpeg build does not include Windows camera capture (DirectShow).",
        "err_unknown": "Unknown video source.",
    },
    "TR": {
        "title": "VolleyStats · Capture — Streaming", "heading": "Capture — Streaming",
        "subtitle": "Kamera veya OBS → maç kaydı → antrenör videosu",
        "sources": {"device": "Kamera / OBS Virtual Camera", "camera": "IP kamera (RTSP / HTTP)", "obs": "OBS (RTMP alımı)", "file": "Video dosyası (test)"},
        "url": "Kamera akış adresi / video yolu", "show_url": "Adresi göster", "choose_video": "Video seç…",
        "refresh": "Kameraları yenile", "search": "Aranıyor…", "device_empty": "Kameraları yenile'ye basın",
        "hint_camera": "Kamera veya YouTube sayfası değil, doğrudan video akış adresi gerekir.",
        "hint_device": "YouTube yayınını sürdürmek için OBS Virtual Camera'yı seçin.\nOBS'de Sanal Kamera'yı başlatın, sonra burada Kameraları yenile'ye basın.",
        "hint_obs": "Bu bilgisayarda OBS: Ayarlar → Yayın → Özel.\nSunucu: rtmp://127.0.0.1:1935/live · Anahtar: volleystats\nÖnce burada Başlat'a basın, ardından OBS yayınını başlatın (2 dakika içinde).",
        "hint_file": "Test için bir video dosyası seçin.", "found": "Bulunan kamera: {count}. Listeden seçin.",
        "folder": "Kayıtlar ve yayın arabelleği klasörü", "choose_folder": "Klasör seç…",
        "record": "MP4'e kaydet", "stream": "Yerel ağda yayınla", "quality": "Kalite", "transport": "RTSP aktarımı",
        "short_delay": "Düşük gecikme (~6 sn; aksi halde ~12 sn, ağa bağlı)", "duration": "Süre, dk (0 = ∞)",
        "start_delay": "Başlangıç gecikmesi, dk", "port": "Bağlantı noktası", "start": "Başlat", "stop": "Durdur", "preview": "Maçta göster",
        "live_buffer": "canlı (yayın arabelleği)", "ready": "Bağlantıya hazır", "scheduled": "Başlaması bekleniyor", "connecting": "Kaynağa bağlanıyor…",
        "running": "Video alınıyor", "stopping": "Kayıt tamamlanıyor…", "stopped": "Oturum tamamlandı", "error": "Hata",
        "wait_obs": "OBS bekleniyor… OBS yayınını başlatın.", "start_in": "{seconds} sn sonra başlar",
        "links_title": "Antrenör bağlantıları (cihazlar aynı ağda olmalı)", "copy_links": "Bağlantıları kopyala",
        "no_links": "Yayın başlamadı veya yalnızca bu bilgisayarda kullanılabilir.",
        "privacy": "Bu pencereyi kapatmak kaydı durdurmaz. Kamera adresi kaydedilmez.\nWindows ağ erişimi sorarsa özel ağlar için izin verin.",
        "video_files": "Video dosyaları", "all_files": "Tüm dosyalar", "devices_title": "Video cihazları", "error_title": "Capture — Streaming",
        "err_camera": "rtsp://, http:// veya https:// ile başlayan doğrudan video akış adresi girin.", "err_file": "Video dosyası bulunamadı.",
        "err_device": "Bir kamera veya OBS Virtual Camera seçin.", "err_obs": "OBS alım adresi rtmp://127.0.0.1:1935/live/volleystats biçiminde olmalı. OBS ve izleyici bağlantı noktaları farklı olmalı.",
        "err_record_stream": "Kayıt veya yayını etkinleştirin.", "err_params": "Video ayarları geçersiz.", "err_port": "Bağlantı noktası 1024 ile 65535 arasında olmalı.",
        "err_time": "Süre sonlu ve negatif olmayan bir sayı olmalı.", "err_folder": "Kayıt klasörü seçin.",
        "err_no_devices": "Kamera bulunamadı. OBS'de OBS Virtual Camera'yı başlatıp Kameraları yenile'ye basın.",
        "err_no_dshow": "Bu FFmpeg derlemesinde Windows kamera yakalama (DirectShow) yok.",
        "err_unknown": "Bilinmeyen video kaynağı.",
    },
}


class CaptureWindow(ctk.CTkToplevel):
    def __init__(self, parent, session, lang="RU"):
        super().__init__(parent)
        # Keep the non-modal capture controls above the main app window on Windows.
        self.transient(parent)
        self.session = session
        self.lang = lang if lang in TEXT else "RU"
        self.kind_code = "device"
        self.inputs = []
        self._static = {}
        self._buttons = {}
        self.geometry("820x770")
        self.minsize(680, 580)
        self.configure(fg_color="#f4f4f5")
        self.protocol("WM_DELETE_WINDOW", self.withdraw)
        body = ctk.CTkScrollableFrame(self, fg_color="#f4f4f5")
        body.pack(fill="both", expand=True, padx=16, pady=16)
        self._static["heading"] = ctk.CTkLabel(body, text="", font=("Segoe UI", 24, "bold"), anchor="w")
        self._static["heading"].pack(fill="x")
        self._static["subtitle"] = ctk.CTkLabel(body, text="", text_color="#64748b", anchor="w")
        self._static["subtitle"].pack(fill="x", pady=(0, 16))
        self.kind = ctk.CTkOptionMenu(body, values=[], command=self._source_changed)
        self.kind.pack(fill="x", pady=4)
        self.inputs.append(self.kind)
        self.url_label = self._label(body, "url")
        self.url = ctk.CTkEntry(body, placeholder_text="", height=34, show="•")
        self.url.pack(fill="x")
        self.inputs.append(self.url)
        self.url_actions = ctk.CTkFrame(body, fg_color="transparent")
        self.url_actions.pack(fill="x")
        self.show_url = ctk.CTkCheckBox(self.url_actions, text="", command=lambda: self.url.configure(show="" if self.show_url.get() else "•"))
        self.show_url.pack(side="left", pady=6)
        self.file_button = self._button(self.url_actions, "choose_video", self._browse_file, side="right", state="disabled")
        self.device_menu = ctk.CTkOptionMenu(self.url_actions, values=[self.tr("device_empty")], width=300)
        self.device_menu.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.refresh_devices = self._button(self.url_actions, "refresh", self._refresh_devices, side="right")
        self.inputs.extend([self.device_menu, self.refresh_devices])
        self.source_hint = ctk.CTkLabel(body, text="", anchor="w", justify="left", wraplength=700, text_color="#64748b")
        self.source_hint.pack(fill="x")
        self.folder_label = self._label(body, "folder")
        self.folder = ctk.CTkEntry(body, height=34)
        self.folder.pack(fill="x")
        self.inputs.append(self.folder)
        base = Path(sys.executable if getattr(sys, "frozen", False) else __file__).parent
        self.folder.insert(0, str(base / "Recordings"))
        self.folder_button = self._button(body, "choose_folder", self._browse_folder, side="right")
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", pady=12)
        self.record = ctk.CTkCheckBox(row, text="")
        self.record.select(); self.record.pack(side="left", padx=(0, 22))
        self.stream = ctk.CTkCheckBox(row, text="")
        self.stream.deselect(); self.stream.pack(side="left")
        self.inputs += [self.record, self.stream]
        options = ctk.CTkFrame(body, fg_color="transparent")
        options.pack(fill="x")
        quality_frame = ctk.CTkFrame(options, fg_color="transparent")
        quality_frame.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.quality_label = self._label(quality_frame, "quality")
        self.quality = ctk.CTkOptionMenu(quality_frame, values=["480p", "720p", "1080p"]); self.quality.set("720p")
        self.quality.pack(fill="x"); self.inputs.append(self.quality)
        transport_frame = ctk.CTkFrame(options, fg_color="transparent")
        transport_frame.pack(side="left", fill="x", expand=True)
        self.transport_label = self._label(transport_frame, "transport")
        self.transport = ctk.CTkOptionMenu(transport_frame, values=["tcp", "udp"]); self.transport.set("tcp")
        self.transport.pack(fill="x"); self.inputs.append(self.transport)
        self.short_delay = ctk.CTkCheckBox(body, text=""); self.short_delay.select()
        self.short_delay.pack(anchor="w", pady=10); self.inputs.append(self.short_delay)
        times = ctk.CTkFrame(body, fg_color="transparent"); times.pack(fill="x")
        self.duration_label, self.duration_entry = self._small_entry(times, "duration", "0")
        self.start_delay_label, self.start_delay_entry = self._small_entry(times, "start_delay", "0")
        self.port_label, self.port_entry = self._small_entry(times, "port", "8765")
        actions = ctk.CTkFrame(body, fg_color="transparent"); actions.pack(fill="x", pady=16)
        self.start_button = self._button(actions, "start", self._start, side="left", fg_color="#e11d48", hover_color="#be123c")
        self.stop_button = self._button(actions, "stop", self._stop, side="left", state="disabled")
        self.preview_button = self._button(actions, "preview", self._preview, side="left", state="disabled")
        self.status_label = ctk.CTkLabel(body, text="", anchor="w", font=("Segoe UI", 14, "bold")); self.status_label.pack(fill="x")
        self.detail = ctk.CTkLabel(body, text="", anchor="w", justify="left", wraplength=700, text_color="#64748b"); self.detail.pack(fill="x", pady=6)
        self._static["links_title"] = ctk.CTkLabel(body, text="", anchor="w"); self._static["links_title"].pack(fill="x", pady=(8, 2))
        self.links = ctk.CTkTextbox(body, height=72); self.links.pack(fill="x")
        self.copy_button = self._button(body, "copy_links", self._copy_links, side="right")
        self._static["privacy"] = ctk.CTkLabel(body, text="", anchor="w", justify="left", text_color="#64748b"); self._static["privacy"].pack(fill="x", pady=8)
        self._links_text = None
        self._busy = None
        self.set_language(self.lang)
        self._poll()

    def tr(self, key, **kwargs):
        value = TEXT[self.lang].get(key, TEXT["EN"].get(key, key))
        return value.format(**kwargs) if kwargs else value

    def _label(self, parent, key, side=None):
        label = ctk.CTkLabel(parent, text=self.tr(key), anchor="w")
        if side == "left":
            label.pack(side="left", fill="x", expand=True, padx=(0, 8))
        else:
            label.pack(fill="x", pady=(8, 2))
        return label

    def _button(self, parent, key, command, side=None, **kwargs):
        btn = ctk.CTkButton(parent, text=self.tr(key), command=command, **kwargs)
        btn.pack(side=side or "top", anchor="e" if side is None else None, padx=8 if side == "left" else 0,
                 pady=4 if side is None else 0)
        self._buttons[key] = btn
        return btn

    def set_language(self, lang):
        self.lang = lang if lang in TEXT else "RU"
        self.title(self.tr("title"))
        for key in ("heading", "subtitle", "links_title", "privacy"):
            self._static[key].configure(text=self.tr(key))
        for key, label in (("url", self.url_label), ("folder", self.folder_label), ("quality", self.quality_label),
                           ("transport", self.transport_label), ("duration", self.duration_label),
                           ("start_delay", self.start_delay_label), ("port", self.port_label)):
            label.configure(text=self.tr(key))
        for key, button in self._buttons.items():
            button.configure(text=self.tr(key))
        self.show_url.configure(text=self.tr("show_url"))
        self.record.configure(text=self.tr("record")); self.stream.configure(text=self.tr("stream"))
        self.short_delay.configure(text=self.tr("short_delay"))
        source_values = [TEXT[self.lang]["sources"][k] for k in ("device", "camera", "obs", "file")]
        self.kind.configure(values=source_values)
        self.kind.set(TEXT[self.lang]["sources"][self.kind_code])
        if self.device_menu.get() in sum((list(t["sources"].values()) for t in TEXT.values()), []):
            self.device_menu.configure(values=[self.tr("device_empty")]); self.device_menu.set(self.tr("device_empty"))
        self._source_changed()
        self._refresh()

    def _selected_source_code(self):
        label = self.kind.get()
        return next((key for key, value in TEXT[self.lang]["sources"].items() if value == label), self.kind_code)

    def _small_entry(self, parent, label_key, default):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(side="left", fill="x", expand=True, padx=(0, 8))
        label = self._label(frame, label_key)
        entry = ctk.CTkEntry(frame, height=34); entry.insert(0, default); entry.pack(fill="x")
        self.inputs.append(entry)
        return label, entry

    def _source_changed(self, _value=None):
        self.kind_code = self._selected_source_code()
        code = self.kind_code
        self.file_button.configure(state="normal" if code == "file" and not self.session.busy else "disabled")
        self.device_menu.pack_forget(); self.refresh_devices.pack_forget()
        self.url.pack(fill="x"); self.show_url.pack(side="left", pady=6)
        self.refresh_devices.configure(state="disabled" if self.session.busy else "normal")
        if code == "device":
            self.url.pack_forget(); self.show_url.pack_forget()
            self.device_menu.pack(side="left", fill="x", expand=True, padx=(0, 8)); self.refresh_devices.pack(side="right")
            hint = "hint_device"
        elif code == "obs":
            if _value is not None:
                self.url.delete(0, "end"); self.url.insert(0, "rtmp://127.0.0.1:1935/live/volleystats")
                self.show_url.select(); self.url.configure(show="")
            hint = "hint_obs"
        elif code == "file":
            hint = "hint_file"
            if _value is not None and self.url.get().startswith("rtmp://"):
                self.url.delete(0, "end")
        else:
            hint = "hint_camera"
            if _value is not None and self.url.get().startswith("rtmp://"):
                self.url.delete(0, "end")
        self.source_hint.configure(text=self.tr(hint))

    def _browse_file(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[(self.tr("video_files"), "*.mp4 *.mkv *.avi *.mov *.ts"), (self.tr("all_files"), "*.*")])
        if path:
            self.url.delete(0, "end"); self.url.insert(0, path)

    def _refresh_devices(self):
        self.refresh_devices.configure(state="disabled", text=self.tr("search")); self.update_idletasks()
        try:
            devices = list_video_devices(); self.device_menu.configure(values=devices)
            if self.device_menu.get() not in devices:
                self.device_menu.set(next((x for x in devices if "obs" in x.lower()), devices[0]))
            self.source_hint.configure(text=self.tr("found", count=len(devices)))
        except ValueError as exc:
            message = str(exc)
            if "DirectShow" in message: message = self.tr("err_no_dshow")
            elif "Камеры не найдены" in message: message = self.tr("err_no_devices")
            messagebox.showinfo(self.tr("devices_title"), message, parent=self)
        finally:
            self.refresh_devices.configure(state="normal", text=self.tr("refresh"))

    def _browse_folder(self):
        path = filedialog.askdirectory(parent=self)
        if path:
            self.folder.delete(0, "end"); self.folder.insert(0, path)

    def _localize_error(self, error):
        value = str(error)
        for source, key in {
            "Укажите прямой адрес видеопотока rtsp://, http:// или https://.": "err_camera",
            "Видеофайл не найден.": "err_file", "Выберите камеру или OBS Virtual Camera.": "err_device",
            "Включите запись или трансляцию.": "err_record_stream", "Неверные параметры видео.": "err_params",
            "Порт должен быть от 1024 до 65535.": "err_port", "Выберите папку записи.": "err_folder",
            "Неизвестный источник видео.": "err_unknown",
        }.items():
            if value == source: return self.tr(key)
        if value.startswith("Адрес приёма OBS:"): return self.tr("err_obs")
        if value.startswith("Время должно быть конечным") or "could not convert string to float" in value:
            return self.tr("err_time")
        if "invalid literal for int()" in value:
            return self.tr("err_port")
        return value

    def _start(self):
        try:
            code = self._selected_source_code()
            source = self.device_menu.get() if code == "device" else self.url.get().strip()
            config = CaptureConfig(source=source, folder=self.folder.get().strip(), quality=self.quality.get(),
                                   record=bool(self.record.get()), stream=bool(self.stream.get()), port=int(self.port_entry.get()),
                                   duration=float(self.duration_entry.get().replace(",", ".")) * 60,
                                   start_delay=float(self.start_delay_entry.get().replace(",", ".")) * 60,
                                   short_delay=bool(self.short_delay.get()), transport=self.transport.get(),
                                   source_kind=code)
            self.session.start(config)
        except (ValueError, OSError) as exc:
            messagebox.showerror(self.tr("error_title"), self._localize_error(exc), parent=self)
        self._refresh()

    def _stop(self):
        self.session.stop(); self._refresh()

    def _preview(self):
        self.master.show_embedded_video()

    def _copy_links(self):
        links = self.session.lan_urls()
        if links:
            self.clipboard_clear(); self.clipboard_append("\n".join(links))

    def _poll(self):
        if not self.winfo_exists():
            return
        self._refresh()
        self.after(500, self._poll)

    def _refresh(self):
        status = self.session.status(); busy = self.session.busy
        if busy != self._busy:
            self._busy = busy
            for widget in self.inputs: widget.configure(state="disabled" if busy else "normal")
            self.start_button.configure(state="disabled" if busy else "normal")
            self.stop_button.configure(state="normal" if busy else "disabled")
            self._source_changed()
        self.preview_button.configure(state="normal" if self.session.server else "disabled")
        names = {"idle": "ready", "scheduled": "scheduled", "connecting": "connecting", "running": "running",
                 "stopping": "stopping", "stopped": "stopped", "error": "error"}
        seconds = int(status["elapsed"])
        label = f"{self.tr(names.get(status['state'], 'error'))}  ·  {seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}"
        if status["state"] == "connecting" and self.session.config.source_kind == "obs": label = self.tr("wait_obs")
        if status["state"] == "scheduled": label += f"  ·  {self.tr('start_in', seconds=int(status['scheduled_in']))}"
        self.status_label.configure(text=label)
        detail = self._localize_error(status["error"]) if status["error"] else ""
        if self.session.directory:
            filename = "recording.mp4" if status["record"] else self.tr("live_buffer")
            detail += ("\n" if detail else "") + str(self.session.directory / filename)
        self.detail.configure(text=detail)
        links = "\n".join(self.session.lan_urls()) or self.tr("no_links")
        if links != self._links_text:
            self._links_text = links; self.links.configure(state="normal")
            self.links.delete("1.0", "end"); self.links.insert("1.0", links); self.links.configure(state="disabled")
