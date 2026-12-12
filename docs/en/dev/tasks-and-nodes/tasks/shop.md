---
title: Shop (商店)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Shop (商店)

Task entry: `Shop`

Task file: `assets/resource/tasks/Shop.json`

Pipeline entry file: `assets/resource/pipeline/Shop.json`

Entry node: `Shop_Main`

## Feature Overview

自动购物 (Auto Shopping) first jumps from any screen to the “高账商店” (VIP Shop, the exclusive shop), then buys the goods selected in the task options one by one.

The goods in the VIP shop fall into free and paid categories, and players usually buy only some of them, so this task selects targets by **item name**: the options write item names into the `attach` of the `Shop_Buy` node, and the [高账商店购物管理器 (VIP Shop Purchase Manager)](/en/dev/tasks-and-nodes/custom/shop-manager-VIP#parameters) (`Shop_VIP_Manager`) matches the cells by name on the current page, opens the details, sets the quantity, and completes the purchase.

Sold-out markers, insufficient currency, quantity increase/decrease, closing the details, item-obtained pop-ups, and page turning are all handled by scene nodes; the action only does flow control and judgment.

## Main Nodes

### Entry and Navigation

- `Shop_Main`: task entry. Its `next` points to the navigation node, and `focus` prompts “正在前往高账商店……” (Heading to the VIP Shop…).
- `Shop_Do:JumpToVipShop`: the common `SceneJump` (`target: "VIP_Shop"`) jumps from any screen to the VIP shop, with a `post_delay` of 1s to wait for the screen to stabilize.

### Purchasing

- `Shop_Buy`: Custom action `Shop_VIP_Manager`. The items to buy are written into the node's `attach` by the options (one key per item); when no item is injected at all, it fails and exits directly and never falls back to “buy everything”.
- `Shop_Finish`: task-completion notification node.

### Dependent Scene Nodes

| Node | File | Purpose |
| --- | --- | --- |
| `UI_Shop_Sold` | `pipeline/Scene/UI/Shop.json` | sold-out marker template matching (`UI/Shop/sold.png`) |
| `UI_Shop_Confirm:Money` | same as above | insufficient currency (the price is shown in red) |
| `SceneDo_Shop_Swipe_Next` / `_Last` | `pipeline/Scene/Do/Shop.json` | swipe right / swipe back one page |
| `SceneDo_Shop_Detail_Click_Max` / `_Min` / `_Plus` / `_Minus` | same as above | quantity control on the details page |
| `SceneDo_Shop_CloseInfo` | same as above | clicks “点击空白区域关闭弹窗” (Tap the blank area to close the pop-up) to close the details |
| `SceneDo_GetItem` | `pipeline/Scene/Do/Common.json` | item-obtained / settlement pop-ups (shared with the activity shop) |

## Options

File: `assets/resource/tasks/Shop.json`

The goods are divided into two groups, each with a “select all” switch; the per-item multi-select of a group is only exposed when its switch is set to “否” (No).

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `VIPShop_FreeAll` | switch | yes | Select all free items. When “是” (Yes) is selected, the keys of all 5 items are written into `Shop_Buy.attach`; when “否” (No) is selected, `VIPShop_FreeItems` is exposed |
| `VIPShop_FreeItems` | checkbox | none checked | per-item selection of free items |
| `VIPShop_PaidAll` | switch | no | Select all paid items (consumes 打口磁带, the paid shop currency). When “否” (No) is selected, `VIPShop_PaidItems` is exposed |
| `VIPShop_PaidItems` | checkbox | none checked | per-item selection of paid items |

The `pipeline_override` of each case looks like:

```jsonc
{
    "Shop_Buy": {
        "attach": { "军用单兵口粮": "MAX" }
    }
}
```

`attach` is merged by top-level key in `pipeline_override`, so every checked item stacks one more key; besides `"MAX"`, the value can also be `1`/`2`… (how many copies to buy) or `0` (do not buy). For details, see the [parameter description](/en/dev/tasks-and-nodes/custom/shop-manager-VIP#parameters).

Current items (the in-group order matches the game: columns first, then rows; the `attach` keys use item names, and the UI text additionally shows the quantity):

| Group | Items (option text) |
| --- | --- |
| Free | 军用单兵口粮\*2、淡海糖果\*1、第二版能元\*5000、训练用器材\*600、载具研发公式\*100 |
| Paid | 定期发射计划\*1、高级考核材料组合包\*1、中级考核材料组合包\*1 ×2、低级考核材料组合包\*1 ×2、技能升级材料组合包\*1 |

## Start and End States

- Start: any screen; `Shop_Do:JumpToVipShop` handles the navigation.
- End: the goods page of the VIP shop. When currency is insufficient or all targets have been bought or are sold out, the task ends as successful; when some targets were not bought, it ends as failed and lists the item names.

## Notes

- When no item of a group is checked (there is no item key in `attach`), the task fails directly; this is intentional — paid items in the VIP shop consume **打口磁带**, so buying the whole shop cannot be the default.
- “收费商品全选” (Select All Paid Items) is off by default; enable it yourself or check items one by one when you need paid items.
- Using this feature requires an advanced account (VIP) that is already activated in the game; otherwise the VIP shop cannot be entered.
- Item cells that are partially clipped by the screen edge cannot be bought; the task first swipes right, and when it cannot turn any further it swipes back one page to try to make the cell fully visible.
- If a sold-out marker goes beyond the ROI of `UI_Shop_Sold` or the screen boundary (for example the rightmost clipped column), it cannot be matched; the items in that column can be neither bought nor marked as sold out.
- The purchase quantity only supports “page default / MAX / MIN / stepwise ±” and cannot jump precisely to an arbitrary number of copies.

## Acceptance Checklist

1. Navigation: starting from the main screen, other shop pages, and an in-battle screen all reach the VIP shop.
2. Default options (all free items selected): run once and all 5 free items are bought, while paid items are not bought.
3. Per-item multi-select: turn off both select-all switches, check 1–2 items in each group, and only the checked items are bought.
4. Select all paid: with enough 打口磁带 everything is bought; when it is insufficient, the task stops correctly and ends as successful.
5. Sold-out skip: when a target is already sold out, no error is reported, no repeated clicking occurs, and the task ends normally.
6. Extreme layouts: a full page of 5 columns, only 3 purchasable columns left, and only 1 purchasable item left — the target can be bought in all three cases.
7. Page turning and restoration: when the target is on the next page, it can be turned to and bought, and the shop returns to its starting position after the task ends.

## Maintenance Priorities

- When item names change in the game, update the `attach` keys of the corresponding cases in `tasks/Shop.json` and the text in `locales/interface/zh_cn.json` accordingly.
- When the shop card size/spacing changes, update `CELL_W`, `CELL_H`, `LEFT_RIGHT_DIST`, and `BOTTOM_BORDER_Y` in `vip_shop.py`, as well as the ROIs of the quantity buttons and the sold-out template in the scene nodes.
- When adding an item, add a case in the checkbox of the corresponding group and add it to the `attach` of the “select all” case as well, so that “select all” does not fail to buy the new item.
