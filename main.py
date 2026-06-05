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


def download_hook(status: dict, output_format: str = "mp3") -> None:
    if status.get("status") == "downloading":
        print(f"Downloading: {status.get('filename', '...')} {status.get('downloaded_bytes', 0)} / {status.get('total_bytes', 0)}")
    elif status.get("status") == "finished":
        message = f"Download finished, converting to {output_format.upper()}..." if output_format == "mp3" else f"Download finished..."
        print(f"{GREEN}{message}{RESET}")


def download_youtube_video(url: str, output_dir: str, output_format: str = "mp3", bitrate: str = "192") -> bool:
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        print("ERROR: yt-dlp is not installed. Run: pip install yt-dlp")
        return False

    if output_format == "mp3":
        ffmpeg_path = get_ffmpeg_path()
        if not ffmpeg_path:
            print("ERROR: FFmpeg is not available on PATH and could not be downloaded automatically. Install FFmpeg or rerun pip install -r requirements.txt.")
            return False

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    output_template = str(output_path / "%(title)s.%(ext)s")

    postprocessors = []
    if output_format == "mp3":
        postprocessors.append({
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": bitrate,
        })
        format_str = "bestaudio/best"
    else:  # mp4
        # Prefer MP4 formats, then remux to MP4 if needed
        format_str = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
        postprocessors.append({
            "key": "FFmpegVideoRemuxer",
            "preferedformat": "mp4",
        })

    ydl_opts = {
        "format": format_str,
        "outtmpl": output_template,
        "postprocessors": postprocessors,
        "noplaylist": True,
        "progress_hooks": [lambda status: download_hook(status, output_format)],
        "quiet": False,
    }

    if output_format == "mp3":
        ydl_opts["ffmpeg_location"] = str(Path(ffmpeg_path).parent)
    else:  # mp4 needs FFmpeg for remuxing
        ffmpeg_path = get_ffmpeg_path()
        if ffmpeg_path:
            ydl_opts["ffmpeg_location"] = str(Path(ffmpeg_path).parent)

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if output_format == "mp3":
                output_file = Path(filename).with_suffix(".mp3")
            else:
                output_file = Path(filename)
            print(f"{GREEN}Saved {output_format.upper()} to: {output_file}{RESET}")
            return True
    except Exception as error:
        print(f"ERROR: Failed to download or convert video: {error}")
        return False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download YouTube audio/video and convert to MP3 or MP4 using yt-dlp")
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("-o", "--output-dir", default=str(Path.home() / "Downloads"), help="Directory to save files")
    parser.add_argument("-f", "--format", choices=["mp3", "mp4"], default="mp3", help="Output format: mp3 (audio only) or mp4 (video)")
    parser.add_argument("-q", "--quality", default="192", help="MP3 bitrate (e.g. 128, 192, 256) - only used for MP3 format")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    url = args.url
    if not url:
        url = input("Enter the YouTube URL to convert to MP3: ").strip()

    if not url:
        print("No URL provided. Exiting.")
        return 1

    success = download_youtube_video(url, args.output_dir, args.format, args.quality)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
