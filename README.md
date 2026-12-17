# OnlyFy Patcher

Version 0.1.0 — read-only compatibility checker.

This initial implementation inventories a locally supplied APK, calculates its SHA-256, compares it with a known reference, and optionally verifies ZIP CRC integrity. It does not modify, sign, install, or redistribute APKs.

## Usage (Windows, macOS, Linux)

Install Python 3.9 or newer. No third-party Python packages are needed.

```powershell
python inspect_apk.py "C:\path\to\spotify.apk" --verify --require-reference
```

Omit `--require-reference` to inspect other APK versions. Exit code 0 means inspection succeeded, 1 means inspection failed, and 2 means the exact reference did not match when required.

## Initial reference

- Version label from supplied filename: Spotify 9.2.8.2987
- Size: 161,356,927 bytes
- SHA-256: e1e2008e305724928f16db980cce2fdea03b6bc4ad3a4747c1ca89c60d7fcd9f
- DEX files: 14
- ZIP entries: 4,660
- ABIs: arm64-v8a, armeabi-v7a, x86, x86_64

The supplied file passed ZIP CRC verification and exact-hash comparison. Synthetic fixtures also passed the architecture/count and missing-manifest checks. A hash match does not establish publisher authenticity. Manifest contents and Android signing identity have not been independently verified. An unmatched APK is not necessarily incompatible.

## Scope

Read-only APK diagnostics and future authorized UI compatibility testing. No subscription, advertising, authentication, or DRM bypasses. No Spotify binaries are distributed. This is not an installable Android app or a working patch engine yet.
