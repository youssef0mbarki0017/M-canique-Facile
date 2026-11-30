# PhoneBridge — Android companion

The app label and product name are **PhoneBridge**. Current app version: **1.0.1**.

## Included in this MVP
- Material 3 dark interface and a persistent six-digit pairing code.
- Foreground service using Android's `connectedDevice` foreground-service type.
- Live UI status based on the server's actual bind/stop state, not an optimistic button toggle.
- Pair-code protected `GET /status` endpoint.
- Pair-code protected `POST /upload?name=filename` endpoint (up to 200 MB).
- Uploaded files are stored in the app-specific external folder under `Android/data/com.phonebridge.companion/files/Received`.
- Existing files are not overwritten; duplicate names receive a numbered suffix.
- Incomplete uploads are written to a temporary file and discarded if the upload fails.

## Current limitations
The Windows desktop UI is **not yet connected** to these HTTP endpoints. This Android companion is an initial local-network bridge, not the complete PhoneBridge experience. It does not yet provide screen mirroring, notification sync, clipboard sync, audio sync, or automatic PC discovery. Android screen mirroring/control remains handled by the Windows scrcpy integration over USB or Android Wireless Debugging.

## Build
Open this folder in Android Studio with JDK 17 and Android SDK 35, then run:

```bash
gradle --no-daemon :app:assembleDebug
```

APK output:

`app/build/outputs/apk/debug/app-debug.apk`

## API
All requests require this header:

```http
Authorization: Bearer YOUR_SIX_DIGIT_PAIR_CODE
```

- `GET http://PHONE_IP:8765/status`
- `POST http://PHONE_IP:8765/upload?name=example.bin` with a valid `Content-Length` header and raw file body.

Both devices must be on the same trusted private network. This MVP uses local HTTP, not TLS. Do not expose port 8765 to the public internet, and stop the server when you are not using it.
