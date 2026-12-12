---
title: VIP Shop Purchase Manager (高账商店购物管理器)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# VIP Shop Purchase Manager (高账商店购物管理器)

Custom Action: `Shop_VIP_Manager`

File: `agent/custom/action/vip_shop.py`

Dependent scene nodes: `assets/resource/pipeline/Scene/UI/Shop.json`, `assets/resource/pipeline/Scene/Do/Shop.json`, `assets/resource/pipeline/Scene/Do/Common.json`

## Feature Overview

Buys specified items by **item name** in the “高账商店” (VIP Shop, the exclusive shop).

Prerequisites: already on the item page of the VIP Shop (with no item details pop-up). The action itself first re-checks the “专属商店” (Exclusive Shop) marker and closes any leftover pop-up when necessary.

Unlike “耀斑商店购物” (Flare Shop Shopping, `Shop_Activity_1_Manager`), the VIP Shop items fall into free and paid categories and players usually buy only some of them, so:

- **The selection dimension is the item name**: the item list is passed in by the caller through the node's `attach` (for multi-select, each option case only needs to write one key and they stack up);
- **No “buy everything”**: when no item at all is specified it fails and exits immediately, to avoid spending money by accident on paid items (which consume “打口磁带”, the paid shop currency);
- Sold-out states, insufficient currency, quantity increase/decrease, closing the details, the item-obtained pop-up, and paging are all handled by pipeline nodes; the action only decides “which one to click, how many times, and what the result is”.

## Quick Usage

Call it from a pipeline:

```jsonc
{
    "Shop_Buy": {
        "action": {
            "type": "Custom",
            "param": {
                "custom_action": "Shop_VIP_Manager"
            }
        },
        "attach": {
            "军用单兵口粮": "MAX",
            "淡海糖果": 1
        }
    }
}
```

Before calling, navigate to the VIP Shop first (for example, use `SceneJump` to jump to `VIP_Shop`).

Prefer putting parameters in the node's `attach` rather than `custom_action_param`: `pipeline_override` merges `attach` **by top-level key**, so one item key per option case stacks up the checked selections; nested objects, however, are replaced wholesale by the later write, so do not stuff all items into a single `buy` map.

### Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `<item name>` | — | Top-level `attach` key; the key name is the item name, and the value is the purchase mode (see the table below) |
| `items` | `[]` | Item name list / comma- or newline-separated string / `{"item name": true}` map, equivalent to the entry above |
| `buy` | `{}` | Map form equivalent to `items`, used only when several items are given at once in the same parameter set |
| `max_quantity` | `true` | Whether an item without a specified quantity is bought to the maximum or only 1 |
| `max_rounds` | `24` | Main loop safety limit |
| `search_roi` | `[315, 175, 930, 440]` | Item cell search region |
| `qty_roi` | `[530, 290, 580, 110]` | “购买数量” (Purchase Quantity) label region (used to decide whether the details page is open) |
| `qty_count_roi` | `[561, 353, 511, 47]` | Quantity row (`MIN - 1/N + MAX`) recognition region |
| `confirm_roi` | `[890, 500, 210, 70]` | “确认购买” (Confirm Purchase) button region |
| `marker_roi` | `[340, 110, 200, 50]` | “专属商店” (Exclusive Shop) page marker region |
| `max_node` / `plus_node` / `minus_node` / `min_node` | `SceneDo_Shop_Detail_Click_Max` / `_Plus` / `_Minus` / `_Min` | Override the quantity-control node names |
| `sold_node` / `money_node` / `close_node` / `get_item_node` | `UI_Shop_Sold` / `UI_Shop_Confirm:Money` / `SceneDo_Shop_CloseInfo` / `SceneDo_GetItem` | Override the sold-out, currency, close-window, and item-obtained node names |
| `swipe_next_node` / `swipe_last_node` | `SceneDo_Shop_Swipe_Next` / `_Last` | Override the paging node names |

Semantics of the purchase mode values:

| Value | Behavior |
| --- | --- |
| `"MAX"` / `"max"` | Click MAX to buy the maximum, then read the quantity row back to confirm the upper limit |
| `1` | Buy only 1 (the page default; if the read-back confirms 1, no button is clicked) |
| `2`, `3`… | Buy N: click `+` or `-` based on `current/limit`, and buy the limit when above the purchasable maximum |
| `true` | Buy, using `max_quantity` for the quantity |
| `0` / `false` | Do not buy |
| `{"quantity": 2}` / `{"max_quantity": false}` | Single-item parameter object; other per-item settings can be added |

## Cell Splitting

Item cells are found by **per-cell recognition** rather than by “whole-row gray-pixel statistics + row-band grouping”. The reason is that sold-out cards have a different name-bar style from normal cards: when only 1–3 purchasable columns remain on a page, whole-row statistics chop the name-bar rows into fragments and no cell can be cut out at all.

1. **Determine columns**: within the search region, a column that contains a consecutive gray run (value `[44,53]`) of length ≥ `MIN_V_RUN` (40) counts as a vertical line, and adjacent columns are merged into a segment; two adjacent vertical lines are paired into a column only when their start points differ by about `LEFT_RIGHT_DIST` (187), with `x0 = left line start - 1`. Only paired vertical lines are accepted; guessing a “left/right boundary” from a single vertical line produces a misaligned window that overlaps the name bar of the adjacent cell.
2. **Determine the name bar (per cell)**: within the 192 px width of that column, count gray pixels row by row and take the “solid row runs” with a share ≥ `SOLID_RATIO` (85%); two adjacent runs (gap ≤ `NAME_BAR_EDGE_GAP` (25) rows, total height 15–40 rows) form the name bar, with `y0 = upper run start - 1`. The top and bottom edges of the name bar are solid dark gray, the middle is a light gray background with white text, and the cell body is colored artwork, so even a single cell can be cut out reliably.
3. **Validation**: there must be a gray horizontal bar at `y0 + BOTTOM_BORDER_Y` (203) (this rejects false runs formed by “the previous cell's bottom border + the next cell's top edge”), and the cell must fall entirely inside `search_roi`.
4. **Sold-out cells are built separately**: instead of being cut out by features, the recognition box of `UI_Shop_Sold` is converted back into a cell box (`x0 = box.x`, `y0 = box.y - 66`), which enters the cell list together with the purchasable cells and is marked `sold`. The name bar of a sold-out card is not dark gray, so only this step keeps it from being “invisible”.

Item names are used only to decide “what is in this cell”: the item area is OCR'd once, and the text falling inside each cell's name bar is assigned to that cell; matching normalizes the text and then scores it fuzzily (exact match > prefix/suffix truncation > containment > common prefix), with sold-out cells penalized.

## Workflow

```mermaid
flowchart TD
    A[Verify the exclusive-shop marker] --> B[Cut cells: purchasable cells + sold-out cells]
    B --> C{Any target purchasable?}
    C -->|Yes| D[Click the cell to enter the details]
    D --> E[Click MAX / MIN / + / - for the target quantity and read back the quantity row]
    E --> F{Insufficient currency?}
    F -->|Yes| G[Close the window → finish as insufficient currency]
    F -->|No| H[Click Confirm Purchase → SceneDo_GetItem → confirm return to the list]
    H --> C
    C -->|Not on this page| I{Did swiping right change anything?}
    I -->|Yes| B
    I -->|No| J{Already swiped back?}
    J -->|No| K[Swipe back one page] --> B
    J -->|Yes| L[Wrap up: restore the page position]
```

## Result Determination

| Situation | Result |
| --- | --- |
| Insufficient currency | Success (already-bought items are kept) |
| All targets purchased / sold out | Success |
| Some target not purchased | Failure; the log lists the item names that were not purchased |
| The same item fails `MAX_ITEM_FAILURES` (2) times in a row | Failure |
| The screen state cannot be determined after the purchase (`BUY_UNKNOWN`) | Treated as “already handled”, no retry, to avoid duplicate purchases |

## Fault Tolerance and Fallbacks

| Fallback | Threshold | Result on trigger |
| --- | --- | --- |
| Main loop rounds | `max_rounds` (24) | Stop purchasing and wrap up with the results so far |
| Forward pages | `MAX_PAGES - 1` (4) | Stop swiping right |
| Swipe-back fallback | Only once | Covers the case where the first column is clipped and only shows up after a swipe; afterwards it no longer oscillates |
| Quantity adjustment rounds | `QTY_MAX_ROUNDS` (12) | Give up on that item (for max/1, continue with the default when the quantity row cannot be read) |
| Failures for the same item | `MAX_ITEM_FAILURES` (2) | Give up on that item |

When the quantity row cannot be read it does not click blindly: `"MAX"` still clicks MAX once (idempotent), `1` continues with the page default, and a request for N > 1 gives up on that item.

## Known Limitations

- Columns partly clipped by the screen do not participate in purchasing (`search_roi` + full-visibility validation) and need a swipe so that the whole cell is revealed; the action swipes right first and, when paging does not move, swipes back once.
- If the sold-out marker goes beyond the ROI of `UI_Shop_Sold` or the screen boundary, it cannot be matched; the items in that column are then neither purchasable nor marked as sold out.
- The quantity only supports “page default / MAX / MIN / one ± at a time” and cannot jump exactly to an arbitrary quantity.
- Item names must match the in-game text (fuzzy matching tolerates a little truncation, but when the text changes the caller's key names must be updated accordingly).

## Maintenance Priorities

- When the shop card size/spacing changes, update `CELL_W`, `CELL_H`, `LEFT_RIGHT_DIST`, `BOTTOM_BORDER_Y`, and `SOLD_TEMPLATE_DY`, as well as the template ROIs of `SceneDo_Shop_Detail_Click_*` and `UI_Shop_Sold`.
- The quantity, close-window, paging, sold-out, and currency nodes are all defined in class constants; when they are renamed, prefer overriding them through `attach` (the `*_node` parameters) rather than editing scattered code.
- To add a purchase mode (for example, a quantity cap), extend `_parse_item_spec` / `_resolve_quantity`; the cell-splitting and click logic need no changes.
