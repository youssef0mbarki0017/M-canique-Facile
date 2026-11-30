# PhoneBridge PC

**A local-first Windows desktop companion for Android phones.** Connect over USB or Android Wireless Debugging, mirror and control the screen, capture screenshots, record video, and move files between your phone and PC.

> iPhone support is limited to the Windows photo-import workflow. iOS does not provide an ADB-equivalent interface for general USB screen control.

## Highlights

- **Device discovery:** detects authorized Android devices through ADB.
- **Screen mirroring and control:** powered by scrcpy; mouse and keyboard control depend on Android/device support.
- **Low-latency USB mirroring:** optimized H.264 profiles (low latency 1280p/8 Mbps/60 FPS, balanced, and high quality); scrcpy keeps audio forwarding enabled where Android supports it.
- **Screen recording:** saves a video capture to a location you choose.
- **Screenshots:** captures the current Android screen as PNG.
- **Photo import:** copies the Android DCIM folder to a PC folder you choose.
- **File transfer:** sends selected files to the phone's Downloads folder.
- **Wireless debugging:** guided Android 11+ pairing and connection directly from the app.
- **Smart diagnostics:** collects local Windows, ADB, scrcpy and authorized Android device details into a readable troubleshooting report.
- **ChatGPT handoff:** copies the diagnostic report and opens ChatGPT; the user chooses whether to paste and share it. No diagnostics are sent automatically.
- **Connection guide:** built-in USB setup and troubleshooting instructions for Android and iPhone.
- **Privacy-first:** no account, analytics, cloud relay, or telemetry is built into this app.


USB is recommended for the most stable, lowest-latency experience. Actual delay and frame rate depend on the phone, cable, USB mode, Windows graphics drivers, and workload; no fixed latency can be guaranteed. On this PC, start with the Low latency profile.

## Compatibility

- Windows 10/11, 64-bit
- Android devices with USB debugging or Wireless debugging enabled
- USB data cable for first-time USB setup
- Python 3.10+ only when running from source

## Quick start — installed EXE

1. Download the latest **PhoneBridge-PC-Setup.exe** from [GitHub Releases](https://github.com/youssef0mbarki0017/M-canique-Facile/releases).
2. Run the installer and launch PhoneBridge PC.
3. On Android, enable Developer options → USB debugging.
4. Connect the phone, unlock it, and approve the computer's RSA debugging prompt.
5. In PhoneBridge PC, press **Refresh**, then choose your device.

Windows may display a SmartScreen warning because community builds are not code-signed. Only download releases from this repository. Do not run builds from unknown sources.

## Run from source

1. Install Python 3.10+ for Windows.
2. Extract this folder.
3. Run `setup.bat` to download the official Android Platform Tools and the latest official 64-bit scrcpy release into `tools/`.
4. Run `run.bat`.

The app expects `tools/adb.exe`, `tools/scrcpy.exe`, and the scrcpy distribution DLLs beside them.

## Build locally

1. Run `setup.bat`.
2. Run `build.bat`.
3. The portable one-folder build is created at `dist/PhoneBridgePC/`.

To create a setup EXE locally, install Inno Setup 6 and run:

```powershell
iscc PhoneBridgePC.iss
```

The output is `PhoneBridge-PC-Setup.exe`.

## Automated Windows build

The GitHub Actions workflow runs when files under `PhoneBridge-PC/` change on `main`, or when manually started from the Actions tab. It downloads the Windows ADB and scrcpy dependencies, builds the app, packages it with Inno Setup, uploads a workflow artifact, and publishes a GitHub Release.

- [Build workflow](https://github.com/youssef0mbarki0017/M-canique-Facile/actions/workflows/windows-build.yml)
- [Latest releases](https://github.com/youssef0mbarki0017/M-canique-Facile/releases)

A release is available only after the workflow completes successfully. Builds are not code-signed.

## Android wireless connection

1. Connect the phone and PC to the same Wi-Fi network.
2. On Android 11+, open Developer options → Wireless debugging → Pair device with pairing code.
3. In a terminal where ADB is available, run `adb pair PHONE_IP:PAIR_PORT` and enter the pairing code.
4. In PhoneBridge PC, click **Wi-Fi setup** and enter the pairing address, six-digit code, and the connection address shown by Android. The app runs the ADB pairing and connect steps for you.

Use the IP address and ports shown on the phone. Wireless debugging should be disabled when no longer needed on untrusted networks.

## iPhone

Install the Apple Devices app if Windows does not recognize the iPhone. Connect and unlock the iPhone, tap **Trust This Computer**, then use Windows Photos → Import → From a connected device. PhoneBridge does not currently mirror or remotely control an iPhone screen; this is an iOS/Windows platform limitation, not an app setting.

## Troubleshooting

| Problem | What to try |
|---|---|
| Phone not listed | Use a data-capable cable, unlock the phone, enable USB debugging, approve the RSA prompt, then refresh. |
| Device says unauthorized | Reconnect and accept the prompt; if needed revoke USB debugging authorizations on Android. |
| ADB missing | Re-run setup or reinstall the app. |
| scrcpy missing | Re-run setup and ensure the complete scrcpy release folder is copied into `tools/`. |
| Wireless device not listed | Confirm pairing and `adb connect` succeeded and both devices share the same network. |

## Smart diagnostics and ChatGPT support

Use **Smart diagnostics** to generate a local report containing Windows version, bundled ADB/scrcpy availability, ADB device status, and basic authorized Android device details. **Ask ChatGPT** copies a troubleshooting prompt and report to the clipboard, then opens ChatGPT. Nothing is transmitted automatically; review the report before pasting it into any external service.

## Privacy and safety

ADB grants powerful access to a device. Approve debugging only on computers you trust, and revoke USB debugging authorizations when appropriate. File transfers are initiated by the user and run over the local USB/Wi-Fi connection.

## Third-party components

- [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools) — Google
- [scrcpy](https://github.com/Genymobile/scrcpy) — Genymobile
- [PyInstaller](https://pyinstaller.org/) — packaging
- [Inno Setup](https://jrsoftware.org/isinfo.php) — Windows installer

Review each component's license and release notes before redistributing builds.
