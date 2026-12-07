# Modular Drawers: how the system works and what's left

Reviewed 2026-11-19 from **ModularDrawers - Claude** (`c1f3594b6f062bbce36ab673`), Main workspace.
Nothing in Onshape was changed.

## The system (what already works)

Dividers are hollow A-frame walls, open at the bottom: **20 mm tall, 12 mm wide at the base, 5 mm rounded top**
(`height`, `width_bottom`, `width_top` in GlobalParams). Connectors are hubs with tapered plugs and a
snap bump; the plugs slide into the open ends of the dividers. "Border" pieces are the same shape cut off
flat on one side to sit against the drawer wall.

| Tab | Part | Use | Configurable |
|---|---|---|---|
| Divider | Divider | Interior wall | `DividerLength` (0–256 mm) |
| BorderDivider | BDDivider | Wall piece against the drawer side | `DividerLength` (0–256 mm) |
| XConnector | XConnector | 4-way interior crossing | no |
| TConnector | TConnector | 3-way interior junction | no |
| CornerConnector | CornerConnector | Interior L | no |
| StraightConnector | StraightConnector | Join two interior dividers in a line (long runs) | no |
| StraightHalfConnector | StraightHalf | Dead-end cap for a divider that stops mid-drawer | no |
| BorderCornerConnector | BDCorner | Drawer corner | no |
| BorderTConnector | BDTConnector | Interior divider meets the wall | no |
| BorderStraightConnector | BDStraightCon | Join two border dividers along a wall | no |

That is a complete set for any rectangular (straight-line) layout.

## Measured geometry (from STL exports)

Every connector is built around a node point:
- Connector body extends **6.99 mm** from the node along each arm; plugs reach 16.33 mm.
- Border pieces' flat back is **2.72 mm** from the divider centerline.

So, drawing the layout as centerlines:
- Outer loop of centerlines sits **2.72 mm inside** the drawer walls.
- **Divider length = node-to-node distance − 13.98 mm** (call it 14).
- A plain wall with only corners: border divider = interior wall length − 19.42 mm − clearance.
- Divider length is capped at 256 mm in the configuration (likely the print bed). Longer runs are
  split with a Straight / BorderStraight connector (which also costs 14 mm).

STL export works through the read-only API key at any `DividerLength`
(the export redirects to `cad-usw2.onshape.com`, which is blocked; re-request the same
`/modelexport?...` path on `cad.onshape.com` instead).

## Problems found

- **Bethany's Drawer is a pile of parts, not a layout**: 4 BDCorner + 14 BDDivider (28/35/42/252 mm),
  1 mate, no T or X connectors. It can't be checked for fit as-is.
- **Bend, Bend2, BendRight, BendRight Copy 1 don't produce a solid** (only a wire curve, or nothing).
  The curved/lowered divider idea is unfinished.
- Bend2's configuration labels don't match their variables (`StraightFactor` is labelled "Bend",
  `RaisedFactor1` "Lower", `Lower1Factor` "Lowered", `Lower2Factor` "Raise").
- GlobalParams `snap_height_factor` and CalculatedParams `bendlength` are blank, yet `snap_radius`
  uses `snap_height_factor`.
- Leftover/empty tabs: `Part Studio 1` (one sketch), `Part Studio 2` (one derive, no part), second
  `Divider` and `Divider2` (just a profile sketch), `Profile_Template`, `Profile2`, `BendRight Copy 1`,
  `TestAssembly`, `Assembly 1`.

## Recommendations

1. **Finish line = straight-line dividers only.** Make a Version now ("V3 – straight system print-ready").
   Move the Bend experiments to a branch; don't let them block the gift.
2. **Design → parts is a calculation, not a new model**: layout → list of nodes (corner, T, X, …) and
   segments → divider length = segment − 14 mm → export each STL at its length. This can be done
   from a dimensioned sketch of the design plus the drawer's inside measurements.
3. **Print a fit test first**: one BDCorner + one short BDDivider + one TConnector + one Divider.
   Check the snap (`gap` 0.15, `gap_top` 0.16) on the actual printer before printing everything.
4. **Leave clearance**: aim ~1–2 mm short per wall so the frame drops in.
5. **Later (the fun part)**: a Feature Studio custom feature that takes a layout sketch and generates
   every piece, or a Bethany's Drawer assembly that's actually mated as a visual check.

## Bethany's drawer: the hand-drawn layout (photos 2026-11-19)

Encoded in `drawers/bethany_layout.py` (run it for the parts list; `drawers/bethany_layout.png` is
the layout drawn back). Every count matches Trevor's tally on the sketch:

- Border: 28B x3, 35B x4, 42B x6, 49B, 63B, 126B, 168B, 196B, 224B, 252B (20 pieces)
- Interior: 21, 28 x3, 35 x4, 42 x6, 56, 77, 154 x2, 168 x3, 196 x8 (7 + the bent one), 224 (30 pieces)
- Connectors: BL x4, BT x16, T x12, plus the special spots below
- Assembled frame outside: **474.4 x 453.4 mm** (south wall x west wall). Nothing over 256 mm,
  so no straight joiners are needed.
- Material: about 820 cm3 of plastic, roughly **1 kg of PLA**.

Three spots the current parts can't build:

1. **"196 L?" bent divider** (from the 35B/42B border-T on the south wall): jogs 7 mm over its length.
   The Bend studios don't make a solid yet. Straightening it costs nothing: move that border T
   7 mm (swap the 35B and 42B on the south wall, or the 42 and 35 in the row above). Same parts list.
2. **"TT"** (where the 224 from the north wall meets the 196 from the south wall): two Ts 14 mm
   apart, so the divider between them would be 0 mm. Fix: one custom "double T" = two TConnectors
   fused end to end (a 10-minute Part Studio: derive TConnector twice, rotate one 180°, move 14 mm,
   union). Or move the 224 over 14 mm so it becomes a standard X (north wall 49B/28B -> 35B/42B,
   east-side 28 -> 42).
3. **"T L T" step** (end of the 21, under the two 154s): the lines are 21 mm apart one way and
   14 mm the other, leaving 0 mm and 7 mm gaps; dividers need at least ~19 mm (plugs go 9.3 mm in
   each end). Fix: one custom "step" connector (both Ts plus a short solid bar between them), or
   rework that corner of the layout.

### Decisions (Trevor, 2026-11-19)
- The bend stays: large spoons go on each side of it. Built as `Divider_196mm_BENT_x1`
  (7 mm S-jog over the middle 49 mm).
- TT and the step: custom fused connectors (`Custom_DoubleT`, `Custom_Step`).
- Drawer measured, frame fits. 20 mm height is right. The wavy line was just freehand.
- Full print set: `drawers/print/`, list in `drawers/PRINT_LIST.md`.

### Why the Bend tabs never made a part
- **Bend**: the rollback bar sits at feature 16 of 41, so the lofts never run.
- **Bend2**: its final Loft fails, leaving only a curve. Lofting through 7-9 section sketches is fragile.

### Doing the bend natively in Onshape (later, so the master lives in Onshape)
1. New Part Studio "BentDivider", configuration inputs DividerLength, JogOffset (7 mm), JogLength (49 mm).
2. Sketch the centreline on Top: straight line, two tangent arcs forming the S, straight line.
   Arc radius = (JogLength² + JogOffset²) / (4 x JogOffset), which is 87.5 mm for 49/7. Keep the
   straight ends at least 10 mm so the plug sockets are straight.
3. Sweep the divider profile (from the Profile tab) along that path.
4. Cut the sockets exactly like the Divider tab: derive MaleConnector at each end, Move face by
   `gap_top`, Boolean subtract with offset `gap`.
The custom connectors are just Derive (TConnector x2, or T + Corner + T) + Transform + Boolean union.

## Needed from Trevor (answered 2026-11-19, kept for reference)

- Pictures of the design, with compartment sizes (or which ones are equal).
- Drawer **inside** width, depth and height (dividers are 20 mm tall; is that right for this drawer?).
- Printer and bed size.
- Any curved or lowered dividers in her design?

## In Onshape: branch `claude-fixes` (2026-11-20)

Trevor gave a read+write key (no delete). Version **"Before Claude edits"** (`1506cc77d0bcc2af5bb77e0f`)
snapshots Main; branch **claude-fixes** (`6dcc85354eb72817400f9cdc`) was made from it. Main is untouched.

New tabs:
| Tab | What |
|---|---|
| Drawer Features (`58af070e0f8fa80c5afd624e`) | FeatureScript: *S-bend divider*, *Place body*, *Name by length*. Source: `drawers/featurescript/drawer_features.fs` |
| BentDivider (`1fa7ccd71f83e697f9a02a0e`) | Derive Divider at `#DividerLength` + S-bend. Config: DividerLength 196, JogOffset 7, JogLength 49, JogCenter 0 |
| DoubleTConnector (`1b210cf58b1f393817727634`) | Two TConnectors fused, 14 mm apart |
| StepConnector (`3e814082c43d9d01d0c8205f`) | T + Corner + T + 11 mm of StraightConnector body, fused |
| Bethany's Drawer - full layout (`d443a2aa4b2739f515fb9cea`) | All 84 pieces placed; its BOM is the print list |
| UNUSED - delete me (`ff38775265297f884e35f017`) | Failed first try at the double T; key can't delete it |

Changed tabs (one feature added at the end of each):
- Divider, BorderDivider: *Name by length* (part Description = "Divider 42 mm" etc.)
- BorderTConnector: *Fuse into one part* (was two solids: BDTConnector + StraightHalf)

Checks: the bent divider's ends match the straight Divider exactly; volumes of the double T (7.39 cm3)
and step (10.72 cm3) match the mesh versions; the assembly is 474.44 x 453.44 x 20 mm; BOM = 84 pieces,
matching the tally. How-to for Trevor: `drawers/HOWTO_ONSHAPE.md`.

## Lowered middle: built 2026-11-20 (was parked)
Trevor's old Bend tab had a "Lowered" option (dip the divider's height for easier reach). Not built;
Trevor is moving ahead without it and may revisit. Plan if we do: a separate "Lower" custom feature
in Drawer Features, run after the S-bend: split out the low stretch, scale it in Z only, loft short
ramps back to full height (two same-shape sections, so the loft is reliable). Works on bent or straight
dividers and can overlap the bend; must stay ~10 mm clear of the plug sockets. At 20 mm tall there's
only ~6-8 mm to take off, so print a test piece first.

Built on claude-fixes: FeatureScript *Lower middle* (split at 4 planes, sink the middle, extrude the
end cross-sections down a slope as ramps, fuse, trim below the floor). Tabs **LoweredDivider**
(`c1f1572e606b46cb67d4e318`, config DividerLength / LowerDrop 6 mm / LowFraction 0.4 / RampFraction 0.1)
and **LoweredBentDivider** (`320b7d41515cdca3c53e698f`), assembly **Bethany's Drawer - layout_lowered**
(`8e9ea99c9e62ead6e63a9281`): 14 lowered pieces (Trevor: not the short 56). Socket ends checked
identical to the straight Divider. Trevor merged claude-fixes into Main once mid-build; a second
merge is needed for the lowered assembly's contents.

## Snap fix (2026-12-05)
Trevor spotted that the interior dividers and connectors had no snap (the little pin on the plug and
the matching notch in the divider socket); border pieces had it. Cause: in **FittingSketchMale** the
rollback bar sat at feature 4 of 6, so its *Snap* sketch and *Extrude 1* never ran (Onshape still
reports them OK). Fixed on claude-fixes by moving the rollback bar to the end. Nothing else changed.
- Everything interior derives from FittingSketchMale, so it all picked it up: Divider (and Bent,
  Lowered, Lowered bent), Corner/T/X/Straight/StraightHalf connectors, the inward stem of the border
  T, DoubleT and Step. Each plug gained 15 mm3 (the pin, dia 5.6 mm, 3.5 mm up, 3.6 mm long); each
  interior divider lost 31 mm3 (two notches). Border dividers and corners unchanged.
- Both print sets re-exported (20 files); sizes unchanged, volumes moved by exactly those amounts.

## Height 20 -> 50 mm (2026-12-07)
Trevor merged claude-fixes, saved version "Bethany's dividers - as printed" and cleaned up tabs.
For the height change: version **"20 mm, before height change"** (`72f02d39667e2a5b0fd173d3`) of Main,
branch **claude-50mm** (`0c294603909894dab15e1888`) from it. Changes on that branch:
- GlobalParams `height` 20 mm -> 50 mm. Everything regenerates, no errors; all parts 50 mm tall
  (border pieces 50.04), widths/lengths unchanged. Plug pins scale with height (snap_height = 20%
  of height_linear).
- GlobalParams `snap_height_factor` blank -> `0` (the API refuses to save a blank expression; it
  already behaved as 0, snap sizes unchanged).
- LoweredDivider / LoweredBentDivider: **LowerDrop** 6 -> 36 mm (max 45) so the dip stays at 14 mm off
  the floor, like the 20 mm version. Dip level = height - LowerDrop. Ramps are now ~60 deg; raise
  RampFraction (max ~0.2 for the 154s) for gentler slopes. Base narrows to ~7 mm in the dip.
- Print sets re-exported from claude-50mm (export_print_set.py now takes ONSHAPE_WS, default Main):
  ~2.6 kg PLA full height, ~2.0 kg lowered. 20 mm STLs are in git history.
- Found 3 parts dragged out of place in both Main and the branch (SE border corner 13 mm off in the
  full layout; in layout_lowered the SE corner 0.1 mm and the T above the bent divider 25.7 mm off,
  which showed as a bare plug at 50 mm). Moved back on claude-50mm and locked both assemblies with a
  Group ("Lock layout (Claude)"); every part checked to 0.0000 mm of the plan. Suppress the Group to
  move individual parts on purpose.

## Deeper drawer (2026-12-07)
Trevor restored Main to the merge (Onshape: left-click the history entry, then choose Restore in
the window; there's no right-click Restore). Drawer measured ~1 5/8" deeper; changes kept on the
7 mm grid, front = 35B/28B wall: front rows +7 (right side +28), back rows +35 (right side +14),
both sides +42 in total. Version **"50 mm, before deeper drawer"** (`cdcc78a2d7c82bf33251279d`),
branch **claude-deeper** (`c8caf0a823926977516dc8dd`):
- bethany_layout.py: rows are named levels; `LEVELS["original"]` / `LEVELS["deeper"]`, VERSION = deeper.
- BorderDivider DividerLength max 256 -> 260 (259B front-left wall; print diagonally).
- BentDivider default 196 -> 203; LoweredBentDivider expressions 196 mm -> 203 mm.
- Both assemblies updated in place (update_assembly_layout.py): 18 instances re-inserted at new
  lengths, 47 moved, 19 unchanged; lock Group rebuilt. Checked: 84/84, 0.0000 mm, BOM matches,
  474.44 x 495.44 x 50.04 mm.
- 19 lengths changed: 196->203 (x5 + bent), 196->224 (x2), 168->203 (x3), 154->189 (x2), 224->238,
  56->35, walls 252B->259B, 168B->203B, 196B->224B, 224B->238B.
- Print sets re-exported (lowered set: 20 shared files copied, 5 exported). ~2.8 / 2.1 kg PLA.
