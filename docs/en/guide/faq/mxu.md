---
title: MXU FAQ
order: 6
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# MXU FAQ

This page collects frequently asked questions related to the MXU interface. For general questions, see the [FAQ overview](/en/guide/faq/).

## Interface and Configuration

::: details What is MXU?

**MXU** (MaaFramework Next UI) is a generic GUI client based on the [MaaFramework PI V2](https://github.com/MaaXYZ/MaaFramework/blob/main/docs/zh_cn/3.3-ProjectInterfaceV2%E5%8D%8F%E8%AE%AE.md) protocol, and provides an out-of-the-box graphical interface for this project.

:::

::: details Why is MXU recommended?

MXU has the advantages of simple configuration, convenient interaction, and well-developed log management, and is currently the mainstream MaaFramework GUI that fits this project best.
If MXU cannot run properly, you can switch to [MFAA](/en/guide/quickstart/mfaa).

:::

::: details What is a configuration / tab?

MXU displays MaaFramework configurations in the form of tabs, and each tab is equivalent to an independent set of configurations, so you can create configurations separately for different usage scenarios.

:::

::: details What does a configuration cover?

- **Independent tasks**: task lists, detailed task settings, and task enabled states and expanded states are independent of each other.
- **Independent scheduled execution**: the scheduled execution settings of each configuration do not affect each other.
- **Independent connection settings**: the controller, the connection window, and the real-time screenshot display state are independent of each other.
- **Shared global settings**: the contents of **设置** (“Settings”) are shared by all configurations.

:::

::: details About preset configurations

Commonly used configurations will later be consolidated into several presets and applied automatically on first launch. If you do not need them, close the corresponding tab to delete them.
If you delete a preset configuration by mistake, you can select the corresponding preset when creating a new configuration to restore it.

:::

::: details About scheduled execution configurations

Scheduled execution can be set in the lower-right corner of a configuration, and the scheduled settings of each configuration are independent of each other.

:::

---

## Tasks and Connections

::: details What is a task?

Each automation feature of MAK is provided as an independent task and can be freely enabled or disabled. Each task corresponds to a specific operation or gameplay in the game. After checking the tasks to be executed in the task list, MAK executes them in list order.

:::

::: details What is the execution order of tasks?

Tasks **execute sequentially from top to bottom in the list**, and unchecked tasks are skipped. Drag the six dots to the left of a task title to adjust the execution order.

:::

::: details Why is running multiple tasks at the same time not supported?

Running multiple tasks at the same time would cause operations to interfere with each other, so MAK is designed to execute tasks sequentially.

:::

::: details What is a controller?

A controller is the component in MaaFramework used to interact with the game window. MAK provides one type of controller: `ADB`, which can be selected in the connection settings in the upper-right corner.

:::

::: details How do I tell whether a task is running normally?

You can view real-time runtime logs in the log panel. When a task is abnormal or fails, a corresponding error message is given in the logs.

:::
