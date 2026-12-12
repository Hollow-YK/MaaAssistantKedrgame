---
title: Return Gift (自动回礼)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Return Gift (自动回礼)

Task entry: `ReturnGift`

PI file: `assets/resource/tasks/Friend/ReturnGift.json`

Pipeline entry file: `assets/resource/pipeline/Friend/ReturnGift.json`

Entry node: `ReturnGiftMain`

## Feature Overview

Return Gift first scans the friendship-point records in the friend “互动履历” (Interaction History) that are **received**, filters out the friends who gave you friendship points on the target game day (yesterday by default) and whose amount is not 0, then goes back to the friend list and returns the friendship points one by one in chronological order, until today's gift count is used up or all gifts have been returned.

The time judgment follows the **game day**: the game day rolls over at 05:00 Beijing time, so a record at `02:46` belongs to the previous day. The “回礼日期” (Return Gift Date) option provides the offset (`0` = today, `1` = yesterday, and so on), which is passed to the Custom through the node's `attach`.

Flow skeleton:

```text
any screen --SceneJump--> friend list
  --SceneDo_Click_Friend_InteractionHistory--> interaction history
  --ReturnGiftHistory_SwipeNext repeated--> scan records
  --SceneDo_Close_Friend_InteractionHistory--> friend list
  --build name-card cells + ReturnGiftFriend_Sendable + ReturnGiftFriend_SwipeNext--> return gifts one by one
  --> today's gifts used up / all gifts returned
```

## Main Nodes

- `ReturnGiftMain`: `SceneJump` (`target: Friend_FriendList`) jumps to the friend list.
- `ReturnGift_Do:ReturnGift`: Custom action `Friend_ReturnGift`; the entire return-gift flow is orchestrated here.
- `ReturnGiftQuota`: OCR over `[1120,660,140,32]`, `expected: \d+\s*[/／]\s*\d+`; reads “今日赠礼 X/Y” (Today's Gifts X/Y) to decide whether the quota is used up.
- `ReturnGiftFriend_Sendable`: Custom recognition `Common_AllOfIntersect`, with the same criteria as `SendGiftDo` (template `sendgift.png` ∩ golden connected component), `action: Click`. The node's own `roi` is the whole column of gift buttons; the Custom first replaces every `roi` in it with “the gift-button area inside the current cell” before recognizing, so it clicks only when the friend can be gifted and already-gifted gray buttons naturally do not hit.
- `ReturnGiftHistory_SwipeNext`: scrolls the interaction history down by one screen, bringing earlier records into the visible area.
- `ReturnGiftFriend_SwipeNext`: `(680,600) → (680,260)`, swipes the friend list upward to keep looking for the next friend.

## Custom: `Friend_ReturnGift`

`agent/custom/action/friend.py`. The parameters are passed through the node's `attach` (`custom_action_param` serves as a compatibility fallback; when both exist, `attach` takes priority):

| Parameter | Description |
| --- | --- |
| `day` | offset of the target game day, `0` = today, `1` = yesterday (default), and so on |
| `dry_run` | when `true`, only scan without gifting, for debugging |
| `max_gifts` | maximum number of gifts to send; defaults to the daily limit shown on the page |
| `max_history_scrolls` / `max_friend_swipes` | swipe limits for the two lists |
| `settle_interval` / `swipe_delay` | waits after page operations and swipes (seconds) |
| `*_node` | overrides the pipeline node names of each step (`history_open_node`, `sendable_node`, `quota_node`, etc.) |
| `geometry` | overrides the cell geometry parameters (for example `{"list_bottom": 700}`) |

### 1. Scanning the Interaction History

1. Execute `SceneDo_Click_Friend_InteractionHistory` and wait for `UI_Friend_InteractionHistory_Selected` to hit;
2. Take a screenshot and OCR the record area `[205,242,858,328]`, using the text boxes of the **date column** as row anchors, and then assign the text in the same row that falls in the player name / type / friendship point columns to that row;
3. Repeatedly execute `ReturnGiftHistory_SwipeNext` to scroll down, until a record earlier than the target game day appears (the list is in reverse chronological order, so nothing after it needs to be examined) or the content is unchanged after two consecutive scrolls (the bottom has been reached);
4. Execute `SceneDo_Close_Friend_InteractionHistory` to return to the friend list;
5. Keep only the records that are “获赠” (Received) with a non-zero friendship-point value and whose date falls on the target game day; each giver is returned only once, sorted in chronological order.

### 2. Returning Gifts One by One

1. Take a screenshot and build the **name-card cells** (see below), OCR the player name in each cell, and fuzzy-match it against the target friends;
2. Use `ReturnGiftFriend_Sendable` to decide whether the cell can be gifted: click it if it can; if the button cannot be gifted, that means a gift has already been sent today, so skip it;
3. When the target friend is not on this page, execute `ReturnGiftFriend_SwipeNext` to keep looking down; **once the visible friends no longer change after two consecutive swipes**, the whole friend list is considered traversed;
4. Before starting the next friend, first execute `SceneDo_Click_Friend_AddFriend` to switch tabs, wait one second, then execute `SceneDo_Click_Friend_FriendList` to switch back, which instantly returns to the top of the list;
5. After each gift, read today's gift count back with `ReturnGiftQuota`; once the count is used up, the task ends.

### Building the Name-Card Cells

A cell is the size of `assets/resource/image/0.png` (1077x131). The anchor is the **avatar's white frame**: roughly `[32,1,131,131]` is the avatar, the white frame is a 124x124 rounded white border whose top-left corner is covered by the level number, but the **right vertical line** (x≈158 inside the cell) and the **bottom border** always exist:

- Within 200 px on the left side of the list, scan column by column for near-white vertical lines with a length ≥100, merging adjacent columns into one edge line;
- Different y segments on the same edge line correspond to different cells and are grouped by y range;
- `x0 = right vertical line x - 158`, `y0 = white frame top edge - 4` (when the top is clipped by the list, use `white frame bottom edge - 127` instead);
- Verify that the bottom border exists and that the “赠送” (Send) button falls completely inside the visible area (half cells are not used; they will appear again after swiping).

When the white frame is unavailable (the name-card skin is not white), it falls back to the **UID text anchor**: `y0 = UID text center - 45` (the UID area is roughly `[185,32,185,26]`, and the nickname area is roughly `[185,4,185,31]`).

## Dependencies

| Content | Location | Description |
| --- | --- | --- |
| `UI_Friend_*` | `pipeline/Scene/UI/Friend.json` | friend list / interaction history tabs, name card, gift icon |
| `SceneDo_Click_Friend_*`, `SceneDo_Close_Friend_InteractionHistory` | `pipeline/Scene/Do/Friend.json` | switching between tabs, opening and closing the interaction history |
| `Common_AllOfIntersect` | `agent/custom/recognition/common.py` | the combined recognition that decides “giftable” |
| `Friend`, `Friend_FriendList` scenes | `agent/custom/action/scene_jump_map.json` | used by `SceneJump` to plan the route |

## Start and End States

- Start: any screen; `SceneJump` handles the navigation.
- End: the friend list; when today's quota is used up or all gifts have been returned, the task ends as successful.

## Notes

- The ROIs, templates, and geometry parameters of this task come from real-device measurements of `assets/resource/image/0.png`, `1.png`, and `2.png`, and **must be verified item by item at the real-device resolution of 1280x720**.
- “获赠” (Received) records require a non-zero friendship-point value: `获赠 0` (Received 0) on the screen means the other party did not send successfully or sent 0 points, and such records are not returned.
- The game day switches at 05:00 Beijing time, and the device time is assumed to match Beijing time; a wrong device time zone will filter the wrong dates.
- Friend names may be truncated in the list, so matching allows “first/last truncation”, “containment”, and “similarity ≥ 0.8”, while single-character names only match exactly; approximate names below the threshold are logged but not gifted.
- If the game pops up a settlement or second-confirmation window after gifting, this task does not handle it (it has not been confirmed on a real device whether it appears), and subsequent clicks will then have no effect; corresponding nodes need to be added if required.
- The daily limit comes from `X/Y` on the page (measured 20), so changing the limit in the game does not require code changes.
- **Debugging the two Swipe nodes separately (`ReturnGiftHistory_SwipeNext` / `ReturnGiftFriend_SwipeNext`) fails** with `Actuator::swipe failed to get swipe begin rect`: these two nodes are pure `DirectHit` + `Swipe`, and the framework's recognition stage does not need a screen, so it does not take a screenshot; in a newly created Tasker, `controller.cached_image()` is empty, and the `begin`/`end` rectangles are squeezed to 0×0 when they are cropped to the screen size, so no starting point can be obtained. Running `SendGiftSwipe` or `Award_Activity_1_DailyAward_Swipe` alone fails in the same way. The normal flow never hits this: the Custom always calls `post_screencap` before invoking a swipe node. To test swiping alone in a plugin, first run any recognition-type node (or run this task once) so that the controller has a cached screenshot.
