---
title: Main Menu Interaction (主界面互动)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Main Menu Interaction (主界面互动)

Task entry: `MainMenuInteraction`

PI file: `assets/resource/tasks/MainMenuInteraction.json`

Pipeline entry file: `assets/resource/pipeline/MainMenuInteraction.json`

Entry node: `MainMenuInteractionMain`

## Feature Overview

`SceneJump` first navigates to the main menu and only continues once the main menu is reached. After that, each round goes through `MainMenuInteractionLoop` → `MainMenuInteractionVerify`:

- `Verify` still has clicks left (fewer than five) → its `next` runs: click once when the main menu is recognized; when it is not recognized, the main menu was left, so jump back and `[JumpBack]` returns to `Verify`'s `next` to continue;
- five clicks done → `Verify` is skipped by `max_hit` and `Loop` goes straight to `Done` to wrap up.

The click area is the center 200x100 of the screen (`[540,310,200,100]`, its center being the screen center), and each “recognize + click” round is about 1 second apart.

No options (`option` is empty); the task group is `Daily`, and the controller is limited to `ADB`.

## Main Nodes

- `MainMenuInteractionMain`: `SceneJump` (`target: MainMenu`) navigates from any screen to the main menu and only continues once it is confirmed.
- `MainMenuInteractionLoop`: the loop pacing node (default `DirectHit`), `next: [MainMenuInteractionVerify, MainMenuInteractionDone]`; `pre_delay` / `post_delay` are set to 0 so they do not stretch the click interval.
- `MainMenuInteractionVerify`: the branch node (default `DirectHit`; it only branches and performs no action); `max_hit: 5` counts the click rounds; `next: [MainMenuInteractionClick, [JumpBack]MainMenuInteractionBack]`; `timeout: 5000` makes the task wrap up quickly once the jump-back attempts are used up instead of waiting the default 20 seconds.
- `MainMenuInteractionClick`: `recognition: And` (`all_of: [Status_In_MainMenu]`) recognizes the main menu and then `Click`s the center area; `post_delay: 1000` sets the interval and `next` returns to the loop node.
- `MainMenuInteractionBack`: `SceneJump` (`target: MainMenu`) jumps back to the main menu; `max_hit: 5` is the fallback for the number of jump-back attempts; `[JumpBack]` returns to the branch node to keep recognizing its `next` afterwards.
- `MainMenuInteractionDone`: the wrap-up node.

## Why the Counter Lives on Verify

`Verify`'s `max_hit` counts “how many times this node is entered”, which is the number of **click rounds**:

- after every successful click, `Click.next` returns to `Loop`, and `Loop` enters `Verify` again — one hit means one click round;
- on a jump back, `[JumpBack]` returns to the **parent's next recognition** (i.e. it keeps recognizing `Verify.next`) and does not hit `Verify` again, so jump backs never consume the counter and a jump back never costs a click;
- once five clicks are done, `Verify` is skipped in `Loop.next` and the flow falls straight into `Done`, so the task finishes right after the fifth click without confirming the screen again.

`Back` needs no recognition condition: in `Verify.next`, when `Click` cannot recognize the main menu (meaning the main menu was left), `Back` hits unconditionally and jumps back; while on the main menu, `Click` hits first and `Back` is never reached.

## Dependencies

| Content | Location | Description |
| --- | --- | --- |
| `Status_In_MainMenu` | `pipeline/Scene/Status.json` | reuses the main-menu state check (all four main-menu buttons must hit), used by the click node |
| `MainMenu` scene and its incoming edges | `agent/custom/action/scene_jump_map.json` | used by `SceneJump` to plan the route to the main menu (both for the entry and for jumping back) |

## Start and End States

- Start: any screen; `SceneJump` handles the navigation.
- End: right after the fifth click.

## Notes

- The click area is 200x100 with its center at the screen center; `Click` picks a random point inside it, so it is not always the same point.
- The main menu is re-recognized every round: if a click leaves the main menu (a dialog pops up, the screen switches elsewhere, etc.), `Click` fails to recognize it and the flow jumps back, then continues with the remaining clicks instead of skipping them.
- Jumping back uses `SceneJump`, which also takes care of short-lived overlays on the main menu (such as an item-obtained pop-up); if the screen is not in the jump table at all, `SceneJump` waits for it to change (default `wait_timeout` is 300 seconds; it can be lowered through `custom_action_param`).
- Jumping back is attempted at most five times (`max_hit` of `MainMenuInteractionBack`), which covers the extreme case of “one jump back after every click”; if the main menu still cannot be reached, the loop node wraps up within 5 seconds.
- If the jump-back action itself fails (`SceneJump` times out because the screen is not in the jump table and never disappears on its own), the task ends immediately and no further clicks are made.
- Coordinates are based on 720p (1280x720).
- The in-game effect (whether the game triggers the expected interaction after the click) still needs real-device/emulator verification.
