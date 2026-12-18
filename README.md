# OnlyFy Patcher

Version 0.2.02 — local appearance patching and compatibility checking.

This project edits appearance resources in a locally supplied APK for personal, authorized customization. It does not redistribute Spotify binaries or modify playback, subscriptions, advertising, authentication, DRM or executable code. The optional local installation identity step modifies only the manifest.

## Supported input

Spotify 9.2.8.2987, package com.spotify.music, version code 149442989.
Exact SHA-256: e1e2008e305724928f16db980cce2fdea03b6bc4ad3a4747c1ca89c60d7fcd9f

Other builds, including different builds with the same version name, are rejected until independently reviewed. A hash match alone does not establish publisher authenticity.

## Windows / macOS / Linux

Install Python 3.11 or newer. No third-party Python packages are needed.

1. Inspect your local APK:

```powershell
python inspect_apk.py "spotify.apk" --verify --require-reference
```

2. Apply any combination of appearance patches:

```powershell
python patch_appearance.py "spotify.apk" "OnlyFy-unsigned.apk" --accent blue --amoled --icon blue
```

- `--accent blue|purple|pink`: recolors 28 named bright-accent resource values, including base, highlighted and pressed variants.
- `--amoled`: changes two base-background resources to pure black.
- `--icon blue|purple|pink`: recolors the default adaptive icon's foreground vector (Android 8+). Legacy raster icons are unchanged.
- Omit flags for any appearance patch you do not want.

The patcher validates the input hash and original values, writes a new archive, checks CRCs and checks that all unrelated entries are unchanged. The source APK is never overwritten.

## Local signing (required before Android installation)

The output is unsigned, not an installable APK. If you have permission to modify the app, use the Android SDK Build Tools and your own private signing key. Keep the key and password private. For example, with recent build tools on PATH:

```powershell
zipalign -P 16 -v 4 OnlyFy-unsigned.apk OnlyFy-aligned.apk
apksigner sign --ks your-local-key.jks --out OnlyFy-signed.apk OnlyFy-aligned.apk
apksigner verify --verbose OnlyFy-signed.apk
```

See https://developer.android.com/tools/apksigner and https://developer.android.com/tools/zipalign.

A locally signed APK cannot update an official installation signed by Spotify. Do not remove the official app merely to test this: app data may be lost. Login, playback and integrity checks may fail on modified builds. No signature-check bypasses are provided.

## Verification

The exact reference APK was inspected. The blue + AMOLED + blue icon combination was rebuilt locally and passed archive CRC verification. Independent SHA-256 comparisons of all 4,660 entries confirmed that only resources.arsc and the adaptive foreground vector changed. All 14 DEX files, the manifest, and native libraries retained their original contents.

No Android signing tools or emulator were available for runtime verification. Actual UI coverage and launch/login/playback compatibility remain unverified. Hardcoded and server-provided colors may be unchanged. The purple and pink palettes use the same verified resource locations.

This is a local desktop Python patcher, not an Android patcher app or a published APK release.

## Additional test-build source

- `clone_identity.py`: local installation identity customization for the v0.2.01 test build. It preserves executable code. Its output is unsigned.
- `refine_theme.py`: the v0.2.02 appearance-only refinement. It requires the exact signed v0.2.01 input, adjusts 21 color values and increments the manifest version code.

The local test APK v0.2.02 was previously checked for archive integrity, alignment and signing-certificate continuity with v0.2.01; Android runtime behavior was not verified. The APK and private signing key are not in this repository. These files are patcher source, not the original application's proprietary source code. [v0.2.02](https://github.com/gatofile/OnlyFy_Patcher/releases/tag/v0.2.02) is published as a source-only release; no APK asset is attached.

## Repeatable authorized appearance builds

See [BUILDING.md](BUILDING.md) for private input, one-time signing setup, and the manual build workflow. Future runs produce a signed cosmetic-only test APK in a draft release. No subscription or advertising restrictions are changed.
