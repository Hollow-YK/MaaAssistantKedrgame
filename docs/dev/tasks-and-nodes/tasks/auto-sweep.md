---
title: 自动刷本
---

# 自动刷本

任务入口：`AutoSweep`

PI 文件：`assets/resource/tasks/AutoSweep.json`

Pipeline 入口文件：`assets/resource/pipeline/AutoSweep.json`

入口节点：`AutoSweepMain`

## 功能概述

自动刷本从主界面进入出击页面，根据用户选择的关卡模式、区域和具体关卡，选关后进入关卡详情，通过游戏内「自动战斗」功能进行快速扫荡。「刷取方式」分为两种：

- **用尽体力**：循环扫荡，直到体力不足以继续刷取该关卡（默认，与旧行为一致）。
- **指定次数**：累计刷满「刷取次数」指定的次数后停止；中途体力不足则保留已刷次数并结束。

「自动战斗倍率」决定游戏内**单次**扫荡次数（`自动` = 最大次数，体力不足时自动递减；`1`-`6` = 固定次数）。

当前支持的模式：

- `MaterialQuests`（资源收集）：已适配 特别军费行动、作战体能训练、兵种能力评级、载具对抗演练 四个区域。
- `SkillMaterial`（技能演练）：已适配 基础技能演练（1-1 ~ 1-3）、专业技能演练（2-1 ~ 2-3）。该玩法的选关界面是卡片式，由 `AutoSweep_Stage_SkillMaterial` 直接点击关卡节点进入详情，不走 `Stage_Select`。

核心逻辑由 `AutoSweepManager`（custom action）接管：从进入关卡详情开始，负责解锁检查、开启自动战斗、设置次数、体力检查与循环控制，直到体力耗尽或达到指定次数。

## 主要节点

### 入口与路由

- `AutoSweepMain`：自动刷本入口。`next` 中以 `[JumpBack]AutoSweep_Do:JumpToField` 作为通用导航兜底，前往所选区域的关卡页面。
- `AutoSweep_Do:JumpToField`：通用导航节点。调用 `SceneJump` custom action（`target` 由选项注入，如 `Combat_MaterialQuests_1`），从任意界面跳转到资源收集对应区域页面。
- `AutoSweepStage`：关卡页面确认节点。使用 `And` 识别确认已到达目标关卡页面，然后进入选关流程。

### 选关流程

- `AutoSweep_Stage`：选关节点（资源收集）。调用 `Stage_Select` custom action（`field` 为选关地图名、`stage` 为目标关卡，均由选项注入），按 `assets/resource/stage/map.json` 记录的关卡顺序逐屏定位并点击目标关卡，成功后进入 `AutoSweepManager`。
- `AutoSweep_Stage_SkillMaterial`：选关节点（技能演练）。卡片式选关界面无需地图扫描：`And` 识别目标关卡节点后直接 `Click` 进入关卡详情，`next` 为 `AutoSweepManager`；识别的关卡节点由选项覆盖 `all_of` 注入，`AutoSweepStage.next` 在技能演练选项中被覆盖指向本节点。

### 扫荡管理（custom）

文件：`agent/custom/action/sweep.py`

- `AutoSweepManager`：扫荡管理器。进入关卡详情后接管流程控制：
  - 参数经节点 `attach` 传入（`sweep_mode` 刷取方式、`sweep_count` 刷取次数、`batch_size` 单次扫荡次数），`pipeline_override` 对 `attach` 按顶层键合并，多个选项可以各自叠加。
  - 等待关卡详情界面加载完成（识别扫荡开关）。
  - 检查自动战斗是否解锁（`AutoSweep_Check_unlock`），未解锁则通知失败。
  - 开启自动战斗开关（OCR 识别"打开/关闭"，识别到"打开"则点击）。
  - 设置本轮次数：单次次数按「自动战斗倍率」计算（`auto` 取最大），指定次数模式下再与剩余次数取小。
  - 检查体力（`AutoSweep_Check_Stamina`，红像素计数），不足时递减次数重试（`auto` 倍率与指定次数模式；用尽体力 + 固定倍率直接结束）。
  - 点击开始扫荡，进入 pipeline 结算流程，结束后回到开关确认，继续下一轮；指定次数模式累计刷满后结束。

### 扫荡与结算流程

- `AutoSweep_Click_Start`：识别并点击「开始扫荡」按钮（`UI/Combat/StageDetails/Sweep_Start.png`）。
- `AutoSweep_Check_Stamina2`：保底体力确认（识别体力不足弹窗 `no_stamina.png`）。识别到弹窗则关闭后按模式处理（`auto` 倍率与指定次数模式减次重试；用尽体力 + 固定倍率直接结束）。
- `AutoSweep_Click_Start2`：识别并点击编队界面「开始战斗」按钮（`UI/Combat/Start2.png`，绿幕）。
  - next 包含：
    - `[JumpBack]AutoSweep_Click_Stage_finish`：等待并点击结算画面（`battle_victory.png`），循环直到消失。
    - `[JumpBack]SceneDo_GetItem`：获得物品弹窗循环点击，直到弹窗关闭。
    - `AutoSweep_BackToStage`：确认已回到关卡详情（识别扫荡开关"打开/关闭"）后结束本轮。

### 收尾

- `AutoSweepFinish`：任务完成通知节点。

## 选项

文件：`assets/resource/tasks/AutoSweep.json`

- `AutoSweep_Category`：模式选择（资源收集 / 技能演练）。
- `AutoSweep_Field_MaterialQuests`：资源收集区域选择（特别军费行动 / 作战体能训练 / 兵种能力评级 / 载具对抗演练）。
- `AutoSweep_Stage_MaterialQuests_N`：各区域的具体关卡选择。
- `AutoSweep_Field_SkillMaterial`：技能演练区域选择（基础技能演练 / 专业技能演练）。除跳转目标与区域标题外，还会把 `AutoSweepStage.next` 覆盖为 `AutoSweep_Stage_SkillMaterial`。
- `AutoSweep_Stage_SkillMaterial_N`：技能演练各区域的具体关卡选择（1-1 ~ 1-3 / 2-1 ~ 2-3），通过 `pipeline_override` 注入 `AutoSweep_Stage_SkillMaterial.all_of`（对应 `UI_Combat_SkillMaterial_Field_N_Stage_M` 节点）。
- `AutoSweep_SweepMode`：刷取方式（`用尽体力` / `指定次数`），通过 `pipeline_override` 注入 `AutoSweepManager.attach.sweep_mode`（`exhaust` / `count`）。选择「指定次数」时挂出 `AutoSweep_SweepCount`。
- `AutoSweep_SweepCount`：刷取次数输入框（正整数，`pipeline_type: int`、`verify: ^[1-9]\d*$`），注入 `AutoSweepManager.attach.sweep_count`；只在指定次数模式下出现。
- `AutoSweep_BatchSize`：自动战斗倍率（`auto` 最大次数 / `1`-`6` 固定次数），注入 `AutoSweepManager.attach.batch_size`。

## 关键设计

- **参数经 `attach` 传入**：`AutoSweepManager` 的参数写在节点 `attach` 里；`pipeline_override` 对 `attach` 按顶层键合并，所以「刷取方式」「刷取次数」「自动战斗倍率」多个选项可以各写一个键而不会像 `custom_action_param` 那样被整体覆盖。`custom_action_param` 仍保留为兼容回退，两者同时存在时 `attach` 优先。
- **custom 与 pipeline 分工**：`AutoSweepManager` 负责循环控制、次数计算、体力判定等 pipeline 难以表达的逻辑；具体 UI 识别与点击通过 pipeline 节点完成，custom 通过 `context.run_task` / `context.run_recognition` 调用。
- **操作间隔**：所有识别与点击操作之间至少间隔 0.5s，避免操作过快导致界面未就绪。
- **结算容错**：结算画面与获得物品弹窗均通过 `[JumpBack]` 反复点击直到消失，防止游戏卡顿导致卡在结算界面。
