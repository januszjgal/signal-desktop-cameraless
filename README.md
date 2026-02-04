# Signal Desktop - Camera-less Device Linking

This patch enables linking Signal Desktop to Signal Android without using the camera.

## What It Does

- Enables copying the provisioning URL by double-clicking the QR code (works in packaged builds, not just dev mode)
- Includes `signal-bridge.py` script to transfer the URL to Android via ADB

## Files

- `signal-desktop-cameraless.patch` - Patch to apply to Signal Desktop source
- `signal-bridge.py` - Python script to bridge Desktop and Android via ADB

## Prerequisites

- Python 3.6+ with `pyperclip` (`pip install pyperclip`)
- ADB (Android Debug Bridge) in PATH
- Android device with USB debugging enabled
- Modified Signal Android APK (see [signal-android-cameraless](https://github.com/januszjgal/signal-android-cameraless))

## Installation

### 1. Clone Signal Desktop

```bash
git clone https://github.com/signalapp/Signal-Desktop.git
cd Signal-Desktop
```

### 2. Apply the Patch

```bash
git apply /path/to/signal-desktop-cameraless.patch
```

### 3. Build Signal Desktop

```bash
pnpm install
pnpm run generate
pnpm start  # Development mode
# OR
pnpm run build-release -- --arm64  # Production build (Windows ARM64)
```

## Usage

1. Start Signal Desktop and navigate to **Settings > Linked Devices > Link New Device**
2. **Double-click the QR code** to copy the provisioning URL to clipboard
3. Run the bridge script:
   ```bash
   python signal-bridge.py
   ```
4. The script will detect the URL and send it to your Android device via ADB
5. Signal Android will automatically process the URL and complete linking

## How It Works

1. Desktop generates a provisioning URL: `sgnl://linkdevice?uuid=X&pub_key=Y&capabilities=Z`
2. User copies URL to clipboard by double-clicking QR code
3. Bridge script monitors clipboard and detects the URL
4. Script sends URL to Android via ADB intent:
   ```bash
   adb shell am start -n org.thoughtcrime.securesms/.DeviceProvisioningActivity \
     -a android.intent.action.VIEW -d 'sgnl://linkdevice?...'
   ```
5. Modified Android app receives intent and processes linking

## Security

- Uses the same Signal Protocol provisioning as camera scanning
- URL contains ephemeral UUID (expires in ~5-10 minutes)
- ECDH key exchange with AES-256-CBC encryption
- No weakening of Signal's security model

## License

Same license as Signal Desktop (AGPL-3.0)

## Credits

Camera-less linking modification by januszjgal with Claude Opus 4.5
