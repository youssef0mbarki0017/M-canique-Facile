# PhoneBridge PC

A Windows desktop companion for connecting Android phones to a PC. The UI is built with Python's standard Tkinter library; Android connectivity uses Google's ADB and the open-source scrcpy project.

## Features
- Detect Android phones connected by USB with ADB
- Mirror and control Android using scrcpy (mouse and keyboard support depends on device/Android permissions)
- Record the phone screen to MP4
- Save a screenshot to the PC
- Import the phone's DCIM folder
- Send files to `/sdcard/Download`
- Guided wireless ADB setup
- iPhone photo-import guidance via Windows Photos

## Requirements
- Windows 10/11 64-bit
- Python 3.10+ for running from source
- Android Platform Tools (ADB) and scrcpy for Android features
- Android: enable Developer options → USB debugging and approve the PC fingerprint

## Install / run
1. Extract the project folder.
2. Run `setup.bat` as a normal user. It installs scrcpy through winget and downloads Android Platform Tools.
3. Connect an Android phone by USB, unlock it, accept the USB debugging prompt, and click Refresh.
4. Run `run.bat` or `py phonebridge.py`.

If Windows does not find scrcpy after winget installation, copy `scrcpy.exe` and its accompanying DLL files from the scrcpy installation directory into the project's `tools` folder.

## Build a Windows app
Run `build.bat` after `setup.bat`. The standalone folder is generated at `dist/PhoneBridgePC/`. It is not a signed MSI installer. A Windows GitHub Actions workflow is included; after pushing the project to a GitHub repository, run the **Build PhoneBridge PC (Windows)** workflow and download its `PhoneBridgePC-Windows-x64` artifact. For public distribution, package the folder with an installer and sign the executable.

## iPhone limitations
This application does not provide full iPhone screen mirroring or remote control. Apple does not expose an Android-like ADB interface. For photos, connect and unlock the iPhone, tap **Trust This Computer**, then use Windows Photos → Import → From a connected device. Wireless AirPlay mirroring requires a compatible receiver and is outside this app's current scope.

## Privacy
PhoneBridge has no account, analytics, cloud relay, or telemetry. ADB and scrcpy communicate locally with the connected device. Only transfer files you own or have permission to access.

## Troubleshooting
- **No device:** use a data-capable USB cable, unlock the phone, enable USB debugging, accept the authorization prompt, install the phone manufacturer's USB driver if required, then click Refresh.
- **Unauthorized:** revoke USB debugging authorizations on Android and reconnect; accept the new prompt.
- **scrcpy not found:** verify `tools/scrcpy.exe` exists and includes its required DLL files.
- **Wireless:** follow the in-app Wi-Fi setup instructions; wireless debugging pairing is currently performed using ADB commands.

## Credits
- Android Platform Tools: https://developer.android.com/tools/releases/platform-tools
- scrcpy: https://github.com/Genymobile/scrcpy
