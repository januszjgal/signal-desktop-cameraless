#!/usr/bin/env python3
"""
Signal Desktop to Android Camera-less Linking Bridge

Transfers provisioning URL from Signal Desktop to Signal Android via ADB.
Enables device linking without using the camera.

Usage:
    python signal-bridge.py

Requirements:
    - ADB (Android Debug Bridge) in PATH
    - Python 3.6+
    - pyperclip library: pip install pyperclip
    - Android device with USB debugging enabled
    - Modified Signal Android APK installed

Author: Camera-less linking modification for Signal
"""

import subprocess
import sys
import time

try:
    import pyperclip
except ImportError:
    print("Error: pyperclip not installed")
    print("Install with: pip install pyperclip")
    sys.exit(1)


def check_adb():
    """Verify ADB is installed and device is connected."""
    try:
        result = subprocess.run(['adb', 'devices'],
                              capture_output=True,
                              text=True,
                              check=True)

        lines = result.stdout.strip().split('\n')
        devices = [line for line in lines[1:] if line.strip() and 'device' in line]

        if len(devices) < 1:
            print("Error: No Android devices connected")
            print("Please:")
            print("  1. Connect your Android device via USB")
            print("  2. Enable USB debugging:")
            print("     Settings → About Phone → Tap 'Build Number' 7 times")
            print("     Settings → Developer Options → USB Debugging")
            print("  3. Accept 'Allow USB debugging' prompt on your device")
            return False

        print(f"[OK] ADB found, {len(devices)} device(s) connected")
        for device in devices:
            print(f"  Device: {device.split()[0]}")
        return True
    except FileNotFoundError:
        print("Error: ADB not found in PATH")
        print("\nPlease install Android Platform Tools from:")
        print("https://developer.android.com/tools/releases/platform-tools")
        print("\nThen add to PATH:")
        print("  Windows: Add platform-tools folder to System Environment Variables")
        print("  Linux/Mac: export PATH=$PATH:/path/to/platform-tools")
        return False
    except subprocess.CalledProcessError as e:
        print(f"Error: ADB command failed: {e}")
        return False


def wait_for_url():
    """Wait for user to copy provisioning URL to clipboard."""
    print("\n" + "=" * 60)
    print(" Signal Desktop Camera-less Linking Bridge")
    print("=" * 60 + "\n")

    print("Instructions:")
    print("  1. Open Signal Desktop")
    print("  2. Navigate to Settings > Linked Devices > Link New Device")
    print("  3. Double-click the QR code to copy the provisioning URL")
    print("     (Or wait for the 'Copy Link' button if using modified Desktop)")
    print("  4. URL will be detected automatically from clipboard\n")

    print("Waiting for provisioning URL in clipboard...")
    print("(Press Ctrl+C to cancel)\n")

    last_clipboard = ""
    dots = 0

    while True:
        try:
            clipboard = pyperclip.paste()

            # Show activity indicator
            dots = (dots + 1) % 4
            print(f"\rScanning clipboard{'.' * dots}   ", end='', flush=True)

            # Check if it's a new clipboard value
            if clipboard != last_clipboard:
                last_clipboard = clipboard

                # Validate it's a provisioning URL
                if clipboard.startswith("sgnl://linkdevice"):
                    print("\r" + " " * 40)  # Clear the dots
                    print("\n[OK] Found provisioning URL!")
                    print(f"  URL: {clipboard[:60]}...")

                    # Basic validation
                    if "uuid=" in clipboard and "pub_key=" in clipboard:
                        print("  [OK] URL appears valid (has uuid and pub_key)")
                        return clipboard
                    else:
                        print("  [ERROR] URL missing required parameters")
                        print("    Make sure the full URL was copied")
                        continue

            time.sleep(0.5)
        except KeyboardInterrupt:
            print("\n\nCancelled by user")
            sys.exit(0)
        except Exception as e:
            print(f"\nError reading clipboard: {e}")
            time.sleep(1)


def send_to_android(url):
    """Send provisioning URL to Android via ADB intent."""
    print("\nSending URL to Android device...")

    # IMPORTANT: The URL contains & characters which the shell interprets as
    # command separators. We must wrap the entire am start command in quotes
    # and escape properly for the shell.
    #
    # Using single quotes around the URL to prevent shell interpretation of &
    # The command structure: adb shell "am start ... -d 'URL'"
    shell_command = f"am start -n org.thoughtcrime.securesms/.DeviceProvisioningActivity -a android.intent.action.VIEW -d '{url}'"

    cmd = [
        'adb', 'shell', shell_command
    ]

    print(f"  Command: adb shell \"{shell_command[:80]}...\"")
    print(f"  Full URL length: {len(url)} characters")

    try:
        result = subprocess.run(cmd,
                              capture_output=True,
                              text=True,
                              check=True)

        print("[OK] Intent sent to Android successfully\n")
        print("Check your Android device:")
        print("  - Signal should open automatically")
        print("  - Device linking should proceed")
        print("  - Desktop will show 'Linked!' when complete\n")

        if result.stdout.strip():
            print(f"ADB output: {result.stdout.strip()}")

        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Error sending intent")
        print(f"  Return code: {e.returncode}")
        if e.stderr:
            print(f"  Error: {e.stderr}")
        print("\nTroubleshooting:")
        print("  - Ensure modified Signal Android APK is installed")
        print("  - Check ADB connection: adb devices")
        print("  - Try manually: adb shell am start -a android.intent.action.VIEW -d 'URL' org.thoughtcrime.securesms/.DeviceProvisioningActivity")
        return False


def clear_clipboard():
    """Clear clipboard for security."""
    try:
        pyperclip.copy("")
        print("[OK] Clipboard cleared for security")
    except Exception:
        pass  # Not critical if this fails


def main():
    print("Signal Camera-less Linking Bridge v1.0\n")

    # Check ADB
    if not check_adb():
        sys.exit(1)

    # Wait for URL
    url = wait_for_url()

    # Send to Android
    if send_to_android(url):
        print("[OK] Bridge script completed successfully\n")
        print("The provisioning URL has been sent to your Android device.")
        print("Follow the on-screen prompts to complete linking.\n")

        # Clear clipboard for security
        clear_clipboard()

        sys.exit(0)
    else:
        print("\n[ERROR] Bridge script failed")
        print("Please check the troubleshooting steps above and try again.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
