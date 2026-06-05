import shutil
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

DEFAULT_OUTPUT_DIR = Path.home() / "Downloads"
GREEN = "#008000"
RED = "#cc0000"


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


def sanitize_filename(name: str) -> str:
    return "".join("_" if c in r'\\/:*?\"<>|' else c for c in name).strip() or "output"


def download_youtube_video(url: str, output_dir: str, output_format: str, bitrate: str, filename: str, set_status) -> None:
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        set_status("yt-dlp is not installed. Run: pip install yt-dlp", RED)
        return

    if output_format == "mp3":
        ffmpeg_path = get_ffmpeg_path()
        if not ffmpeg_path:
            set_status("FFmpeg is not available on PATH and could not be downloaded automatically. Install FFmpeg or rerun pip install -r requirements.txt.", RED)
            return

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    if filename:
        cleaned_name = sanitize_filename(filename)
        output_template = str(output_path / f"{cleaned_name}.%(ext)s")
    else:
        output_template = str(output_path / "%(title)s.%(ext)s")

    def progress_hook(status: dict) -> None:
        if status.get("status") == "downloading":
            filename = status.get("filename", "...")
            downloaded = status.get("downloaded_bytes", 0)
            total = status.get("total_bytes", 0)
            set_status(f"Downloading: {filename} {downloaded} / {total}")
        elif status.get("status") == "finished":
            message = f"Download finished, converting to {output_format.upper()}..." if output_format == "mp3" else "Download finished..."
            set_status(message, GREEN)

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
        "progress_hooks": [progress_hook],
        "quiet": True,
    }

    if output_format == "mp3":
        ydl_opts["ffmpeg_location"] = str(Path(ffmpeg_path).parent)
    else:  # mp4 needs FFmpeg for remuxing
        ffmpeg_path = get_ffmpeg_path()
        if ffmpeg_path:
            ydl_opts["ffmpeg_location"] = str(Path(ffmpeg_path).parent)

    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)
            set_status(f"Saved {output_format.upper()} to: {output_path}", GREEN)
    except Exception as error:
        set_status(f"Error: {error}", RED)


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("YouTube to MP3/MP4")
        self.root.resizable(False, False)
        self.create_widgets()

    def create_widgets(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="YouTube URL:").grid(row=0, column=0, sticky="w")
        self.url_var = tk.StringVar()
        ttk.Entry(frame, width=60, textvariable=self.url_var).grid(row=1, column=0, columnspan=2, pady=(4, 12), sticky="w")

        ttk.Label(frame, text="Output folder:").grid(row=2, column=0, sticky="w")
        self.output_var = tk.StringVar(value=str(DEFAULT_OUTPUT_DIR))
        ttk.Entry(frame, width=50, textvariable=self.output_var).grid(row=3, column=0, sticky="w")
        ttk.Button(frame, text="Browse...", command=self.browse_output).grid(row=3, column=1, padx=(8, 0), sticky="e")

        ttk.Label(frame, text="Output filename (optional):").grid(row=4, column=0, sticky="w", pady=(12, 0))
        self.filename_var = tk.StringVar()
        ttk.Entry(frame, width=50, textvariable=self.filename_var).grid(row=5, column=0, columnspan=2, pady=(4, 12), sticky="w")

        ttk.Label(frame, text="Output format:").grid(row=6, column=0, sticky="w")
        self.format_var = tk.StringVar(value="mp3")
        format_frame = ttk.Frame(frame)
        format_frame.grid(row=7, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Radiobutton(format_frame, text="MP3 (audio only)", variable=self.format_var, value="mp3", command=self.on_format_change).pack(side="left", padx=(0, 12))
        ttk.Radiobutton(format_frame, text="MP4 (video)", variable=self.format_var, value="mp4", command=self.on_format_change).pack(side="left")

        ttk.Label(frame, text="MP3 Bitrate:").grid(row=8, column=0, sticky="w")
        self.quality_var = tk.StringVar(value="192")
        self.bitrate_combo = ttk.Combobox(frame, width=10, textvariable=self.quality_var, values=["128", "192", "256", "320"], state="readonly")
        self.bitrate_combo.grid(row=9, column=0, sticky="w", pady=(0, 12))

        self.convert_button = ttk.Button(frame, text="Convert", command=self.on_convert)
        self.convert_button.grid(row=10, column=0, columnspan=2, pady=(16, 0), sticky="ew")

        self.status_label = ttk.Label(frame, text="Ready", foreground="black", wraplength=440)
        self.status_label.grid(row=11, column=0, columnspan=2, pady=(12, 0), sticky="w")

    def browse_output(self) -> None:
        directory = filedialog.askdirectory(initialdir=self.output_var.get() or str(DEFAULT_OUTPUT_DIR))
        if directory:
            self.output_var.set(directory)

    def on_format_change(self) -> None:
        # Enable bitrate combo only for MP3
        if self.format_var.get() == "mp3":
            self.bitrate_combo.state(["readonly"])
        else:
            self.bitrate_combo.state(["disabled"])

    def set_status(self, message: str, color: str = "black") -> None:
        self.status_label.after(0, lambda: self.status_label.configure(text=message, foreground=color))

    def on_convert(self) -> None:
        url = self.url_var.get().strip()
        if not url:
            self.set_status("Please enter a YouTube URL.", RED)
            return

        output_dir = self.output_var.get().strip() or str(DEFAULT_OUTPUT_DIR)
        filename = self.filename_var.get().strip()
        output_format = self.format_var.get()
        bitrate = self.quality_var.get().strip() or "192"

        self.convert_button.state(["disabled"])
        self.set_status("Starting download...", "black")

        def worker() -> None:
            try:
                download_youtube_video(url, output_dir, output_format, bitrate, filename, self.set_status)
            finally:
                self.convert_button.after(0, lambda: self.convert_button.state(["!disabled"]))

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
