---
title: PVP (玩家对战)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# PVP (玩家对战)

Task entry: `PVP`

PI file: `assets/resource/tasks/PVP.json`

Pipeline entry file: `assets/resource/pipeline/PVP.json`

Entry node: `PVPMain`

## Feature Overview

玩家对战 (PVP) enters the PVP screen from the “对战” entry on the main screen, automatically picks the **lowest-level** opponent among the three opponents and challenges them, and supports multiple battles (1–6 battles, controlled by the `PVP_BattleCount` option). After each battle it recognizes the score and rank changes, until the count is used up or today's challenge count reaches its limit, then it returns to the main screen.

> Porting reference: the `pvp` task from [MaaKEDR](https://github.com/APPLe-DF/MaaKEDR) (the ROIs, template images, and recognition logic all come from its real-device configuration and are not AI-generated).

## Main Nodes

### Entry and Routing

- `PVPMain`: task entry. It first tries `PVP_Click:Exercise` (directly on the main screen); when not on the main screen, it returns to the main screen through `[JumpBack]PVP_Do:JumpToMain` and retries.
- `PVP_Do:JumpToMain`: uses the common `SceneJump` (`target: "MainMenu"`) to jump back to the main screen from any screen; the scene graph `scene_jump_map.json` already contains the `PVP` scene (`detect: PVP_Verify:BattleInterface`) and the `PVP → MainMenu` edge (`jump: SceneDo_PauseHomeButton`), as well as the formation screen scene `Team` (`detect: AutoSweep_Click_Start2`; after the back button `SceneDo_PauseBackButton` it may end up on `MainMenu` or `PVP`), so restarting the task on any screen can return to the main screen correctly.
- `PVP_Click:Exercise`: reuses `UI_MainMenu_exercise` (main screen — 对战 (PVP)) to recognize and click the entry. After the click, the `next` list first tries the season-reset candidate `PVP_Click:SeasonReset_Continue` (recognizing the “点击任意处继续” (Tap Anywhere to Continue) prompt); if that does not hit, the same `next` list continues trying `PVP_Verify:BattleInterface` to confirm the battle screen (the fallback happens at the parent node's `next` list level). During a season reset it runs through “点击继续” (Click Continue) → “编辑” (Edit) → “快速编队” (Quick Formation) → “人数确认” (Headcount Confirmation) → “保存编队” (Save Formation) → “进入布阵” (Enter Deployment) → “保存部署位置” (Save Deployment Position) in order; the nodes in the chain each carry their own retry fallback, and after completion it returns to the normal `PVP_Verify:BattleInterface` flow.
- `PVP_Verify:BattleInterface`: confirms that the PVP battle screen has been entered (`PVP/battle_interface.png`).

### Opponent Selection

- `PVP_Do:InitBattleCount`: Custom action `InitPVPBattleCount`, which initializes the battle counter (`target_count` is injected by the task option).
- `PVP_Select:Opponent`: Custom recognition `SelectPVPOpponent`, which runs OCR separately on the 3 opponent level areas (`rois`) and selects and clicks the lowest level (`click_positions`).
- `PVP_Check:ChallengeLimit`: today's challenge count is used up (parallel candidate); when it hits, it outputs a log through `PVP_Log` and jumps to `PVP_Click:MainMenu` to end the task (no pop-up).

### Battle

- `PVP_Click:StartBattle`: clicks to start the battle (reuses the common template `UI/Combat/Start2.png`, the “开始战斗” (Start Battle) button on the formation screen, shared with Auto Battle / Auto Sweep); after the click it waits 7 seconds interruptibly through `ClickAndSleep` (replacing the non-interruptible `post_delay`, so it exits immediately when stopped).
- `PVP_Click:BeginCombat`: clicks “作战开始” (Commence Operation) (reuses the common template `UI/Combat/Start3.png`). `timeout: 30000ms` covers long loading scenarios (the loading screen keeps animating, so `post_wait_freezes` cannot be used); in `next` it retries itself until `PVP_Check:InBattle` hits.
- `PVP_Check:InBattle`: detects whether a battle is in progress (parallel candidate); when it hits, it proceeds to `PVP_Click:Speed2x`.
- `PVP_Click:Speed2x`: clicks 2× speed.
- `PVP_Wait:BattleLoop`: battle loop wait (`timeout: 300000ms`), polling `PVP_Check:BattleEnd` (OCR “跳过” (Skip)); after a timeout it falls back through `on_error` to `PVP_Read:Result`.

### Settlement

- `PVP_Check:BattleEnd`: OCR recognizes “跳过” (Skip) (`only_rec` recognizes the ROI directly and clicks it).
- `PVP_Wait:Settlement`: waits for the settlement animation to finish playing; `PVP_Wait:Settlement_End` uses `InterruptibleSleep` to wait 5 seconds interruptibly (replacing the non-interruptible `post_delay`).
- `PVP_Wait:ReadResult`: `InterruptibleSleep` waits 5 seconds interruptibly, replacing the original `pre_delay` of `PVP_Read:Result`.
- `PVP_Read:Result`: Custom recognition `ReadPVPResult`, which reads the result, the current score/rank, and the change value (the OCR uses the `PVP_TextFilter` color mask); the result details are output to the agent log through `log_message` (printed on every successful recognition, with nothing left over), and focus keeps only the common prompt (“PVP 战斗结束” (PVP Battle Finished)). Advanced-account failure protection rule: protection is considered active only when **the OCR of the score-change area is empty and the result text is a failure** (no score is deducted for that battle); if the result is not a failure, it is distinguished with the “change value not recognized” wording, so that OCR/mask problems are not misjudged as protection.
- **Prompt note**: PVP does not use pop-ups (toasts); all prompts take the form of logs — key events are output through `log_message` (stderr + `info:` prefix, visible in MFAAvalonia/MXU/VSC plugins) and partly through focus logs (`Node.PipelineNode.Starting`, only for regular events such as sequence progress/task completion), avoiding the same prompt being repeated across multiple channels.
- `PVP_Click:ExitResult`: clicks to exit the result screen, closes the item-obtained pop-up in a loop (`[JumpBack]SceneDo_GetItem`), and then returns to the battle screen.

### Loop and Exit

- `PVP_Verify:BackToBattleInterface`: confirms the return to the battle screen.
- `PVP_Do:CheckBattleCount`: Custom action `CheckPVPBattleCount`, which decrements the counter; after each decrement it outputs “PVP 剩余战斗次数: N” (Remaining PVP Battles: N) through `log_message`, and when the count is used up it outputs “PVP 战斗次数已用完，返回主界面” (PVP battles exhausted, returning to the main screen) and changes `next` to `PVP_Click:MainMenu`.
- `PVP_Click:MainMenu`: reuses `UI_Common_HomeButton` to click the return-to-home button.
- `PVP_End`: task-completion prompt.

## Start and End States

- Start: any screen is fine; `PVPMain` first returns to the main screen and then enters PVP.
- End: the main screen (count used up / challenge limit reached).

## Notes

- Unlike MaaKEDR, `PVP_Check:ChallengeLimit` is a **normal parallel candidate** in the `next` of `PVP_Select:Opponent` (without `[JumpBack]`); when the challenge count is used up, the task ends in the normal success state instead of triggering the error fallback.
- Unlike MaaKEDR, `PVP_Do:CheckBattleCount` does not set `timeout` (MaaKEDR uses 5000ms): the fallback wait for a failed opponent recognition uses the default 20s, which is more stable when loading is slow, at the cost of exiting slightly more slowly in abnormal scenarios.
- Battle count note: there are 5 PVP chances per day; advanced accounts include first-failure protection (the first loss does not consume a chance), so up to 6 battles can be fought; choose “6次” (6 times) to fight them all.
- Automation is only responsible for the operation flow and does not guarantee victory or defeat.

## Acceptance Checklist

1. Opponent selection: the levels of the three opponents are OCR'd correctly, and the lowest level is selected and clicked.
2. Single battle end to end: main screen → enter PVP → start the battle → settlement → back to the battle screen.
3. Multi-battle loop: the number of battles selected by the option is fought and the task returns to the main screen normally.
4. Restarting at any progress point (in battle / settling / result screen) can continue or exit correctly.
5. When today's challenge count is used up, it prompts correctly and returns to the home screen.
6. Full regression: running it together with other tasks (launch, claim rewards, sweeping) produces no conflicts.
