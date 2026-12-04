# SW20 OS — safe interface edition

This is an installable Android application/interface for the SmartWatcher ESSENCE SW20, not a replacement firmware or a new kernel.

## Target device profile
- Android 5.1 / API 22
- MediaTek MT6580, ARMv7
- 240 × 240 display
- Board reported as PGD_C5_240_208_SPI

## Included in v1
- Full-screen 240 × 240 watch-style home screen
- Live digital clock and date
- Battery percentage
- Shortcut to Android Settings

## Important safety note
This APK runs on top of the watch's existing Android installation. It does not repartition, format, erase, unlock, or flash the watch. It does not claim to provide Wear OS, Linux, Bluetooth notification forwarding, Wi-Fi drivers, or fitness sensor support. Those require verified device-specific hardware support and firmware.

## Build
The GitHub Actions workflow builds a debug APK using Android Gradle Plugin 8.2.2 and JDK 17. The APK is an unsigned debug build intended for testing on the matching device.
