---
title: SceneJump
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# SceneJump

<Badge text="Work in Progress" type="warning" />

Custom Action: `SceneJump`

File: `agent/custom/action/scene_jump.py`

Data table: `agent/custom/action/scene_jump_map.json`

Schema: `agent/custom/action/scene_jump_map.schema.json`

## Feature Overview

Automatically navigates from any screen to a target screen.

Based on the data in `scene_jump_map.json`, it determines the current scene automatically, plans the shortest path with Dijkstra, and reaches the target scene through multiple “single-step jumps”.

Compared with a Pipeline implementation: easier to maintain, and in theory more performant.

## Quick Usage

Call it from a pipeline:

```jsonc
{
    "MyJump": {
        "action": {
            "type": "Custom",
            "param": {
                "custom_action": "SceneJump",
                "custom_action_param": {
                    "target": "Combat_SkillMaterial"
                }
            }
        }
    }
}
```

`custom_action_param` also accepts the target scene name written directly as a string:

```jsonc
"custom_action_param": "Combat_SkillMaterial"
```

### Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `target` | Required | Target scene name (must be defined in `scenes`) |
| `max_attempts` | 3 | Number of jump retries within a single edge |
| `settle_interval` | 1.0 | Polling detection interval (seconds) |
| `retry_interval` | 10 | Retry interval (seconds) when the screen is still on `from` after a jump |
| `wait_timeout` | 300 | Maximum wait (seconds) for an unknown screen / no path / waiting for a natural transition; timeout is treated as failure |
| `max_total_edges` | 30 | Maximum number of jump edges executed in the whole flow (loop protection) |
| `strict` | false | When true, an unexpected scene that is not recorded fails the run immediately |

## Data Table Format

`scene_jump_map.json` consists of two parts: `scenes` (scene definitions) and `edges` (jump relationships).
The file supports JSONC comments (`//` and `/* */`); comments do not affect loading, validation, or the extension features, and make it convenient to annotate groups by `region`.

### scenes

```jsonc
{
    "scenes": {
        "Activity_1": { "desc": "活动1（抽象分组，仅作 parent）" },
        "MainMenu": { "desc": "主界面", "detect": "Status_In_MainMenu" },
        "Combat": { "desc": "出击界面", "detect": "Status_In_Combat" },
        "Combat_SkillMaterial": {
            "desc": "出击-技能演练",
            "detect": "UI_Combat_SkillMaterial_Tab_selected",
            "parent": "Combat" // Multiple parents can be written as an array, e.g. ["Combat", "Activity_1"]
        }
    }
}
```

| Field | Description |
| --- | --- |
| `desc` | Scene description, used in logs and for extension hover |
| `detect` | (Optional) Recognition condition used to identify the scene; **omitting it means the scene is an abstract scene used only as a `parent`**, which is not recognized directly and does not require a corresponding pipeline node. Both the string form and the combined form are supported; see below |
| `parent` | (Optional) Parent scene name; can be **a single scene name or an array of scene names** (multiple parents). It means “being in a child scene counts as being in the parent scene”; during planning, a child scene may use the outgoing edges of all parent scenes (along the `parent` chain) |

#### The Two Forms of detect

**Form 1: a single node name string**

```jsonc
"detect": "UI_Shop_VipShop"
```

A hit on that node means the screen is in this scene.

**Form 2: combined recognition (And / Or)**

```jsonc
"detect": {
    "type": "And",
    "all_of": [
        "UI_Shop_VipShop",
        "UI_Shop_OCRSelected_1"
    ]
}
```

```jsonc
"detect": {
    "type": "Or",
    "any_of": [
        "UI_Shop_VipShop",
        "UI_Shop_Shop"
    ]
}
```

| type | Field | Semantics |
| --- | --- | --- |
| `And` | `all_of` | The screen is in this scene only if all child nodes hit |
| `Or` | `any_of` | The screen is in this scene if any child node hits |

The combined form is used to distinguish multiple child scenes that **share the same parent screen node**. For example, the shop sub-pages all live on the same `UI_Shop_VipShop` screen and are told apart by tab OCR:

```jsonc
"Shop":        { "desc": "常驻商店", "detect": "UI_Shop_VipShop" },
"Shop_Shop_1": { "desc": "推荐商店", "detect": { "type": "And", "all_of": ["UI_Shop_VipShop", "UI_Shop_OCRSelected_1"] } },
"Shop_Shop_2": { "desc": "兑换商店", "detect": { "type": "And", "all_of": ["UI_Shop_VipShop", "UI_Shop_OCRSelected_2"] } }
```

The field names match the pipeline's `And`/`Or` (`And` uses `all_of`, `Or` uses `any_of`);
list elements **only support node name strings** (inline recognition objects, `box_index`, and `sub_name` are not supported).

> **Recognition performance**: within one detection cycle (one screenshot), each pipeline node is recognized at most once; the combined form also preserves short-circuiting (`And` stops at the first false, `Or` stops at the first true). So in the example above, `UI_Shop_VipShop` is recognized only once; if it does not hit, `Shop_Shop_*` short-circuits immediately and their own OCR nodes are not recognized. During a full scan, 34 references can drop to 29 recognitions.

### edges

```jsonc
{
    "edges": [
        {
            "from": "MainMenu",
            "to": "Combat_SkillMaterial",
            "cost": 10,
            "jump": ["AnySceneEnter_Combat_SkillMaterial"],
            "via": ["Loading_Screen", "Combat"]
        },
        {
            "from": "StartGame",
            "to": ["MainMenu", "DailyAward"],
            "cost": 1,
            "jump": ["StartGame_ClickStart"]
        }
    ]
}
```

| Field | Description |
| --- | --- |
| `from` | Current scene name (must exist in `scenes`) |
| `to` | Target scene name, **or a list of scene names** (after the operation there is a chance of entering any of them) |
| `cost` | Cost of this single-step jump (default 1; smaller is preferred) |
| `jump` | Pipeline node names to execute for the single-step jump (multiple allowed, executed in order); **may be empty `[]`**, meaning no operation is needed and a natural transition is awaited. When executed, **only the node itself runs and its `next` chain is ignored**, so subsequent nodes are not cascaded |
| `via` | Intermediate scenes that “may be passed through” during the jump (**passing through is not guaranteed**; they may be skipped) |

## Semantics

- **Path planning**: when multiple paths exist between two scenes, Dijkstra finds the path with the “lowest total cost” (path cost = the sum of each edge's `cost`) rather than the fewest steps.
- **Multiple candidate `to`**: after executing the jump there is a chance of landing on any candidate; when landing on a non-target candidate, planning continues from that candidate for the next step.
- **Empty `jump`**: means the `from` scene needs no operation; after waiting, the `to` scene will naturally be entered at some point.
- **`jump` ignores the `next` chain**: executing a jump node performs only that node itself (recognition + action) and does not follow its `next` chain.
  For example, using `Award_DailyAward_Click:Get` as a jump does not additionally execute the monthly-card check / return-to-main-screen nodes in its `next`; after the click, SceneJump re-recognizes the scene and decides according to `to`.
- **Abstract scenes without `detect`**: abstract groups used only as a `parent` (such as `Activity_1`) do not participate in recognition;
  they can be referenced by `parent` and can also be targets (child scenes satisfy them through the `parent` chain).
- **Combined `detect`**: `{"type":"And","all_of":[...]}` requires all hits, while `{"type":"Or","any_of":[...]}`
  requires any hit; used to distinguish multiple child scenes that share the same parent screen node. List elements only support node names.
- **Recognition performance**: within one detection cycle each node is recognized at most once (node-level cache), and the combined form preserves short-circuiting,
  so shared nodes are not recognized repeatedly and, on failure, subsequent combined scenes short-circuit immediately.
- **`parent` outgoing edge inheritance**: being in a child scene allows using the outgoing edges of its parent scenes (along the `parent` chain). For example,
  `MainMenu → Combat_MainStory` (child scene), then use `Combat`'s outgoing edges to reach `Combat_SkillMaterial`.
- **Multiple `parent`**: `parent` can be written as an array (such as `["Combat", "Activity_1"]`), in which case the child scene is considered to be in
  all parent scenes at once; both the “is the target reached” check and the available outgoing edges take the union of all parent scenes (each parent may in turn have its own `parent`,
  and diamond structures are allowed; cycles in the parent chain are de-duplicated automatically and do not loop forever).
- **Multiple starting scene selection**: several scenes may satisfy recognition at the same time (such as the Combat page and its child tabs); all of them can be starting points,
  and the one with the “lowest total cost to the target” is chosen automatically.

## Fault Tolerance

- When the screen is unknown, or the current scene has no path to the target, it waits for the scene to change by itself, up to `wait_timeout` seconds; timeout is treated as failure.
- Clicks/events may be lost because of game bugs: if the screen is still on `from` after executing a jump, it waits `retry_interval` seconds and retries the jump
  (up to `max_attempts` times).

## Schema Validation

`scene_jump_map.schema.json` describes the valid structure of the data table (for example, `to` accepts a string or a list, `jump` may be empty,
and `detect` accepts a string or an And/Or combination). It is registered in `.vscode/settings.json`, so VS Code validates in real time and offers completion while editing.

## Validation Tool

`tools/validate_scene_map.py` performs cross-file consistency validation: it resolves every node reference in `scene_jump_map.json`
(scene references → `scenes` definitions, node references → pipeline definitions) to the corresponding definition and surfaces misspelled or nonexistent node names.

```bash
python tools/validate_scene_map.py          # Output every resolved reference + validation
python tools/validate_scene_map.py --quiet  # Only errors (suitable for CI)
```

## VS Code Extension

The workspace extension `.vscode/extensions/maak-scene-jump/` provides the following for `scene_jump_map.json`: go to definition
(Ctrl+Click / F12), hover, find references, documentation links, and node name completion. See the `README.md` bundled with the extension for details.
