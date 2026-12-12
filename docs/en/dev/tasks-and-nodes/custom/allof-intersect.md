---
title: AllOfIntersect
---

::: warning AI Translation Notice
This document was translated using AI. Please refer to the Chinese documentation for the definitive version.
:::

# AllOfIntersect

Custom Recognition: `Common_AllOfIntersect`

File: `agent/custom/recognition/common.py`

## Feature Overview

Extracts the parts that several recognitions hit “at the same time” and picks one of them in order.

The framework's built-in `And` can output only **one** box (`box_index` selects which child recognition's box is used), and cannot express “first filter out some hits by condition, then take the topmost one”. `Common_AllOfIntersect` is essentially an `And` that **can list all intersection candidates**:

1. Execute each child recognition in `all_of` order and get **all** of its hit boxes (`all_results`);
2. Use the hit boxes of the **first child recognition** as candidates;
3. A candidate box counts as a “simultaneous hit” only if it overlaps some result box of every other child recognition (intersection area as a share of the candidate box area ≥ `min_overlap`);
4. Sort the passing candidates by `order_by`, take the one at `index`, and return that candidate's box from the child recognition specified by `box_from`.

Execution of the child recognitions is delegated entirely to MaaFramework: an inline definition is wrapped into a temporary node and passed to `run_recognition`, and the framework performs parameter parsing, default completion, threshold and connected-component checks, and debug image output; the recognizer itself only does “collect boxes → intersect → sort”.

## Quick Usage

```jsonc
{
    "MyNode": {
        "recognition": {
            "type": "Custom",
            "param": {
                "custom_recognition": "Common_AllOfIntersect",
                "custom_recognition_param": {
                    "all_of": [
                        {
                            "type": "TemplateMatch",
                            "param": {
                                "template": "UI/Friend/sendgift.png",
                                "roi": [970, 110, 125, 595],
                                "green_mask": true
                            }
                        },
                        {
                            "type": "ColorMatch",
                            "param": {
                                "roi": [970, 110, 125, 595],
                                "lower": [235, 235, 80],
                                "upper": [255, 255, 115],
                                "connected": true,
                                "count": 600
                            }
                        }
                    ],
                    "order_by": "Vertical",
                    "index": 0
                }
            }
        }
    }
}
```

Each item of `all_of` can also be an **existing node name**, which reuses that node's recognition parameters directly:

```jsonc
"all_of": ["UI_Friend_SendGift", "UI_Friend_SendGift_Gold"]
```

### Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `all_of` | Required (≥2 items) | Child recognition list. `string` = an existing pipeline node name; `object` = an inline `{type, param}` definition, and the node body `{recognition: {...}}` can also be written directly |
| `order_by` | `Vertical` | Candidate ordering: `Vertical` (topmost first, then left to right at the same height) / `Horizontal` / `Area` (largest area first) / `Random`. It applies to the box specified by `box_from` |
| `index` | `0` | Which candidate to take; negative values are supported (`-1` is the last one), and an out-of-range index counts as no hit |
| `box_from` | `0` | Which child recognition's box to return. Defaults to `0`, i.e. the candidate box itself (usually the template box); set it to `1` to see the color block |
| `min_overlap` | `0` | Minimum ratio of the intersection area to the candidate box area. `0` means any overlap is enough |

Child recognition parameters may include only the fields of interest; the rest take the framework defaults (equivalent to omitting fields in a pipeline). `order_by` / `index` written by a child recognition itself do not take part — this recognizer uses all results.

### Returned detail

| Field | Description |
| --- | --- |
| `candidates` | All candidates that passed filtering, already sorted; each element is a list of boxes in `all_of` order |
| `index` | The selected index |
| `order_by` | The ordering actually used |

## Comparison with `And`

| Scenario | `And` | `Common_AllOfIntersect` |
| --- | --- | --- |
| Deciding “both conditions hit” | ✅ Supported | ✅ Supported (a non-empty intersection is a hit) |
| The conditions hit but the **pairing relationship** differs (the template hits 5 rows while the color hits only row 3) | ❌ Can only give one box, easily picking row 1 | ✅ Keeps only candidates overlapping the color block, taking the topmost by default |
| Taking the “topmost / largest area / Nth” intersection | ❌ No sorting or indexing | ✅ `order_by` + `index` |
| Needing all hit boxes of a child recognition | ❌ Only the child recognition's `detail` | ✅ All listed in `candidates` |

## Notes

- “Area-based” child recognitions such as `ColorMatch` usually need `connected: true`: otherwise the whole ROI is treated as one result, any template box overlaps it, and the intersection degenerates into “everything passes”.
- The candidate source is always the **first** child recognition; swapping the order changes the candidate set and the structure of `candidates`.
- An inline definition generates a temporary node (named like `__Common_AllOfIntersect_sub<node name>_<index>`), which only takes effect in the current task context; to avoid temporary nodes entirely and observe recognition boxes individually in a debugger, write the child recognition as a regular pipeline node and reference it by node name.
- In the binding layer, the `box` of a child recognition's `all_results` may be a `Rect` or `[x, y, w, h]`; this recognizer handles both.
