---
title: Shop (自动购物)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Shop (自动购物)

Automatically go to the **高账商店** (“VIP Shop”) and buy the selected items one by one.

---

## What Does This Feature Do?

When you use **自动购物** (“Shop”), MAK will automatically:

1. Navigate from the current screen to the **高账商店** (“VIP Shop”).
2. Scan the item cells on the current page.
3. Buy the selected items one by one.

If it runs into **insufficient currency** while buying, it stops automatically and ends the task; **sold-out** items are skipped.

::: caution Note
Do not use this feature without a premium account (VIP)!
:::

---

## How Do I Configure It?

Items are split into the **免费物品** (“Free Items”) and **收费物品** (“Paid Items”) groups, and each group has a **select all** switch:

| Setting | Description |
| ------- | ----------- |
| **免费物品全选** (“Select All Free Items”) | Default: **on**. On = buy every free item in the shop once; when turned off, you can tick items individually under **免费物品** (“Free Items”) |
| **免费物品** (“Free Items”) | Multi-select; only appears when **免费物品全选** (“Select All Free Items”) is off |
| **收费物品全选** (“Select All Paid Items”) | Default: **off**. On = buy every paid item in the shop once (this consumes currency) |
| **收费物品** (“Paid Items”) | Multi-select; only appears when **收费物品全选** (“Select All Paid Items”) is off |

---

## Currently Supported Items

| Free items | Paid items |
| ------ | ------ |
| 军用单兵口粮 (Military Individual Ration) | 定期发射计划 (Periodic Launch Plan) |
| 淡海糖果 (Light Sea Candy) | 高级考核材料组合包 (Advanced Assessment Material Bundle) |
| 第二版能元 (Second Edition Energy Unit) | 中级考核材料组合包 (Intermediate Assessment Material Bundle) |
| 训练用器材 (Training Equipment) | 低级考核材料组合包 (Basic Assessment Material Bundle) |
| 载具研发公式 (Vehicle R&D Formula) | 技能升级材料组合包 (Skill Upgrade Material Bundle) |

---

## Execution Flow

```mermaid
flowchart TD
    A[Navigate to the VIP shop] --> B[Scan the item cells on the current page]
    B --> C{Is there a target item to buy?}
    C -->|Yes| D[Open the item details]
    D --> E[Adjust the purchase quantity according to the settings]
    E --> F{Insufficient currency?}
    F -->|Yes| G[Close the popup and end the task]
    F -->|No| H[Confirm the purchase → Obtain the item → Back to the list]
    H --> C
    C -->|Not on this page| I{Can it page further?}
    I -->|Yes| J[Turn to the next page] --> B
    I -->|No| K[Turn back to the first page → Task complete]
```

---

## Notes

- Make sure the game **has the premium account (VIP) activated**.
- **Do not operate the emulator** while the task is running.
- Paid items consume **打口磁带** (“Cut-out Cassette Tapes”); on first use, it is recommended to select only one item and confirm that the consumption matches your expectations.
- Item names come from the in-game text. If an update changes a name so that an item can never be bought, you can adjust the corresponding entry in the task configuration.
