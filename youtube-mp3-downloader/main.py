"""Điểm khởi chạy chính cho ứng dụng YouTube MP3 Downloader."""

from gui import YoutubeMp3App


def main() -> None:
    app = YoutubeMp3App()
    app.mainloop()


if __name__ == "__main__":
    main()
