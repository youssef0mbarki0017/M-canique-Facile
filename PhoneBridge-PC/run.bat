@echo off
cd /d "%~dp0"
py phonebridge.py
if errorlevel 1 pause
