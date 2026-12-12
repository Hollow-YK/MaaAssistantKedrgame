---
title: Return Gift (自动回礼)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Return Gift (自动回礼)

Automatically review friends' **互动履历** (“Interaction History”), find the people who sent you friendship points today, and return friendship points in chronological order until today's gifting limit is reached or all gifts have been returned.

---

## What Does This Feature Do?

When you use **自动回礼** (“Return Gift”), MAK will automatically:

1. Navigate from the current screen to the **好友列表** (“Friend List”).
2. Open the **互动履历** (“Interaction History”) and page through the record list.
3. Filter out the records that are **获赠** (“Received”), whose friendship points are not `0`, and whose date falls on the **target game day**.
4. In chronological order, go back to the friend list, find each of these friends one by one, and send gifts.
5. After each gift, confirm today's gifting progress, and wrap up once the limit (such as `20/20`) is reached.

If the same friend sent you points several times, only one gift is returned; once today's gifting quota runs out, the remaining friends are no longer gifted.

---

## How Do I Configure It?

| Setting | Description |
| ------ | ----------- |
| **回礼日期** (“Return Gift Date”) | Which day's records to return gifts for: today / yesterday / the day before yesterday … up to 6 days ago. The default is **昨天** (“Yesterday”) |

::: tip About “game day”
Dates are calculated by **game day**, and the game day rolls over at **5:00 AM Beijing time**: for example, a record at `11-07 02:46` counts as `11-06`. So if you are still playing at 2:00 AM and select **当天** (“Today”), it means the new day that starts at 0:00, not the “yesterday” that has just passed.
:::

The task belongs to the **日常** (“Daily”) and **好友** (“Friends”) groups, and only the **ADB controller** is supported.

---

## Execution Flow

```mermaid
flowchart TD
    A[Navigate to the friend list] --> B[Open the interaction history]
    B --> C[OCR the record list]
    C --> D{Scrolled to an earlier date?}
    D -->|No| E[Scroll down one screen]
    E --> C
    D -->|Yes| F[Close the interaction history]
    F --> G[Filter the received records on the target game day and sort them by time]
    G --> H{Today's gifting full or everything returned?}
    H -->|Yes| Z[Task complete]
    H -->|No| I[Find the next friend in the friend list]
    I --> J{Found on this page?}
    J -->|Yes| K[Tap to send the gift and confirm the count increased]
    J -->|No| L[Swipe up one screen]
    L --> I
    K --> H
```

---

## Notes

- The game must have the **好友功能** (“Friend Feature”) unlocked; navigation fails if it is not unlocked.
- **Do not operate the emulator** while the task is running, otherwise swipe and tap positions will be off.
- If a friend has already been gifted today, their button is gray; MAK skips it and will not tap it twice.
- Records of **获赠 0** (“Received 0”) are not returned: the other person's send did not succeed or sent 0 points.
- When there are many friends, MAK repeatedly scrolls the friend list up and down to look for people; once it reaches the bottom (two consecutive swipes with no change), it moves on to the next friend and starts searching again from the top of the list.
- After returning gifts, MAK does not close any in-game screens; when the task finishes it stays on the friend list.
