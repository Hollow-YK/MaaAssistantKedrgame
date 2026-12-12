---
title: Send Gift (赠送礼物)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Send Gift (赠送礼物)

Task entry: `SendGift`

PI file: `assets/resource/tasks/Friend/SendGift.json`

Pipeline entry file: `assets/resource/pipeline/Friend/SendGift.json`

Entry node: `SendGiftMain`

## Feature Overview

Send Gift jumps from any screen to the friend list, then in each round finds the **topmost giftable** friend and clicks them once, and swipes one screen; this repeats until OCR reads “今日赠礼 20/20” (Today's Gifts 20/20) or the fallback round count is exhausted. Whether a friend is “giftable” is decided by [AllOfIntersect (combined recognition intersection)](/en/dev/tasks-and-nodes/custom/allof-intersect): the template hit box must overlap a golden connected component, so gray buttons that have already been gifted are skipped naturally.

No options (`option` is empty); the task groups are `Daily` / `Friend`, and the controller is limited to `ADB`.

## Main Nodes

- `SendGiftMain`: `SceneJump` (`target: Friend_FriendList`) jumps to the friend list.
- `SendGiftLoop`: each round tries `SendGiftQuotaFull` → `[JumpBack]SendGiftStep` → `SendGiftFinish` in order.
- `SendGiftQuotaFull`: OCR over `[1120,665,135,25]`, `expected: 20\s*[/／]\s*20`; when it hits, it goes to `SendGiftFinish` to wrap up.
- `SendGiftStep`: the anchor for one round (default `DirectHit`), `next: [SendGiftDo, SendGiftSwipe]` — click if there is something to click, otherwise swipe directly, so every round is guaranteed one swipe; `max_hit: 50` is the fallback for the total number of rounds.
- `SendGiftDo`: Custom recognition `Common_AllOfIntersect` (template `sendgift.png` ∩ golden block, `order_by: Vertical`, `index: 0`), `action: Click`, `next: [SendGiftSwipe]`, `max_hit: 20`.
- `SendGiftSwipe`: `(680,420) → (680,270)`, `end_hold: 1000`, bringing the rows below into the visible area.
- `SendGiftFinish`: task-completion prompt.

## Dependencies

| Content | Location | Description |
| --- | --- | --- |
| `UI_Friend_*` | `pipeline/Scene/UI/Friend.json` | friend card, selected state of each tab, gift / already-gifted icons |
| `SceneDo_Click_Friend*`, `SceneDo_Close_Friend_InteractionHistory` | `pipeline/Scene/Do/Friend.json` | entering the friend screen and switching between tabs |
| `Friend`, `Friend_*` scenes; `MainMenu → Friend_FriendList`, `Friend → MainMenu`, and the tab-switch edges | `agent/custom/action/scene_jump_map.json` | used by `SceneJump` to plan the route |

## Start and End States

- Start: any screen; `SceneJump` handles the navigation.
- End: the friend list; when today's quota is used up or the rounds are exhausted, the task ends as successful.

## Notes

- The `ColorMatch` sub-recognition must use `connected: true`, otherwise the entire ROI is treated as a single result and the intersection stops working.
- The daily limit number is hard-coded in `expected`, so it must be updated when the game changes the limit (you can also use `(\d+)\s*[/／]\s*\1`).
- `max_hit` counts **successful hits**: after `SendGiftDo` has hit 20 times it is skipped, and the remaining rounds only swipe.
- If a second confirmation or an “获得物品” (Item Obtained) pop-up appears while gifting, the current flow does not handle it, and additional nodes are needed.
