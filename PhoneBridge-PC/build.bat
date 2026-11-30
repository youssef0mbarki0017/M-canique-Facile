@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo          PhoneBridge PC Builder
echo ========================================
if not exist tools\adb.exe (
  echo [ERROR] tools\adb.exe is missing.
  echo Run setup.bat first.
  pause
  exit /b 1
)
if not exist tools\scrcpy.exe (
  echo [ERROR] tools\scrcpy.exe is missing.
  echo Run setup.bat first and ensure scrcpy.exe and its DLL files are in tools.
  pause
  exit /b 1
)
py -3 --version >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python 3 is not installed or the py launcher is unavailable.
  pause
  exit /b 1
)
py -3 -m pip install --upgrade pip pyinstaller
if errorlevel 1 goto fail
py -3 -m PyInstaller --noconfirm --clean --windowed --name PhoneBridgePC --add-data "tools;tools" phonebridge.py
if errorlevel 1 goto fail
echo.
echo Build complete: dist\PhoneBridgePC\PhoneBridgePC.exe
echo.
echo To create the installer EXE, install Inno Setup 6 and run:
echo ISCC.exe PhoneBridgePC.iss
pause
exit /b 0
:fail
echo.
echo [ERROR] Build failed. Review the messages above.
pause
exit /b 1
