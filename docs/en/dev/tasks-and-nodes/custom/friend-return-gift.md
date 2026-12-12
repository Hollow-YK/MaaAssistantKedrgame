---
title: Return Gift Manager (自动回礼管理器)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Return Gift Manager (自动回礼管理器)

Custom Action: `Friend_ReturnGift`

File: `agent/custom/action/friend.py`

Dependent nodes: `assets/resource/pipeline/Friend/ReturnGift.json`, `assets/resource/pipeline/Scene/UI/Friend.json`, `assets/resource/pipeline/Scene/Do/Friend.json`, `assets/resource/pipeline/Scene/Do/Common.json`

## Feature Overview

Scans friends' “互动履历” (Interaction History), filters the “获赠” (Received) records whose friendship points are not 0 on the **target game day**, then goes back to the friend list and sends the friendship points back one by one in chronological order.

- The data source is the **record list** of the Interaction History: the action OCRs the record area itself and joins 玩家名称 / 类型 / 友情点 / 日期 (player name / type / friendship points / date) per row, while scrolling and opening or closing the Interaction History are still left to pipeline nodes;
- Time is judged by **game day** (rolling over at 05:00 Beijing time), and the target day is passed in by the caller through `attach`'s `day` (`0` = today, `1` = yesterday, …);
- Friends are located by **name-card cells**: the cells are cut using the avatar's white frame as the anchor, and the nickname inside a cell is then fuzzy-matched;
- Whether gifting is possible is left to the `ReturnGiftFriend_Sendable` node (the same criterion as `SendGiftDo`); the action only translates that node's ROI onto the current cell.

## Quick Usage

```jsonc
{
    "ReturnGift_Do:ReturnGift": {
        "action": {
            "type": "Custom",
            "param": {
                "custom_action": "Friend_ReturnGift"
            }
        },
        "attach": {
            "day": 1
        }
    }
}
```

Before calling, you must already be on the friend list (`ReturnGiftMain` uses `SceneJump` to jump to `Friend_FriendList`).

Prefer putting parameters in the node's `attach`: `pipeline_override` merges `attach` by top-level key, so option cases do not overwrite each other; `custom_action_param` remains as a compatibility fallback, and `attach` wins when both are present.

### Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `day` | `1` | Target game day offset (`0` today, `1` yesterday, …) |
| `dry_run` | `false` | Scan only, do not gift |
| `max_gifts` | Daily limit | Maximum number of gifts |
| `max_history_scrolls` | `25` | Maximum number of scrolls of the Interaction History |
| `max_friend_swipes` | `30` | Maximum number of friend-list swipes when looking for one friend |
| `settle_interval` | `0.8` | Wait after a page operation (seconds) |
| `swipe_delay` | `1.0` | Wait after a swipe (seconds) |
| `*_node` | See below | Override the node names used by each step |
| `geometry` | See below | Override the cell geometry parameters (strings are converted to the corresponding type) |

Overridable node names: `history_open_node` (default `SceneDo_Click_Friend_InteractionHistory`),
`history_close_node` (`SceneDo_Close_Friend_InteractionHistory`),
`history_selected_node` (`UI_Friend_InteractionHistory_Selected`),
`history_swipe_node` (`ReturnGiftHistory_SwipeNext`),
`friend_swipe_node` (`ReturnGiftFriend_SwipeNext`),
`sendable_node` (`ReturnGiftFriend_Sendable`),
`quota_node` (`ReturnGiftQuota`),
`add_friend_node` (`SceneDo_Click_Friend_AddFriend`),
`friend_list_node` (`SceneDo_Click_Friend_FriendList`),
`friend_list_selected_node` (`UI_Friend_FriendList_Selected`).

## Name-Card Cells

The cell size is the same as `assets/resource/image/0.png`: **1077x131**. The anchor is the white frame around the avatar (roughly `[32,1,131,131]` is the avatar); the white frame is a 124x124 rounded white border whose top-left corner is covered by the level number, but the **right vertical line** and the **bottom border** are always present:

| Field | Default | Description |
| --- | --- | --- |
| `cell_left` / `cell_w` / `cell_h` | `19` / `1077` / `131` | Cell left edge (left boundary of the list) and size |
| `list_top` / `list_bottom` | `110` / `690` | Visible list area; half cells outside it do not participate in recognition |
| `frame_*` | `124` / `158` / `4` / `127` | White frame size, offset of the right vertical line from the cell's left edge, and upper/lower edge offsets |
| `frame_scan_w` / `frame_min_run` | `200` / `100` | White frame search width, and minimum vertical line length in pixels |
| `white_min` | `220` | Near-white threshold (all three RGB channels) |
| `name_roi` / `uid_roi` | `[185,4,185,31]` / `[185,32,185,26]` | Nickname and UID regions |
| `uid_center_offset` | `45` | When there is no white frame, derive the cell from the UID text center |
| `gift_roi` | `[960,18,112,108]` | Recognition region of the “赠送” (Send) button inside a cell |

Algorithm:

1. For each column, find consecutive near-white vertical runs with a length ≥ `frame_min_run`, and merge adjacent columns into edge lines;
2. Different y ranges on the same edge line correspond to different cells; group them by y range;
3. `x0 = right vertical line x - 158`, `y0 = white frame top edge - 4`; when the top is clipped, use `white frame bottom edge - 127` instead;
4. Validate that the bottom border exists and the “赠送” (Send) button falls entirely inside the visible area (half cells are skipped and appear again after swiping).

When the white frame is unavailable (the name-card skin is not white), it falls back to the **UID text anchor**: `y0 = UID text center - 45`.

## Nickname Matching

Names in the Interaction History and in the friend list may be truncated or differ because of OCR, so matching is score-based:

| Situation | Score |
| --- | --- |
| Exact match | `1.0` |
| One is a prefix of the other (truncation) | `0.9` |
| One is a suffix of the other | `0.85` |
| One contains the other (length ≥ 2) | `0.75` |
| `difflib` similarity ≥ 0.8 | `0.7` |

Anything below `0.6` is not treated as the target friend, but the closest candidate and its score are written to the log. Single-character names only accept an exact match, to avoid sending a gift to the wrong person.

## ROI Override Approach

The `ReturnGiftFriend_Sendable` node itself has two `roi` values covering the gift buttons of a whole column; when gifting, the action reads the node's parsed data (`context.get_node_data`), recursively replaces every `roi` in it with “the gift button area inside the current cell”, and then uses this override to first `run_recognition` to decide whether gifting is possible and, on a hit, `run_action` to click.

The benefit is that **the node definition remains the single source of truth** (templates, color ranges, and connected-component parameters all live in the pipeline), and the code only translates them without copying recognition parameters.

## Flowchart

```mermaid
flowchart TD
    subgraph ENTRY["Entry (Pipeline)"]
        E1["ReturnGiftMain<br/>SceneJump → Friend_FriendList"]
        E2["ReturnGift_Do:ReturnGift<br/>Custom Action: Friend_ReturnGift"]
        E3["ReturnGiftFinish<br/>Log: return gift complete"]
        E1 --> E2
    end

    subgraph SCAN["1. Scan the Interaction History"]
        S0{"On the friend list?<br/>UI_Friend_FriendList_Selected"}
        S1["SceneDo_Click_Friend_InteractionHistory<br/>Click Interaction History"]
        S2{"UI_Friend_InteractionHistory_Selected<br/>Poll up to 8 times"}
        S3["Screenshot + OCR the record area 205,242,858,328"]
        S4["Split rows using the date text box as the row anchor<br/>Group into player name / type / friendship points / date"]
        S5["Keep received records with friendship points ≠ 0"]
        S6{"Any record earlier than the target game day?"}
        S7{"Is this page identical to the previous one?"}
        S8["ReturnGiftHistory_SwipeNext<br/>Wait 1s"]
        S9["SceneDo_Close_Friend_InteractionHistory<br/>Wait 0.8s, up to 3 times"]
        S10{"No change twice in a row / 25 pages reached?"}
        S11["Filter day == target game day<br/>Keep only the earliest record per name → sort ascending by time"]
        S12{"Any friend to return a gift to?"}
        S0 -->|Yes| S1
        S1 --> S2
        S2 -->|Hit| S3
        S3 --> S4 --> S5 --> S6
        S6 -->|Yes, later pages are earlier| S9
        S6 -->|No| S7
        S7 -->|Yes| S10
        S7 -->|No| S8
        S8 --> S3
        S10 -->|Yes| S9
        S10 -->|No| S8
        S9 --> S11 --> S12
    end

    subgraph GIFT["2. Return gifts one by one (in chronological order)"]
        G0{"Today's gift count X/Y full<br/>or gifted ≥ max_gifts?"}
        G1{"Did the previous round swipe the list?"}
        G2["SceneDo_Click_Friend_AddFriend<br/>Wait 1s"]
        G3["SceneDo_Click_Friend_FriendList<br/>Wait 1s (back to top)"]
        G4["Screenshot → find_cells builds name-card cells<br/>Avatar white frame (right vertical line + bottom border)<br/>Fall back to the UID text anchor if not found"]
        G5["OCR the name column → name / UID per cell"]
        G6{"Nickname match ≥ 0.6?"}
        G7["ReturnGiftFriend_Sendable<br/>Translate the node ROI to that cell's button area"]
        G8{"Giftable?"}
        G9["run_action Click<br/>Wait 1.2s"]
        G10["Read back ReturnGiftQuota + re-check that cell's button"]
        G11{"Count +1 or button grayed out?"}
        G12["Gift returned"]
        G13["Gift failed (all 6 checks failed)"]
        G14["Already gifted today → skip"]
        G15["Next giver<br/>need_reset = whether this round swiped"]
        G16{"Same visible friends (UID) as the last scan?"}
        G17{"Twice in a row?"}
        G18["Consider the whole friend list traversed → not found"]
        G19{"Swipes reach max_friend_swipes?"}
        G20["ReturnGiftFriend_SwipeNext<br/>Wait 1s, scrolled=True"]
        G0 -->|Yes| E3
        G0 -->|No| G1
        G1 -->|Yes| G2
        G1 -->|No| G4
        G2 --> G3 --> G4
        G4 --> G5 --> G6
        G6 -->|Yes| G7
        G6 -->|No| G16
        G7 --> G8
        G8 -->|Yes| G9 --> G10 --> G11
        G8 -->|No| G14
        G11 -->|Yes| G12
        G11 -->|No| G13
        G16 -->|Yes| G17
        G16 -->|No| G19
        G17 -->|Yes| G18
        G17 -->|No| G19
        G19 -->|Yes| G18
        G19 -->|No| G20
        G20 --> G4
        G12 --> G15
        G13 --> G15
        G14 --> G15
        G18 --> G15
        G15 --> G0
    end
```
