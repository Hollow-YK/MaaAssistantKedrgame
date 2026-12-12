---
title: Send Gift (赠送礼物)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Send Gift (赠送礼物)

Automatically navigate to the **好友列表** (“Friend List”) and send gifts to friends one by one until today's gifting limit is reached.

---

## What Does This Feature Do?

When you use **赠送礼物** (“Send Gift”), MAK will automatically:

1. Navigate from the current screen to the **好友列表** (“Friend List”).
2. Find the **topmost friend who can currently receive a gift** on the current screen, and send one gift.
3. Swipe up one screen and keep looking for the next friend who can receive a gift.
4. Check today's gifting progress every round, and wrap up once the limit (such as `20/20`) is reached.

Friends who have already received a gift have a gray button; MAK skips them automatically and will not tap them twice.

---

## How Do I Configure It?

This feature has **no extra settings**; just add the task and run it.

| Setting | Description |
| ------- | ----------- |
| **无** (“None”) | The task itself needs no configuration; the gifting order follows the on-screen order from top to bottom. If you want to change the order, sort your friends in the game yourself. |

The task belongs to the **日常** (“Daily”) and **好友** (“Friends”) groups, and only the **ADB controller** is supported.

---

## Execution Flow

```mermaid
flowchart TD
    A[Navigate to the friend list] --> B{Is today's gifting full?}
    B -->|Yes| Z[Task complete]
    B -->|No| C[Find the topmost friend who can receive a gift]
    C --> D{Found?}
    D -->|Yes| E[Tap to send the gift]
    D -->|No| F[Swipe up one screen]
    E --> F
    F --> G{Round limit reached?}
    G -->|Yes| Z
    G -->|No| B
```

---

## Notes

- The game must have the **好友功能** (“Friend Feature”) unlocked; navigation fails if it is not unlocked.
- **Do not operate the emulator** while the task is running, otherwise swipe and tap positions will be off.
- If the friend list is empty, the task ends on its own after swiping a few screens and does not report an error.
- If a popup such as a second confirmation appears during gifting, please file an Issue, or close it manually and try again.
