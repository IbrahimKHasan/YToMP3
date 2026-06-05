# YouTube to MP3 Converter

A small Python app that downloads YouTube audio and converts it to MP3 using `yt-dlp`.

## Install

1. Install Python 3.9+.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   This installs Python packages only, not the separate `ffmpeg.exe` program.
3. Ensure `ffmpeg` is installed and available on your PATH if you want a system-wide ffmpeg installation.
   If `ffmpeg` is missing, the app will attempt to use a compatible ffmpeg binary automatically when run via `imageio-ffmpeg`.

### Downloading FFmpeg manually

If you want the local `ffmpeg.exe` binary, download it from an official source:

- https://ffmpeg.org/download.html
- for Windows builds, use a trusted provider such as https://www.gyan.dev/ffmpeg/builds/

After download:

1. Extract the ZIP.
2. Copy `ffmpeg.exe` (and optionally `ffplay.exe`, `ffprobe.exe`) to:
   - a folder on your PATH, or
   - the same folder as `yt_to_mp3_gui.exe` / `main.py`.

## Usage

Run the GUI app:

```bash
python yt_to_mp3_gui.py
```

The GUI includes an optional output filename field; leave it blank to use the video title.

Or use the CLI interface:

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Or run without an argument and enter the URL when prompted:

```bash
python main.py
```

MP3 files are saved to your OS `Downloads` folder by default.

## Options

- `-o, --output-dir`: Output directory for MP3 files.
- `-q, --quality`: Audio bitrate, e.g. `128`, `192`, `256`.

## Building a Windows executable

1. Install PyInstaller:

```powershell
pip install pyinstaller
```

2. Build the GUI executable and place it at the repo root:

```
powershell -ExecutionPolicy Bypass -File .\build_root_exe.ps1
```

This script builds `yt_to_mp3_gui.exe` and copies it to the repository root.

3. The generated executable at the repo root can run alongside `ffmpeg.exe`:

```text
yt_to_mp3_gui.exe
ffmpeg.exe
```

### Notes

- If the root executable is already running, close it before rebuilding.
- `ffmpeg.exe` should be next to `yt_to_mp3_gui.exe` for local root execution.
- `--onefile` builds a single binary.
- `--windowed` hides the console window.

## Publishing to GitHub

1. Initialize Git (if needed):

```bash
git init
```

2. Add project files:

```bash
git add .
```

3. Commit:

```bash
git commit -m "Initial commit: YouTube to MP3 converter with GUI"
```

4. Add your remote repo:

```bash
git remote add origin https://github.com/<your-username>/<your-repo>.git
```

5. Push to GitHub:

```bash
git branch -M main
git push -u origin main
```

### Recommended .gitignore

This project includes a `.gitignore` to exclude generated files and caches:
- `build/`
- `dist/`
- `*.spec`
- `__pycache__/`
- `*.pyc`
- `*.log`

## Download release build

After creating a GitHub release tagged like `v1.0.0`, the built executable will be uploaded automatically and can be downloaded from:

```text
https://github.com/<your-username>/<your-repo>/releases/latest/download/yt_to_mp3_gui.exe
```

### Notes for GitHub

- Do not commit `dist/` unless you want the executable stored in the repo.
- Keep `main.py`, `yt_to_mp3_gui.py`, `README.md`, and `requirements.txt` as the core project files.
