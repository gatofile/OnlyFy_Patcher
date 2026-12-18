# One-time setup for authorized cosmetic APK builds

The v0.2.02 release is a source-only release. The compiled v0.2.02 test APK is separate from this repository. Only upload application binaries for which you have the right to redistribute them.

## Existing v0.2.02 release

If authorized to distribute the existing signed v0.2.02 APK, edit the v0.2.02 release in GitHub and attach the file as a release asset. Update the title and notes to clearly identify the APK as an appearance-only test build. Do not claim a Premium unlock.

## Future builds

The manual **Build authorized appearance APK** workflow creates a signed cosmetic-only APK and attaches it to a new **draft** release for review. It rejects a different input APK hash and never overwrites an existing release. This workflow does not modify subscription or advertising behavior.

1. Create a private GitHub repository for authorized build inputs. Add the supported, original APK as a release asset named reference.apk, e.g. under tag input-v1. Keep that repo private and verify that the input SHA-256 matches the README.
2. Create a fine-grained GitHub access token with read-only Contents permission for only that private input repository. In this patcher repository, open Settings → Secrets and variables → Actions. Add repository secret APK_INPUT_READ_TOKEN with that token. Do not post the token in chat, commits, issues, or logs.
3. In the Variables tab add APK_INPUT_REPO (owner/private-repo), APK_INPUT_TAG (input-v1), and APK_INPUT_ASSET (reference.apk).
4. Store an Android signing keystore securely. If the previous signing key is not available, generate your own once using a locally installed JDK:

       keytool -genkeypair -v -keystore onlyfy-local.jks -storetype JKS -alias onlyfy -keyalg RSA -keysize 2048 -validity 10000

   Choose a strong password when prompted and back up the keystore privately. Never commit it. An APK signed with a new key cannot update the old APK in place; preserve any necessary data before changing installations. Keep using the same key for subsequent builds.

5. Base64-encode your keystore locally. In PowerShell, copy the encoded data directly to your clipboard:

       [Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path .\onlyfy-local.jks))) | Set-Clipboard

   Add it as the GitHub Actions secret APK_KEYSTORE_BASE64. Add APK_KEYSTORE_PASSWORD with the password and, if the key password differs, APK_KEY_PASSWORD. Add the repository variable APK_KEY_ALIAS with onlyfy (or your actual key alias). Do not share the encoded keystore or passwords with anyone.
6. In Actions, select **Build authorized appearance APK** and use **Run workflow**. Choose a new release tag, starting with v0.2.03. Use Android version code 149442991 for the first new build, increasing it each time. The workflow compiles the Python scripts, verifies the input, builds the cosmetic APK, aligns it and signs it with your key, and verifies the signature before creating a draft release.
7. Review the draft, test installation and playback on your device, then publish only if you have distribution rights. APK assets must not contain private signing keys, credentials, or personal account data.

After the one-time setup, each new appearance build can use the same private input and signing key. If the underlying APK version changes, it needs a separate compatibility review. Runtime behavior is not guaranteed. The original source application is not included in this repository.
