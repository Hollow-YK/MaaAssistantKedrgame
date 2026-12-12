---
title: MaaFwApp (Android) FAQ
order: 8
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# MaaFwApp (Android) FAQ

This page collects frequently asked questions related to the Android client (MaaFwApp). For general questions, see the [FAQ overview](/en/guide/faq/).

## Installation

::: details Which APK should I download?

| File | Applicable scenario |
| --- | --- |
| `MAK-android-universal-xxx.apk` | Choose this when unsure about the device architecture |
| `MAK-android-arm64-v8a-xxx.apk` | The vast majority of phones |
| `MAK-android-x86_64-xxx.apk` | Emulators (x86 images) |

The universal package contains both architectures and is larger in size; single-architecture packages are smaller in size but can only be installed on devices with the corresponding architecture.

:::

::: details What should I do if **解析包时出现问题** (“There was a problem parsing the package”) is prompted during installation?

This is usually caused by an incomplete download or an architecture mismatch. Please download it again, and make sure to choose the `arm64-v8a` or `universal` version.

:::

::: details What should I do if **签名冲突** (“Signature conflict”) is prompted during installation?

Another version with the same package name (for example, a test build) already exists on the device. Please uninstall the old package first, and then install the new package.

:::

---

## Permissions and Runtime

::: details Why are Shizuku or root required?

The Android client takes screenshots and simulates taps through the local native controller, without going through ADB, so privilege escalation is required. Shizuku does not require root; just grant the authorization by following its guide. Devices that have obtained root permission can also grant root permission to MAK directly.

:::

::: details What should I do if it prompts insufficient permissions after I tap start?

Please confirm that Shizuku is running and has authorized MAK, and then restart MAK. When using root, please confirm that MAK has been allowed in the permission manager.

:::

::: details Which Android versions are supported?

Android 10 (API 29) and later. The Android client only provides background virtual-display mode, and Android 9 and earlier are blocked by the system.

:::

::: details Can I lock the screen or switch to other apps while tasks are running?

Yes. Tasks run on a background virtual display and do not depend on the foreground interface.

:::

---

## Updates and Resources

::: details Why does the app not prompt a new version?

In-app update checks rely on MirrorChyan, which this repository has not yet integrated. Please go to the [Release](https://github.com/Hollow-YK/MaaAssistantKedrgame/releases) page to download a new version manually.

:::

::: details Are hot updates of resources supported?

No. Resources are packed into the APK at build time, and changing resources requires reinstalling a new package.

:::

::: details Why is there no need to set the resolution?

The Android client uses a background virtual display with a fixed resolution of 1280×720@240dpi, which is consistent with the resource baseline. Only the PC version requires manually setting the emulator to 16:9.

:::
