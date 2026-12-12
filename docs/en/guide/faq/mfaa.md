---
title: MFAA FAQ
order: 7
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# MFAA FAQ

This page collects frequently asked questions related to the MFAA interface. For general questions, see the [FAQ overview](/en/guide/faq/).

## Interface and Configuration

::: details What is MFAA?

**MFAA** (MFAAvalonia) is a generic GUI for [MaaFramework](https://github.com/MaaXYZ/MaaFramework) built on [Avalonia UI](https://github.com/AvaloniaUI/Avalonia), and provides another out-of-the-box graphical interface for this project.

:::

::: details Why is MFAA provided?

MFAA supports the same tasks as MXU, but its interface layout and operation method are different. MFAA displays the task list, task settings, live view, and logs in separate areas, making it easy to view the configuration and running state on the same page.

:::

::: details What is a configuration / tab?

MFAA displays configurations in the form of tabs at the top of the window, and each tab is equivalent to one configuration scheme. In each configuration you can select the resource type, the controller type, and the current controller, and manage the task list of that configuration.

:::

::: details How do I switch or create a configuration?

- Click a tab at the top to switch directly; click **+** on the right to create a new configuration.
- You can also go to **设置** (“Settings”) → **切换配置** (“Switch Configuration”) in the lower-left corner: switch in **当前配置** (“Current Configuration”), or fill in **新增配置名称** (“New Configuration Name”) and click **添加** (“Add”) to create a new configuration based on the current one.

:::

::: details About scheduled execution configurations

Go to **设置** (“Settings”) → **定时执行** (“Scheduled Execution”) to set a scheduled execution plan, and specify the configurations to execute in **自定义配置选择** (“Custom Configuration Selection”).

After **强制定时启动** (“Force Scheduled Start”) is enabled, if a task is already running when the schedule triggers, MFAA will first stop the current task, and then start the new task after the stop is complete.

:::

::: details What areas does the MFAA main interface contain?

The following main entries are provided on the left:

- **主页** (“Home”): manage the resources, controller, and tasks of the current configuration.
- **总控台** (“Dashboard”): view and manage running content in one place.
- **截图** (“Screenshot”): use screenshot-related features.
- **设置** (“Settings”): modify options such as configuration, runtime, and interface.

The areas on the **主页** (“Home”) page are as follows:

| Area | Position | Purpose |
| --- | --- | --- |
| Resource and controller | Top of the page | Select the resource type, controller type, and current controller |
| Task list | Left | Add and enable tasks and adjust the execution order |
| Task settings | Middle upper | Modify the options of the current task |
| Task description | Middle lower | View the description of the current task |
| Live view | Upper right | View device screenshots |
| Logs | Lower right | View connection, task execution, and error information |

:::

::: details What can be adjusted in the settings?

- **切换配置** (“Switch Configuration”): switch to an existing configuration, or create a new configuration based on the current one.
- **游戏客户端** (“Game Client”): select the game version (Official server / Bilibili server / TapTap server), which affects the client opened when launching the game.
- **定时执行** (“Scheduled Execution”): set the scheduled execution plan of the configuration.
- **性能设置** (“Performance Settings”): adjust performance-related options.
- **运行设置** (“Runtime Settings”): adjust task execution-related options.
- **连接设置** (“Connection Settings”): adjust device connection-related options.
- **启动设置** (“Startup Settings”): adjust options related to software startup.
- **界面设置** (“Interface Settings”): adjust interface display-related options.
- **外部通知** (“External Notifications”): configure external notifications.
- **热键设置** (“Hotkey Settings”): configure keyboard shortcuts.
- **更新设置** (“Update Settings”): adjust update-related options.
- **关于我们** (“About Us”): view software information.

:::

---

## Tasks and Connections

::: details What is a task?

Each automation feature of MAK is provided as an independent task. After adding and checking tasks in the task list on the left, the middle area displays the settings and description of that task when the task is selected.

:::

::: details What is the execution order of tasks?

Tasks **execute sequentially from top to bottom in the list**, and unchecked tasks are skipped. You can drag tasks directly to adjust the execution order.

:::

::: details Why is running multiple tasks at the same time not supported?

Running multiple tasks at the same time would cause operations to interfere with each other, so MAK is designed to execute tasks sequentially.

:::

::: details What is a controller? How do I select a controller?

A controller is the component in MaaFramework used to interact with the game window. MAK currently provides the `ADB` controller.

Select `ADB 控制器` (“ADB Controller”) in **控制器类型** (“Controller Type”) at the top of the configuration page, and then select the emulator or device to connect in **当前控制器** (“Current Controller”).

:::

::: details How do I tell whether a task is running normally?

You can view the device screen in **实时视图** (“Live View”) on the right, and view the connection status and runtime information in **日志** (“Logs”). When a task is abnormal or fails, a corresponding prompt is given in the logs or in an interface notification.

:::
