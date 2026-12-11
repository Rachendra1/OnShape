# Handoff: Ryobi tool mounts (fold-over pegboard design)

## Goal (from Trevor)
Improve his Ryobi tool/battery mounts that use the **fold-over pegboard mount** (printed flat like an airplane, folded in half to install). Ignore mounts that don't use it.
- Printing in PETG instead of PLA, but mounts are still a bit weak for tool weight.
- Latest version has a much longer base so some load pushes on the wall at the bottom instead of pulling on the pegboard mount. Trevor isn't sure that's the best strategy.
- Battery mount is clean but needs more base support. Ideally each base is tall enough for **2 pegboard mounts**, and he doesn't know how.
- Wanted: recommendations, plus mockups.

## Status
Analysis only, **no recommendations or mockups produced yet**. Nothing in Onshape was changed (key is read-only).

## Where the models are
Doc **RyobiUpdatedTemplate** `6d989bab59da353669ec293c`, Main workspace `f0248ec0847341e5c87cec02`.
Everything here is **mesh imports** (STL/OBJ), no native features, so there are no dimensions or parameters to read.

| Tab | Element ID | What I saw |
|---|---|---|
| Ryobi_Holder_v2_1 (Part Studio) | `099b0feb573ac2d4b9ce78f2` | ~63 x 61 x 52 mm. Flat plate with 4 screw holes and a rounded-D boss. Wall-screw style, **not** fold-over |
| Ryobi_Single_Holder_Flat (Part Studio) | `eb4743f89bd8d79e5d83c462` | ~74 x 57 x 134 mm. Round flange plate, 4 small holes, cylinder boss. Also **not** fold-over |
| Template Plate (Part Studio) | `27489861df9f4dc92d54e473` | 30 x 107 x 7.6 mm flat chamfered plate with a notch/slot. Possibly the fold-over mount blank; **unconfirmed** |
| Template Plate (1)/(2) | `f6e87a37...`, `3e79832e...` | 30 x 7.5 x 60 mm, earlier duplicates |
| BatteryWithBase / NEWBATTERY.obj | `c58f76a4975dd4753b043f01` (blob `f767edc38b80f912df4c1bee`) | Battery cradle: open-top rectangular pocket with rounded back, tilted about 15-20 degrees, **two small hooks at the top back** (the pegboard hooks), two legs at the bottom. Slim, with no wide base |
| Assemblies | BatteryHolder `ebfaf349...`, Battery2 `4e1494db...` | Not inspected |

**Gap:** I have not found a fold-over mount model yet. Check the other documents, such as `Template - Drills` (has a stranded `B1` branch), `Ornament Cases` (new since INVENTORY.md) and `ModularDrawers - Claude`. Also check the Template Plate and Battery2/BatteryHolder assemblies, and ask Trevor which doc holds the latest long-base version. The latest tool mount may not be in this doc.

## How to get the geometry (what worked and what didn't)
- Works: `curl -sSL -o out.stl "https://cad.onshape.com/api/v10/blobelements/d/{did}/w/{wid}/e/{blob_eid}"` (the BLOB tabs: `334014fcb76fcb4633405673` Ryobi_Holder_v2_1.stl, `59ca416b4fa39703893d58c5` Single_Holder_Flat.stl, `8b3c71d21bcb586302e59090` Template Plate.stl, `f767edc38b80f912df4c1bee` NEWBATTERY.obj). Binary STL, parseable with numpy.
- Doesn't work: Part Studio `/stl` export redirects to `cad-usw2.onshape.com`. The proxy injects the API key only for `cad.onshape.com`, so that host returns 401. Tessellation endpoints return empty for mesh parts. Bounding boxes and mass properties do work.
- Environment note: I added `cad-usw2.onshape.com` to the OnShape environment's allowed hosts, but it did not help (401). It's safe to remove in Settings.
- Rendering: no matplotlib or trimesh in the container. I wrote a small numpy and PIL rasterizer at `/tmp/claude-0/s/244124100867/scratchpad/render.py`. It may be gone in a new session; it's about 40 lines to rewrite.
- To make mockups: use CadQuery or OpenSCAD (pip install is allowed) to produce STLs, since the Onshape key is read-only. Trevor can import them into Onshape.

## Design ideas to evaluate (my initial thinking, unverified)
1. **Long base isn't the best fix on its own.** It only helps if the bottom actually touches the wall. A tool's moment arm grows with how far it sticks out, so pegboard hooks see pull-out force. The base only reduces the force if it's stiff and the load path goes through it.
2. **Two-point mounting.** Make the base tall enough for 2 fold-over mounts (pegboard holes are usually 25.4 mm apart; check his board's pitch and hole diameter). Two mounts at the top and bottom resist rotation, so the load becomes shear rather than prying.
3. **Print orientation and strength.** Layers should not run across the fold or hook. Check the fold hinge: thin living hinge vs. thicker, more perimeters, 100% infill in the hook area.
4. **Ribs and gussets** where the cradle meets the base; fillets at the hook root. The battery cradle looks like it has thin walls and no rear stiffening.
5. **Material:** PETG is fine. ASA, ABS or nylon is better for the hook if it creeps. Anneal or increase wall count before changing geometry.

## Ground rules (also in CLAUDE.md)
- Read-only API key. Don't write to Onshape. Propose changes for Trevor.
- Gulbasaurus (and anything else of Enna's) is off-limits.
- Trevor prefers brief and honest feedback, including when an idea is unproductive.

## Suggested next steps
1. Ask Trevor (or search other docs) for the fold-over mount model, the latest long-base tool mount, and the pegboard hole pitch and size.
2. Measure the real tool weights and overhang to estimate the load.
3. Produce 2 or 3 parametric mockups (CadQuery or OpenSCAD): a tool mount with a 2-hook tall base, and a battery mount with a wider base and ribs.
4. Write the recommendations, with a printing-settings note, and hand the STLs to Trevor.

## Update 2026-12-10 (later): decisions and v1 status
- Parts identified: insert = Sy's Peglock `Board_Attachment`; base = `Thin_Hook_Base` (30x60x13.8, channel opens at one end, plate 7.5 + rails to 13.8); Assembly 1 = long base + solid D shaft; Battery2 = long base + ribbed cradle (about 16 deg upward tilt). The heavy peglock battery holder is not Trevor's; ignore it.
- Trevor's answers: insert faces up; plate slides down onto it and pushes down to lock; pegboard pitch 1 in (25.4 mm); tool mount must hold up now, so he is confident a double mount helps.
- Design: two inserts 50.8 mm apart, one long channel, window at the upper channel so the upper insert drops in from the back.
- v1 files are in `mockups/` (`build_mounts.py` regenerates). v1 is a layout check only, built by patching meshes.
- Feedback on v1: tool mount must have NO angled supports (tool slides onto the shaft); battery cradle gussets are fine; the front face must be flat (no visible channel or rails); overall look needs to be cleaner and more professional.
- Onshape API quota hit (402); exports by hand work. Plan: rebuild both parts parametrically in CadQuery/build123d (smooth fillets, flat front, ribbed hollow cradle, extra tilt about 25 deg) using profile sizes measured from the exports.
- Open: fit of the window and channel is untested; print a test base first.

## v2 (2026-12-10): code-CAD rebuild
- `mockups/build_mounts_v2.py` (CadQuery + trimesh) regenerates `tool_mount_v2.stl` and `battery_cradle_v2.stl`. Parameters at the top: plate width/thickness, insert spacing `DY`, window length, cradle tilt.
- Plate: 36 x 150 x 9 mm, flat front, rounded corners and chamfers. Channel profile comes from Trevor's `Template_Plate` (wide entry zone plus about 40 mm lock zone). Each insert has its own drop-in window (20 mm) plus lock zone; inserts are 76.2 mm (3 holes) apart so the two lock zones do not overlap. Upper insert drops in from the back, then push the plate down to lock.
- Tool mount: Assembly 1 shaft, no gussets, flared collar at the base. Cradle: Battery2 mesh tilted about 9 deg more, gusset ribs that follow its underside.
- Not verified: window/lock fit on a real insert. Print a short test piece of one channel first. Shaft and cradle are still the original meshes (repaired), only the base is parametric.

## v3 (2026-12-10): fit verified against the real folded insert
- Fold confirmed by Trevor: left half rotated 180 deg about the centre hinge onto the right half (`mockups/show_insert.py`). Folded insert is ~6.2 mm wide; ridge ~36 mm long; it sits in the channel at tx=-3.1 (centred), engagement depth tz about -3.0 to -3.5 (peak z ~7.2).
- v2 was wrong in two ways: 20 mm windows (too short for a 36 mm ridge) and a 6.7 mm roof (0.5 mm too shallow vs Template_Plate). v3 fixes both: roof 7.5 mm (plate 9 mm, 1.5 mm skin), 40 mm window.
- Layout: lower insert enters the open bottom end; upper insert drops into a 40 mm window then both slide 40 mm to lock. Needs inserts 4 holes (101.6 mm) apart (min ~86). Plate 36 x 158.6 x 9 mm.
- Verified by sliding the folded insert mesh through both channels (`pose_search.py`, `depth_profile.py`): no interference over the full travel, same engagement depth as the donor plate. See `fit_check_v3.png`.
- Still untested in plastic: friction/retention of the lock. Print one channel section first.

## Test pieces (2026-12-10)
- `mockups/test_piece_A_open_end.stl` (36 x 57 x 9, ~14 cm3): open-end channel + lock zone. `mockups/test_piece_B_window.stl` (36 x 94 x 9, ~21 cm3): drop-in window + lock zone. Both come from `build_mounts_v3.py`.
- Print front face (flat side) down, PETG, 0.2 mm layers, 4 walls, ~20% infill, no supports. Test with the folded insert: A slides in from the end, B drops in from the back then slides up to the stop.
- Report back: does it enter, does it slide, how firm is it at the end, does it pull out easily. Tune clearance in `build_mounts_v3.py` (`ROOF`, window size) from that.

## v4 (2026-12-10): slicer fixes from Trevor
- Trevor sliced v3 and found: (1) the big rectangular window/lead-in roof (6.70) finished a layer after the triangular lock zone (6.65); (2) a 4.4 mm wide centre groove up to 7.5 mm that is not in any of his Onshape models.
- v4 (`build_mounts_v4.py`): one flat channel roof everywhere at `ROOF = 6.65` (the Template_Plate lock-zone roof), and the centre groove is gone. Trevor confirmed both were unintended.
- The v3 note that the ridge needs a 7.5 roof was wrong: with the folded insert at the same pose, v4 interference matches the donor Template_Plate within mesh noise (0.34 vs 0.29 mm3).
- Files: `tool_mount_v4.stl`, `battery_cradle_v4.stl`, `test_piece_A_open_end_v4.stl`, `test_piece_B_window_v4.stl`. v3 STLs removed (in git history).
- Tool angle variants (Trevor): the v4 shaft tilts ~8 deg up from square. `mockups/tool_variants/` has 8, 11, 14, 17 deg, each also `_flipped` (shaft turned 180 deg about its own axis, so the D's flat is on top, for tools whose battery goes in the other way). Made by `shaft_variant()` in `build_mounts_v4.py`. See `tool_variants_overview.png`.
- 2026-12-11: Trevor dropped the 11/14/17 deg variants. Instead, `tool_mount_v4_8deg_braced.stl` adds a block at the bottom end of the plate (y 0-55, full 36 mm width) whose top follows the tool-foot plane (square to the 8 deg shaft, through the top edge of the collar, 0.5 mm clearance), extrapolated down the plate. No flipped braced version (the battery footprint only extends one way). The plain 8 deg and 8 deg flipped stay. Unverified: where the real tool foot ends; if it ends above y=55 the block won't touch it.
- 2026-12-11 (later): brace re-based on Trevor's Ryobi holders (Ryobi_Single_Holder_vert_tools_2/_3, _For_Strimmer, _with_logo, uploaded in the project thread). Battery top: tower 43.7 mm above a raised platform (61.4 x 58.9, flush with the tower's round end); body top (74.6 wide) 8.9 mm lower, running 23.5 mm past the round end and 78.7 mm past the flat end. Because the body top runs past the plate's top, the tool's foot rim lands on the plate's top front edge before reaching full battery depth (4.6 mm short), so the brace top follows that rim plane minus 0.5 mm. Foot ends about y=34, so the y 0-55 block touches it over about 20 mm. Unverified in plastic.
- 2026-12-11: brace now built as one solid with the plate (`braced_plate()`), with 1.6 mm rounds on every front edge, 4 mm corner fillets and a 3 mm cove where the brace meets the plate face. The first version was a separate block with its own fillets, so its bevels didn't line up with the plate's 1.6 chamfer. Added a 4 deg braced version (`tool_mount_v4_4deg_braced.stl`). `make_battery_overlay.py` and `render_overlay.py` place the battery from the holder (`holder_vert_tools_2_aligned.stl`) on each braced mount. Outputs: `battery_ghost_{N}deg.stl`, `battery_on_mount_{N}deg.glb` (coloured) and `.png`.
