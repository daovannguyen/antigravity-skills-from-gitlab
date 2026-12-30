"""Bộ đọc và chuẩn hóa danh sách URL YouTube từ tệp .txt và .csv."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from urllib.parse import urlparse


YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}

URL_PATTERN = re.compile(r"https?://[^\s,;\"'<>]+", re.IGNORECASE)


@dataclass
class ParseResult:
    """Kết quả đọc và làm sạch danh sách liên kết."""

    urls: List[str] = field(default_factory=list)
    duplicate_count: int = 0
    invalid_lines: List[str] = field(default_factory=list)


def is_valid_youtube_url(text: str) -> bool:
    """Kiểm tra một chuỗi có phải URL video YouTube hợp lệ hay không."""
    candidate = text.strip()
    if not candidate:
        return False

    try:
        parsed = urlparse(candidate)
    except ValueError:
        return False

    if parsed.scheme not in ("http", "https"):
        return False

    host = (parsed.netloc or "").lower().split(":")[0]
    if host not in YOUTUBE_HOSTS:
        return False

    # Yêu cầu có đường dẫn hoặc query (tránh link trang chủ youtube.com trống)
    if not parsed.path.strip("/") and not parsed.query:
        return False

    return True


def _extract_url_from_cell(cell: str) -> str | None:
    """Trích xuất URL đầu tiên trong một ô văn bản nếu có."""
    cleaned = cell.strip()
    if not cleaned:
        return None
    if is_valid_youtube_url(cleaned):
        return cleaned
    match = URL_PATTERN.search(cleaned)
    if match and is_valid_youtube_url(match.group(0)):
        return match.group(0)
    return None


def _detect_url_column(rows: List[List[str]]) -> int | None:
    """Tự động nhận diện chỉ số cột chứa nhiều URL YouTube nhất trong tệp CSV."""
    if not rows:
        return None

    col_scores: dict[int, int] = {}
    for row in rows:
        for idx, cell in enumerate(row):
            if _extract_url_from_cell(cell):
                col_scores[idx] = col_scores.get(idx, 0) + 1

    if not col_scores:
        return None

    return max(col_scores, key=lambda idx: col_scores[idx])


def _looks_like_header(cell: str) -> bool:
    """Nhận diện dòng tiêu đề phổ biến trong CSV để không báo nhầm là link hỏng."""
    lowered = cell.strip().lower()
    return lowered in {
        "url",
        "urls",
        "link",
        "links",
        "video",
        "video_url",
        "youtube",
        "youtube_url",
        "lien_ket",
    }


def parse_links_file(file_path: str | Path) -> ParseResult:
    """Đọc tệp .txt hoặc .csv, bỏ dòng trống, lọc trùng lặp và giữ thứ tự ban đầu."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp đầu vào: {path}")

    ext = path.suffix.lower()
    if ext not in (".txt", ".csv"):
        raise ValueError("Chỉ hỗ trợ tệp danh sách định dạng .txt hoặc .csv.")

    result = ParseResult()
    seen: set[str] = set()

    if ext == ".txt":
        with path.open("r", encoding="utf-8-sig", errors="replace") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue

                url = _extract_url_from_cell(line)
                if not url:
                    result.invalid_lines.append(f"Dòng {line_no}: {line}")
                    continue

                if url in seen:
                    result.duplicate_count += 1
                    continue

                seen.add(url)
                result.urls.append(url)
        return result

    # Xử lý tệp .csv (hỗ trợ UTF-8 BOM, có hoặc không có dòng tiêu đề)
    with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as fh:
        rows = [row for row in csv.reader(fh) if any(cell.strip() for cell in row)]

    if not rows:
        return result

    url_col = _detect_url_column(rows)
    if url_col is None:
        # Không phát hiện cột URL nào: ghi nhận các dòng không rỗng là không hợp lệ
        for row_idx, row in enumerate(rows, start=1):
            joined = ", ".join(c.strip() for c in row if c.strip())
            if row_idx == 1 and len(row) >= 1 and _looks_like_header(row[0]):
                continue
            result.invalid_lines.append(f"Dòng {row_idx}: {joined}")
        return result

    for row_idx, row in enumerate(rows, start=1):
        if url_col >= len(row):
            continue
        cell = row[url_col].strip()
        if not cell:
            continue

        url = _extract_url_from_cell(cell)
        if not url:
            if row_idx == 1 and _looks_like_header(cell):
                continue
            result.invalid_lines.append(f"Dòng {row_idx}: {cell}")
            continue

        if url in seen:
            result.duplicate_count += 1
            continue

        seen.add(url)
        result.urls.append(url)

    return result
