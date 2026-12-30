"""Giao diện Desktop GUI (CustomTkinter) cho ứng dụng tải hàng loạt video YouTube."""

from __future__ import annotations

import os
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from downloader import BatchSummary, ProgressEvent, QUALITY_OPTIONS, download_batch, has_ffmpeg
from parser import parse_links_file


class YouTubeDownloaderApp(ctk.CTk):
    """Cửa sổ chính của ứng dụng tải hàng loạt video YouTube."""

    def __init__(self, app_dir: Path) -> None:
        super().__init__()

        self.app_dir = app_dir
        self.default_output_dir = self.app_dir / "downloads"
        self.default_output_dir.mkdir(parents=True, exist_ok=True)

        self._is_downloading = False

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.title("YouTube Batch Downloader")
        self.geometry("760x580")
        self.minsize(680, 520)

        self._file_var = ctk.StringVar(value="")
        self._output_var = ctk.StringVar(value=str(self.default_output_dir))
        self._quality_var = ctk.StringVar(value="1080p")

        self._build_ui()
        self._check_environment_on_start()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Vùng 1: Cấu hình đầu vào, thư mục lưu và chất lượng ---
        config_frame = ctk.CTkFrame(self)
        config_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        config_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(config_frame, text="Tệp danh sách (.txt / .csv):").grid(
            row=0, column=0, padx=(12, 8), pady=(12, 6), sticky="w"
        )
        self._file_entry = ctk.CTkEntry(
            config_frame,
            textvariable=self._file_var,
            placeholder_text="Chọn tệp .txt hoặc .csv chứa danh sách link YouTube...",
        )
        self._file_entry.grid(row=0, column=1, padx=4, pady=(12, 6), sticky="ew")
        self._browse_file_btn = ctk.CTkButton(
            config_frame, text="Chọn tệp...", width=110, command=self._choose_input_file
        )
        self._browse_file_btn.grid(row=0, column=2, padx=(6, 12), pady=(12, 6))

        ctk.CTkLabel(config_frame, text="Thư mục lưu video:").grid(
            row=1, column=0, padx=(12, 8), pady=6, sticky="w"
        )
        self._output_entry = ctk.CTkEntry(config_frame, textvariable=self._output_var)
        self._output_entry.grid(row=1, column=1, padx=4, pady=6, sticky="ew")

        dir_btn_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        dir_btn_frame.grid(row=1, column=2, padx=(6, 12), pady=6, sticky="e")
        self._browse_dir_btn = ctk.CTkButton(
            dir_btn_frame, text="Chọn thư mục", width=110, command=self._choose_output_dir
        )
        self._browse_dir_btn.pack(side="left")

        ctk.CTkLabel(config_frame, text="Chất lượng video (.mp4):").grid(
            row=2, column=0, padx=(12, 8), pady=(6, 12), sticky="w"
        )
        quality_row = ctk.CTkFrame(config_frame, fg_color="transparent")
        quality_row.grid(row=2, column=1, columnspan=2, padx=(4, 12), pady=(6, 12), sticky="ew")

        self._quality_menu = ctk.CTkOptionMenu(
            quality_row,
            variable=self._quality_var,
            values=list(QUALITY_OPTIONS),
            width=140,
        )
        self._quality_menu.pack(side="left")

        self._open_dir_btn = ctk.CTkButton(
            quality_row,
            text="Mở thư mục lưu",
            width=130,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self._open_output_dir,
        )
        self._open_dir_btn.pack(side="right")

        # --- Vùng 2: Nút tải và thanh tiến trình ---
        progress_frame = ctk.CTkFrame(self)
        progress_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        progress_frame.grid_columnconfigure(0, weight=1)

        self._start_btn = ctk.CTkButton(
            progress_frame,
            text="Bắt đầu tải",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._start_download,
        )
        self._start_btn.grid(row=0, column=0, padx=12, pady=(12, 10), sticky="ew")

        self._video_status_label = ctk.CTkLabel(
            progress_frame, text="Sẵn sàng. Hãy chọn tệp danh sách để bắt đầu.", anchor="w"
        )
        self._video_status_label.grid(row=1, column=0, padx=12, pady=(0, 4), sticky="ew")

        self._video_progress = ctk.CTkProgressBar(progress_frame)
        self._video_progress.set(0.0)
        self._video_progress.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="ew")

        self._overall_status_label = ctk.CTkLabel(
            progress_frame,
            text="Tổng tiến độ: 0/0 | Thành công: 0 | Bỏ qua: 0 | Lỗi: 0",
            anchor="w",
        )
        self._overall_status_label.grid(row=3, column=0, padx=12, pady=(0, 4), sticky="ew")

        self._overall_progress = ctk.CTkProgressBar(progress_frame)
        self._overall_progress.set(0.0)
        self._overall_progress.grid(row=4, column=0, padx=12, pady=(0, 12), sticky="ew")

        # --- Vùng 3: Nhật ký trạng thái ---
        log_frame = ctk.CTkFrame(self)
        log_frame.grid(row=2, column=0, padx=16, pady=(8, 16), sticky="nsew")
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(log_frame, text="Nhật ký tải:").grid(
            row=0, column=0, padx=12, pady=(10, 4), sticky="w"
        )

        self._log_box = ctk.CTkTextbox(log_frame, state="disabled", wrap="word")
        self._log_box.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")

    def _check_environment_on_start(self) -> None:
        self._append_log(f"Thư mục lưu mặc định: {self.default_output_dir}")
        if has_ffmpeg():
            self._append_log("Kiểm tra môi trường: Đã sẵn sàng ffmpeg (hỗ trợ ghép 1080p+ ra .mp4).")
        else:
            self._append_log(
                "Cảnh báo: Chưa phát hiện ffmpeg. Nhiều video YouTube tách riêng hình và tiếng nên "
                "cần ffmpeg để ghép. Hãy chạy lại run.bat (hoặc pip install -r requirements.txt) "
                "để tự cài gói ffmpeg tích hợp."
            )

    def _choose_input_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Chọn tệp danh sách link YouTube",
            initialdir=str(self.app_dir),
            filetypes=[
                ("Danh sách link (*.txt;*.csv)", "*.txt *.csv"),
                ("Text files (*.txt)", "*.txt"),
                ("CSV files (*.csv)", "*.csv"),
            ],
        )
        if selected:
            self._file_var.set(selected)

    def _choose_output_dir(self) -> None:
        selected = filedialog.askdirectory(
            title="Chọn thư mục lưu video",
            initialdir=self._output_var.get() or str(self.default_output_dir),
        )
        if selected:
            self._output_var.set(selected)

    def _open_output_dir(self) -> None:
        target = Path(self._output_var.get().strip() or self.default_output_dir)
        target.mkdir(parents=True, exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(str(target))

    def _append_log(self, message: str) -> None:
        self._log_box.configure(state="normal")
        self._log_box.insert("end", f"{message}\n")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self._file_entry.configure(state=state)
        self._browse_file_btn.configure(state=state)
        self._output_entry.configure(state=state)
        self._browse_dir_btn.configure(state=state)
        self._quality_menu.configure(state=state)
        self._start_btn.configure(
            state=state, text="Bắt đầu tải" if enabled else "Đang tải danh sách..."
        )

    def _start_download(self) -> None:
        if self._is_downloading:
            return

        input_path = self._file_var.get().strip()
        output_dir = self._output_var.get().strip() or str(self.default_output_dir)
        quality = self._quality_var.get()

        if not input_path:
            messagebox.showwarning("Thiếu tệp đầu vào", "Vui lòng chọn tệp .txt hoặc .csv.")
            return

        try:
            parsed = parse_links_file(input_path)
        except Exception as exc:
            messagebox.showerror("Lỗi đọc tệp", str(exc))
            return

        if parsed.duplicate_count > 0:
            self._append_log(f"[LỌC DANH SÁCH] Đã tự động bỏ qua {parsed.duplicate_count} link trùng lặp.")
        if parsed.invalid_lines:
            self._append_log(
                f"[LỌC DANH SÁCH] Bỏ qua {len(parsed.invalid_lines)} dòng không phải URL YouTube hợp lệ."
            )
            for bad_line in parsed.invalid_lines[:5]:
                self._append_log(f"  - {bad_line}")
            if len(parsed.invalid_lines) > 5:
                self._append_log(f"  - ... và {len(parsed.invalid_lines) - 5} dòng khác.")

        if not parsed.urls:
            messagebox.showwarning(
                "Không có link hợp lệ",
                "Không tìm thấy URL YouTube hợp lệ nào trong tệp bạn chọn.",
            )
            return

        self._output_var.set(output_dir)
        self._is_downloading = True
        self._set_controls_enabled(False)
        self._video_progress.set(0.0)
        self._overall_progress.set(0.0)
        self._append_log(
            f"--- Bắt đầu phiên tải {len(parsed.urls)} video (chất lượng: {quality}) ---"
        )

        # Chạy tải tuần tự trên đúng 1 background thread để UI không bao giờ bị đơ
        worker = threading.Thread(
            target=self._run_download_worker,
            args=(parsed.urls, output_dir, quality),
            daemon=True,
        )
        worker.start()

    def _run_download_worker(self, urls: list[str], output_dir: str, quality: str) -> None:
        try:
            summary = download_batch(
                urls=urls,
                output_dir=output_dir,
                quality=quality,
                on_log=lambda msg: self.after(0, self._append_log, msg),
                on_progress=lambda evt: self.after(0, self._handle_progress, evt),
            )
            self.after(0, self._on_download_complete, summary)
        except Exception as exc:
            self.after(0, self._on_download_crash, str(exc))

    def _handle_progress(self, event: ProgressEvent) -> None:
        percent_ratio = min(max(event.video_percent / 100.0, 0.0), 1.0)
        self._video_progress.set(percent_ratio)

        speed_suffix = f" ({event.speed_text})" if event.speed_text else ""
        self._video_status_label.configure(
            text=f"{event.status_text} — {event.video_percent:.1f}%{speed_suffix}"
        )

        done_count = event.succeeded + event.skipped + event.failed
        overall_ratio = (done_count / event.total) if event.total > 0 else 0.0
        self._overall_progress.set(min(max(overall_ratio, 0.0), 1.0))
        self._overall_status_label.configure(
            text=(
                f"Tổng tiến độ: {done_count}/{event.total} | "
                f"Thành công: {event.succeeded} | Bỏ qua: {event.skipped} | Lỗi: {event.failed}"
            )
        )

    def _on_download_complete(self, summary: BatchSummary) -> None:
        self._is_downloading = False
        self._set_controls_enabled(True)
        self._overall_progress.set(1.0 if summary.total > 0 else 0.0)
        self._video_status_label.configure(text="Đã hoàn tất toàn bộ danh sách.")
        self._overall_status_label.configure(
            text=(
                f"Tổng tiến độ: {summary.total}/{summary.total} | "
                f"Thành công: {summary.succeeded} | Bỏ qua: {summary.skipped} | Lỗi: {summary.failed}"
            )
        )

        detail = (
            f"Tổng số video: {summary.total}\n"
            f"- Thành công: {summary.succeeded}\n"
            f"- Bỏ qua (đã tồn tại): {summary.skipped}\n"
            f"- Thất bại: {summary.failed}"
        )
        if summary.failed_file_path:
            detail += f"\n\nDanh sách link lỗi đã lưu tại:\n{summary.failed_file_path}"

        messagebox.showinfo("Hoàn tất phiên tải", detail)

    def _on_download_crash(self, error_message: str) -> None:
        self._is_downloading = False
        self._set_controls_enabled(True)
        self._append_log(f"[LỖI NGHIÊM TRỌNG] {error_message}")
        messagebox.showerror("Lỗi không mong muốn", error_message)
