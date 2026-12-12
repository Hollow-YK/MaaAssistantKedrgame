---
title: Main Menu Interaction (主界面互动)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Main Menu Interaction (主界面互动)

Automatically navigate to the main menu and then tap the center area of the screen five times. If it leaves the main menu midway, it first jumps back to the main menu and then continues the remaining taps.

---

## What Does This Feature Do?

When you use **主界面互动** (“Main Menu Interaction”), MAK will automatically:

1. Navigate from the current screen to the **main menu**.
2. Confirm it is still on the main menu and tap the **center area of the screen** (200x100, its center being the screen center) once.
3. Repeat the previous step about once per second, and **finish as soon as five taps are done**.
4. If the screen leaves the main menu midway (a dialog pops up, the screen switches elsewhere, etc.), first **jump back to the main menu** and then finish the remaining taps.

---

## How Do I Configure It?

This feature has **no extra settings**; just add the task and run it.

| Setting | Description |
| ------- | ----------- |
| **无** (“None”) | The task itself needs no configuration. |

The task belongs to the **日常** (“Daily”) group, and only the **ADB controller** is supported.

---

## Execution Flow

```mermaid
flowchart TD
    A[Navigate to the main menu] --> B{Still on the main menu?}
    B -->|Yes| C{Five taps done?}
    C -->|Yes| Z[Task complete]
    C -->|No| D[Tap the center area of the screen] --> B
    B -->|No| E[Jump back to the main menu] --> B
```

---

## Notes

- The tap position is a random point inside the center 200x100 area, so it is not always the same pixel.
- After leaving the main menu it jumps back and keeps tapping, attempting the jump back at most five times; if it can never get back, the task ends on its own.
- **Do not operate the emulator** while the task is running, otherwise tap positions will be off, and the game may end up on a screen MAK does not recognize and cannot return from.
- The feature only simulates taps; whether and what interaction the game triggers is decided by the game itself.
