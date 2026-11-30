@echo off
setlocal
cd /d "%~dp0"
py -m pip install --upgrade pip pyinstaller
if errorlevel 1 goto fail
py -m PyInstaller --noconfirm --clean --windowed --name PhoneBridgePC --add-data "tools;tools" phonebridge.py
if errorlevel 1 goto fail
echo Build complete: dist\PhoneBridgePC\PhoneBridgePC.exe
pause
exit /b 0
:fail
echo Build failed. Check the Python and pip installation.
pause
exit /b 1
