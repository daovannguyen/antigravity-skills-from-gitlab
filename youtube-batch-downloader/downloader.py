"""Lõi tải tuần tự video YouTube dùng yt-dlp với xử lý lỗi không gây block."""

from __future__ import annotations

import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

import yt_dlp
from yt_dlp.utils import DownloadError


QUALITY_OPTIONS = ("720p", "1080p", "Tốt nhất")

WINDOWS_INVALID_CHARS = re.compile(r'[\\/:*?"<>|]+')
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*m")

NON_RETRYABLE_KEYWORDS = (
    "private video",
    "video unavailable",
    "this video has been removed",
    "account associated with this video has been terminated",
    "sign in to confirm",
    "members-only",
    "join this channel",
    "copyright",
    "not a valid url",
    "unsupported url",
    "incomplete youtube id",
    "drm",
    "requested format is not available",
)


@dataclass
class ProgressEvent:
    """Thông tin tiến trình tải gửi về giao diện."""

    current_index: int
    total: int
    url: str
    title: str
    video_percent: float  # 0.0 -> 100.0
    speed_text: str = ""
    status_text: str = ""
    succeeded: int = 0
    skipped: int = 0
    failed: int = 0


@dataclass
class BatchSummary:
    """Tổng kết cuối phiên tải."""

    total: int = 0
    succeeded: int = 0
    skipped: int = 0
    failed: int = 0
    failed_entries: List[tuple[str, str]] = field(default_factory=list)
    failed_file_path: Optional[Path] = None


def get_ffmpeg_path() -> Optional[str]:
    """Tìm đường dẫn ffmpeg từ hệ thống PATH, nếu không có thì dùng bản đi kèm imageio-ffmpeg."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    try:
        import imageio_ffmpeg  # type: ignore

        bundled = imageio_ffmpeg.get_ffmpeg_exe()
        if bundled and Path(bundled).is_file():
            return bundled
    except Exception:
        pass

    return None


def has_ffmpeg() -> bool:
    """Kiểm tra đã sẵn sàng ffmpeg (hệ thống hoặc tích hợp) hay chưa."""
    return get_ffmpeg_path() is not None


def _clean_error_message(exc: Exception) -> str:
    """Loại bỏ mã màu ANSI để hiển thị lỗi sạch trên giao diện."""
    raw = str(exc).strip() or exc.__class__.__name__
    return ANSI_ESCAPE_RE.sub("", raw).strip()


def sanitize_windows_filename(title: str, max_length: int = 160) -> str:
    """Làm sạch tiêu đề video để đặt tên tệp an toàn trên Windows."""
    cleaned = WINDOWS_INVALID_CHARS.sub("_", title or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    if not cleaned:
        cleaned = "youtube_video"
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip(" .")
    return cleaned


def build_format_selector(quality: str, ffmpeg_available: bool) -> str:
    """Ánh xạ lựa chọn chất lượng sang chuỗi format chuẩn của yt-dlp."""
    if not ffmpeg_available:
        # Không có ffmpeg: dùng luồng progressive có sẵn cả hình + tiếng
        if quality == "720p":
            return "best[height<=720][ext=mp4]/best[height<=720]/best[ext=mp4]/best"
        return "best[ext=mp4]/best"

    if quality == "720p":
        return (
            "bestvideo[height<=720][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/"
            "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/"
            "bestvideo[height<=720]+bestaudio/"
            "best[height<=720][ext=mp4]/best[height<=720]/best"
        )
    if quality == "1080p":
        return (
            "bestvideo[height<=1080][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/"
            "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/"
            "bestvideo[height<=1080]+bestaudio/"
            "best[height<=1080][ext=mp4]/best[height<=1080]/best"
        )
    # Tốt nhất
    return (
        "bestvideo[ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/"
        "bestvideo[ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo+bestaudio/"
        "best[ext=mp4]/best"
    )


def _is_retryable_error(error_message: str) -> bool:
    """Phân biệt lỗi mạng tạm thời (nên retry) với lỗi video không tải được."""
    lowered = error_message.lower()
    return not any(keyword in lowered for keyword in NON_RETRYABLE_KEYWORDS)


class _SilentLogger:
    """Chặn yt-dlp in trực tiếp ra stdout/stderr để kiểm soát log sạch trên GUI."""

    def debug(self, msg: str) -> None:
        pass

    def warning(self, msg: str) -> None:
        pass

    def error(self, msg: str) -> None:
        pass


def download_batch(
    urls: List[str],
    output_dir: str | Path,
    quality: str = "1080p",
    max_retries: int = 2,
    retry_delay_sec: float = 2.5,
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[ProgressEvent], None]] = None,
) -> BatchSummary:
    """Tải tuần tự danh sách URL YouTube về thư mục đích với cô lập lỗi."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    summary = BatchSummary(total=len(urls))

    def log(msg: str) -> None:
        if on_log:
            on_log(msg)

    def emit(event: ProgressEvent) -> None:
        if on_progress:
            on_progress(event)

    ffmpeg_path = get_ffmpeg_path()
    ffmpeg_ok = ffmpeg_path is not None
    if not ffmpeg_ok:
        log(
            "[CẢNH BÁO] Không tìm thấy ffmpeg. "
            "Nhiều video YouTube hiện tách riêng hình và tiếng nên sẽ cần ffmpeg để ghép. "
            "Hãy chạy lại run.bat (hoặc pip install -r requirements.txt) để cài gói ffmpeg tích hợp."
        )
    else:
        log(f"[THÔNG TIN] Đã sẵn sàng ffmpeg. Chất lượng đã chọn: {quality}.")

    format_selector = build_format_selector(quality, ffmpeg_ok)

    for idx, url in enumerate(urls, start=1):
        current_title = url
        emit(
            ProgressEvent(
                current_index=idx,
                total=summary.total,
                url=url,
                title=current_title,
                video_percent=0.0,
                status_text=f"Đang kiểm tra video {idx}/{summary.total}...",
                succeeded=summary.succeeded,
                skipped=summary.skipped,
                failed=summary.failed,
            )
        )

        # Bước 1: Lấy metadata nhẹ để xác định tên tệp và kiểm tra tồn tại trước khi tải
        try:
            probe_opts = {
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
                "logger": _SilentLogger(),
                "socket_timeout": 20,
            }
            with yt_dlp.YoutubeDL(probe_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info and info.get("title"):
                    current_title = str(info["title"])
        except Exception as exc:
            err_msg = _clean_error_message(exc)
            if not _is_retryable_error(err_msg):
                summary.failed += 1
                summary.failed_entries.append((url, err_msg))
                log(f"[{idx}/{summary.total}] THẤT BẠI (không thể tải): {url} | Lý do: {err_msg}")
                emit(
                    ProgressEvent(
                        current_index=idx,
                        total=summary.total,
                        url=url,
                        title=current_title,
                        video_percent=0.0,
                        status_text=f"Lỗi video {idx}/{summary.total}",
                        succeeded=summary.succeeded,
                        skipped=summary.skipped,
                        failed=summary.failed,
                    )
                )
                continue
            # Nếu lỗi mạng khi probe, vẫn tiếp tục xuống vòng retry tải chính

        safe_name = sanitize_windows_filename(current_title)
        expected_mp4 = out_path / f"{safe_name}.mp4"

        if expected_mp4.exists() and expected_mp4.stat().st_size > 0:
            summary.skipped += 1
            log(f"[{idx}/{summary.total}] ĐÃ TỒN TẠI - BỎ QUA: {expected_mp4.name}")
            emit(
                ProgressEvent(
                    current_index=idx,
                    total=summary.total,
                    url=url,
                    title=current_title,
                    video_percent=100.0,
                    status_text=f"Đã tồn tại - Bỏ qua ({idx}/{summary.total})",
                    succeeded=summary.succeeded,
                    skipped=summary.skipped,
                    failed=summary.failed,
                )
            )
            continue

        # Bước 2: Tải video với cơ chế retry cho lỗi mạng tạm thời
        def progress_hook(data: dict) -> None:
            status = data.get("status")
            if status == "downloading":
                total_bytes = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
                downloaded = data.get("downloaded_bytes") or 0
                percent = (downloaded / total_bytes * 100.0) if total_bytes > 0 else 0.0
                speed = data.get("speed")
                speed_text = f"{speed / (1024 * 1024):.2f} MB/s" if speed else ""
                emit(
                    ProgressEvent(
                        current_index=idx,
                        total=summary.total,
                        url=url,
                        title=current_title,
                        video_percent=min(max(percent, 0.0), 100.0),
                        speed_text=speed_text,
                        status_text=f"Đang tải {idx}/{summary.total}: {current_title}",
                        succeeded=summary.succeeded,
                        skipped=summary.skipped,
                        failed=summary.failed,
                    )
                )
            elif status == "finished":
                emit(
                    ProgressEvent(
                        current_index=idx,
                        total=summary.total,
                        url=url,
                        title=current_title,
                        video_percent=100.0,
                        status_text=f"Đang hoàn tất / ghép tệp ({idx}/{summary.total})...",
                        succeeded=summary.succeeded,
                        skipped=summary.skipped,
                        failed=summary.failed,
                    )
                )

        ydl_opts = {
            "format": format_selector,
            "outtmpl": str(out_path / f"{safe_name}.%(ext)s"),
            "noplaylist": True,
            "windowsfilenames": True,
            "nooverwrites": True,
            "quiet": True,
            "no_warnings": True,
            "logger": _SilentLogger(),
            "progress_hooks": [progress_hook],
            "socket_timeout": 30,
        }
        if ffmpeg_ok and ffmpeg_path:
            ydl_opts["merge_output_format"] = "mp4"
            ydl_opts["ffmpeg_location"] = ffmpeg_path

        downloaded_ok = False
        last_error = ""

        for attempt in range(1, max_retries + 2):
            try:
                if attempt == 1:
                    log(f"[{idx}/{summary.total}] Đang tải: {current_title}")
                else:
                    log(
                        f"[{idx}/{summary.total}] Thử lại lần {attempt - 1}/{max_retries}: "
                        f"{current_title}"
                    )

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                downloaded_ok = True
                break
            except (DownloadError, Exception) as exc:
                last_error = _clean_error_message(exc)
                if attempt <= max_retries and _is_retryable_error(last_error):
                    log(
                        f"[{idx}/{summary.total}] Lỗi tạm thời ({last_error}). "
                        f"Chờ {retry_delay_sec:.1f}s để thử lại..."
                    )
                    time.sleep(retry_delay_sec)
                else:
                    break

        if downloaded_ok:
            summary.succeeded += 1
            log(f"[{idx}/{summary.total}] THÀNH CÔNG: {safe_name}.mp4")
            emit(
                ProgressEvent(
                    current_index=idx,
                    total=summary.total,
                    url=url,
                    title=current_title,
                    video_percent=100.0,
                    status_text=f"Hoàn thành {idx}/{summary.total}",
                    succeeded=summary.succeeded,
                    skipped=summary.skipped,
                    failed=summary.failed,
                )
            )
        else:
            summary.failed += 1
            summary.failed_entries.append((url, last_error))
            log(f"[{idx}/{summary.total}] THẤT BẠI: {url} | Lý do: {last_error}")
            emit(
                ProgressEvent(
                    current_index=idx,
                    total=summary.total,
                    url=url,
                    title=current_title,
                    video_percent=0.0,
                    status_text=f"Thất bại {idx}/{summary.total} — chuyển video tiếp theo",
                    succeeded=summary.succeeded,
                    skipped=summary.skipped,
                    failed=summary.failed,
                )
            )

    # Bước 3: Xuất failed_links.txt vào thư mục lưu nếu có link thất bại
    if summary.failed_entries:
        failed_path = out_path / "failed_links.txt"
        with failed_path.open("w", encoding="utf-8") as fh:
            for failed_url, _reason in summary.failed_entries:
                fh.write(f"{failed_url}\n")
        summary.failed_file_path = failed_path
        log(f"[TỔNG KẾT] Đã xuất {len(summary.failed_entries)} link lỗi tại: {failed_path}")

    log(
        f"[HOÀN TẤT] Tổng: {summary.total} | Thành công: {summary.succeeded} | "
        f"Bỏ qua: {summary.skipped} | Thất bại: {summary.failed}"
    )
    return summary
