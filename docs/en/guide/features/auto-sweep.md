---
title: Auto Sweep (自动刷本)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Auto Sweep (自动刷本)

<Badge text="Experimental Feature" type="tip" />Farms stages using the in-game **自动战斗** (“Auto Battle”) feature.

Best for stages where 快速战斗 (“Quick Battle”) is already unlocked; choose **用尽体力** (“Drain Stamina”) to sweep until stamina runs out, or **指定次数** (“Fixed Count”) to sweep a set number of times.

---

## What Does This Feature Do?

When you use **自动刷本** (“Auto Sweep”), MAK will automatically:

1. Enter the **出击** (“Combat”) page.
2. Navigate to the appropriate **stage mode** according to your settings: **资源收集** (“Resource Collection”) or **技能演练** (“Skill Training”).
3. Enter the appropriate **area** and swipe to select the **specific stage** you want to play.
4. Enable the stage's **自动战斗** (“Auto Battle”) feature.
5. Set the single sweep **count** to the maximum (Auto multiplier) or a fixed `1`–`6` according to your settings.
6. Tap **开始扫荡** (“Start Sweep”), then complete formation confirmation, settlement, and item acquisition.
7. Repeat the sweep until **stamina is depleted** (drain stamina) or the **specified count is reached** (fixed count).

> Unlike **自动战斗** (“Auto Battle”), **自动刷本** relies on the in-game **自动战斗** feature, so the stage must have 快速战斗 (“Quick Battle”) unlocked (usually by clearing the stage with three stars).

---

## How Do I Configure It?

| Setting | Description |
|---------|-------------|
| **模式** (“Mode”) | Select the mode containing the stage: 资源收集 (“Resource Collection”) or 技能演练 (“Skill Training”) |
| **区域选择** (“Area Selection”) | Select the area containing the stage (only applies in 资源收集 (“Resource Collection”) mode) |
| **关卡选择** (“Stage Selection”) | Select the specific stage to play |
| **刷取方式** (“Sweep Mode”) | `用尽体力` (“Drain Stamina”: sweep until stamina is insufficient) or `指定次数` (“Fixed Count”: stop once the specified count is reached) |
| **刷取次数** (“Sweep Count”) | Total number of sweeps in fixed-count mode; a positive integer (default `1`) |
| **自动战斗倍率** (“Auto Battle Multiplier”) | In-game sweeps per round: `自动` (“Auto”, set to max and decrease automatically when stamina is insufficient) or `1`–`6` (fixed) |

---

## Currently Supported Content

### 资源收集 (Resource Collection)

| Area | Supported Stages |
|------|------------------|
| 特别军费行动 (Special Military Funding Operation) | 1-1、1-2、1-3、1-4、1-5 |
| 作战体能训练 (Combat Fitness Training) | 2-1、2-2、2-3、2-4 |
| 兵种能力评级 (Unit Capability Rating) | 3-1、3-2、3-3、3-4 |
| 载具对抗演练 (Vehicle Combat Drill) | 4-1、4-2、4-3、4-4、4-5 |

### 技能演练 (Skill Training)

| Area | Supported Stages |
|------|------------------|
| 基础技能演练 (Basic Skill Training) | 1-1、1-2、1-3 |
| 专业技能演练 (Professional Skill Training) | 2-1、2-2、2-3 |

---

## How It Works

```mermaid
flowchart TD
    A[Go to main screen] --> B[Tap Combat]
    B --> C{Select mode}
    C --> G{Select area}
    G --> H{Select stage}
    H --> I[Enter stage details]
    I --> J{Check Auto Battle unlocked?}
    J -->|No| K[Task failed]
    J -->|Yes| L[Enable Auto Battle]
    L --> M{Sweep mode}
    M -->|Drain stamina| N[Set round count by multiplier and check stamina]
    M -->|Fixed count| O[Set round count by multiplier and remaining count]
    N --> P[Start sweep]
    O --> P
    P --> Q[Formation confirm → Settlement → Items]
    Q --> R{Continue?}
    R -->|Drain stamina and stamina left| L
    R -->|Fixed count not reached| L
    R -->|Stamina insufficient / count reached| S[Task complete]
```

---

## Notes

- Make sure the game is logged in before use.
- **Do not operate the emulator** while it is running.
- This feature depends on the in-game **自动战斗** (“Auto Battle”) feature and only works for stages where 快速战斗 (“Quick Battle”) is unlocked.
- In **用尽体力** (“Drain Stamina”) mode with the `自动` multiplier, when stamina is insufficient the count is decreased automatically until the count reaches 1 and is still insufficient.
- In **指定次数** (“Fixed Count”) mode, if stamina runs out before the count is reached, the sweeps already done are kept and the task ends.
