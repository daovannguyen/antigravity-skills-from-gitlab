"""Giao diện đồ họa (CustomTkinter) cho ứng dụng YouTube MP3 Downloader."""

from __future__ import annotations

import queue
import threading
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from downloader import (
    DEFAULT_BITRATE,
    DEFAULT_LINKS_FILE,
    DEFAULT_OUTPUT_DIR,
    VALID_BITRATES,
    DownloadSummary,
    YoutubeMp3Downloader,
    check_ffmpeg,
    parse_links_file,
)

BASE_DIR = Path(__file__).resolve().parent


def _resolve_relative_path(raw_path: str) -> Path:
    """Giải mã đường dẫn tương đối theo thư mục chứa mã nguồn."""
    cleaned = raw_path.strip()
    candidate = Path(cleaned)
    if candidate.is_absolute():
        return candidate
    return (BASE_DIR / candidate).resolve()


def _format_display_path(selected_path: str) -> str:
    """Ưu tiên hiển thị đường dẫn tương đối ./ nếu nằm trong thư mục mã nguồn."""
    target = Path(selected_path).resolve()
    try:
        rel = target.relative_to(BASE_DIR)
        return f"./{rel.as_posix()}"
    except ValueError:
        return str(target)


class YoutubeMp3App(ctk.CTk):
    """Cửa sổ chính của ứng dụng tải MP3 YouTube từ file .txt."""

    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.title("YouTube MP3 Downloader")
        self.geometry("800x620")
        self.minsize(700, 540)

        self._ui_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self._stop_event = threading.Event()
        self._worker_thread: threading.Thread | None = None
        self._is_downloading = False

        self._links_var = ctk.StringVar(value=DEFAULT_LINKS_FILE)
        self._output_var = ctk.StringVar(value=DEFAULT_OUTPUT_DIR)
        self._bitrate_var = ctk.StringVar(value=DEFAULT_BITRATE)
        self._add_index_var = ctk.BooleanVar(value=False)
        self._overall_status_var = ctk.StringVar(value="Tiến trình tổng: 0 / 0 (0%)")
        self._item_status_var = ctk.StringVar(value="Video hiện tại: Chưa bắt đầu")

        self._build_layout()
        self._refresh_ffmpeg_banner()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(100, self._poll_queue)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # 1. Banner cảnh báo FFmpeg (ẩn nếu máy đã có FFmpeg)
        self._ffmpeg_banner = ctk.CTkFrame(self, fg_color="#7f1d1d", corner_radius=8)
        self._ffmpeg_label = ctk.CTkLabel(
            self._ffmpeg_banner,
            text=(
                "Chưa tìm thấy FFmpeg trên máy! Hãy cài bằng lệnh:\n"
                "winget install Gyan.FFmpeg   (sau đó đóng và mở lại run.bat)"
            ),
            text_color="#fef2f2",
            justify="left",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self._ffmpeg_label.pack(padx=12, pady=10, anchor="w")

        # 2. Khung chọn đường dẫn đầu vào / đầu ra
        path_frame = ctk.CTkFrame(self)
        path_frame.grid(row=1, column=0, padx=16, pady=(14, 8), sticky="ew")
        path_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(path_frame, text="File danh sách (.txt):").grid(
            row=0, column=0, padx=(12, 8), pady=(12, 6), sticky="w"
        )
        self._links_entry = ctk.CTkEntry(path_frame, textvariable=self._links_var)
        self._links_entry.grid(row=0, column=1, padx=4, pady=(12, 6), sticky="ew")
        self._browse_links_btn = ctk.CTkButton(
            path_frame, text="Chọn file...", width=110, command=self._browse_links_file
        )
        self._browse_links_btn.grid(row=0, column=2, padx=(6, 12), pady=(12, 6))

        ctk.CTkLabel(path_frame, text="Thư mục lưu MP3:").grid(
            row=1, column=0, padx=(12, 8), pady=(6, 12), sticky="w"
        )
        self._output_entry = ctk.CTkEntry(path_frame, textvariable=self._output_var)
        self._output_entry.grid(row=1, column=1, padx=4, pady=(6, 12), sticky="ew")
        self._browse_output_btn = ctk.CTkButton(
            path_frame, text="Chọn thư mục...", width=110, command=self._browse_output_dir
        )
        self._browse_output_btn.grid(row=1, column=2, padx=(6, 12), pady=(6, 12))

        # 3. Khung tùy chọn MP3 & Nút bắt đầu
        options_frame = ctk.CTkFrame(self)
        options_frame.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        options_frame.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(options_frame, text="Chất lượng MP3 (kbps):").grid(
            row=0, column=0, padx=(12, 8), pady=12, sticky="w"
        )
        self._bitrate_menu = ctk.CTkOptionMenu(
            options_frame,
            values=list(VALID_BITRATES),
            variable=self._bitrate_var,
            width=100,
        )
        self._bitrate_menu.grid(row=0, column=1, padx=(0, 16), pady=12, sticky="w")

        self._index_checkbox = ctk.CTkCheckBox(
            options_frame,
            text="Đánh số thứ tự tên file (001_TenBai.mp3)",
            variable=self._add_index_var,
        )
        self._index_checkbox.grid(row=0, column=2, padx=(0, 16), pady=12, sticky="w")

        self._start_btn = ctk.CTkButton(
            options_frame,
            text="Bắt đầu tải MP3",
            width=150,
            font=ctk.CTkFont(weight="bold"),
            command=self._start_download,
        )
        self._start_btn.grid(row=0, column=4, padx=(8, 12), pady=12, sticky="e")

        # 4. Thanh tiến trình tách riêng: Tiến trình tổng & Video hiện tại
        progress_frame = ctk.CTkFrame(self)
        progress_frame.grid(row=3, column=0, padx=16, pady=6, sticky="ew")
        progress_frame.grid_columnconfigure(0, weight=1)

        self._overall_status_label = ctk.CTkLabel(
            progress_frame,
            textvariable=self._overall_status_var,
            anchor="w",
            font=ctk.CTkFont(weight="bold"),
        )
        self._overall_status_label.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="ew")

        self._overall_progress_bar = ctk.CTkProgressBar(progress_frame)
        self._overall_progress_bar.set(0.0)
        self._overall_progress_bar.grid(row=1, column=0, padx=12, pady=(0, 10), sticky="ew")

        self._item_status_label = ctk.CTkLabel(
            progress_frame,
            textvariable=self._item_status_var,
            anchor="w",
        )
        self._item_status_label.grid(row=2, column=0, padx=12, pady=(0, 4), sticky="ew")

        self._item_progress_bar = ctk.CTkProgressBar(progress_frame, progress_color="#16a34a")
        self._item_progress_bar.set(0.0)
        self._item_progress_bar.grid(row=3, column=0, padx=12, pady=(0, 12), sticky="ew")

        # 5. Khung Log trạng thái từng link
        log_frame = ctk.CTkFrame(self)
        log_frame.grid(row=4, column=0, padx=16, pady=(6, 16), sticky="nsew")
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            log_frame, text="Nhật ký tải (Log):", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        self._log_box = ctk.CTkTextbox(log_frame, state="disabled", wrap="word")
        self._log_box.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")

    def _refresh_ffmpeg_banner(self) -> bool:
        ffmpeg_path = check_ffmpeg()
        if ffmpeg_path:
            self._ffmpeg_banner.grid_forget()
            return True
        self._ffmpeg_banner.grid(row=0, column=0, padx=16, pady=(14, 0), sticky="ew")
        return False

    def _browse_links_file(self) -> None:
        initial_dir = str(BASE_DIR)
        selected = filedialog.askopenfilename(
            title="Chọn file danh sách link YouTube (.txt)",
            initialdir=initial_dir,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if selected:
            self._links_var.set(_format_display_path(selected))

    def _browse_output_dir(self) -> None:
        initial_dir = str(BASE_DIR)
        selected = filedialog.askdirectory(
            title="Chọn thư mục lưu file MP3",
            initialdir=initial_dir,
        )
        if selected:
            self._output_var.set(_format_display_path(selected))

    def _append_log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._log_box.configure(state="normal")
        self._log_box.insert("end", f"[{timestamp}] {message}\n")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self._links_entry.configure(state=state)
        self._output_entry.configure(state=state)
        self._browse_links_btn.configure(state=state)
        self._browse_output_btn.configure(state=state)
        self._bitrate_menu.configure(state=state)
        self._index_checkbox.configure(state=state)
        self._start_btn.configure(
            state=state,
            text="Bắt đầu tải MP3" if enabled else "Đang tải tuần tự...",
        )

    def _start_download(self) -> None:
        if self._is_downloading:
            return

        if not self._refresh_ffmpeg_banner():
            messagebox.showwarning(
                "Thiếu FFmpeg",
                "Không tìm thấy FFmpeg trên hệ thống.\n\n"
                "Vui lòng mở PowerShell/CMD và chạy lệnh:\n"
                "    winget install Gyan.FFmpeg\n\n"
                "Sau khi cài xong, hãy đóng cửa sổ này và chạy lại run.bat.",
            )
            return

        raw_links = self._links_var.get().strip()
        raw_output = self._output_var.get().strip()
        if not raw_links or not raw_output:
            messagebox.showwarning(
                "Thiếu đường dẫn",
                "Vui lòng nhập đầy đủ đường dẫn file .txt và thư mục lưu MP3.",
            )
            return

        links_path = _resolve_relative_path(raw_links)
        output_dir = _resolve_relative_path(raw_output)

        try:
            links = parse_links_file(links_path)
        except FileNotFoundError:
            self._append_log(
                f"[Lỗi] Không tìm thấy file: {links_path}. "
                "Hãy tạo file links.txt (mỗi dòng 1 link YouTube) hoặc chọn file khác."
            )
            messagebox.showwarning(
                "Không tìm thấy file .txt",
                f"Không tìm thấy file:\n{links_path}\n\n"
                "Hãy tạo file links.txt ngay trong thư mục ứng dụng hoặc bấm 'Chọn file...'.",
            )
            return
        except Exception as exc:  # noqa: BLE001
            self._append_log(f"[Lỗi] Không thể đọc file .txt: {exc}")
            messagebox.showerror("Lỗi đọc file", f"Không thể đọc file .txt:\n{exc}")
            return

        if not links:
            self._append_log("[Thông báo] File .txt không có link hợp lệ nào (trống hoặc toàn dòng #).")
            messagebox.showinfo(
                "Danh sách trống",
                "File .txt hiện không có dòng link nào để tải.",
            )
            return

        self._is_downloading = True
        self._stop_event.clear()
        self._set_controls_enabled(False)
        self._overall_progress_bar.set(0.0)
        self._item_progress_bar.set(0.0)
        self._overall_status_var.set(f"Tiến trình tổng: 0 / {len(links)} (0%)")
        self._item_status_var.set("Video hiện tại: Đang chuẩn bị...")
        self._append_log(
            f"Bắt đầu tải {len(links)} link | Bitrate: {self._bitrate_var.get()} kbps | "
            f"Đánh số: {'Có' if self._add_index_var.get() else 'Không'} | Lưu tại: {output_dir}"
        )

        bitrate = self._bitrate_var.get()
        add_index = self._add_index_var.get()

        self._worker_thread = threading.Thread(
            target=self._run_worker,
            args=(links, output_dir, bitrate, add_index),
            daemon=True,
        )
        self._worker_thread.start()

    def _run_worker(
        self,
        links: list[str],
        output_dir: Path,
        bitrate: str,
        add_index: bool,
    ) -> None:
        downloader = YoutubeMp3Downloader(
            output_dir=output_dir,
            bitrate=bitrate,
            add_index=add_index,
            log_callback=lambda msg: self._ui_queue.put(("log", msg)),
            progress_callback=lambda done, total: self._ui_queue.put(("progress", (done, total))),
            item_progress_callback=lambda ratio, text: self._ui_queue.put(("item_progress", (ratio, text))),
            stop_event=self._stop_event,
        )
        try:
            summary = downloader.download_batch(links)
            self._ui_queue.put(("done", summary))
        except Exception as exc:  # noqa: BLE001
            self._ui_queue.put(("error", str(exc)))

    def _poll_queue(self) -> None:
        while True:
            try:
                event_type, payload = self._ui_queue.get_nowait()
            except queue.Empty:
                break

            if event_type == "log":
                self._append_log(str(payload))
            elif event_type == "progress":
                done, total = payload  # type: ignore[misc]
                ratio = (done / total) if total > 0 else 0.0
                percent = int(ratio * 100)
                self._overall_progress_bar.set(ratio)
                self._overall_status_var.set(f"Tiến trình tổng: {done} / {total} ({percent}%)")
            elif event_type == "item_progress":
                ratio, text = payload  # type: ignore[misc]
                self._item_progress_bar.set(min(max(float(ratio), 0.0), 1.0))
                self._item_status_var.set(f"Video hiện tại: {text}")
            elif event_type == "done":
                summary: DownloadSummary = payload  # type: ignore[assignment]
                self._is_downloading = False
                self._set_controls_enabled(True)
                self._overall_status_var.set(
                    f"Tiến trình tổng: Hoàn tất — Thành công: {summary.succeeded} | "
                    f"Bỏ qua: {summary.skipped} | Lỗi: {summary.failed}"
                )
            elif event_type == "error":
                self._is_downloading = False
                self._set_controls_enabled(True)
                self._append_log(f"[Lỗi nghiêm trọng] {payload}")
                self._overall_status_var.set("Tiến trình tổng: Phiên tải bị gián đoạn do lỗi.")

        self.after(100, self._poll_queue)

    def _on_close(self) -> None:
        if self._is_downloading:
            if not messagebox.askyesno(
                "Đang tải xuống",
                "Quá trình tải vẫn đang chạy. Bạn có chắc muốn đóng ứng dụng không?",
            ):
                return
            self._stop_event.set()
        self.destroy()
