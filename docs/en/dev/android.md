---
title: Android Packaging
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Android Packaging

This document explains how to build the Android APK for MAK. The Android client uses [MaaFwApp](https://github.com/Aliothmoon/MaaFwApp) as its shell and packs this repository's Project Interface (PI) into the APK **at build time**. At runtime, privilege is escalated through [Shizuku](https://shizuku.rikka.app/) or root, and screen capture and tapping are performed by the on-device native controller, without going through ADB.

::: tip
If you need to download the installer, see the [MaaFwApp (Android) guide](/en/guide/quickstart/maafwapp). This document is intended for developers who need to produce packages locally or modify the packaging pipeline.
:::

## Integration Approach

MaaFwApp is placed under `Android/MaaFwApp` as a **git submodule** and pinned to a specific commit (currently `de65f7a4` / v0.2.2). `.gitmodules` **does not set `branch`**, so `git submodule update --remote` will not change its version; upgrading requires switching the commit explicitly.

CI additionally asserts the submodule's gitlink against `MAAFWAPP_REF`; the build fails immediately if the two do not match.

```text
MaaAssistantKedrgame/
├── Android/
│   ├── MaaFwApp/               # shell submodule, fixed commit
│   ├── profile.yaml            # packaging recipe (committed)
│   └── requirements-android.txt
├── assets/                     # PI root (interface.json / resource / resource_*)
├── agent/                      # Python Agent
└── tools/android/              # build scripts
```

::: warning Note
`Android/MaaFwApp/` is a submodule and **must not** be added to `.gitignore`. Only `Android/pi/` and `Android/agent-dist/` are build outputs.
:::

## Version Alignment

The MaaFramework `.so` inside the APK must be the same version as the Python bindings bundled with the agent kernel; otherwise the front-end and back-end protocols may not match. `maafw==X` in `requirements.txt` is the target version, resolved by `tools/android/resolve_versions.py`:

| Component | Source |
| --- | --- |
| Target version | `maafw==X` in `requirements.txt` |
| Android client `.so` | MaaFramework tag resolved by the resolver |
| Android agent kernel | `MaaAgentCoreAndroid` release resolved by the resolver |
| MaaFwApp shell | submodule gitlink (asserted by CI via `MAAFWAPP_REF`) |

The resolver looks for a kernel release paired with `*-maafwX` in [MaaAgentCoreAndroid](https://github.com/AliothMoon/MaaAgentCoreAndroid):

- If an exact pairing exists: both the `.so` and the kernel use `X`.
- If the kernel has not released `X` yet: fall back to **the highest pairing not higher than X** and output `core_fallback=true`. The client `.so` follows the kernel version; the front end and back end inside the APK still remain consistent with each other and are merely older than the version pinned by `requirements.txt`. Once upstream releases the corresponding version, the fallback is lifted automatically.
- If no version is available for fallback: fail immediately and list the currently available pairings.

Pre-release version spellings are normalized first; for example, `5.15.0-beta.1` and `5.15.0b1` are treated as the same version.

```bash
# Show the resolved result
python tools/android/resolve_versions.py

# Same as CI: resolve first, then build
python tools/android/build_apk.py --assemble release --resolve-versions
```

::: note
By default, local builds require the kernel and the `.so` to be exactly the version pinned by `requirements.txt`. Fallback is allowed only when `--resolve-versions` (or `--allow-core-fallback`) is passed.
:::

## Local Build

### Prerequisites

- Submodules initialized: `git submodule update --init --recursive`
- JDK 17 or later (CI uses 25; Gradle 9.4.1)
- Android SDK (`ANDROID_HOME` or `ANDROID_SDK_ROOT` set)
- Android NDK and CMake `3.22.1` (CI pins NDK `29.0.13113456`)
- Python 3.13 or later

### Commands

```bash
# 1. Stage the PI (supplements OCR models from MaaCommonAssets)
python tools/android/stage_pi.py

# 2. Build a debug APK (arm64-v8a)
python tools/android/build_apk.py --assemble debug

# 3. Build the release universal package (arm64-v8a + x86_64)
python tools/android/build_apk.py --assemble release

# 4. Build a single-ABI release package (about half the size of the universal package)
python tools/android/build_apk.py --assemble release --abi arm64-v8a
python tools/android/build_apk.py --assemble release --abi x86_64
```

`build_apk.py` performs version validation, PI staging, MaaFramework `.so` deployment, agent runtime build, `local.properties` writing, and the Gradle build in sequence. The artifacts are located at:

```text
Android/MaaFwApp/app/build/outputs/apk/debug/*.apk
Android/MaaFwApp/app/build/outputs/apk/release/*.apk
```

To rerun only a single step:

```bash
# Regenerate the PI only
python tools/android/stage_pi.py

# Redeploy MaaFramework only / rebuild the agent runtime only
python tools/android/build_apk.py --assemble debug --skip-stage --skip-agent
python tools/android/build_apk.py --assemble debug --skip-stage --skip-framework

# Validate the versions and submodule only, without building
python tools/android/build_apk.py --check-only --resolve-versions
```

### Release Signing

MaaFwApp reads the following environment variables; when `KEYSTORE_PATH` is missing, it outputs an unsigned APK:

```bash
set KEYSTORE_PATH=D:\path\to\release.jks
set KEYSTORE_PASSWORD=******
set KEY_ALIAS=******
set KEY_PASSWORD=******
python tools/android/build_apk.py --assemble release
```

### Networking in Mainland China

```bash
# Clone / update the submodule through a mirror (the original GitHub URL is kept in .gitmodules)
git config --global url."https://mirror.example.com/https://github.com/".insteadOf "https://github.com/"

# The MaaFramework / kernel download scripts use urllib, so setting a proxy is enough
set HTTPS_PROXY=http://127.0.0.1:7890
set HTTP_PROXY=http://127.0.0.1:7890
```

## Upgrading MaaFwApp

```bash
git -C Android/MaaFwApp fetch
git -C Android/MaaFwApp checkout <new commit>
git add Android/MaaFwApp
```

You must also update `MAAFWAPP_REF` in `.github/workflows/android-build.yml`; otherwise the CI assertion will fail.

## CI and Releases

`.github/workflows/android.yml` calls the reusable `android-build.yml` on push / PR / manual trigger. All four jobs run on `ubuntu-latest`:

| job | Content |
| --- | --- |
| `meta` | Resolves `maafw_tag` / `core_tag` / `core_fallback` and runs the version unit tests |
| `verify` | Runs `verifyReleaseResources` to validate library module resources |
| `build` | Builds the universal package: single ABI for debug, dual ABI for release |
| `abi-split` | Release only: builds `arm64-v8a` / `x86_64` single-ABI packages in a matrix |

A release produces three APKs in total:

```text
MAK-android-universal-<tag>.apk
MAK-android-arm64-v8a-<tag>.apk
MAK-android-x86_64-<tag>.apk
```

::: warning Note
The file naming is the basis on which the in-app updater selects an installer: **the universal package must not carry an ABI marker, and single-ABI packages must carry an ABI marker**. Do not change the file names arbitrarily.
:::

`.github/workflows/install.yml` calls `android-build.yml` on `v*` tags, and the three APKs are published to the GitHub Release together with the desktop packages. This repository has not yet integrated MirrorChyan, so no MirrorChyan upload is performed.

`v*` tag releases require signing: the build fails immediately when `KEYSTORE_BASE64` is missing (an unsigned APK cannot be installed and cannot use the in-app updater). Manual dispatch or PR releases may still produce unsigned packages, with only a warning in the log.

## Runtime Requirements

- Android 10 (API 29) or later.
- Shizuku or root privilege escalation is required.
- Resources are made against a 720P baseline, and the background virtual screen is fixed at 1280×720@240dpi; the recipe has disabled foreground mode.
- The package name is `com.aliothmoon.maafw.mak`; changing the package name changes the app identity.

## Troubleshooting

| Symptom | Cause and Fix |
| --- | --- |
| `MaaFwApp 子模块未初始化` (MaaFwApp submodule is not initialized) | Run `git submodule update --init --recursive` |
| `子模块检出的 commit 与索引不一致` (the commit checked out in the submodule does not match the index) | Run `git submodule update -- Android/MaaFwApp`; do not switch branches manually |
| `子模块有未提交的修改` (the submodule has uncommitted changes) | The shell directory has been modified; restore it with `git -C Android/MaaFwApp checkout .` |
| `找不到 OCR 模型` (OCR models not found) | `assets/MaaCommonAssets` is not checked out |
| `未设置 ANDROID_HOME` (`ANDROID_HOME` is not set) | Install the Android SDK and set the environment variable |
| `the agent runtimes ... do not match` | `agent-dist` is missing the corresponding ABI; check whether `--abi` matches `build.debugAbi/releaseAbi` |
| The agent fails to start on the device | Use `adb logcat -s MaaFw` to view the privileged process logs, and confirm that the APK contains `libMaaAgentServer.so` |
| Abnormally large APK | Incremental builds leave stale entries in `assets/pi.zip`; delete the old APK and rebuild |

### APK Size Growth in Incremental Builds

When packaging, MaaFwApp updates `assets/pi.zip` inside the APK in place, so replaced old data is retained in the file as orphan entries. The APK can still be installed normally, but its size keeps growing. If you notice an abnormally large installer, delete the old artifacts and rebuild:

```bash
rm Android/MaaFwApp/app/build/outputs/apk/release/app-release.apk
./gradlew :app:assembleRelease
```
