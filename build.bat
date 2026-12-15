@echo off
rem Builds MasterList.exe next to this file.
rem Uses its own clean Python environment, so unrelated big libraries on this PC don't end up inside the app.
cd /d "%~dp0"
set ENV=%TEMP%\masterlist-buildenv
if not exist "%ENV%\Scripts\python.exe" python -m venv "%ENV%" || exit /b 1
"%ENV%\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check pywebview pyinstaller soundfile numpy scipy pystray pillow || exit /b 1
"%ENV%\Scripts\python.exe" -m PyInstaller --noconfirm --onefile --windowed --name MasterList --add-data "%~dp0masterlist.html;." --hidden-import pystray._win32 --icon "%~dp0MasterList.ico" --distpath "%~dp0." --workpath "%TEMP%\masterlist-build" --specpath "%TEMP%\masterlist-build" MasterList.py
