---
title: FAQ
order: 5
icon: fa-solid:question
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# FAQ

This section mainly provides conceptual answers related to MAK (the 《雪松》 assistant). Interface-related questions are categorized by UI as follows:

- [MXU FAQ](/en/guide/faq/mxu)
- [MFAA FAQ](/en/guide/faq/mfaa)
- [MaaFwApp (Android) FAQ](/en/guide/faq/maafwapp)

> ⚠️ **Encountering a runtime error or abnormal behavior?** Check the [Troubleshooting Guide](/en/guide/trouble-shooting) first, which contains more detailed troubleshooting steps.

---

## General Questions

::: details Which game versions does MAK support?

MAK currently mainly supports the **official server** of 《雪松》 (the version downloaded from the official website). The Bilibili server and TapTap server load the corresponding channel resources on top of the common resources, so in theory they can also be used.

Game clients of different channels have different package names, so you need to select the version you actually installed under **设置** (“Settings”) → **游戏客户端** (“Game Client”):

- **官服** (Official server): the game version downloaded from the official website.
- **B 服** (Bilibili server): the Bilibili channel version.
- **TapTap 服** (TapTap server): the TapTap channel version.

Select the corresponding client type at the top of the configuration page according to the game version you have actually installed. Choosing the wrong one will prevent 启动游戏 (Launch Game) from opening the client.

:::

::: details Why can't tasks run at the same time?

MAK implements automation through image recognition and simulated operations, and running multiple tasks at the same time would interfere with each other. Tasks are therefore designed to **execute sequentially from top to bottom in the list**.

:::

::: details There are not many features. Will more be added later?

This project is currently in an early stage of development and is maintained by the developer in their spare time. New features will be added gradually; please follow the [GitHub Release](https://github.com/Hollow-YK/MaaAssistantKedrgame/releases) page.

:::

::: details Will using MAK get my account banned?

MAK only simulates finger taps on the screen and does not modify game data, so it is essentially the same as manual operation.

However, according to the game's user agreement, using third-party assistance tools carries certain risks. **Please evaluate the risks yourself before use**; this project is not responsible for any consequences.

:::

::: details Is macOS supported?

MAK currently only supports Windows and Android, and macOS is not yet supported.

:::

::: details How do I submit a suggestion or report a bug?

- Already registered on GitHub: give feedback through [GitHub Issues](https://github.com/Hollow-YK/MaaAssistantKedrgame/issues).
- Not registered on GitHub: join the QQ group **253843401** and give feedback there.

:::

::: details How can I participate in development?

Please refer to the [development documentation](/en/dev/).

:::

---

> 💡 Still have questions? Please join the QQ group **253843401** and give feedback there.
