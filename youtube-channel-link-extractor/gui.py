from __future__ import annotations

import logging
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from extractor import (
    ExtractionCancelled,
    ExtractionError,
    ExtractionResult,
    build_default_filename,
    extract_channel_links,
    resolve_unique_filepath,
    sanitize_filename,
    write_links_file,
)


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_RELATIVE_OUTPUT = "./output"
LOGS_DIR = BASE_DIR / "logs"


def _setup_logger() -> logging.Logger:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("youtube_channel_link_extractor")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(LOGS_DIR / "app.log", encoding="utf-8")
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S")
        )
        logger.addHandler(handler)
    return logger


LOGGER = _setup_logger()


class ChannelLinkExtractorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("YouTube Channel Link Extractor")
        self.root.geometry("740x560")
        self.root.minsize(660, 500)

        self._event_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self._cancel_event: threading.Event | None = None
        self._worker_thread: threading.Thread | None = None
        self._last_saved_path: Path | None = None

        self.url_var = tk.StringVar()
        self.videos_var = tk.BooleanVar(value=True)
        self.shorts_var = tk.BooleanVar(value=False)
        self.streams_var = tk.BooleanVar(value=False)
        self.output_dir_var = tk.StringVar(value=DEFAULT_RELATIVE_OUTPUT)
        self.filename_var = tk.StringVar()
        self.auto_number_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Sẵn sàng. Dán link kênh YouTube và bấm Xuất file.")

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(100, self._poll_queue)

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=14)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Label(
            container,
            text="Xuất toàn bộ link video kênh YouTube ra file .txt",
            font=("Segoe UI", 13, "bold"),
        )
        header.pack(anchor=tk.W, pady=(0, 10))

        # 1. Channel URL section
        url_frame = ttk.LabelFrame(container, text="1. Đường link kênh YouTube", padding=10)
        url_frame.pack(fill=tk.X, pady=(0, 10))

        url_row = ttk.Frame(url_frame)
        url_row.pack(fill=tk.X)

        self.url_entry = ttk.Entry(url_row, textvariable=self.url_var)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.paste_btn = ttk.Button(url_row, text="Dán", width=8, command=self._paste_url)
        self.paste_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.clear_url_btn = ttk.Button(url_row, text="Xóa", width=8, command=self._clear_url)
        self.clear_url_btn.pack(side=tk.LEFT)

        ttk.Label(
            url_frame,
            text="Hỗ trợ: @handle, /channel/UC..., /c/..., /user/... (có hoặc không có /videos)",
            foreground="#555555",
        ).pack(anchor=tk.W, pady=(6, 0))

        # 2. Content types section
        tabs_frame = ttk.LabelFrame(container, text="2. Loại nội dung cần lấy", padding=10)
        tabs_frame.pack(fill=tk.X, pady=(0, 10))

        self.videos_chk = ttk.Checkbutton(
            tabs_frame, text="Videos (video dài thông thường)", variable=self.videos_var
        )
        self.videos_chk.pack(side=tk.LEFT, padx=(0, 18))

        self.shorts_chk = ttk.Checkbutton(
            tabs_frame, text="Shorts", variable=self.shorts_var
        )
        self.shorts_chk.pack(side=tk.LEFT, padx=(0, 18))

        self.streams_chk = ttk.Checkbutton(
            tabs_frame, text="Livestreams", variable=self.streams_var
        )
        self.streams_chk.pack(side=tk.LEFT)

        # 3. Output settings section
        out_frame = ttk.LabelFrame(container, text="3. Nơi lưu & Tên file .txt", padding=10)
        out_frame.pack(fill=tk.X, pady=(0, 10))

        dir_row = ttk.Frame(out_frame)
        dir_row.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(dir_row, text="Thư mục lưu:", width=14).pack(side=tk.LEFT)
        self.dir_entry = ttk.Entry(dir_row, textvariable=self.output_dir_var)
        self.dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.browse_btn = ttk.Button(
            dir_row, text="Chọn thư mục...", command=self._choose_output_dir
        )
        self.browse_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.open_dir_btn = ttk.Button(
            dir_row, text="Mở thư mục", command=self._open_output_dir
        )
        self.open_dir_btn.pack(side=tk.LEFT)

        name_row = ttk.Frame(out_frame)
        name_row.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(name_row, text="Tên file (tùy chọn):", width=14).pack(side=tk.LEFT)
        self.filename_entry = ttk.Entry(name_row, textvariable=self.filename_var)
        self.filename_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(
            out_frame,
            text="Để trống sẽ tự đặt theo tên kênh (vd: ten_kenh_links.txt). Mặc định lưu tại ./output cùng thư mục chương trình.",
            foreground="#555555",
        ).pack(anchor=tk.W, pady=(0, 6))

        self.auto_number_chk = ttk.Checkbutton(
            out_frame,
            text="Tự thêm hậu tố (_1, _2...) nếu trùng tên file (bỏ chọn để hỏi xác nhận ghi đè)",
            variable=self.auto_number_var,
        )
        self.auto_number_chk.pack(anchor=tk.W)

        # 4. Action buttons
        action_row = ttk.Frame(container)
        action_row.pack(fill=tk.X, pady=(2, 10))

        self.start_btn = ttk.Button(
            action_row, text="Xuất file .txt", command=self._start_extraction
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.cancel_btn = ttk.Button(
            action_row, text="Hủy", command=self._cancel_extraction, state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.progress_bar = ttk.Progressbar(action_row, mode="indeterminate")
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 5. Status & log
        status_label = ttk.Label(container, textvariable=self.status_var, font=("Segoe UI", 9, "bold"))
        status_label.pack(anchor=tk.W, pady=(0, 6))

        log_frame = ttk.Frame(container)
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(
            log_frame,
            height=9,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Consolas", 9),
        )
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.configure(yscrollcommand=scrollbar.set)

    def _append_log(self, message: str, level: str = "info") -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)
        if level == "error":
            LOGGER.error(message)
        elif level == "warning":
            LOGGER.warning(message)
        else:
            LOGGER.info(message)

    def _clear_log(self) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _paste_url(self) -> None:
        try:
            clip = self.root.clipboard_get().strip()
        except tk.TclError:
            return
        if clip:
            self.url_var.set(clip)

    def _clear_url(self) -> None:
        self.url_var.set("")
        self.url_entry.focus_set()

    def _resolve_output_dir(self) -> Path:
        raw = self.output_dir_var.get().strip() or DEFAULT_RELATIVE_OUTPUT
        path = Path(raw)
        if not path.is_absolute():
            path = (BASE_DIR / path).resolve()
        return path

    def _choose_output_dir(self) -> None:
        current = self._resolve_output_dir()
        initial = str(current if current.exists() else BASE_DIR)
        selected = filedialog.askdirectory(initialdir=initial, title="Chọn thư mục lưu file .txt")
        if not selected:
            return
        selected_path = Path(selected).resolve()
        try:
            rel = selected_path.relative_to(BASE_DIR)
            self.output_dir_var.set(f"./{rel.as_posix()}" if str(rel) != "." else ".")
        except ValueError:
            self.output_dir_var.set(str(selected_path))

    def _open_output_dir(self) -> None:
        target = self._resolve_output_dir()
        target.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(target))
        except OSError as exc:
            messagebox.showerror("Lỗi mở thư mục", f"Không thể mở thư mục:\n{exc}")

    def _set_running_state(self, running: bool) -> None:
        widget_state = tk.DISABLED if running else tk.NORMAL
        for widget in (
            self.url_entry,
            self.paste_btn,
            self.clear_url_btn,
            self.videos_chk,
            self.shorts_chk,
            self.streams_chk,
            self.dir_entry,
            self.browse_btn,
            self.filename_entry,
            self.auto_number_chk,
            self.start_btn,
        ):
            widget.configure(state=widget_state)

        self.cancel_btn.configure(state=tk.NORMAL if running else tk.DISABLED)
        if running:
            self.progress_bar.start(12)
        else:
            self.progress_bar.stop()

    def _start_extraction(self) -> None:
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Thiếu đường link", "Vui lòng dán đường link kênh YouTube.")
            self.url_entry.focus_set()
            return

        selected_tabs: list[str] = []
        if self.videos_var.get():
            selected_tabs.append("videos")
        if self.shorts_var.get():
            selected_tabs.append("shorts")
        if self.streams_var.get():
            selected_tabs.append("streams")

        if not selected_tabs:
            messagebox.showwarning(
                "Chưa chọn loại nội dung",
                "Vui lòng tick ít nhất một mục (Videos, Shorts hoặc Livestreams).",
            )
            return

        self._clear_log()
        self._set_running_state(True)
        self.status_var.set("Đang khởi tạo quá trình quét kênh...")
        self._append_log(f"Bắt đầu quét kênh: {url}")

        self._cancel_event = threading.Event()
        cancel_event = self._cancel_event

        def worker() -> None:
            try:
                result = extract_channel_links(
                    raw_channel_url=url,
                    selected_tabs=selected_tabs,
                    cancel_event=cancel_event,
                    on_progress=lambda msg: self._event_queue.put(("progress", msg)),
                )
                self._event_queue.put(("success", result))
            except ExtractionCancelled:
                self._event_queue.put(("cancelled", None))
            except ExtractionError as exc:
                self._event_queue.put(("error", str(exc)))
            except Exception as exc:
                self._event_queue.put(("error", f"Lỗi không mong muốn: {exc}"))

        self._worker_thread = threading.Thread(target=worker, daemon=True)
        self._worker_thread.start()

    def _cancel_extraction(self) -> None:
        if self._cancel_event and not self._cancel_event.is_set():
            self._cancel_event.set()
            self.cancel_btn.configure(state=tk.DISABLED)
            self.status_var.set("Đang hủy quá trình quét...")
            self._append_log("Người dùng yêu cầu hủy — đang dừng an toàn (không ghi file nửa vời)...")

    def _finalize_save(self, result: ExtractionResult) -> None:
        output_dir = self._resolve_output_dir()
        custom_name = self.filename_var.get().strip()
        if custom_name:
            if custom_name.lower().endswith(".txt"):
                custom_name = custom_name[:-4]
            filename = f"{sanitize_filename(custom_name)}.txt"
        else:
            filename = build_default_filename(result.channel_name)

        output_dir.mkdir(parents=True, exist_ok=True)
        target_path = output_dir / filename

        if target_path.exists():
            if self.auto_number_var.get():
                target_path = resolve_unique_filepath(output_dir, filename)
            else:
                answer = messagebox.askyesnocancel(
                    "File đã tồn tại",
                    f"File '{target_path.name}' đã tồn tại trong thư mục đích.\n\n"
                    "- Chọn Yes (Có): Ghi đè file cũ\n"
                    "- Chọn No (Không): Tự thêm số (_1, _2...) để giữ cả hai\n"
                    "- Chọn Cancel (Hủy): Không lưu file",
                )
                if answer is None:
                    self.status_var.set("Đã hủy lưu file (file cũ được giữ nguyên).")
                    self._append_log("Đã hủy lưu file theo yêu cầu người dùng.")
                    return
                if answer is False:
                    target_path = resolve_unique_filepath(output_dir, filename)

        try:
            saved_path = write_links_file(target_path, result.urls)
        except OSError as exc:
            self.status_var.set("Lỗi khi ghi file kết quả.")
            self._append_log(f"LỖI GHI FILE: {exc}")
            messagebox.showerror("Lỗi ghi file", f"Không thể lưu file .txt:\n{exc}")
            return

        self._last_saved_path = saved_path
        total = len(result.urls)
        summary_parts = [f"{k}: {v}" for k, v in result.tab_counts.items()]
        summary_text = ", ".join(summary_parts)

        self.status_var.set(f"Hoàn tất! Đã xuất {total} link video.")
        self._append_log(f"Kênh: {result.channel_name}")
        self._append_log(f"Chi tiết theo tab: {summary_text}")
        if result.skipped_empty_tabs:
            self._append_log(
                f"Tab trống đã bỏ qua: {', '.join(result.skipped_empty_tabs)}"
            )
        self._append_log(f"Đã lưu thành công ({total} link): {saved_path}")

        messagebox.showinfo(
            "Xuất file thành công",
            f"Đã xuất {total} link video của kênh '{result.channel_name}'.\n\n"
            f"Đường dẫn file:\n{saved_path}",
        )

    def _poll_queue(self) -> None:
        try:
            while True:
                event_type, payload = self._event_queue.get_nowait()
                if event_type == "progress":
                    msg = str(payload)
                    self.status_var.set(msg)
                    self._append_log(msg)
                elif event_type == "success":
                    self._set_running_state(False)
                    assert isinstance(payload, ExtractionResult)
                    self._finalize_save(payload)
                elif event_type == "cancelled":
                    self._set_running_state(False)
                    self.status_var.set("Đã hủy quá trình quét. Không tạo file kết quả.")
                    self._append_log("Đã hủy thành công — không có file nửa vời nào được ghi.")
                elif event_type == "error":
                    self._set_running_state(False)
                    err_msg = str(payload)
                    self.status_var.set("Có lỗi xảy ra khi quét kênh.")
                    self._append_log(f"LỖI: {err_msg}", level="error")
                    messagebox.showerror("Không thể xuất link", err_msg)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self._poll_queue)

    def _on_close(self) -> None:
        if self._worker_thread and self._worker_thread.is_alive():
            if not messagebox.askyesno(
                "Đang quét kênh",
                "Ứng dụng đang quét dữ liệu. Bạn có chắc muốn hủy và đóng cửa sổ không?",
            ):
                return
            if self._cancel_event:
                self._cancel_event.set()
        self.root.destroy()


def run_gui() -> None:
    root = tk.Tk()
    try:
        style = ttk.Style(root)
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except tk.TclError:
        pass
    ChannelLinkExtractorApp(root)
    root.mainloop()
