# SW20 Flash Manager

A small Windows desktop utility for read-only diagnostics of the SmartWatcher ESSENCE SW20.

## Build the EXE
1. Open this folder on Windows 10/11.
2. Install Python 3.11+ from https://www.python.org/downloads/ and enable **Add Python to PATH**.
3. Double-click `build_windows.bat`.
4. Find the executable at `dist\SW20FlashManager.exe`.

A Windows EXE is also built automatically by GitHub Actions when this project folder changes. Download it from the workflow run's **Artifacts** section.

## Features
- Locate/select `adb.exe`
- Detect an authorized ADB device and show Android/device properties
- Save a read-only diagnostic report
- Inspect partition names in a MediaTek scatter text file

## Important safety limits
This is NOT a firmware flasher. It does not format, erase, unlock, or write to partitions. A diagnostic report is not a complete firmware backup. Do not flash the SW20 until the exact matching firmware/scatter, a verified full backup, and a recovery method are available. Never erase or overwrite NVRAM/NVDATA, protect, proinfo, seccfg, secro, or keystore partitions.
