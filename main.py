import argparse
import shutil
import sys
from pathlib import Path

GREEN = "\033[32m"
RESET = "\033[0m"


def check_ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def get_ffmpeg_path() -> str | None:
    ffmpeg_exec = shutil.which("ffmpeg")
    if ffmpeg_exec:
        return ffmpeg_exec

    candidate_paths = []
    if getattr(sys, "frozen", False):
        candidate_paths.append(Path(sys.executable).parent / "ffmpeg.exe")
    candidate_paths.append(Path(__file__).resolve().parent / "ffmpeg.exe")
    candidate_paths.append(Path.cwd() / "ffmpeg.exe")

    for path in candidate_paths:
        if path.exists():
            return str(path)

    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except Exception:
        return None


def download_hook(status: dict) -> None:
    if status.get("status") == "downloading":
        print(f"Downloading: {status.get('filename', '...')} {status.get('downloaded_bytes', 0)} / {status.get('total_bytes', 0)}")
    elif status.get("status") == "finished":
        print(f"{GREEN}Download finished, converting to MP3...{RESET}")


def download_youtube_mp3(url: str, output_dir: str, bitrate: str = "192") -> bool:
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        print("ERROR: yt-dlp is not installed. Run: pip install yt-dlp")
        return False

    ffmpeg_path = get_ffmpeg_path()
    if not ffmpeg_path:
        print("ERROR: FFmpeg is not available on PATH and could not be downloaded automatically. Install FFmpeg or rerun pip install -r requirements.txt.")
        return False

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    output_template = str(output_path / "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": bitrate,
            }
        ],
        "ffmpeg_location": str(Path(ffmpeg_path).parent),
        "noplaylist": True,
        "progress_hooks": [download_hook],
        "quiet": False,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            mp3_file = Path(filename).with_suffix(".mp3")
            print(f"{GREEN}Saved MP3 to: {mp3_file}{RESET}")
            return True
    except Exception as error:
        print(f"ERROR: Failed to download or convert video: {error}")
        return False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download YouTube audio and convert to MP3 using yt-dlp")
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("-o", "--output-dir", default=str(Path.home() / "Downloads"), help="Directory to save MP3 files")
    parser.add_argument("-q", "--quality", default="192", help="MP3 bitrate (e.g. 128, 192, 256)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    url = args.url
    if not url:
        url = input("Enter the YouTube URL to convert to MP3: ").strip()

    if not url:
        print("No URL provided. Exiting.")
        return 1

    success = download_youtube_mp3(url, args.output_dir, args.quality)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
