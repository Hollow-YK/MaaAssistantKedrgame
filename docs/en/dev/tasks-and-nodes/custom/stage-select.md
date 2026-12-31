---
title: Stage Select (通用选关)
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# Stage Select (通用选关)

<Badge text="Work in Progress" type="warning" />

Custom Action: `Stage_Select`

File: `agent/custom/action/stage_select.py`

Data table: `assets/resource/stage/map.json`

Schema: `tools/schema/stage_map.schema.json`

## Feature Overview

Automatically locates and clicks the target stage on a stage-selection map.

Stage-selection maps have different shapes depending on the game mode (the main story is organized by chapter, resource collection by area, and so on), and the on-screen arrangement of stages differs as well.
`Stage_Select` does not assume any pattern in code; instead, the stage order of each map is recorded in `map.json`, and at runtime it converges screen by screen as follows: “if the target is to the left of the visible stages, swipe back; in all other cases swipe forward”, until the target stage appears in view, and then clicks it.

Difference from a Pipeline implementation: a pipeline needs one template-matching node per stage and manual control of the number of swipes through `Swipe2next`'s `max_hit`; `Stage_Select` only needs one more stage name in `map.json`.

## Quick Usage

Call it from a pipeline:

```jsonc
{
    "MyStage_Select": {
        "action": {
            "type": "Custom",
            "param": {
                "custom_action": "Stage_Select",
                "custom_action_param": {
                    "field": "MaterialQuests_2",
                    "stage": "2-3"
                }
            }
        }
    }
}
```

Before the call, the node must have completed navigation and be on the stage-selection map screen of the corresponding game mode.

### Parameters

`field` and `stage` are required, and the remaining parameters may be omitted (when omitted, the value in `custom_action_param` is used first, then the configuration of that field in `map.json`, and finally the class-level default).

| Parameter | Default | Description |
| --- | --- | --- |
| `field` | Required | Stage-selection map name; must be a top-level key in `map.json` |
| `stage` | Required | Target stage; must be in the `stage` order of that field |
| `roi` | `[0, 200, 1280, 400]` | OCR region of the stage-selection map |
| `swipe_begin` | `SceneDo_Swipe_Stage_Swipe2begin` | Pipeline node name for the leftward (backward) swipe |
| `swipe_next` | `SceneDo_Swipe_Stage_Swipe2next` | Pipeline node name for the rightward (forward) swipe |
| `load_wait` | `5` | Seconds to wait after entering the stage-selection screen |
| `max_swipes` | `50` | Maximum number of swipes (safety limit) |
| `swipe_wait` | `3` | Upper limit in seconds for waiting until the map settles after each swipe |
| `verify` | `true` | Whether to OCR-verify the entered stage after clicking |
| `verify_roi` | `[130, 25, 290, 70]` | OCR region of the stage title used for verification |
| `verify_wait` | `3` | Seconds to wait for the stage details to load after clicking |

## Data Table Format

The top-level keys of `map.json` are the `field` names, and each value describes that map's stage layout and swipe parameters.
The file supports JSONC comments (`//` and `/* */`), can annotate groups with `region`, and comments do not affect loading.

```jsonc
{
    "MaterialQuests_2": {
        "desc": "资源收集-作战体能训练",
        "stage": [
            "2-1",
            "2-2",
            "2-3",
            "2-4",
            "2-5"
        ]
    }
}
```

| Field | Description |
| --- | --- |
| `desc` | (Optional) Map description, used only for log readability |
| `stage` | **Required**, the stage order on the map from left to right, such as `["1-1", "1-2"]` |
| `roi` | (Optional) OCR region of the stage-selection map, default `[0, 200, 1280, 400]` |
| `swipe_begin` | (Optional) Pipeline node name for the leftward (backward) swipe |
| `swipe_next` | (Optional) Pipeline node name for the rightward (forward) swipe |
| `load_wait` | (Optional) Seconds to wait after entering the stage-selection screen, default `5` |
| `max_swipes` | (Optional) Maximum number of swipes (safety limit), default `50` |
| `swipe_wait` | (Optional) Upper limit in seconds for waiting until the map settles after each swipe, default `3` |
| `verify` | (Optional) Whether to verify the entered stage after clicking, default `true` |
| `verify_roi` | (Optional) OCR region of the stage title used for verification |
| `verify_wait` | (Optional) Seconds to wait for the stage details to load after clicking, default `3` |

The top-level keys are the field names (starting with a letter or an underscore); notes at the top of the file are written directly as JSONC comments.

## Workflow

```mermaid
flowchart TD
    A[Read map.json and get the stage order of the field] --> B[Convert to the target stage index]
    B --> C[Wait load_wait seconds]
    C --> D[OCR the current view and parse the visible stages]
    D --> E{Is the target a visible stage?}
    E -->|Yes| F[Click the stage center]
    F --> G{verify check}
    G -->|success| H[Return success]
    G -->|mismatch / failed| I[Click the close button, return to the map, and rescan]
    I --> D
    E -->|No| J[Decide the swipe direction from the target index and the visible indices]
    J --> L{Is the view identical to the previous screen?}
    L -->|Yes| M{Reached the limit of consecutive no-change views?}
    M -->|Yes| N[Consider the boundary reached and return failure]
    M -->|No| O[Try the opposite direction instead]
    O --> K
    L -->|No| K[Perform the swipe and poll until the map settles]
    K --> D
```

Direction rules:

- Target index **less than** the smallest visible stage index → swipe back (`swipe_begin`)
- All other cases (the target is on the right, or the target index falls inside the visible range but was not recognized) → swipe forward (`swipe_next`)
- No stage of this map recognized on the current screen → keep the previous direction and retry

## Semantics

- **Only stages of this map count**: the raw OCR text is first parsed into a stage identifier, which must then exist in the current field's `stage`.
  Stages of adjacent stage-selection maps are ignored even when recognized, so they do not interfere with the direction decision.
- **Sorted by x coordinate**: multiple stages recognized on the same screen are sorted left to right by the center x of their OCR boxes, which determines the “leftmost/rightmost visible stage”.
- **Not compared as strings**: the raw OCR text is post-processed into a `StageKey` (chapter number + stage number + EX flag) before comparison,
  instead of “stripping symbols, uppercasing, and comparing strings”. Therefore `EX 2 - 1`, `ex2-1`, and `第2-1关` (Stage 2-1) all parse into the same
  `StageKey(2, 1, ex=True)`, and `1-1` is not mistaken for the same stage as `1-11` (field equality rather than substring containment).
- **Verification tolerates a missing EX prefix**: during the `verify` comparison, if the target is `EX2-1`, an OCR result of `2-1` is also accepted.
- **Swipe nodes are data-driven**: different maps may use different swipe nodes, so the node names are written in `map.json` rather than hard-coded.
- **Adaptive wait for swipe settling**: after a swipe it does not sleep for a fixed time but polls recognition until “the visible stages and their positions are identical twice in a row”
  (positions are quantized to 8 pixels to absorb OCR jitter), waiting at most `swipe_wait` seconds. A fixed duration does not work on real devices —
  the inertia animation length is uncertain, so a wait that is too short OCRs an intermediate frame and one that is too long wastes time. When no stage can be recognized, the view is **not** considered settled
  (it cannot distinguish “still animating” from “already swiped off the map”), and blind swiping takes over.
- **Boundary detection looks only at the view, not at the direction**: if after a swipe the set of visible stages is exactly the same as the previous screen, that direction has reached the boundary,
  and the opposite direction is tried once; after `MAX_UNCHANGED_VIEWS` consecutive no-change views the boundary is considered reached and the run fails. The key deliberately excludes the direction —
  the direction is changed by “try the opposite direction”, so if the direction were part of the key, a flip would always differ from the previous screen and the counter would be reset again and again
  (making this fallback useless and relying only on `MAX_SAME_VIEW`, with the direction jumping back and forth meaninglessly at both ends).

## Fault Tolerance and Fallbacks

Any place in the stage-selection loop that gets stuck must be able to exit, so multiple limits are set:

| Fallback | Threshold | Result on trigger |
| --- | --- | --- |
| Repeated clicks at the same position | Above `MAX_CLICK_ATTEMPTS` (3) | The target stage is never entered after clicking → return failure |
| The same screen recurring | Above `MAX_SAME_VIEW` (4) | Suspected bouncing between two points → return failure |
| No change in the view after a swipe | `MAX_UNCHANGED_VIEWS` (2) consecutive times | Reached the map boundary and still cannot find it → return failure |
| No stages scanned for a run after the map was recognized | Above `MAX_BLIND_SCANS` (6) | Suspected to have swiped off the map → return failure |
| Total swipes | Above `max_swipes` (50) | Limit reached → return failure |

Distinguishing “screen not ready” from “blind swiping”: when no stage can be scanned right at the start, it may keep trying up to `max_swipes` (the screen may still be loading),
while only after **the map has been recognized successfully once** does a run of failed scans fail early as having swiped off the map.

Handling of the verification branches:

- `success`: entered the target stage → return success
- `mismatch`: entered another stage → click `UI_Combat_StageDetails_Close_Button` to close the details, then rescan the map
- `failed`: the stage name was not recognized (it may still be loading) → likewise close the details and rescan

If verification is confirmed unnecessary (for example, a later pipeline confirms the state itself), set `verify` to `false` to return success immediately after the click.

## Schema Validation

`tools/schema/stage_map.schema.json` describes the valid structure of the data table (for example, `stage` is required, stage names must look like
`1-1` / `EX2-2`, and `roi` consists of 4 integers). It is registered in `.vscode/settings.json`, so VS Code validates in real time
and offers completion while editing.

::: tip
`stage_map.schema.json` lives in `tools/schema/` rather than the resource directory, because `assets/resource/**` is copied wholesale into the
installation package by `tools/install.py`, while the schema is used only by editors during development and is not needed at runtime.
`map.json` must stay in `assets/resource/stage/` (the agent needs to read it at runtime).
:::

::: tip
`assets/resource/stage/` is not a `pipeline/` directory, so MaaFramework does not parse it as a pipeline;
therefore custom structures such as the stage order in `map.json` do not cause resource loading errors.
:::

## Difference from `Activity_Stage_Select`

The project has two stage-selection customs for different scenarios:

| | `Stage_Select` | `Activity_Stage_Select` |
| --- | --- | --- |
| File | `agent/custom/action/stage_select.py` | `agent/custom/action/activity/stage_select.py` |
| Positioning basis | Stage order in `map.json` | EP (chapter) number in the stage name |
| Applicable scenario | General stage-selection maps | Activity stage maps |
| Behavior after clicking | Configurable verification, plus closing the details and searching again | Fixed verification, and handles the “challenge attempts exhausted” branch |

`Activity_Stage_Select` relies on the rule that stage names look like `EX2-1` → EP2, swiping to the beginning of the target EP and then searching screen by screen;
`Stage_Select` makes no such assumption, so maps with irregular stage layouts should use the latter.
