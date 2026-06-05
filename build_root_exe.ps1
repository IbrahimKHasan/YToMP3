# Build the GUI executable and place it at the repository root.
python -m PyInstaller --onefile --windowed --name yt_to_mp3_gui yt_to_mp3_gui.py
Copy-Item -Path .\dist\yt_to_mp3_gui.exe -Destination . -Force
Write-Host "Built and copied yt_to_mp3_gui.exe to repository root."