---
title: MaaFwApp (Android) Guide
order: 4
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# MaaFwApp (Android) Guide

This guide will show you how to install and use MAK on an Android device.

## Step 1: Check Your Device

Before you start, make sure your device meets the following requirements:

1. Your device runs **Android 10 (API 29) or later**.
2. Your device already has **Shizuku** installed, or has obtained **root** permission.
3. Your device architecture is **arm64-v8a** (the vast majority of phones) or **x86_64** (some emulators).

::: info What is Shizuku?
Shizuku is a tool that lets apps obtain some system permissions without root. MAK uses it to take screenshots and simulate taps, so no computer or ADB connection is needed.

If you have not installed Shizuku yet, go to the [Shizuku website](https://shizuku.rikka.app/) to download and install it.
:::

::: warning Note
The Android client only provides background virtual-display mode, and **Android 9 and earlier cannot run it**.
:::

---

## Step 2: Download MAK

::: tip Download with MirrorChyan (third party)
You can also download the Android version from the third-party distribution platform MirrorChyan: [Android / MaaFwApp download entry](https://mirrorchyan.com/en/projects?channel=stable&os=android&arch=x64&rid=MAK)

MirrorChyan is not an official MAK service, and downloads usually require filling in a CDK key (obtained through a paid subscription); please evaluate it yourself before use.
:::

1. Open your browser.
2. Enter the following address in the address bar, then press Enter:

   ``` text
   https://github.com/Hollow-YK/MaaAssistantKedrgame/releases
   ```

3. You will see a download page. Find the latest release (the one at the top). The **MaaFwApp** packages provided by MAK come in the following kinds:

   | Interface | File type | Example file name | Recommendation |
   | ------ | --------- | ----------- | --------- |
   | **MaaFwApp** | Universal package | `MAK-android-universal-xxx.apk` | ⭐ Recommended |
   | **MaaFwApp** | Single-architecture package | `MAK-android-arm64-v8a-xxx.apk` | Recommended |
   | **MaaFwApp** | Single-architecture package | `MAK-android-x86_64-xxx.apk` | As needed |

   The universal package contains both architectures and is larger in size; single-architecture packages are smaller in size but can only be installed on devices with the corresponding architecture. If you are unsure about your device architecture, just choose the universal package.

---

## Step 3: Installation

1. Tap the downloaded `.apk` file.
2. If the system prompts **禁止安装未知来源应用** (“Installing apps from unknown sources is prohibited”), follow the prompt to allow the current browser or file manager to install apps.
3. After the installation finishes, open **雪松小助手** (“《雪松》 Assistant”).

::: tip Tip
If you previously installed a MAK build with a different package name (for example, a test build), you need to uninstall the old package before installing; otherwise a signature conflict may be reported.
:::

---

## Step 4: Grant Permissions

MAK needs screenshot and simulated-tap permissions, which are granted on Android through Shizuku or root. **No ADB connection is required**.

::: tabs#android-permission

@tab Shizuku

1. Install and start [Shizuku](https://shizuku.rikka.app/).
2. Complete the authorization by following Shizuku's guide (on Android 11 and later, it can be started through wireless debugging).
3. Open MAK and allow MAK to use Shizuku as prompted.

@tab root

1. Make sure the device is rooted and that MAK has been granted root permission.
2. Open MAK and complete the authorization as prompted.

:::

---

## Step 5: Using MAK for the First Time

1. **Start MAK**: find the **雪松小助手** (“《雪松》 Assistant”) icon on the home screen and tap it to open it.
2. **Add tasks**: follow the prompts on the current interface to add or check the tasks you want MAK to complete for you.
3. **Select the device**: select the current device in the device list.
4. **Start running**: click the start button in the interface, and MAK will start working!

---

## Step 6: Understand the Limitations

- The client runs on a background virtual display, so you can turn off the screen or switch to other apps while tasks are running.
- The resolution is fixed at 1280×720, and no manual setting is required.
- Resources are bound to the APK and **do not support hot updates**; to change resources, you need to reinstall a new package.
- In-app update checks rely on MirrorChyan, which this repository has not yet integrated; go to the Release page to download a new version manually.

---

## More

For more, see the [MaaFwApp FAQ](/en/guide/faq/maafwapp).

### Running Into Problems?

Don't worry! Check the [Troubleshooting Guide](/en/guide/trouble-shooting) first—the answer you need may be there.

If that still doesn't solve it, feel free to join the QQ group: `253843401`.
