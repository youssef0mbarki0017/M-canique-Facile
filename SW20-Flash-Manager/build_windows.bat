@echo off
setlocal
cd /d "%~dp0"
py -m pip install --upgrade pip
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SW20FlashManager sw20_flash_manager.py
if errorlevel 1 (
  echo Build failed. Review the error above.
  pause
  exit /b 1
)
echo.
echo EXE created: %CD%\dist\SW20FlashManager.exe
pause
