---
title: Custom
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Custom

This section documents the project's custom extensions (Custom): the capabilities carried by `agent/custom/`, such as Custom Actions and Custom Recognitions. Unlike the pipeline nodes in [Tasks and Nodes](/en/dev/tasks-and-nodes/), the material here describes more complex business capabilities implemented in code.

Current contents:

1. [SceneJump (通用场景跳转)](/en/dev/tasks-and-nodes/custom/scene-jump)
2. [Stage_Select (通用选关)](/en/dev/tasks-and-nodes/custom/stage-select)
3. [Shop_VIP_Manager (高账商店购物)](/en/dev/tasks-and-nodes/custom/shop-manager-VIP)
4. [Friend_ReturnGift (自动回礼)](/en/dev/tasks-and-nodes/custom/friend-return-gift)
5. [Common_AllOfIntersect (组合识别取交集)](/en/dev/tasks-and-nodes/custom/allof-intersect)

## Honoring Stop Requests

A custom action occupies the pipeline thread while it runs: after the user clicks “停止任务” (Stop Task) at the upper layer, the framework can stop only when the current custom returns. Therefore, any custom with a loop or a wait must actively honor stop requests; otherwise the stop delay depends on the length of the loop (scenarios such as waits, sweeping, and return gifts can take several minutes).

The helper functions live in `agent/custom/action/general.py`:

- `stop_requested(context)`: queries `context.tasker.stopping`; returns `True` once a stop request has been received.
- `interruptible_sleep(context, seconds)`: replaces `time.sleep`; checks the stop flag every 250 ms (aligned with MaaEnd) and returns `False` if a stop request was received in the meantime.

Conventions:

- Check `stop_requested` once per loop iteration; on a hit, immediately `return CustomAction.RunResult(success=False)`.
- Always use `interruptible_sleep` for waits, and check its return value.
- After a stop, do not perform wrap-up operations such as closing pop-ups or swiping the list back: they are rejected by the framework and they also slow the stop down.
- Long `pre_delay` / `post_delay` values in a pipeline are sleeps inside the framework that cannot be interrupted; fixed waits of roughly 5 seconds or more should use the `InterruptibleSleep` custom action (parameter `duration_ms`), otherwise the stop gets stuck in the middle of the wait. For `Click` plus a long wait, use `ClickAndSleep` (parameter `duration_ms`); it keeps the original node and the `[JumpBack]` jump-back target unchanged.
- If a custom keeps module state across tasks, follow MaaEnd's `runStateResetSink` and register a `TaskerEventSink` to clear it when the task reaches `Succeeded` / `Failed`; the current remaining PVP attempt count is handled this way.
