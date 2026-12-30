"""Điểm khởi chạy chính của ứng dụng YouTube Batch Downloader."""

from pathlib import Path

from gui import YouTubeDownloaderApp


def main() -> None:
    app_dir = Path(__file__).resolve().parent
    app = YouTubeDownloaderApp(app_dir=app_dir)
    app.mainloop()


if __name__ == "__main__":
    main()
