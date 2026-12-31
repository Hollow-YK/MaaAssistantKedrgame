---
title: Auto Sweep (自动刷本)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Auto Sweep (自动刷本)

Task entry: `AutoSweep`

PI file: `assets/resource/tasks/AutoSweep.json`

Pipeline entry file: `assets/resource/pipeline/AutoSweep.json`

Entry node: `AutoSweepMain`

## Feature Overview

自动刷本 (Auto Sweep) navigates from the main screen to 出击 (Combat), selects a stage, then enters the stage details screen to sweep quickly using the in-game **自动战斗** (Auto Battle) feature. **刷取方式** (“Sweep Mode”) has two options:

- **用尽体力** (“Drain Stamina”): sweep repeatedly until stamina is insufficient for the selected stage (default, same as the previous behavior).
- **指定次数** (“Fixed Count”): stop after sweeping the stage the number of times given by **刷取次数** (“Sweep Count”); if stamina runs out early, keep the sweeps already done and finish.

**自动战斗倍率** (“Auto Battle Multiplier”) controls the in-game **single-run** sweep count (`自动` = maximum, decreased automatically when stamina is insufficient; `1`–`6` = fixed).

Currently supported modes:

- `MaterialQuests` (资源收集 / Resource Collection): four areas, 特别军费行动 (Special Military Funding Operation), 作战体能训练 (Combat Fitness Training), 兵种能力评级 (Unit Capability Rating), and 载具对抗演练 (Vehicle Combat Drill), have been adapted.
- `SkillMaterial` (技能演练 / Skill Training): 基础技能演练 (Basic Skill Training, stages 1-1 ~ 1-3) and 专业技能演练 (Professional Skill Training, stages 2-1 ~ 2-3) have been adapted. Its stage-selection screen is card-based, so `AutoSweep_Stage_SkillMaterial` clicks the stage node directly instead of using `Stage_Select`.

Core logic is handled by `AutoSweepManager` (a custom action): from entering the stage details screen, it manages unlock checks, enabling Auto Battle, setting the sweep count, stamina checks, and the loop control until stamina is depleted or the specified count is reached.

## Main Nodes

### Entry and Routing

- `AutoSweepMain`: the 自动刷本 (Auto Sweep) entry point. Its `next` contains `[JumpBack]AutoSweep_Do:JumpToField` as the universal navigation fallback, routing to the target stage page for the selected area.
- `AutoSweep_Do:JumpToField`: universal navigation node. Calls the `SceneJump` custom action (`target` is injected by the option, e.g. `Combat_MaterialQuests_1`), navigating from any screen to the resource-collection area page.
- `AutoSweepStage`: the stage-page verification node. It uses `And` recognition to confirm arrival at the target stage page, then enters the stage-selection flow.

### Stage Selection Flow

- `AutoSweep_Stage`: the stage-selection node (资源收集 / Resource Collection). It calls the `Stage_Select` custom action (`field` is the stage-map name and `stage` is the target stage, both injected by the option), locating and clicking the target stage screen by screen according to the stage order recorded in `assets/resource/stage/map.json`, then enters `AutoSweepManager`.
- `AutoSweep_Stage_SkillMaterial`: the stage-selection node (技能演练 / Skill Training). The card-based screen needs no map scan: it recognizes the target stage node with `And` and simply `Click`s it to open the stage details, with `next` set to `AutoSweepManager`; the stage node is injected by options overriding `all_of`, and the Skill Training options override `AutoSweepStage.next` to point at this node.

### Sweep Management (custom)

File: `agent/custom/action/sweep.py`

- `AutoSweepManager`: the sweep manager. It takes over flow control once the stage details screen is entered:
  - Parameters are passed through the node's `attach` (`sweep_mode` sweep mode, `sweep_count` sweep count, `batch_size` single-run sweep count); `pipeline_override` merges `attach` by top-level key, so multiple options stack up.
  - Waits for the stage details screen to finish loading (recognizes the sweep switch).
  - Checks whether Auto Battle is unlocked (`AutoSweep_Check_unlock`); notifies failure if locked.
  - Enables the Auto Battle switch (OCR recognizes “打开/关闭”; clicks when “打开” is found).
  - Sets this round's count: the single-run count comes from **自动战斗倍率** (`auto` = maximum), and in fixed-count mode it is capped by the remaining count.
  - Checks stamina (`AutoSweep_Check_Stamina`, red-pixel counting) and decreases the count to retry when insufficient (in `auto` multiplier and fixed-count modes; drain-stamina with a fixed multiplier ends immediately).
  - Clicks to start the sweep, enters the pipeline settlement flow, then returns to the switch check for the next round; fixed-count mode stops once the total is reached.

### Sweep and Settlement Flow

- `AutoSweep_Click_Start`: recognizes and clicks the “开始扫荡” (Start Sweep) button (`UI/Combat/StageDetails/Sweep_Start.png`).
- `AutoSweep_Check_Stamina2`: fallback stamina check (recognizes the insufficient-stamina dialog `no_stamina.png`). If the dialog is found, it is closed and handled per mode (`auto` multiplier and fixed-count modes decrease the count and retry; drain-stamina with a fixed multiplier ends immediately).
- `AutoSweep_Click_Start2`: recognizes and clicks the formation screen's “开始战斗” (Start Battle) button (`UI/Combat/Start2.png`, green screen).
  - `next` contains:
    - `[JumpBack]AutoSweep_Click_Stage_finish`: waits for and clicks the settlement screen (`battle_victory.png`), looping until it disappears.
    - `[JumpBack]SceneDo_GetItem`: loops clicking the item-acquisition dialog until it closes.
    - `AutoSweep_BackToStage`: confirms return to the stage details screen (recognizes the sweep switch “打开/关闭”) and ends this round.

### Wrap-up

- `AutoSweepFinish`: task-complete notification node.

## Options

File: `assets/resource/tasks/AutoSweep.json`

- `AutoSweep_Category`: mode selection (资源收集 / 技能演练).
- `AutoSweep_Field_MaterialQuests`: resource-collection area selection (特别军费行动 / 作战体能训练 / 兵种能力评级 / 载具对抗演练).
- `AutoSweep_Stage_MaterialQuests_N`: specific stage selection for each area.
- `AutoSweep_Field_SkillMaterial`: skill-training area selection (基础技能演练 / 专业技能演练). Besides the jump target and area title it also overrides `AutoSweepStage.next` to `AutoSweep_Stage_SkillMaterial`.
- `AutoSweep_Stage_SkillMaterial_N`: specific stage selection for each skill-training area (1-1 ~ 1-3 / 2-1 ~ 2-3), injecting `AutoSweep_Stage_SkillMaterial.all_of` (the matching `UI_Combat_SkillMaterial_Field_N_Stage_M` node) via `pipeline_override`.
- `AutoSweep_SweepMode`: sweep mode (`用尽体力` drain stamina / `指定次数` fixed count), injected into `AutoSweepManager.attach.sweep_mode` (`exhaust` / `count`) via `pipeline_override`. Selecting “指定次数” exposes `AutoSweep_SweepCount`.
- `AutoSweep_SweepCount`: sweep-count input (positive integer, `pipeline_type: int`, `verify: ^[1-9]\d*$`), injected into `AutoSweepManager.attach.sweep_count`; only shown in fixed-count mode.
- `AutoSweep_BatchSize`: Auto Battle multiplier (`auto` = maximum / `1`–`6` = fixed), injected into `AutoSweepManager.attach.batch_size`.

## Key Design Points

- **Parameters via `attach`**: `AutoSweepManager`'s parameters live in the node's `attach`; `pipeline_override` merges `attach` by top-level key, so the “sweep mode”, “sweep count”, and “Auto Battle multiplier” options can each write one key without being overwritten wholesale the way `custom_action_param` is. `custom_action_param` remains as a compatibility fallback, and `attach` wins when both are present.
- **Custom / pipeline division of labor**: `AutoSweepManager` handles loop control, count calculation, and stamina determination — logic that is hard to express in pipeline. Concrete UI recognition and clicks are done through pipeline nodes, which the custom calls via `context.run_task` / `context.run_recognition`.
- **Operation interval**: at least 0.5s between every recognition/click operation, to avoid UI not being ready when operations run too fast.
- **Settlement tolerance**: both the settlement screen and the item-acquisition dialog are clicked repeatedly via `[JumpBack]` until they disappear, preventing getting stuck on the settlement screen due to game lag.
