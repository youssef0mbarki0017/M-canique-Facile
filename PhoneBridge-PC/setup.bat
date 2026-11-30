@echo off
setlocal
cd /d "%~dp0"
if not exist tools mkdir tools
where winget >nul 2>nul
if errorlevel 1 (
  echo winget was not found. Install App Installer from Microsoft Store, then rerun setup.
  pause
  exit /b 1
)
echo Installing scrcpy...
winget install --id Genymobile.scrcpy -e --accept-package-agreements --accept-source-agreements
if errorlevel 1 echo scrcpy installation may have failed; you can install it manually from https://github.com/Genymobile/scrcpy/releases
if not exist tools\platform-tools.zip (
  echo Downloading Android Platform Tools...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile 'tools\platform-tools.zip'"
)
if exist tools\platform-tools.zip (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Path 'tools\platform-tools.zip' -DestinationPath 'tools' -Force"
  if exist tools\platform-tools\adb.exe copy /Y tools\platform-tools\adb.exe tools\adb.exe >nul
  if exist tools\platform-tools\AdbWinApi.dll copy /Y tools\platform-tools\AdbWinApi.dll tools\AdbWinApi.dll >nul
  if exist tools\platform-tools\AdbWinUsbApi.dll copy /Y tools\platform-tools\AdbWinUsbApi.dll tools\AdbWinUsbApi.dll >nul
)
where scrcpy >nul 2>nul
if errorlevel 1 (
  for /f "delims=" %%i in ('where /r "%LOCALAPPDATA%\Microsoft\WinGet\Packages" scrcpy.exe 2^>nul') do (
    if not exist tools\scrcpy.exe (
      copy /Y "%%i" tools\scrcpy.exe >nul
      for %%d in ("%%i\..") do xcopy /E /I /Y "%%~fd\*" tools\ >nul
    )
  )
)
echo.
echo Setup finished. If scrcpy.exe is not found in the tools folder, install scrcpy and copy scrcpy.exe plus its DLL files into tools.
pause
