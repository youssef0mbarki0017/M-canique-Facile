@echo off
setlocal
cd /d "%~dp0"
title PhoneBridge PC - Setup
echo ========================================
echo       PhoneBridge PC - Setup
echo ========================================
where powershell.exe >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Windows PowerShell was not found.
  pause
  exit /b 1
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 (
  echo.
  echo Setup failed. Check your internet connection and try again.
  pause
  exit /b 1
)
echo.
pause
