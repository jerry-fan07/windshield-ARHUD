# Cycle 4 item lofi-route-c-cad: Builder slot (LoFi, B-8): route-C carrier, strap-mount tab and cable-clip CAD in build123d with dimension tests, STL notes and a checked wiring list

Fixer report, 2026-12-05. Worker, three red-team lenses (sources, engineering, integrity), then this fixer pass.

## Summary

The worker built the route-C printed parts in build123d: the carrier with its snap lid, two strap cable clips and a
collar clip. It also wrote STL notes, a machine-readable wiring list with its diagram, and dimension tests. All
three reviewers said acceptance was met (quality 4 each). They raised 3 major problems, 21 minor ones and 2 refuted
claims. The fixer checked each against the cited sources and applied every one that held, inside the owned paths.
The main fixes:

- **Lens on the strap's centre line.** The lens axis now sits on the pivot (`cam_x_from_pivot` 0, ASSUMED M20/M29).
  The worker's draft had it 22.35 mm left of the pivot, which used 3-4.6° of the ±5.5° crop window.
- **More room behind the CM3 board.** The relief grows from 3.25 to 4.26 mm. The readings imply the rear connector
  can reach 3.76 mm behind the board; the old relief let it hit the pocket floor.
- **Ribbon guard.** A printed guard now sits under the ribbon's exposed U-turn.
- **Retagged provenance.** The clip wall, snap ratio and tab-root values are now ASSUMED.
- **Cat6 OD.** The source now records the 5.8 vs 6.0 mm CONFLICT.
- **Pivot clearance.** It is tighter: 0.10 mm per side instead of 0.15.
- **Print settings.** They now name the BOM's filament: the fan range comes from the Polymaker PETG wiki extract, and
  the PolyLite values are flagged as a different SKU.
- **Tests.** There are 3 new geometry or layout tests, and the no-build123d test now proves the skips come from the
  failed import.

The head-worn printed-part estimate is now **25.97 g** (DRYRUN; 1.27 g/cm³ x infill 1.0). It is 26.58 g at
1.30 g/cm³ and 27.28 g at 1.334 g/cm³. design.md carries ASSUMED 8 g, so the scored leaf `mass.head.carrier` is
optimistic. That is a designer follow-up, since this item may not edit params.

**Checks:**

- `python3 -m calc.sources`: 0 errors.
- The 32 item tests pass.
- Full suite: see Checks below.

## Files

The item's owned paths only. Other lanes' commits swept in all of the fixer's edits while this pass was running: `262a201` (engine-real-timeline-gates) and `47f4d23` (sim-p4b-switch-c4), which also holds an early draft of this report. This item did not commit. Diff the item paths against `6e0486d` to see the whole fixer change. Only the final edit of this report is uncommitted.

| File | Change |
|---|---|
| `build/lofi/cad/lofi_params.py` | Provenance and value fixes, and 13 new constants: `cm3_board_t_min`, `cm3_overall_t`, `clr_cable`, `saddle_opening_dir`, `gp_knob_r`, `gp_knob_len`, `cam_x_from_pivot`, `ffc_fold_gap`, `petg_density_lit`, `print_brim`, plus 3 URL constants. 56 ASSUMED constants (was 47). |
| `build/lofi/cad/lofi_carrier.py` | Relief from the largest connector projection; tab on the lens axis; ribbon guard; the C-clip opening and radial play come from params; reference solids for the U-turn and both thumbscrew knobs; manifest: mass ceiling, carrier centroid, knob gap, the pivot's offset ahead of the slot floor. |
| `build/lofi/cad/README.md` | New mass table; density not bounded; print settings re-sourced; M8 rows (tab gauge print, knob, ribbon, rear connector, Cat6 CONFLICT); a corrected M8 replacement path; regenerated ASSUMED table; 11 designer questions. |
| `build/lofi/wiring/lofi_wiring.py` | `PASSIVE_RE` widened (cord, protector, safety glasses, eyewear, goggles); rev label. |
| `build/lofi/wiring/README.md` | C2 length tagged UNVERIFIED as in its record; rev label; passive-word note. |
| `build/lofi/tests/test_lofi_cad.py` | No-CAD proof strengthened; cable-bore check includes `clr_cable`; new `test_lens_axis_sits_on_the_pivot_line`, `test_ribbon_u_turn_is_guarded`, `test_ribbon_route_fits_the_8_cm_ribbon`; the boards-fit check now also covers the U-turn and knobs. |
| `build/lofi/tests/test_lofi_wiring.py` | unchanged |
| `build/lofi/README.md` | The cad row mentions the ribbon guard and the tab on the lens axis. |
| `cycles/c004/lofi-route-c-cad.md` | this report |

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens (c confirmed, r refuted, u unverifiable, - not
reviewed by that lens).

| Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|
| Head-worn printed parts ESTIMATE 24.95 g (carrier 18.87, lid 1.78, strap clips 2.15 each); 25.54 g at 1.30; collar 1.39 g; all 26.34 g | DRYRUN manifest: volume x 1.27 x 1.0 | c | c | c | Superseded by the fixes: **25.97 g** (carrier 19.89 g, 15,660.1 mm³), 26.58 g at 1.30, 27.28 g ceiling at 1.334; collar 1.39 g; all parts 27.36 g |
| PETG density 1.27 g/cm³ | OrcaSlicer fdm_filament_pet.json (read) | c | c | c | Report now says the density is not bounded and adds the 1.334 ceiling (`petg_density_lit`, PMC13667183) |
| Infill factor 1.0 is an upper bound | ASSUMED (M9); PMC13667183 porosity 6.37% | c | c | c | Wording: it bounds printed/solid mass, not the mass |
| design.md carries 8 g for carrier + 2 strap clips | design.md section 4 Head mass | c | c | c | Designer follow-up: the scored leaf is optimistic (Issues left 1) |
| GoPro interface 3.0 fingers/slots, 15.0 stack, R7.5, R7.75 slot floor | weygoldt README (read) | c | c | c | none |
| M5 hole 5, bore 5.5, tab root 12.5 | ridercz GoPro.scad (read) | c | c | c | `gp_root` is now ASSUMED (M8): 12.5 is ridercz's default leg_height 17 + base 3 - 7.5, a library default |
| Tab clearance 0.15 per side, between weygoldt 0.05 and ridercz 0.25 | ASSUMED (M8) | c (MoonCactus misattributed) | c (but too loose, see problems) | c | `clr_pivot` 0.10, src quotes weygoldt's warning; MoonCactus dropped; README adds a gauge print of the tab |
| CM3 board 25 x 23.862, holes 2.2 at 21.0 x 12.5 | design.md section 6 step 5 | c | c | c | none |
| CM3 pocket from record 25 x 24 + 0.25 per side | data/sensing-compute-power.yaml#rpi-camera-module-3.size_mm; clr_fit ASSUMED | c | - | c | none |
| CM3 lens/module/tail/land values (fpgas reading) | fpgas-online boards.py at 2273d7d | c | c | c | none |
| CM3 thickness CONFLICT 1.12 (fpgas) vs 0.757 (arbi) | fpgas, arbi | c (misattributed) | - | c | src: arbi reads the PDF as 1.12 and the STEP carrier (RP-008154-DS-1) as 0.75692 |
| "The pins stand 0.4 mm proud of 1.12, so both fit" | geometry | - | **r** | - | README question 7 and `cm3_pin_proud`: the pins engage either board, but a 0.757 board rattles 0.36 mm and its connector reaches 3.56-3.76 mm back; the relief now allows for that |
| Seat 10.000° to the datum; pins 21.0 x 12.5; one through-bore | geometry tests | c | c | c | none (tests still pass) |
| Carrier 124.8 mm wide; camera 22.35 mm left of pivot; 14.35 mm below pivot | manifest | c | c (offset is a problem) | c | Lens now on the pivot (0.0 mm); 16.84 mm below the pivot with the guard; 124.8 mm wide; lens tip [0.0, 34.03, -3.84] from pivot |
| C-clip wall 2.6, snap ratio 0.87 "tuned for PETG" | pipe-clip README (read) | c (scaled, clearance dropped) | c | c (tag dropped: major) | Both now ASSUMED (M10) with the URL as basis; `clr_cable` 0.0 ASSUMED (M10) makes the zero radial play visible |
| Cat6 OD 5.8 (6.1 upper) | UNVERIFIED Monoprice spec-sheet extract | u | u | u | `cat6_od` src records the CONFLICT (6.0 ± 0.3 sibling family, 6.00 line card, 6.0-7.0 guide; extracts); `cat6_od_max` 6.3; wording: locates with no radial preload |
| Print settings: nozzle 255, max vol 10 (generic PET); bed 70, flow 0.95, fan 40-90 (PolyLite) | OrcaSlicer profiles (read) | c (different SKU; fan conflict) | c | c (different SKU) | Fan 20-60 % (UNVERIFIED Polymaker PETG wiki extract, CONFLICT with PolyLite 40-90); bed and flow flagged as PolyLite (PB01003), not the BOM's PB05003; nozzle inside the wiki's 240-260 |
| Layer 0.2, 4 perimeters, 25 % gyroid, 5 mm brim | ASSUMED; snapfit-scad PLA basis | c | c | c (brim untagged) | `print_perimeters` now cites the PETG pipe-clip README ("Perimeters: 4 walls for strong clip arms"); `print_brim` ASSUMED (M8) |
| Dry PETG 60 °C 6 h | UNVERIFIED wiki extract | u | - | c | none (stays UNVERIFIED; my search extract agrees) |
| C2 2130 mm from the Cat6 record | data/lofi-parts.yaml#monoprice-cat6-patch-7ft-2306.length_m | c | c | c | wiring README tags it UNVERIFIED, as the record does |
| C3 200 mm, C1 80 mm, longest flex 200 mm | record; design.md section 4 C1 | c | c | c | new route-length test: the C1 polyline is 42.1 mm ≤ 80 - 20 |
| Head-worn signal lines G2, CM3, U6248, Cat6; passive OG110AF, Chums, TELESIN, PETG | bom.csv head_worn | c | c (regex brittle) | c | `PASSIVE_RE` widened |
| Product 2306 is not snagless (50524 is) | record notes | u | - | **r** | `rj45_boot_len` src: 2306 is listed as "Snagless RJ45" (UNVERIFIED extract), boot length not published; claim withdrawn |
| Kit tools: AWS-100-CAL scale, Mitutoyo 500-196-30 | data/lofi-first-article-kit.yaml | c | c | c | none |
| `petg_density_high` 1.30 | UNVERIFIED Polymaker shop extract | u | - | u | none (report-only, stays UNVERIFIED) |
| RJ45 plug 22.5 x 11.7 x 8.5 | UNVERIFIED extracts | u | - | - | none |
| TELESIN has a standard 3-prong mount with screw, 38 mm band | extracts | c | - | - | `gp_screw_d` src records "with Screw" (UNVERIFIED B&H extract) |
| jack_overhang: "the Arducam drawing shows a right-angle jack" | ASSUMED | u | - | - | src no longer claims a drawing: none is published (docs page photos only; record notes) |
| calc.sources 0 errors | rerun | - | c | c | rerun: 0 errors |
| Full suite passes | worker: no summary line | (unconfirmed) | u | c (1310 passed, 1 skipped) | rerun by the fixer: see Checks |

## Rule changes

none

## Fixes made

1. **Lens axis on the pivot line** (engineering, major).
   - New `cam_x_from_pivot` 0.0, ASSUMED (M20, M29); `layout()` sets `x_tab = x_lens - cam_x_from_pivot`.
   - The lens moves from 22.35 mm left of the pivot to 0.
   - Trade recorded in the manifest: the printed carrier's centroid is now 21.91 mm right of the pivot (README
     question 3).
   - New test `test_lens_axis_sits_on_the_pivot_line` measures it from the pocket walls and the bore faces.
2. **Room behind the CM3 board** (engineering, major).
   - New `cm3_overall_t` 11.3 (UNVERIFIED fpgas) and `cm3_board_t_min` 0.757 (UNVERIFIED arbi STEP).
   - `fpc_depth = max(2.75, max(11.3, 11.5) - 6.98 - 0.757) = 3.763`, so the relief goes from 3.25 to 4.263 mm.
   - The `cm3_fpc` reference solid now runs to `fpc_depth`, so the boards-fit test checks it.
3. **Ribbon guard** (engineering, minor).
   - A floor 2.0 mm below the exit slot (`ffc_fold_gap`, ASSUMED M8), joined to the back plate and by a front wall to
     the housing.
   - Open at both sides for threading with tweezers; no supports inside.
   - New `ribbon_fold` reference solid, plus `test_ribbon_u_turn_is_guarded` (room, floor under it, open sides) and
     the pure `test_ribbon_route_fits_the_8_cm_ribbon` (42.1 mm polyline).
   - Cost: the carrier now reaches 16.84 mm below the pivot (was 14.35); README question 9.
4. **Clip constants retagged** (integrity, major; sources minor).
   - `clip_wall` and `snap_ratio` are ASSUMED (M10), with the pipe-clip basis: 15-22 mm copper-pipe clips, only the
     18 mm one fit-checked, 0.3 mm clearance.
   - New `clr_cable` 0.0 ASSUMED (M10), used in every C-clip bore.
   - New `saddle_opening_dir` "+Y" ASSUMED (M10), read by the carrier build. Only +Y can be drawn, because the web
     sits on the -Y side.
5. **Cat6 OD** (sources major, integrity minor).
   - The `cat6_od` src records the CONFLICT: the 2375-2388 diagram gives 6.0 ± 0.3 mm, a Monoprice line card gives
     6.00 mm, and Monoprice's guide gives 6.0-7.0 mm (all search extracts).
   - `cat6_od_max` goes from 6.1 to 6.3 (UNVERIFIED).
   - The wording "grips" becomes "locates with no radial preload; axial grip, strain relief and breakaway order are
     M10 checks".
   - The README M8 row and question 8 are updated.
6. **Pivot clearance** (engineering, minor). `clr_pivot` goes from 0.15 to 0.10 per side (ASSUMED M8).
   - The src quotes weygoldt (0.05 per side; "0.10 is deliberately tight because the failure being fixed was too much
     clearance", read) and ridercz 0.25, and drops MoonCactus.
   - New README row for a gauge print of the tab.
   - Fingers go from 2.7 to 2.8 mm.
7. **Thumbscrew knob** (engineering, minor).
   - `gp_knob_r` 8.75 and `gp_knob_len` 10.5, both ASSUMED M8, from ridercz `gopro_screw_handle` (read): 9.5/2 + 3 -
     1 + 2 = 8.75; handle_length 3 x 3.5 = 10.5.
   - Knob reference solids on both sides; zero overlap is checked.
   - Manifest `knob_to_back_plate_mm` 3.75.
   - The `gp_screw_d` src notes "with Screw" (UNVERIFIED B&H extract).
8. **`gp_root`** (integrity, minor): ASSUMED (M8), with the ridercz library default as its basis.
9. **`cm3_board_t`** (sources, minor): attribution corrected (PDF 1.12 vs STEP 0.75692, both via arbi).
10. **`rj45_boot_len`, `jack_overhang`** (sources minor, integrity refuted): the srcs no longer state facts the
    sources lack.
11. **Print settings** (sources, integrity, minor).
    - `print_fan_pct` (20, 60), UNVERIFIED Polymaker PETG wiki extract, CONFLICT with PolyLite 40-90.
    - `print_bed_c` and `print_flow` are flagged as PolyLite PB01003 values (not the BOM's PB05003); the M8 fit print
      confirms them.
    - `print_nozzle_c` is noted as inside the wiki's 240-260.
    - `print_perimeters` is sourced from the PETG pipe-clip README.
    - New `print_brim` ASSUMED (M8).
    - README table updated to match.
12. **Mass wording** (sources, minor).
    - New `petg_density_lit` 1.334 (PMC13667183) and manifest `head_worn_mass_g_estimate_ceiling` (27.28 g).
    - The README says the density is not bounded and that the scored 8 g leaf is optimistic.
13. **M8 replacement path** (integrity, minor). The README now says a later builder item must add the
    measurement-record form to `SRC_PREFIXES` (CAD provenance only) before any ASSUMED is replaced. As written before,
    the acceptance check `provenance_errors() == []` could not be met.
14. **Wiring** (integrity, engineering, minor).
    - C2 is tagged UNVERIFIED in the README.
    - `PASSIVE_RE` now also matches cord, protector, safety glasses, eyewear and goggles.
15. **No-build123d proof** (engineering, minor).
    - The fixture's env-var skip is removed.
    - The outer test now parses pytest's `SKIPPED [N] ... could not import 'build123d'` and requires N to equal the
      number of `cad`-fixture tests (14, at least 13).
16. **Rev label** (sources, minor): "design.md rev 1.2 (drawing values unchanged in rev 1.3)" in all owned files. The
    fixer checked the rev 1.3 diff: section 6 step 5, the C1-C5 rows and the carrier mass row are unchanged.
17. **Ripple.** README tables regenerated: the mass table and the ASSUMED table (56 rows). The README has 11 designer
    questions. The manifest notes are updated.

## Rejected review points

- **Engineering, E7 test fix:** `out.count("could not import 'build123d'") >= 13` would fail. pytest `-rs` groups
  skips with the same location and reason into one `SKIPPED [N]` line, so the string appears once. The fixer parses
  N instead.
- **Engineering, E1 trade figure:** "carrier + lid + CM3 + ASSUMED 15 g Tx board = 39.7 g at X 26.4 mm". The 15 g Tx
  mass has no source, and none is needed here. The manifest reports the printed carrier's own centroid instead:
  21.91 mm right of the pivot.
- **Engineering, E6 knob length:** the reviewer proposed 12.0 mm ASSUMED. The fixer used 10.5 mm, which ridercz's
  `gopro_screw_handle` defaults give (handle_length = 3 x 3.5). It is still ASSUMED (M8).
- **Engineering, E4 `saddle_opening_dir`:** adopted as an ASSUMED constant read by the build. But only "+Y" can be
  drawn: the saddle web sits on the -Y side, so any other value raises an error rather than producing a clip that
  opens into its web.
- **Sources, `jack_overhang` fix wording:** the reviewer proposed "jack position read by eye from Arducam product
  photos". The fixer could not view those photos (`www.arducam.com` image fetch: proxy HTTP 403 today), so the src
  does not claim a reading of them. It says no Tx board drawing is published and the position is ASSUMED.
- **Engineering, E8 regex:** adopted as proposed, but not extended to a bare "safety" or "OTG". The reviewer's own
  example "Bollé Safety Override OTG" would still not match. The wiring test fails loudly if a new head-worn line is
  misclassified, which is the right signal for a file this item does not own.
- **Sources, "optionally add `petg_density_meas`":** adopted, but named `petg_density_lit`, so that no constant name
  reads like a measurement.

## Checks

| Command | Result |
|---|---|
| `python3 -m calc.sources` | 0 source errors; 1 warning (`assistant/sim/model.yaml inject_p`, not owned); 749 data records |
| `python3 -m pytest -q build/lofi/tests/test_lofi_cad.py build/lofi/tests/test_lofi_wiring.py` | 32 passed (24 CAD + 8 wiring), about 26-47 s |
| No-build123d run, inside `test_without_build123d` | passes: 14 geometry tests skipped by importorskip ("could not import 'build123d'"), pure tests pass |
| `python3 -m pytest -q -p no:cacheprovider` (full suite, from arglasses/) | **1397 passed, 1 skipped in 811.62 s, exit 0**. Two later edits touched only a comment and the CLI's printout, and the item tests were rerun after them: 32 passed. |
| `python3 build/lofi/cad/lofi_carrier.py --out $(mktemp -d) --step` | 5 STLs (header DRYRUN, valid binary), 5 STEP (line 1 DRYRUN, line 2 ISO-10303-21), manifest line 1 DRYRUN; head-worn est 25.97 g (high 26.58, ceiling 27.28) |
| `python3 build/lofi/cad/lofi_carrier.py --out build/lofi/cad/x` | refused, exit 2, nothing written |
| `python3 build/lofi/wiring/lofi_wiring.py --out $(mktemp -d)`; `--out /tmp/measurements/x` | txt, dot, json, each line 1 DRYRUN; measurements path refused, exit 2 |
| Measurement-token grep over the owned files | none |
| YAML | none written |
| Private sim/score check (`ARGLASSES_OUT=$(mktemp -d)`, `assistant.sim.run --tier lofi --runs 100`, `eval.score --quiet`) | lofi **61.2** (claimed 85.9, evidence 52.5%, 10/46 sourced, no hard fails, BOM $952); hifi 48.1 (claimed 70.2) in the same private scorecard; 37 s. No design, params, BOM or sim file changed, so no score effect is expected: the builder slot sits outside the score ranking |
| `git status --short` | No uncommitted change on the owned paths: the edits are in commits `262a201` and `47f4d23`, which other lanes swept in. This report's last edit is uncommitted. Other modified paths belong to other items. |

Graphviz is not installed, so the DOT was not rendered (unchanged from the worker).

Searches used: 2 of 4. Hosts that did not answer:

- `polymaker.gitbook.io` and `polymaker.com`: HTTP 000.
- `www.arducam.com` images: proxy 403.

## Issues left

1. **Designer (next LoFi designer item, with B-76(1)): `mass.head.carrier` is optimistic.**
   - `designs/lofi/params.yaml` has `mass.head.carrier` v 8 (ASSUMED). The drawn carrier, lid and 2 strap clips
     estimate 25.97 g (DRYRUN, 1.27 g/cm³ x 1.0; ceiling 27.28 g; `build/lofi/cad/README.md`).
   - Either raise the ASSUMED value (src stays "ASSUMED: ... replace with M9", no build/ citation) and log the honest
     R-WER-1 regression, or land a lighter carrier whose DRYRUN estimate is at or below the leaf.
   - Acceptance: leaf v ≥ the current drawn estimate, or the lighter carrier's `head_worn_mass_g_estimate` ≤ v;
     `calc.sources` 0 errors.
2. **Cycle-5 lighter carrier (B-76(1)).** Cut mass, the lateral centroid (21.91 mm right of the pivot, printed carrier
   alone) and the depth below the pivot (16.84 mm with the guard).
   - Means: Tx tray below or behind the camera, ribbon out through the back of the housing, right-angle plug.
   - Acceptance: `head_worn_mass_g_estimate`, `|carrier_centroid_from_pivot_mm[0]|` and `carrier_below_pivot_mm` all
     drop in the manifest.
   - These tests must still pass: `test_lofi_cad.py` (pocket, pins, seat angle, tab clearance, single bore, lens
     axis, ribbon guard and route).
3. **Designer: rerun the crop coverage (design.md section 6 step 4, kill fact f) with the drawn camera offsets.**
   - The lens tip is 34.0 mm ahead of and 3.8 mm below the pivot, and the pivot is ≥ 7.75 mm ahead of the mount's slot
     floor. The text assumes about 20 mm ahead of the eyes.
   - Acceptance: section 6 step 4 states the forward and vertical offsets it uses (ASSUMED, M20/M29) and the window
     margin at 280 and 430 mm.
4. **Planner and designer: clip grip by interference.** Should the cable clips grip by interference (bore < OD)?
   - Today's acceptance test (bore ≥ Cat6 OD) forbids it.
   - The design.md claim that "a pull on the cable loads the strap, not the RJ45 socket" rests on axial friction only.
   - Acceptance: a design.md section 4 / M10 row states the intended grip (preload or none) and the breakaway order
     test; `test_cable_bores_take_the_cat6` matches it.
5. **Designer: M8 scope.** design.md section 8's M8 row names only the Tx board and the CM3 lens.
   - Acceptance: the row also names the TELESIN 3-prong mount (with a gauge print of the 2-prong tab), the thumbscrew
     knob, the kit ribbon width and U-turn, and a carrier fit print.
6. **Builder, after STATE.md records delivery and M8: replace the ASSUMED CAD constants.**
   - Add the measurement-record form to `SRC_PREFIXES` in `build/lofi/cad/lofi_params.py` (CAD provenance only), then
     replace the ASSUMED and UNVERIFIED CM3, Tx, mount, knob, ribbon and Cat6 constants with the reviewed records.
   - Acceptance: `provenance_errors() == []` with the new form; the README ASSUMED table shrinks; every geometry test
     passes.
7. **Render the wiring DOT** where Graphviz is installed.
   - Acceptance: `tail -n +2 lofi_wiring.dot | dot -Tsvg` exits 0.
8. **User decision on hosts.** These hosts would verify the UNVERIFIED values; each is an open question for STATE.md:
   - `wiki.polymaker.com`, `polymaker.gitbook.io` and `polymaker.com`: Polymaker PETG fan, bed, density and drying;
   - `downloads.monoprice.com`: Cat6 OD;
   - `pip-assets.raspberrypi.com`: CM3 drawing, thickness and connector;
   - `www.arducam.com` images: Tx jack position;
   - `bhphotovideo.com` or `telesinstore.com`: TELESIN mount and thumbscrew.

   Acceptance: the user allows or refuses each host in STATE.md.

## Follow-ups

- **Integrator: update STATE.md "Build status".**
  - "Ready now (hardware-free tests): ... route-C carrier, strap-mount tab and cable-clip CAD (build123d, dimension
    tests), STL notes and the wiring list and diagram (`build/lofi/cad/`, `build/lofi/wiring/`; B-8 CAD part)."
  - "Not ready: ... the phone leg of B-8's bring-up (stays with B-11)."
  - Tick B-8's CAD/STL/wiring part in backlog.md.
  - Acceptance: STATE.md no longer lists the route-C CAD, STL notes or wiring diagram as Not ready.
- **Integrator:** put Issues left 1 under B-76(1) in backlog.md and in the cycle log's open issues. It is a known
  optimistic scored leaf (CYCLE.md rule 4: correcting it is an honest regression).
- **Integrator:** diff this item against `6e0486d`, because commits `262a201` and `47f4d23` (other lanes) swept in
  the fixer's edits.
- **M9:** weigh the carrier, lid and strap clips; compare with 25.97 g to get the real infill factor.

## Open questions

These are the designer questions, as numbered in the CAD README:

1. **Datum edge.** Which edge does the wearer level: the fore-aft edge of the flat datum roof?
2. **FPC edge down.** The image is turned 180° in software. Is that acceptable, or should the ribbon leave upward?
3. **Lateral position.** Keep the lens on the strap's centre line, which costs a 21.9 mm centroid offset (roll, M29),
   or put the Tx tray below or behind the camera?
4. **Forward offset.** The lens sits about 42 mm or more ahead of the mount; design.md assumes about 20 mm ahead of
   the eyes. Rerun the coverage (Issues left 3).
5. **Width.** The carrier is 124.8 mm wide because of the inline plug and boot. Use a right-angle or short plug in
   cycle 5?
6. **M8 scope.** Covered by Issues left 5.
7. **Board thickness CONFLICT.** The board is 1.12 mm (PDF) or 0.757 mm (STEP); a 0.757 board rattles 0.36 mm. M8
   sets `cm3_board_t`.
8. **Clip grip.** Interference or zero preload (Issues left 4)? The Cat6 OD CONFLICT is 5.8 vs 6.0 ± 0.3 mm.
9. **Guard depth.** Does 16.84 mm below the pivot clear a D3 goggle's top frame (M29)?
10. **Knob access.** The knob sits 3.75 mm from the back plate. Can it be turned with gloves (M29)?
11. **Mass leaf.** Covered by Issues left 1.

Also from the worker, still open:

- the TELESIN band thickness and pivot axis direction (M29);
- the Tx board's ribbon-connector side and jack size (M8).
