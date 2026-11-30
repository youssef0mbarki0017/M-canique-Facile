# PhoneBridge — Android companion

The app label and product name are **PhoneBridge**.

## MVP included
- Material 3 dark interface and six-digit pairing token.
- Foreground local companion server on TCP port 8765.
- Pair-code protected GET /status endpoint.
- Pair-code protected POST /upload?name=filename endpoint (up to 200 MB).
- Uploaded files are stored in the app-specific external folder under Android/data/com.phonebridge.companion/files/Received.

The Android companion server is an initial building block. The existing Windows desktop UI has not yet been wired to these HTTP endpoints. This APK does not yet provide screen mirroring, notification sync, clipboard sync, or automatic discovery. Android screen mirroring/control remains handled by the Windows scrcpy integration.

## Build
Open this folder in Android Studio with JDK 17 and Android SDK 35, then run:
gradle :app:assembleDebug

APK output:
app/build/outputs/apk/debug/app-debug.apk

## API
All requests require header:
Authorization: Bearer YOUR_SIX_DIGIT_PAIR_CODE

- GET http://PHONE_IP:8765/status
- POST http://PHONE_IP:8765/upload?name=example.bin with Content-Length and raw file body.

Use only on a trusted private network. This MVP uses local HTTP, not TLS. Do not expose port 8765 to the public internet.
