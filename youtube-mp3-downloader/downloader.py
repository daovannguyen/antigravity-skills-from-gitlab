"""Core YouTube-to-MP3 sequential downloader and .txt link parser."""

from __future__ import annotations

import re
import shutil
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import yt_dlp

# Cấu hình mặc định (đường dẫn tương đối so với thư mục chứa mã nguồn)
DEFAULT_LINKS_FILE = "./links.txt"
DEFAULT_OUTPUT_DIR = "./output"
DEFAULT_BITRATE = "192"
VALID_BITRATES = ("128", "192", "320")

# Tham số ổn định tải tuần tự (KISS)
MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 2.0
BETWEEN_DOWNLOADS_DELAY_SECONDS = 1.5
SOCKET_TIMEOUT_SECONDS = 30
MAX_FILENAME_LENGTH = 120

_WINDOWS_FORBIDDEN_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
_WHITESPACE_COLLAPSE = re.compile(r"\s+")
_URL_PATTERN = re.compile(r"^https?://\S+$", re.IGNORECASE)
_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

# Chiến lược xoay vòng player_client khi gặp HTTP 403 / lỗi tạm thời
_CLIENT_STRATEGIES: tuple[list[str] | None, ...] = (
    None,
    ["android_vr", "tv", "web"],
    ["ios", "android", "mweb"],
)


@dataclass
class DownloadSummary:
    """Kết quả tổng kết sau một phiên tải."""

    total: int = 0
    succeeded: int = 0
    skipped: int = 0
    failed: int = 0
    failed_items: list[tuple[str, str]] = field(default_factory=list)


def check_ffmpeg() -> str | None:
    """Kiểm tra FFmpeg có sẵn trong PATH hay không. Trả về đường dẫn nếu tìm thấy."""
    return shutil.which("ffmpeg")


def detect_js_runtimes() -> dict[str, dict]:
    """Tự động phát hiện JS runtime (deno/node/bun) giúp yt-dlp giải YouTube JS challenge."""
    runtimes: dict[str, dict] = {}
    for name in ("deno", "node", "bun"):
        if shutil.which(name):
            runtimes[name] = {}
    return runtimes


def _strip_ansi(text: str) -> str:
    """Loại bỏ mã màu ANSI để log hiển thị sạch trên giao diện."""
    return _ANSI_ESCAPE.sub("", text).strip()


def _format_bytes(num_bytes: float | int | None) -> str:
    if not num_bytes or num_bytes <= 0:
        return "?"
    value = float(num_bytes)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024.0 or unit == "GiB":
            return f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{value:.1f} GiB"


def sanitize_filename(name: str, max_length: int = MAX_FILENAME_LENGTH) -> str:
    """Lọc bỏ ký tự cấm của Windows và chuẩn hóa độ dài tên file an toàn."""
    cleaned = _WINDOWS_FORBIDDEN_CHARS.sub(" ", name or "")
    cleaned = _WHITESPACE_COLLAPSE.sub(" ", cleaned).strip(" .")
    if not cleaned:
        cleaned = "untitled_audio"
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip(" .")
    return cleaned or "untitled_audio"


def parse_links_file(file_path: Path) -> list[str]:
    """Đọc file .txt UTF-8, mỗi dòng 1 URL; bỏ qua dòng trống và dòng comment (#)."""
    if not file_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file danh sách link: {file_path}")
    if not file_path.is_file():
        raise ValueError(f"Đường dẫn không phải là tệp tin hợp lệ: {file_path}")

    links: list[str] = []
    with file_path.open("r", encoding="utf-8-sig") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            links.append(line)
    return links


def is_valid_url(url: str) -> bool:
    """Kiểm tra sơ bộ cú pháp URL http/https."""
    return bool(_URL_PATTERN.match(url.strip()))


def _is_permanent_error(error_message: str) -> bool:
    """Nhận diện lỗi vĩnh viễn (video bị xóa, private, chặn vùng) để không cần retry."""
    lowered = error_message.lower()
    permanent_markers = (
        "private video",
        "video unavailable",
        "this video has been removed",
        "sign in to confirm",
        "members-only",
        "copyright",
        "not available in your country",
        "unsupported url",
        "is not a valid url",
    )
    return any(marker in lowered for marker in permanent_markers)


class YoutubeMp3Downloader:
    """Trình tải tuần tự 1 video tại 1 thời điểm sang định dạng MP3."""

    def __init__(
        self,
        output_dir: Path,
        bitrate: str = DEFAULT_BITRATE,
        add_index: bool = False,
        log_callback: Callable[[str], None] | None = None,
        progress_callback: Callable[[int, int], None] | None = None,
        item_progress_callback: Callable[[float, str], None] | None = None,
        stop_event: threading.Event | None = None,
    ) -> None:
        if bitrate not in VALID_BITRATES:
            raise ValueError(f"Bitrate không hợp lệ: {bitrate}. Chỉ hỗ trợ {VALID_BITRATES}.")

        self.output_dir = output_dir
        self.bitrate = bitrate
        self.add_index = add_index
        self._log = log_callback or (lambda _msg: None)
        self._progress = progress_callback or (lambda _done, _total: None)
        self._item_progress = item_progress_callback or (lambda _ratio, _text: None)
        self._stop_event = stop_event or threading.Event()
        self._js_runtimes = detect_js_runtimes()

    def download_batch(self, links: list[str]) -> DownloadSummary:
        """Tải tuần tự toàn bộ danh sách link, bắt lỗi cô lập từng link."""
        summary = DownloadSummary(total=len(links))
        if not links:
            self._log("[Thông báo] Danh sách link rỗng, không có mục nào để tải.")
            self._progress(0, 0)
            self._item_progress(0.0, "Không có video nào để tải.")
            return summary

        self.output_dir.mkdir(parents=True, exist_ok=True)
        seen_urls: set[str] = set()
        downloaded_any = False

        if self._js_runtimes:
            runtimes_str = ", ".join(self._js_runtimes.keys())
            self._log(f"[Hệ thống] Đã bật JS runtime cho yt-dlp: {runtimes_str}")

        self._progress(0, summary.total)
        self._item_progress(0.0, "Đang khởi tạo...")

        for idx, url in enumerate(links, start=1):
            if self._stop_event.is_set():
                self._log("[Thông báo] Đã dừng phiên tải theo yêu cầu.")
                self._item_progress(0.0, "Đã dừng theo yêu cầu.")
                break

            prefix = f"[{idx}/{summary.total}]"

            # 1. Chống trùng link trong cùng file .txt
            if url in seen_urls:
                summary.skipped += 1
                self._log(f"{prefix} [Bỏ qua] Trùng link trong danh sách: {url}")
                self._item_progress(1.0, f"{prefix} Bỏ qua (trùng link)")
                self._progress(idx, summary.total)
                continue
            seen_urls.add(url)

            # 2. Kiểm tra sơ bộ cú pháp URL
            if not is_valid_url(url):
                reason = "Định dạng URL không hợp lệ"
                summary.failed += 1
                summary.failed_items.append((url, reason))
                self._log(f"{prefix} [Lỗi] {reason}: {url}")
                self._item_progress(0.0, f"{prefix} Lỗi URL không hợp lệ")
                self._progress(idx, summary.total)
                continue

            # 3. Nghỉ nhẹ giữa các lượt tải thực tế để giảm nguy cơ rate-limit
            if downloaded_any and BETWEEN_DOWNLOADS_DELAY_SECONDS > 0:
                self._item_progress(0.0, f"{prefix} Chờ nhẹ {BETWEEN_DOWNLOADS_DELAY_SECONDS:.1f}s trước video kế...")
                time.sleep(BETWEEN_DOWNLOADS_DELAY_SECONDS)

            # 4. Thực thi tải đơn lẻ với bắt lỗi cô lập
            try:
                status, detail = self._process_single_link(idx, summary.total, url)
                if status == "succeeded":
                    summary.succeeded += 1
                    downloaded_any = True
                    self._log(f"{prefix} [Thành công] {detail}")
                    self._item_progress(1.0, f"{prefix} Hoàn tất: {detail}")
                elif status == "skipped":
                    summary.skipped += 1
                    self._log(f"{prefix} [Bỏ qua] {detail}")
                    self._item_progress(1.0, f"{prefix} Bỏ qua: {detail}")
                else:
                    summary.failed += 1
                    summary.failed_items.append((url, detail))
                    self._log(f"{prefix} [Lỗi] {url} -> {detail}")
                    self._item_progress(0.0, f"{prefix} Thất bại: {detail}")
            except Exception as exc:  # noqa: BLE001 - cô lập mọi ngoại lệ để không block luồng
                reason = _strip_ansi(str(exc)) or exc.__class__.__name__
                summary.failed += 1
                summary.failed_items.append((url, reason))
                self._log(f"{prefix} [Lỗi] {url} -> {reason}")
                self._item_progress(0.0, f"{prefix} Lỗi: {reason[:90]}")

            self._progress(idx, summary.total)

        self._log(
            f"\n=== TỔNG KẾT === Tổng: {summary.total} | "
            f"Thành công: {summary.succeeded} | "
            f"Bỏ qua: {summary.skipped} | "
            f"Lỗi: {summary.failed}"
        )
        return summary

    def _process_single_link(self, index: int, total: int, url: str) -> tuple[str, str]:
        """Tải 1 link duy nhất kèm cơ chế skip file đã có và retry 1–2 lần khi lỗi mạng/403."""
        prefix = f"[{index}/{total}]"
        self._item_progress(0.0, f"{prefix} Đang lấy thông tin video...")
        self._log(f"[{index}] Đang kiểm tra thông tin: {url}")

        info = self._run_with_retry(
            lambda clients: self._extract_info(url, clients),
            label="lấy thông tin",
        )
        title = info.get("title") or info.get("id") or f"video_{index:03d}"
        safe_title = sanitize_filename(str(title))
        stem = f"{index:03d}_{safe_title}" if self.add_index else safe_title
        target_mp3 = self.output_dir / f"{stem}.mp3"

        if target_mp3.exists():
            return "skipped", f"File đã tồn tại: {target_mp3.name}"

        self._item_progress(0.0, f"{prefix} Đang chuẩn bị tải: {target_mp3.name}")
        self._log(f"[{index}] Đang tải & chuyển sang MP3 ({self.bitrate} kbps): {target_mp3.name}")
        self._run_with_retry(
            lambda clients: self._download_audio(url, self.output_dir / stem, prefix, target_mp3.name, clients),
            label="tải audio",
        )

        if target_mp3.exists():
            return "succeeded", target_mp3.name
        return "failed", "Không tìm thấy file MP3 đầu ra sau khi chuyển đổi"

    def _run_with_retry(
        self,
        operation: Callable[[list[str] | None], dict | None],
        label: str,
    ) -> dict:
        """Chạy thao tác yt-dlp với tối đa MAX_RETRIES lần thử lại và xoay vòng player_client."""
        last_error: Exception | None = None
        total_attempts = MAX_RETRIES + 1

        for attempt in range(1, total_attempts + 1):
            client_strategy = _CLIENT_STRATEGIES[min(attempt - 1, len(_CLIENT_STRATEGIES) - 1)]
            try:
                result = operation(client_strategy)
                return result if isinstance(result, dict) else {}
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                err_text = _strip_ansi(str(exc)) or exc.__class__.__name__
                if _is_permanent_error(err_text) or attempt >= total_attempts:
                    raise
                next_strategy = _CLIENT_STRATEGIES[min(attempt, len(_CLIENT_STRATEGIES) - 1)]
                fallback_note = f" (đổi client: {','.join(next_strategy)})" if next_strategy else ""
                self._log(
                    f"  -> Lỗi tạm thời khi {label} (lần {attempt}/{total_attempts}): "
                    f"{err_text}. Thử lại sau {RETRY_DELAY_SECONDS:.0f}s{fallback_note}..."
                )
                time.sleep(RETRY_DELAY_SECONDS)

        if last_error is not None:
            raise last_error
        return {}

    def _base_ydl_opts(self, player_clients: list[str] | None) -> dict:
        opts: dict = {
            "quiet": True,
            "no_warnings": True,
            "nocolor": True,
            "noplaylist": True,
            "socket_timeout": SOCKET_TIMEOUT_SECONDS,
            "retries": 2,
            "fragment_retries": 2,
        }
        if self._js_runtimes:
            opts["js_runtimes"] = self._js_runtimes
        if player_clients:
            opts["extractor_args"] = {"youtube": {"player_client": player_clients}}
        return opts

    def _extract_info(self, url: str, player_clients: list[str] | None = None) -> dict:
        opts = self._base_ydl_opts(player_clients)
        opts["skip_download"] = True
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            if not isinstance(info, dict):
                raise RuntimeError("Không lấy được metadata từ video")
            return info

    def _download_audio(
        self,
        url: str,
        target_stem: Path,
        prefix: str,
        display_name: str,
        player_clients: list[str] | None = None,
    ) -> None:
        def _progress_hook(data: dict) -> None:
            status = data.get("status")
            if status == "downloading":
                downloaded = data.get("downloaded_bytes") or 0
                total_bytes = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
                ratio = min(max(downloaded / total_bytes, 0.0), 1.0) if total_bytes > 0 else 0.0
                percent = ratio * 100.0
                speed = data.get("speed")
                speed_str = f" • {_format_bytes(speed)}/s" if speed else ""
                eta = data.get("eta")
                eta_str = f" • còn {int(eta)}s" if isinstance(eta, (int, float)) and eta >= 0 else ""
                size_str = f"{_format_bytes(downloaded)} / {_format_bytes(total_bytes)}"
                self._item_progress(
                    ratio,
                    f"{prefix} Đang tải {percent:.1f}% ({size_str}{speed_str}{eta_str}) — {display_name}",
                )
            elif status == "finished":
                self._item_progress(
                    1.0,
                    f"{prefix} Đã tải xong, đang chuyển sang MP3 ({self.bitrate} kbps)...",
                )

        def _postprocessor_hook(data: dict) -> None:
            if data.get("status") == "started":
                self._item_progress(
                    1.0,
                    f"{prefix} FFmpeg đang chuyển đổi MP3 ({self.bitrate} kbps) — {display_name}",
                )

        opts = self._base_ydl_opts(player_clients)
        opts.update(
            {
                "format": "bestaudio/best",
                "outtmpl": f"{target_stem}.%(ext)s",
                "overwrites": False,
                "progress_hooks": [_progress_hook],
                "postprocessor_hooks": [_postprocessor_hook],
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": self.bitrate,
                    }
                ],
            }
        )
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
