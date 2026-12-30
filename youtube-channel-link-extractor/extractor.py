from __future__ import annotations

import re
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urlparse

import yt_dlp
from yt_dlp.utils import DownloadError


VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
WINDOWS_FORBIDDEN_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
MULTISPACE_PATTERN = re.compile(r"\s+")

TAB_CONFIG: list[tuple[str, str, str]] = [
    ("videos", "Videos", "videos"),
    ("shorts", "Shorts", "shorts"),
    ("streams", "Livestreams", "streams"),
]

CHANNEL_TAB_SUFFIXES = {
    "videos",
    "shorts",
    "streams",
    "live",
    "featured",
    "playlists",
    "community",
    "posts",
    "channels",
    "about",
    "releases",
    "podcasts",
    "store",
    "courses",
}

UNAVAILABLE_STATUSES = {
    "private",
    "premium_only",
    "subscriber_only",
    "needs_auth",
}

VALID_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
}


class ExtractionCancelled(Exception):
    """Raised when the user cancels an ongoing channel extraction."""


class ExtractionError(Exception):
    """User-friendly Vietnamese error raised during validation or extraction."""


@dataclass
class ExtractionResult:
    channel_name: str
    urls: list[str]
    tab_counts: dict[str, int] = field(default_factory=dict)
    skipped_empty_tabs: list[str] = field(default_factory=list)


def normalize_channel_url(raw_url: str) -> str:
    """Validate and normalize a YouTube channel URL to its clean base path."""
    cleaned = (raw_url or "").strip()
    if not cleaned:
        raise ExtractionError("Vui lòng nhập đường link kênh YouTube.")

    if cleaned.startswith("@"):
        cleaned = f"https://www.youtube.com/{cleaned}"
    elif not re.match(r"^https?://", cleaned, flags=re.IGNORECASE):
        if cleaned.lower().startswith(("youtube.com/", "www.youtube.com/", "m.youtube.com/")):
            cleaned = f"https://{cleaned}"
        else:
            raise ExtractionError(
                "Đường link không hợp lệ. Vui lòng nhập link kênh YouTube "
                "(ví dụ: https://www.youtube.com/@tenkenh hoặc /channel/UC...)."
            )

    parsed = urlparse(cleaned)
    host = (parsed.netloc or "").lower()
    if host not in VALID_YOUTUBE_HOSTS:
        raise ExtractionError(
            "Link không thuộc YouTube. Vui lòng dùng link có dạng youtube.com/@handle, "
            "/channel/UC..., /c/... hoặc /user/..."
        )

    segments = [seg for seg in parsed.path.split("/") if seg]
    if not segments:
        raise ExtractionError("Link chỉ là trang chủ YouTube, chưa chỉ rõ kênh cụ thể.")

    first = segments[0].lower()
    if first in {"watch", "shorts", "playlist", "results", "feed", "embed"}:
        raise ExtractionError(
            "Đây có vẻ là link video hoặc playlist lẻ, không phải link kênh YouTube."
        )

    if segments[0].startswith("@"):
        base_segments = [segments[0]]
    elif first in {"channel", "c", "user"}:
        if len(segments) < 2:
            raise ExtractionError("Link kênh YouTube bị thiếu tên hoặc ID kênh.")
        base_segments = [segments[0], segments[1]]
    else:
        # Legacy custom URL format: youtube.com/<custom_name>[/videos]
        if len(segments) >= 2 and segments[1].lower() in CHANNEL_TAB_SUFFIXES:
            base_segments = [segments[0]]
        else:
            base_segments = [segments[0]]

    base_path = "/".join(base_segments)
    return f"https://www.youtube.com/{base_path}"


def sanitize_filename(name: str, fallback: str = "youtube_channel") -> str:
    """Sanitize a channel name into a safe Windows filename stem."""
    cleaned = WINDOWS_FORBIDDEN_CHARS.sub(" ", name or "")
    cleaned = MULTISPACE_PATTERN.sub(" ", cleaned).strip(" .")
    if not cleaned:
        return fallback
    # Keep filenames reasonably short for Windows MAX_PATH safety.
    return cleaned[:100].rstrip(" .") or fallback


def build_default_filename(channel_name: str) -> str:
    return f"{sanitize_filename(channel_name)}_links.txt"


def resolve_unique_filepath(directory: Path, filename: str) -> Path:
    """Return a non-colliding file path by appending _1, _2, ... when needed."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix or ".txt"
    counter = 1
    while True:
        next_candidate = directory / f"{stem}_{counter}{suffix}"
        if not next_candidate.exists():
            return next_candidate
        counter += 1


def write_links_file(filepath: Path, urls: Iterable[str]) -> Path:
    """Atomically write normalized URLs (one per line, UTF-8) to target file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = filepath.with_suffix(filepath.suffix + ".tmp")
    content = "\n".join(urls) + "\n"
    try:
        tmp_path.write_text(content, encoding="utf-8", newline="\n")
        tmp_path.replace(filepath)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise
    return filepath


def _is_missing_tab_error(message: str) -> bool:
    lower = (message or "").lower()
    markers = (
        "does not have a",
        "tab does not exist",
        "no videos found",
        "this channel has no",
    )
    return any(marker in lower for marker in markers)


def _translate_ytdlp_error(err: Exception) -> str:
    msg = str(err)
    lower = msg.lower()
    if "429" in lower or "too many requests" in lower or "rate-limit" in lower:
        return (
            "YouTube đang giới hạn tốc độ truy cập (HTTP 429). "
            "Vui lòng đợi vài phút rồi thử lại."
        )
    if any(
        token in lower
        for token in (
            "getaddrinfo failed",
            "failed to resolve",
            "name or service not known",
            "timed out",
            "connection refused",
            "network is unreachable",
            "unable to download webpage",
            "urlopen error",
        )
    ):
        return (
            "Không thể kết nối tới YouTube. Vui lòng kiểm tra kết nối mạng "
            "(hoặc proxy/VPN) rồi thử lại."
        )
    if "404" in lower or "not found" in lower or "does not exist" in lower:
        return (
            "Không tìm thấy kênh YouTube này (lỗi 404). "
            "Vui lòng kiểm tra lại đường link kênh."
        )
    if "this account has been terminated" in lower or "channel is not available" in lower:
        return "Kênh YouTube này không tồn tại hoặc đã bị vô hiệu hóa."
    return f"Lỗi khi quét kênh YouTube: {msg}"


def _clean_channel_title(info: dict, fallback_base_url: str) -> str:
    raw = (
        info.get("channel")
        or info.get("uploader")
        or info.get("title")
        or ""
    ).strip()
    if raw:
        raw = re.sub(r"\s*-\s*(Videos|Shorts|Live|Streams)\s*$", "", raw, flags=re.IGNORECASE).strip()
    if raw:
        return raw
    tail = fallback_base_url.rstrip("/").split("/")[-1]
    return tail.lstrip("@") or "youtube_channel"


def _extract_video_id(entry: dict) -> str | None:
    if not isinstance(entry, dict):
        return None
    availability = (entry.get("availability") or "").lower()
    if availability in UNAVAILABLE_STATUSES:
        return None

    video_id = (entry.get("id") or "").strip()
    if VIDEO_ID_PATTERN.match(video_id):
        return video_id

    url = (entry.get("url") or "").strip()
    if VIDEO_ID_PATTERN.match(url):
        return url

    match = re.search(r"(?:v=|/shorts/|/live/|youtu\.be/)([A-Za-z0-9_-]{11})", url)
    if match:
        return match.group(1)
    return None


def extract_channel_links(
    raw_channel_url: str,
    selected_tabs: list[str],
    cancel_event: threading.Event | None = None,
    on_progress: Callable[[str], None] | None = None,
) -> ExtractionResult:
    """Extract and deduplicate all public video URLs from selected channel tabs."""
    if not selected_tabs:
        raise ExtractionError(
            "Vui lòng chọn ít nhất một loại nội dung (Videos, Shorts hoặc Livestreams)."
        )

    base_url = normalize_channel_url(raw_channel_url)
    seen_ids: set[str] = set()
    urls: list[str] = []
    tab_counts: dict[str, int] = {}
    skipped_empty_tabs: list[str] = []
    channel_name = ""

    ydl_opts = {
        "extract_flat": "in_playlist",
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "ignoreerrors": True,
        "socket_timeout": 20,
        "retries": 3,
    }

    tabs_to_scan = [item for item in TAB_CONFIG if item[0] in selected_tabs]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for tab_key, tab_label, tab_suffix in tabs_to_scan:
            if cancel_event and cancel_event.is_set():
                raise ExtractionCancelled()

            tab_url = f"{base_url}/{tab_suffix}"
            if on_progress:
                on_progress(f"Đang kết nối tab {tab_label}...")

            try:
                info = ydl.extract_info(tab_url, download=False, process=False)
            except DownloadError as exc:
                if _is_missing_tab_error(str(exc)):
                    skipped_empty_tabs.append(tab_label)
                    tab_counts[tab_label] = 0
                    if on_progress:
                        on_progress(f"Tab {tab_label} không có nội dung — đã bỏ qua.")
                    continue
                raise ExtractionError(_translate_ytdlp_error(exc)) from exc
            except Exception as exc:
                raise ExtractionError(_translate_ytdlp_error(exc)) from exc

            if cancel_event and cancel_event.is_set():
                raise ExtractionCancelled()

            if not info:
                skipped_empty_tabs.append(tab_label)
                tab_counts[tab_label] = 0
                if on_progress:
                    on_progress(f"Tab {tab_label} trống hoặc không tồn tại — đã bỏ qua.")
                continue

            if not channel_name:
                channel_name = _clean_channel_title(info, base_url)

            entries = info.get("entries")
            if entries is None:
                skipped_empty_tabs.append(tab_label)
                tab_counts[tab_label] = 0
                continue

            count_in_tab = 0
            try:
                for entry in entries:
                    if cancel_event and cancel_event.is_set():
                        raise ExtractionCancelled()

                    video_id = _extract_video_id(entry)
                    if not video_id or video_id in seen_ids:
                        continue

                    seen_ids.add(video_id)
                    urls.append(f"https://www.youtube.com/watch?v={video_id}")
                    count_in_tab += 1

                    if on_progress and (count_in_tab == 1 or count_in_tab % 25 == 0):
                        on_progress(
                            f"Đang quét tab {tab_label}... đã tìm thấy {len(urls)} link."
                        )
            except ExtractionCancelled:
                raise
            except DownloadError as exc:
                if _is_missing_tab_error(str(exc)):
                    skipped_empty_tabs.append(tab_label)
                    tab_counts[tab_label] = 0
                    continue
                raise ExtractionError(_translate_ytdlp_error(exc)) from exc
            except Exception as exc:
                raise ExtractionError(_translate_ytdlp_error(exc)) from exc

            tab_counts[tab_label] = count_in_tab
            if count_in_tab == 0:
                skipped_empty_tabs.append(tab_label)
            if on_progress:
                on_progress(f"Hoàn tất tab {tab_label}: {count_in_tab} link mới.")

    if not urls:
        raise ExtractionError(
            "Không tìm thấy video công khai nào trong các tab đã chọn của kênh này."
        )

    if not channel_name:
        channel_name = _clean_channel_title({}, base_url)

    return ExtractionResult(
        channel_name=channel_name,
        urls=urls,
        tab_counts=tab_counts,
        skipped_empty_tabs=skipped_empty_tabs,
    )
