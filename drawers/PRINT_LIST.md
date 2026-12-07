# Bethany's drawer: print list

Two complete sets; print **one**:
- `print/`: every divider full height.
- `print_lowered/`: the 14 long interior dividers (the ones running front to back) dip to 14 mm
  off the floor over their middle 40%, for easier reaching in.

The number to print is in each file name (`_x6` = print 6). Parts stand the right way up
(open side down). **84 pieces, 50 mm tall.** About **2.8 kg** of PLA (lowered set about **2.1 kg**).
Assembled frame: **474.4 x 495.4 mm** outside (front = the 35B/28B wall).
Build sheet with every piece labelled: `bethany_build_sheet.pdf`
(`bethany_build_sheet_deeper.pdf` shows what changed for the deeper drawer).

Exported 2026-12-07 from **ModularDrawers - Claude**, branch `claude-deeper`. The BOMs of
*Bethany's Drawer - full layout* and *- layout_lowered* list exactly these pieces.

## Print a fit test first
1 x `BorderCornerConnector`, 1 x `BorderTConnector`, 1 x `TConnector`, 1 x `BorderDivider_028mm`,
1 x `Divider_028mm`. At 50 mm tall, also check the snap and stiffness before the full run.

## Full-height set (`print/`)
| File | Print | Note |
|---|---|---|
| BorderCornerConnector_x4 | 4 |  |
| BorderDivider_028mm_x3 | 3 |  |
| BorderDivider_035mm_x4 | 4 |  |
| BorderDivider_042mm_x6 | 6 |  |
| BorderDivider_049mm_x1 | 1 |  |
| BorderDivider_063mm_x1 | 1 |  |
| BorderDivider_126mm_x1 | 1 |  |
| BorderDivider_203mm_x1 | 1 |  |
| BorderDivider_224mm_x1 | 1 |  |
| BorderDivider_238mm_x1 | 1 |  |
| BorderDivider_259mm_x1 | 1 | front-left wall; longer than 256 mm: **print diagonally** on the bed |
| BorderTConnector_x16 | 16 |  |
| Custom_DoubleT_x1 | 1 | the "TT" spot |
| Custom_Step_x1 | 1 | the "T L T" spot |
| Divider_021mm_x1 | 1 |  |
| Divider_028mm_x3 | 3 |  |
| Divider_035mm_x5 | 5 |  |
| Divider_042mm_x6 | 6 |  |
| Divider_077mm_x1 | 1 |  |
| Divider_189mm_x2 | 2 |  |
| Divider_203mm_BENT_x1 | 1 | the spoon divider (7 mm S-jog) |
| Divider_203mm_x8 | 8 |  |
| Divider_224mm_x2 | 2 |  |
| Divider_238mm_x1 | 1 |  |
| TConnector_x12 | 12 |  |

## Lowered set (`print_lowered/`)
| File | Print | Note |
|---|---|---|
| BorderCornerConnector_x4 | 4 |  |
| BorderDivider_028mm_x3 | 3 |  |
| BorderDivider_035mm_x4 | 4 |  |
| BorderDivider_042mm_x6 | 6 |  |
| BorderDivider_049mm_x1 | 1 |  |
| BorderDivider_063mm_x1 | 1 |  |
| BorderDivider_126mm_x1 | 1 |  |
| BorderDivider_203mm_x1 | 1 |  |
| BorderDivider_224mm_x1 | 1 |  |
| BorderDivider_238mm_x1 | 1 |  |
| BorderDivider_259mm_x1 | 1 | front-left wall; longer than 256 mm: **print diagonally** on the bed |
| BorderTConnector_x16 | 16 |  |
| Custom_DoubleT_x1 | 1 | the "TT" spot |
| Custom_Step_x1 | 1 | the "T L T" spot |
| Divider_021mm_x1 | 1 |  |
| Divider_028mm_x3 | 3 |  |
| Divider_035mm_x5 | 5 |  |
| Divider_042mm_x6 | 6 |  |
| Divider_077mm_x1 | 1 |  |
| LoweredDivider_189mm_x2 | 2 | dips to 14 mm in the middle 40% |
| LoweredDivider_203mm_BENT_x1 | 1 | the spoon divider (7 mm S-jog), dips to 14 mm |
| LoweredDivider_203mm_x8 | 8 | dips to 14 mm in the middle 40% |
| LoweredDivider_224mm_x2 | 2 | dips to 14 mm in the middle 40% |
| LoweredDivider_238mm_x1 | 1 | dips to 14 mm in the middle 40% |
| TConnector_x12 | 12 |  |

## Rebuilding
```
ONSHAPE_WS=<branch or omit for Main> python3 export_print_set.py print              # full-height set
ONSHAPE_WS=<branch or omit for Main> python3 export_print_set.py print_lowered --lowered
python make_build_sheet.py bethany_build_sheet.pdf [--changes]
```
Onshape caps STL exports at roughly 150 a day; the scripts skip files that already exist.

## How the three new pieces were first made (mesh versions, superseded)
- **Bent 196**: the Onshape 196 divider, sliced across its middle 49 mm and each slice slid
  sideways along a smooth S-curve (`make_bent_divider.py`). Both ends, including the plug
  sockets, are untouched (checked: 0.000 mm difference). The steepest part of the jog is 12.6°,
  so the walls there are 2.4 % thinner. Jog size and position are arguments if it needs tuning:
  `--offset 7 --transition 49 --center 0`.
- **Double T**: two of your TConnectors fused end to end, 14 mm apart, stems opposite.
- **Step**: TConnector + CornerConnector + TConnector fused, with a block of connector body
  filling the 7 mm gap (`make_custom_connectors.py`).
  In both, the plugs that would face each other are buried inside the neighbouring body;
  only the four plugs that meet real dividers stick out.

## Rebuilding
```
python3 export_print_set.py print     # all 26 files from the claude-fixes branch (needs the API key)
```
The old mesh scripts (`make_bent_divider.py`, `make_custom_connectors.py`) still work offline as a
fallback; they need `pip install trimesh manifold3d networkx shapely scipy`.

