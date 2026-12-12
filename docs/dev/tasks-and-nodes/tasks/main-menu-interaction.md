---
title: 主界面互动
---

# 主界面互动

任务入口：`MainMenuInteraction`

PI 文件：`assets/resource/tasks/MainMenuInteraction.json`

Pipeline 入口文件：`assets/resource/pipeline/MainMenuInteraction.json`

入口节点：`MainMenuInteractionMain`

## 功能概述

先通过 `SceneJump` 跳到主界面，到达后才继续；之后每一轮走 `MainMenuInteractionLoop` → `MainMenuInteractionVerify`：

- `Verify` 还点得动（未满五次）→ 进入它的 `next`：识别到主界面就点一次；识别不到说明离开了主界面，就跳回主界面，再由 `[JumpBack]` 回到 `Verify` 的 `next` 继续；
- 点满五次 → `Verify` 被 `max_hit` 跳过，`Loop` 直接进入 `Done` 收尾。

点击区域为屏幕中心 200x100（`[540,310,200,100]`，中心即屏幕中心），每轮“识别 + 点击”之间间隔约 1 秒。

无选项（`option` 为空）；任务分组 `Daily`，控制器限 `ADB`。

## 主要节点

- `MainMenuInteractionMain`：`SceneJump`（`target: MainMenu`）从任意界面跳到主界面，只有确认到达才继续。
- `MainMenuInteractionLoop`：循环节拍节点（默认 `DirectHit`），`next: [MainMenuInteractionVerify, MainMenuInteractionDone]`；`pre_delay` / `post_delay` 设为 0，避免额外拉长点击间隔。
- `MainMenuInteractionVerify`：分支节点（默认 `DirectHit`，只做分支不做动作），`max_hit: 5` 用来数点击轮数；`next: [MainMenuInteractionClick, [JumpBack]MainMenuInteractionBack]`；`timeout: 5000` 用于跳回次数用尽后尽快收尾，避免默认 20 秒空等。
- `MainMenuInteractionClick`：`recognition: And`（`all_of: [Status_In_MainMenu]`）识别主界面后 `Click` 中心区域；`post_delay: 1000` 控制间隔，`next` 回到循环节点。
- `MainMenuInteractionBack`：`SceneJump`（`target: MainMenu`）跳回主界面；`max_hit: 5` 是跳回次数的兜底；跳完由 `[JumpBack]` 回到分支节点继续识别 `next`。
- `MainMenuInteractionDone`：收尾节点。

## 计数为什么放在 Verify 上

`Verify` 的 `max_hit` 数的是“进入本节点的次数”，也就是**点击轮数**：

- 每次点击成功后 `Click.next` 回到 `Loop`，`Loop` 再进入 `Verify`——命中一次 = 一轮点击；
- 跳回时 `[JumpBack]` 返回到的是 `Verify` 的**父节点 next 识别**（即继续识别 `Verify.next`），不会重新命中 `Verify`，所以跳回不消耗次数，不会因为跳回导致少点；
- 点满五次后 `Verify` 在 `Loop.next` 里被跳过，直接落到 `Done`，点完即结束，不需要再确认画面。

`Back` 无需识别条件：`Verify.next` 里 `Click` 识别不到（说明不在主界面）时，`Back` 无条件命中并跳回；在主界面时 `Click` 先命中，轮不到 `Back`。

## 依赖

| 内容 | 位置 | 说明 |
| --- | --- | --- |
| `Status_In_MainMenu` | `pipeline/Scene/Status.json` | 复用主界面状态判断（四个主界面按钮同时命中），由点击节点使用 |
| `MainMenu` 场景及其入边 | `agent/custom/action/scene_jump_map.json` | 供 `SceneJump` 规划到主界面的路径（入口与跳回都用它） |

## 起点与结束状态

- 起点：任意界面，`SceneJump` 负责跳转。
- 结束：点满五次即结束。

## 注意事项

- 点击区域为 200x100、中心为屏幕中心；`Click` 会在该区域内随机取点，不是每次都点同一个点位。
- 每轮都会重新识别主界面：点击后若画面离开主界面（弹出对话框、切到别的页面等），`Click` 识别失败并走跳回，回来后从剩下的次数继续点，不会跳过没点完的次数。
- 跳回使用 `SceneJump`，短时挡在主界面前的弹窗（如获得物品）会被顺路处理；若停在跳转表里没有的界面，`SceneJump` 会等待画面变化（默认 `wait_timeout` 300 秒，可通过 `custom_action_param` 调小）。
- 跳回最多尝试五次（`MainMenuInteractionBack` 的 `max_hit`），正好覆盖“每次点击后都需要跳回一次”的极端情况；用尽后仍未回到主界面，循环节点会在 5 秒内收尾。
- 若跳回动作本身失败（`SceneJump` 等待超时，例如停在跳转表里没有、也不会自行消失的界面上），任务会直接结束，不会继续点击。
- 坐标以 720p（1280x720）为基准。
- 实机效果（点击后游戏是否按预期触发互动）需在真机/模拟器上验证。
