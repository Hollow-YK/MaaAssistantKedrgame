---
title: MFAA Guide
order: 3
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# MFAA Guide

This guide will show you how to install and use MAK.

## Step 1: Check Your Computer

Before you start, make sure your computer meets the following requirements:

1. Your computer runs **Windows 10 or Windows 11** (click to view: [How to check your Windows version](https://support.microsoft.com/zh-cn/windows/查看你的-windows-版本-628bec99-476a-2c13-5296-9dd081cdd808))
2. An **emulator** is installed on your computer (software for playing mobile games on a PC)

::: info What is an emulator?
An emulator is software that lets you run mobile games on your computer. The following emulators are recommended:

- **MuMu Emulator**
- **LDPlayer**

In theory, any emulator that provides an ADB connection is also supported, and even a physical device.

If you have not installed an emulator yet, search for the corresponding emulator, download and install it, and then continue.
:::

::: note
If you want to use MAK with a physical device, see [ADB Devices](/en/guide/advanced/adb-device).
:::

---

## Step 2: Download MAK

1. Open your browser.
2. Enter the following address in the address bar, then press Enter:

   ``` text
   https://github.com/Hollow-YK/MaaAssistantKedrgame/releases
   ```

3. You will see a download page. Find the latest release (the one at the top). The **MFAA** builds provided by MAK come in an installer version and an archive version:

   | Interface | File type | Example file name | Recommendation |
   | ------ | --------- | ----------- | --------- |
   | **MFAA** | Installer | `MAK-win-x86_64-xxx-MFAA-Setup.exe` | ⭐ Recommended |
   | **MFAA** | Archive | `MAK-win-x86_64-xxx-MFAA.zip` | Suitable for users who do not want to install |

   The installer version and the archive version differ only in the installation process and provide the same MAK tasks. Choose either one according to your own habits; you do not need to download both.

---

## Step 3: Installation

::: tabs#mfaa-install

@tab Installer

Beginners are recommended to use this method.

1. Click to download the `MAK-win-x86_64-xxx-MFAA-Setup.exe` file.
2. After the download finishes, **double-click** this file (press the left mouse button twice quickly).
3. If a blue warning box pops up, click **仍要运行** (“Run anyway”), or click **更多信息** (“More info”) → **仍要运行** (“Run anyway”).
4. Follow the prompts of the installation wizard to complete the installation.
5. Wait for the installation to finish.

    ::: tip Tip
    Some antivirus software may block the installation. This is a false positive, so please do not worry. If it is blocked, select **允许** (“Allow”) or **信任** (“Trust”) in the antivirus software.
    :::

@tab Archive

1. Click to download the `MAK-win-x86_64-xxx-MFAA.zip` file.
2. After the download finishes, extract it to a separate folder.

    ::: warning Note
    Use a **path containing ASCII characters only**, unless you are capable of solving the problems caused by not using such a path.

    For example, extracting to `D:\MAK` is fine, but extracting to `D:\我的软件\MAK` is not.

    If you use a non-recommended directory, MAK and the developers reserve the right to refuse help with the problems you encounter.
    :::

3. After extraction, open the extracted folder and find `MAK.exe`.
:::

::: tip
Some antivirus software may incorrectly flag the installer or the main program as a risk. Just select **允许** (“Allow”) or **信任** (“Trust”).
:::

---

## Step 4: Set Up the Emulator and the Game

Before using MAK, make sure your emulator and game are set up correctly.

### Emulator Resolution Settings

MAK operates the game by recognizing images on the screen, so the emulator resolution is very important:

1. Open your emulator.
2. Go to **设置** (“Settings”) → **显示** (“Display”) or **分辨率** (“Resolution”) in the emulator.
3. Set the resolution to a **16:9** aspect ratio (**currently only 16:9 is supported; other aspect ratios cannot be used**).
4. The following resolutions are supported:

   | Resolution | Description |
   | ------- | ------ |
   | `1280×720` (720P) | ⭐ Recommended |
   | `1920×1080` (1080P) | ⭐ Recommended |
   | Other 16:9 resolutions | Not recommended; problems may occur |

::: caution Very Important
The resolution must be changed in the emulator's **system settings**, not in the in-game settings. If the emulator resolution is not 16:9, MAK will not work properly.
:::

---

## Step 5: Using MAK for the First Time

1. **Start MAK**:
   ::: tabs#mfaa-install

   @tab Installer
   Find the `MAK` icon on the desktop and double-click it to open it.

   @tab Archive
   Open the extracted folder and double-click `MAK.exe`.
   :::

2. **Select the game version**: choose the game version you have installed (Official server / Bilibili server / TapTap server) under **设置** (“Settings”) → **游戏客户端** (“Game Client”) on the left.

3. **Connect the emulator**: select `ADB 控制器` (“ADB Controller”) under **控制器类型** (“Controller Type”), then select your emulator under **当前控制器** (“Current Controller”). MAK will try to connect automatically.

4. **Add tasks**: add and check the tasks you want MAK to complete for you in the task list on the left.

5. **Start running**: click the start button in the interface, and MAK will start working!

---

## More

For more, see the [MFAA FAQ](/en/guide/faq/mfaa).

### Running Into Problems?

Don't worry! Check the [Troubleshooting Guide](/en/guide/trouble-shooting) first—the answer you need may be there.

If that still doesn't solve it, feel free to join the QQ group: `253843401`.
