# LoFi route-C printed parts: CAD and STL notes (B-8)

The printed PETG parts of `designs/lofi/design.md` rev 1.2, whose drawing values are unchanged in rev 1.3 (section 1a route C, section 3b option A, section 4 strain
relief and breakaway, section 6 step 5 drawing values), modelled in build123d. Nothing here is a measurement and
nothing here may be cited as a src: CAD code is never a source, and the masses below are ESTIMATES. The design keeps
`mass.head.carrier` ASSUMED (8 g, M9) until the printed parts are weighed.

| File | What |
|---|---|
| `lofi_params.py` | Every dimension, each with its provenance: a data record field, a design.md section, a URL read on 2026-12-05, or `ASSUMED: ... (M<n>)`. Pure Python. |
| `lofi_carrier.py` | The parts, the reference solids the checks use (boards, lens, field of view, a modelled 3-prong mount), the geometry queries, and the CLI. |
| `../tests/test_lofi_cad.py` | The checks. Geometry tests skip without build123d; the provenance and output-path tests run anywhere. |

```
python3 build/lofi/cad/lofi_carrier.py --out DIR [--step]   # or set ARGLASSES_OUT
```

It writes a binary `lofi_<part>.stl` per part and `manifest.json`, and with `--step` a `lofi_<part>.step` too.
Every file begins with `DRYRUN`. In an STL that is the 80-byte header, which the binary format leaves as free text, so
the file stays a valid binary STL. In the manifest and STEP files it is the first line, as in the other dry-run files: strip it with
`tail -n +2` before opening a STEP in CAD. The manifest gives each part's bounding box, volume and ESTIMATED mass
(volume x PETG density x the ASSUMED infill factor), and what the part attaches to. The CLI refuses an `--out`
inside the repository or under any `measurements/` folder
(`build/lofi/runtime/lofi_dryrun_io.py`).

## Parts

Route C: every part attaches to the TELESIN strap's 3-prong mount, its band or the wearer's collar. Nothing
attaches to the OG110AF protector, the G2 or a goggle. The only through-bore in any part is the thumbscrew bore of
the 2-prong tab. The boards sit in screwless pockets, and the cable clips hold by friction only, so they release
under a snag (M10). No zip ties.

| Part | Qty | Attaches to | Head-worn | What |
|---|---|---|---|---|
| `carrier` | 1 | the strap's 3-prong mount (2-prong tab + the mount's thumbscrew) | yes | Camera plate with a flat datum roof on top, whose fore-aft and side edges are straight. An internal 10° wedge puts the optical axis 10° below the datum. A screwless CM3 pocket has four printed pins at 21.0 x 12.5 mm for the 2.2 mm holes, and seat pads on the hole lands. There is a ribbon exit under the housing with a printed guard under the ribbon's U-turn, a trough behind the housing, a screwless snap-in Tx tray (≥ 25 x 38 mm), a cable saddle past the RJ45 plug (with room for a boot), and the 2-prong tab, which sits on the lens axis (`cam_x_from_pivot` 0, ASSUMED): the Tx tray and saddle hang to the wearer's right. |
| `carrier_lid` | 1 | the carrier (snaps over the housing beads) | yes | Four pads clamp the board on its hole lands; blind recesses take the pin tips. Lens aperture with a 1 mm keep-out; two snap flaps. |
| `strap_clip_temple`, `strap_clip_back` | 2 | the strap band | yes | A closed loop threaded on the 38 mm band, with a friction C-clip for the Cat6 cable on its outer face. |
| `collar_clip` | 1 | the collar at the nape | no | A friction-only U-clip with a friction C-clip for the Cat6 cable. |

DRYRUN export of 2026-12-05 (`python3 build/lofi/cad/lofi_carrier.py --out $(mktemp -d)`). These are ESTIMATES, not
a src:

| Part | Volume mm³ | Est. mass g (1.27 g/cm³ x 1.0) | Bounding box mm |
|---|---|---|---|
| carrier | 15,660.1 | 19.89 | 124.8 x 39.5 x 33.0 |
| carrier_lid | 1,401.4 | 1.78 | 32.6 x 10.1 x 27.6 |
| strap clip (each) | 1,692.9 | 2.15 | 43.2 x 13.6 x 10.0 |
| collar_clip | 1,098.4 | 1.39 | 11.0 x 12.2 x 19.6 |
| **Head-worn total** (carrier, lid, 2 strap clips) | | **25.97** (26.58 at 1.30 g/cm³; 27.28 at 1.334 g/cm³) | |

The head-worn estimate is about three times design.md's ASSUMED 8 g for "PETG carrier and 2 strap clips" (section 4,
Head mass), so the scored leaf `mass.head.carrier` is optimistic while it stays 8 g (a designer item's call, not
this folder's). The infill factor of 1.0 is an upper bound on printed / solid mass, and these thin parts print nearly
solid at 4 perimeters anyway. The density is not bounded: the slicer default 1.27 g/cm³ sits below Polymaker PETG's
1.3 (UNVERIFIED extract) and the 1.334 ± 0.012 g/cm³ PETG filament measured in PMC13667183, so the solid-mass
ceiling is 27.28 g (`head_worn_mass_g_estimate_ceiling` in the manifest). The cycle-4 fixer's changes (more room
behind the CM3 board for its rear connector, and the ribbon guard) added 801 mm³ (1.02 g) to the worker's carrier.
The carrier is 124.8 mm across because the RJ45 plug (22.5 mm, UNVERIFIED), 10 mm of room for a boot (ASSUMED) and
the saddle run on past the Tx board's jack. The lighter carrier waits for cycle 5 (B-76(1)); this
cycle does not redesign for mass.

## Print settings (PETG, 0.4 mm nozzle)

| Setting | Value | Source |
|---|---|---|
| Nozzle | 255 °C (profile range 220-260 °C) | OrcaSlicer generic PET profile, `nozzle_temperature` 255, range 220-260 ([fdm_filament_pet.json](https://raw.githubusercontent.com/SoftFever/OrcaSlicer/main/resources/profiles/OrcaFilamentLibrary/filament/base/fdm_filament_pet.json), read 2026-12-05). Inside the 240-260 °C of the Polymaker PETG wiki page (UNVERIFIED search extract; the wiki does not answer here). |
| Bed | 70 °C (textured or engineering plate) | OrcaSlicer PolyLite PETG profile, `hot_plate_temp` 70 ([PolyLite PETG @base.json](https://raw.githubusercontent.com/SoftFever/OrcaSlicer/main/resources/profiles/OrcaFilamentLibrary/filament/Polymaker/PolyLite%20PETG%20%40base.json), read 2026-12-05). PolyLite PETG (PB01003) is not the BOM's Polymaker PETG (PB05003, `data/lofi-parts.yaml#polymaker-petg-1kg` notes); 70 °C is the top of the Polymaker PETG wiki's 60-70 °C (UNVERIFIED extract). The M8 fit print confirms it. |
| Flow ratio | 0.95 | same PolyLite PETG profile, `filament_flow_ratio` 0.95: a starting value from a different SKU, which the M8 fit print confirms |
| Part fan | 20-60 % | UNVERIFIED: search extract of the [Polymaker PETG wiki page](https://wiki.polymaker.com/polymaker-products/polymaker-filaments/prime-materials/petg/polymaker-tm-petg-new) for the BOM's filament ("Cooling fan 20-60%"). CONFLICT: the OrcaSlicer PolyLite PETG profile has `fan_min_speed` 40, `fan_max_speed` 90 (a different SKU). |
| Max volumetric speed | 10 mm³/s | generic PET profile, `filament_max_volumetric_speed` 10 |
| Density (mass estimate) | 1.27 g/cm³ | generic PET profile, `filament_density` 1.27; Polymaker's shop page gives 1.3 (UNVERIFIED search extract, CONFLICT) |
| Drying | 60 °C for 6 h if the spool has absorbed moisture | UNVERIFIED: search extract of the [Polymaker PETG wiki page](https://wiki.polymaker.com/polymaker-products/polymaker-filaments/prime-materials/petg/polymaker-tm-petg-new) ("very hygroscopic") |
| Layer height | 0.2 mm (0.1 mm if the pins or snaps print rough) | ASSUMED (M8 fit print). snapfit-scad printed its PLA snap at 0.05 mm ([README](https://raw.githubusercontent.com/CameronBrooks11/snapfit-scad/main/README.md), read 2026-12-05) |
| Perimeters | 4 | The PETG pipe-clip README: "Perimeters: 4 walls for strong clip arms" ([README](https://raw.githubusercontent.com/Aldenback-3DP/radiator-pipe-clips/main/README.md), read 2026-12-05). The 1.6 mm walls then print solid in 0.4 mm lines. snapfit-scad used 3 perimeters in PLA. |
| Infill | 25 % gyroid | ASSUMED (M9): snapfit-scad's PLA snap part used 25 % gyroid (same README). It has not been tested in PETG. With 4 perimeters the walls, fingers and clips are almost all perimeter. |
| Brim | 5 mm on the strap clips and the collar clip | ASSUMED (M8 fit print): snapfit-scad used a 5 mm brim on its PLA snap part (same README as the layer height); the clips stand on a small footprint |

The values are also in `lofi_params.py` (`print_*`, `dry_c_h`, `petg_density*`), each with its source.

## Orientation and supports

| Part | Orientation | Supports |
|---|---|---|
| `carrier` | Upside down, with the datum roof face on the bed. It is the flattest face and the one that sets the aim. The tab fingers then stand on edge with the thumbscrew bore horizontal; see step 2 below if the bore's top prints tight. The ribbon guard's floor then bridges about 10 mm between the back plate and its front wall. This orientation is ASSUMED, and the M8 fit print confirms it. | Tree supports from the bed under the tab, the back plate's +X part, the Tx tray and the saddle arm. None inside the CM3 pocket (it opens forward) and none inside the ribbon guard (they would be hard to clear from the ribbon path). Keep supports off the tab fingers' faces: they set the pivot clearance. |
| `carrier_lid` | Front face on the bed, snap flaps up | none (the 0.8 mm lips are short overhangs) |
| `strap_clip_*` | Standing on end: the band slot and the C-clip bore vertical | none; brim |
| `collar_clip` | Standing on its bridge (top) face, with the legs and C-clip pointing up and the bore vertical | none; brim |

## Post-processing and assembly

1. Remove the supports. Clear any stringing from the band slot, the C-clip bores and the gap between the tab fingers.
   Do not sand the fingers' faces or the seat pads.
2. Check the thumbscrew bore with the mount's thumbscrew: it should pass freely (5.5 mm bore for an M5-class screw).
   If the horizontal print leaves the bore's top tight, clear it by hand with a 5.5 mm drill bit turned in the
   fingers, not in a drill.
3. Fit the camera. Put the CM3 board on the pins, lens out, with the FPC edge down: the ribbon leaves through the
   slot under the housing, turns inside the ribbon guard (open at both sides, so guide it with tweezers) and runs up
   the trough behind it. Snap the lid on over the housing beads. The lens must sit
   in the aperture with a clear gap all round, and the board must not rattle.
4. Snap the Tx board into the tray past the front lips, with the RJ45 jack at the open +X end. Fold the 8 cm ribbon
   through the tray's -X end slot. The ribbon must not be under tension (M10).
5. Cut the latch tab off the Tx-end RJ45 plug (design.md section 4 breakaway). Plug it in and press the cable into the
   saddle's C-clip.
6. Thread the two strap clips onto the band from its free end before buckling: they are closed loops, so they cannot
   fall off. Fit the collar clip at the nape. Press the cable into each C-clip, leaving the slack M10 asks for.
7. Push the tab into the strap's 3-prong mount, set the datum level (design.md section 6 step 5) and tighten the
   thumbscrew.
8. Put the carrier, lid and thumbscrew on the wearer's FOD walk-down list (design.md section 6 step 5).

## Before the final print: M8 caliper checks

Print a fit print first (the carrier and lid at the settings above), and a gauge print of the 2-prong tab alone.
Then caliper the delivered parts with the kit caliper (`data/lofi-first-article-kit.yaml#kit-mitutoyo-500-196-30-caliper`,
0-150 mm, so it spans the 124.8 mm carrier). `provenance_errors()` accepts no measurement-record src today. After
STATE.md records delivery, a later builder item adds the measurement-record form to `SRC_PREFIXES` in
`lofi_params.py` (CAD provenance only, never a params.yaml src) and replaces each `ASSUMED` with the reviewed M8
record (B-25 log); then re-run the tests.

| Check | Constants it sets | Why |
|---|---|---|
| CM3 board outline (25 x 23.862 vs the record's 24) and thickness (1.12 PDF vs 0.757 STEP: CONFLICT) | `cm3_h_drawing`, `cm3_board_t`, `cm3_board_t_min`, `cm3_pin_proud` | pocket size, pin engagement and lid clamp (a 0.757 board rattles 0.36 mm) |
| CM3 hole centres (21.0 x 12.5), hole diameter (2.2) and the lower hole pair's distance from the edge away from the FPC (2.004) | `cm3_hole_*`, `clr_pin` | the pins locate the board |
| CM3 lens centre, sensor-module outline, lens-tip height and the flex tail (it differs from the CM2) | `cm3_lens_xy_d`, `cm3_module_box_d`, `cm3_tail_*`, `cm3_lens_h`, `lens_keepout` | lens aperture and field-of-view clearance |
| CM3 rear connector footprint and how far it reaches behind the board (2.75 arbi; 3.20-3.76 implied by the overall height), and any parts on the board's front other than the lens | `cm3_fpc_box_d`, `cm3_fpc_back`, `cm3_overall_t`, `cm3_relief_margin`, `lid_gap` | the relief behind the board (4.26 mm today) and the lid's standoff |
| Tx board outline, thickness, holes, back-side leads, and the RJ45 jack position and size; the ribbon connector's side | `tx_*`, `jack_*` | the Tx tray, the lips and the plug path |
| Kit ribbon width, and the ribbon's U-turn in the guard with no strain | `ffc_w`, `ffc_slot_margin`, `ffc_channel_t`, `ffc_fold_gap` | the ribbon exit, guard, trough and tray slot |
| TELESIN 3-prong mount: finger and slot widths, finger radius, slot floor, the thumbscrew's thread and shank, and its knob (size, which side) | `gp_*`, `clr_pivot` | the tab interleaves with at least 0.10 mm per side; the bore takes the screw; the knob clears the back plate (3.75 mm today) and can be turned |
| Gauge print of the 2-prong tab alone in the delivered TELESIN mount: it must slip in and clamp with no rattle when the thumbscrew is tightened | `clr_pivot`, `gp_root` | too much clearance stops the thumbscrew clamping (weygoldt), and the aim must hold ±2° |
| Fit print: lid snap, lip overlap, pocket clearance, and pins in the delivered board | `clr_fit`, `bead_h`, `flap_*`, `snap_gap`, `lip_overlap`, `roof_lid_gap` | printer-specific fit |
| Cat6 jacket OD (5.8 vs 6.0 ± 0.3: CONFLICT), plug length and boot (M10) | `cat6_od`, `cat6_od_max`, `clr_cable`, `clip_wall`, `snap_ratio`, `rj45_*` | the C-clip fit and breakaway, and the saddle position |
| Band thickness and width (M29) | `band_t`, `clr_band` | the strap clip slot |

design.md's M8 row names the Tx board and the camera lens. The mount, ribbon and fit-print checks above are not in
it yet (a question for the designer).

## M9: weigh the printed parts

Weigh each part alone on the kit scale (`data/lofi-first-article-kit.yaml#kit-aws-100-cal-scale`, 100 g x
0.01 g; check its zero and the 100 g weight before and after, as that record says): the carrier, the lid and the two
strap clips, which are the head-worn printed parts, and then the collar clip. Write the reviewed record to the B-25
log, never to this folder. That record replaces `mass.head.carrier` (ASSUMED 8 g). Comparing it with the DRYRUN
estimate above (25.97 g at an infill factor of 1.0) gives the real infill factor for the cycle-5 lighter carrier
(B-76(1)).

## ASSUMED dimensions

Every ASSUMED constant in `lofi_params.py`, with the first measurement that replaces it. A test keeps this table in
step with the code (`assumed_table_md()`).

<!-- ASSUMED-TABLE:BEGIN -->
| Constant | Value | Unit | Replaced by | What would replace it |
|---|---|---|---|---|
| `cm3_long_axis_u` | True | flag | M20 | the sensor's long (4608 px, 66 deg) axis runs along the 25 mm board edge, so the board's 25 mm edge is horizontal; M20 photographs a level edge to confirm |
| `cm3_fpc_edge_down` | True | flag | M20 | the FPC edge faces down so the ribbon leaves under the camera and the datum face stays on top; the image is turned 180 deg in software; M20 |
| `cm3_relief_margin` | 0.5 | mm | M8 | room behind the board beyond the largest rear-connector projection the readings imply (3.76 mm: the 11.5 mm record envelope less the 6.98 mm lens and the 0.757 mm STEP board; arbi's own 2.75 mm is smaller); replace from M8 calipers on the delivered board's back |
| `cm3_pin_proud` | 0.4 | mm | M8 | locating-pin height above the board's front face, so the pin still engages a 0.757 mm board (which would then rattle 0.36 mm between the seat and the lid pads until M8 sets cm3_board_t); the lid pads have blind recesses for the tips; M8 |
| `lid_gap` | 2.0 | mm | M8 | lid inner face this far in front of the board's front face (front parts other than the lens module are not dimensioned on any drawing read); M8 |
| `lens_keepout` | 1.0 | mm | M8 | margin round the lens module and its flex tail in the lid aperture, generous until M8 sets the lens position (design.md section 6 step 5) |
| `clr_fit` | 0.25 | mm | M8 | per-side clearance of pockets, slots and the lid for this printer; replace from the M8 caliper check of a fit print |
| `clr_pin` | 0.15 | mm | M8 | radial clearance of the printed pins in the 2.2 mm holes (small features print off-size); M8 checks the pins in the delivered board |
| `clr_pivot` | 0.1 | mm | M8 | per-side clearance of the 2-prong tab in the 3-prong mount; M8 gauge print of the tab in the delivered TELESIN mount |
| `clr_band` | 1.0 | mm | M29 | per-side clearance of the band in the strap clips; the 38 mm is a 1.5 in conversion and the band edge tolerance is not published; M29 |
| `wall_min` | 1.2 | mm | M8, M9 | thinnest structural wall, 3 x 0.4 mm nozzle; M9 weighs and M8 checks the print |
| `wall` | 1.6 | mm | M8, M9 | housing and tray walls, 4 perimeters of a 0.4 mm nozzle; M9 weighs the print, M8 checks stiffness |
| `back_t` | 2.0 | mm | M9, M20 | back plate that carries the tab load; M9 (weigh) and M20 (no flex in the aim) |
| `roof_t` | 1.6 | mm | M20 | datum roof thickness; M20 checks the datum stays flat |
| `lip_overlap` | 0.8 | mm | M8 | snap lip overlap on the Tx board and lid bead; M8 checks no component sits under the lips |
| `bead_h` | 0.5 | mm | M8 | snap bead height on the camera housing sides; M8 fit print |
| `flap_t` | 1.2 | mm | M8 | lid snap flap thickness; M8 fit print |
| `flap_reach` | 3.0 | mm | M8 | how far the lid flaps reach behind the housing rim to the snap bead; M8 fit print |
| `bead_inset` | 1.0 | mm | M8 | the bead and flaps stop this far short of the housing's top and bottom; M8 fit print |
| `snap_gap` | 0.1 | mm | M8 | gap between the lid lip and the bead and housing wall when snapped; M8 fit print |
| `pin_tip_relief` | 0.3 | mm | M8 | extra radius and depth of the lid-pad recesses round the pin tips; M8 |
| `roof_lid_gap` | 0.3 | mm | M8 | gap between the datum roof's front edge and the lid; M8 fit print |
| `clip_wall` | 2.6 | mm | M10 | C-clip wall of the Cat6 clips (saddle, strap and collar clips); M10 pull and breakaway test |
| `snap_ratio` | 0.87 | ratio | M10 | C-clip opening / Cat6 OD; M10 pull and breakaway test |
| `clr_cable` | 0.0 | mm | M10 | radial play of the Cat6 in the C-clips (0: the bore equals cat6_od, so the clip locates the cable with no radial preload); M10 pull and breakaway test sets it |
| `saddle_opening_dir` | +Y | dir | M10 | the saddle C-clip opens forward (+Y, away from the head); a pull toward the temple then seats the cable in the closed side, so the plug leaves the jack only by axial slip; M10 pull test |
| `gp_root` | 12.5 | mm | M8 | tab root this far from the pivot, so the carrier's back plate clears the mount over the pitch range; M8 fit print in the delivered TELESIN mount |
| `gp_knob_r` | 8.75 | mm | M8 | thumbscrew knob radius, not TELESIN's; M8 on the delivered thumbscrew |
| `gp_knob_len` | 10.5 | mm | M8 | thumbscrew knob length beyond the outer finger; M8 |
| `cam_x_from_pivot` | 0.0 | mm | M20, M29 | lens axis on the pivot, i.e. on the strap's centre line (the 3-prong mount at the forehead midline, M29); design.md section 6 step 4 coverage and kill fact f take only a vertical camera offset, so no lateral one is drawn; M20 records where labels fall in the frame, M29 the roll of the carrier on the strap |
| `gp_axis_lateral` | True | flag | M29 | the TELESIN 3-prong pivot axis runs left-right across the forehead, so the joint sets pitch; M29 try-on |
| `band_t` | 2.5 | mm | M29 | elastic band thickness, not published; M29 calipers on the delivered band |
| `strap_clip_len` | 10.0 | mm | M10 | strap clip length along the band; M10 (clip holds, breakaway) |
| `rj45_boot_len` | 10.0 | mm | M10 | room behind the plug for the moulded boot of product 2306, whose length is not published (2306 is listed as 'Snagless RJ45': UNVERIFIED search extract of https://www.monoprice.com/product?p_id=2306 seen by the cycle-4 integrity reviewer; www.monoprice.com is refused); M10 |
| `tx_w` | 25.0 | mm | M8 | Tx board width, from RobotShop's 'Board: 25 x 38 mm' (designs/lofi/design.md section 6 step 5; which board is not stated); M8 calipers |
| `tx_l` | 38.0 | mm | M8 | Tx board length, from RobotShop's 'Board: 25 x 38 mm' (designs/lofi/design.md section 6 step 5); the pocket is no smaller; M8 calipers |
| `tx_t` | 1.6 | mm | M8 | Tx board thickness, not published; M8 calipers |
| `tx_back_relief` | 2.0 | mm | M8 | room behind the Tx board for through-hole leads; M8 |
| `tx_ledge` | 1.5 | mm | M8 | width of the Tx tray ledges the board's back edges rest on; M8 |
| `jack_overhang` | 10.0 | mm | M8 | RJ45 jack overhang past the 38 mm envelope, with the jack at one short end; no Tx board drawing is published (https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/ shows product photos only, read 2026-12-05; data/lofi-parts.yaml#arducam-lan-extension-kit-u6248 notes: 'no board outline is published'); M8 |
| `jack_h` | 14.0 | mm | M8 | RJ45 jack height above the Tx board's front face; M8 |
| `jack_w` | 16.0 | mm | M8 | RJ45 jack width across the Tx board, centred on it; M8 |
| `jack_on_board` | 16.0 | mm | M8 | RJ45 jack length on the Tx board, from its +X end; M8 |
| `ffc_w` | 16.0 | mm | M8 | width of the 15-way ribbon; M8 calipers on the kit ribbon |
| `ffc_slot_margin` | 1.0 | mm | M8 | room each side of the ribbon in its exit slot, trough and tray slot; M8 |
| `saddle_arm` | (4.0, 8.0) | mm | M10 | saddle arm section, thickness (Y) x height (Z); M10 pull test |
| `saddle_web_t` | 4.0 | mm | M10 | web under the saddle's C-clip; M10 pull test |
| `ffc_channel_t` | 3.0 | mm | M8 | ribbon trough depth, room for the 45 deg fold; M8 |
| `ffc_fold_gap` | 2.0 | mm | M8 | room under the housing's ribbon exit, inside the printed ribbon guard, for the ribbon's U-turn into the trough (a flattened fold); M8 fit print with the kit ribbon |
| `carrier_gap` | 3.0 | mm | M8 | gap between the camera housing and the Tx tray for the lid flaps; M8 |
| `collar_gap` | 1.2 | mm | M10 | U-clip gap that pinches a shirt collar by friction; M10 |
| `collar_leg_len` | 18.0 | mm | M10 | collar clip leg length; M10 |
| `infill_factor` | 1.0 | ratio | M9 | printed mass / solid mass; 1.0 is an upper bound on that ratio (PETG printed at 100% infill showed 6.37% porosity, https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:13667183&metadataPrefix=pmc), not on the mass, since the density is not bounded; M9 weighs the parts |
| `print_layer_h` | 0.2 | mm | M8 | layer height for a 0.4 mm nozzle (snapfit-scad printed its PLA snap at 0.05 mm, https://raw.githubusercontent.com/CameronBrooks11/snapfit-scad/main/README.md, read 2026-12-05); drop to 0.1 mm if the M8 fit print shows rough pins or snaps |
| `print_brim` | 5.0 | mm | M8 | brim on the strap and collar clips, which print standing on end; M8 fit print |
| `print_infill_pct` | 25 | % | M9 | 25 % gyroid as snapfit-scad's PLA snap part (https://raw.githubusercontent.com/CameronBrooks11/snapfit-scad/main/README.md, read 2026-12-05), not tested in PETG; the thin parts print near-solid anyway; M9 |
<!-- ASSUMED-TABLE:END -->

UNVERIFIED (read from a secondary source or a search extract, not ASSUMED): the CM3 hole, lens, module and
connector positions, overall height and board thickness (fpgas-online's machine reading of the Raspberry Pi drawing,
and arbi's STEP reading), the Cat6 OD (CONFLICT 5.8 vs 6.0 mm), the RJ45 plug size, the Polymaker PETG fan range,
drying and high density. Each names its source and the M-check that replaces it in `lofi_params.py`.

## Questions for the designer

1. **Datum edge.** design.md says "a straight edge moulded along the top of the camera plate". The CAD makes the
   whole top a flat datum face, with straight fore-aft and side edges. The inclinometer can sit on the face or on
   either edge. Is the fore-aft edge the intended one?
2. **Aim frame.** The board sits with its FPC edge down (`cm3_fpc_edge_down`, ASSUMED, M20), so the image is upside
   down and turned 180° in software. Is that acceptable, or should the ribbon leave upward (through the datum roof)?
3. **Lateral position.** The lens axis sits on the pivot, on the strap's centre line (`cam_x_from_pivot` 0,
   ASSUMED, M20/M29), because section 6 step 4's coverage takes only a vertical camera offset. The worker's first
   draft centred the tab on the back plate instead, which put the lens 22.35 mm left of the pivot: 4.56° sideways at
   280 mm and 2.98° at 430 mm, against the ±5.5° window half-width. The trade: the printed carrier's centroid is now
   21.9 mm right of the pivot (19.9 g printed alone; the Tx board, jack, plug and cable add more on that side), a
   roll moment on the strap that M29 checks. Keep the lens centred, or put the Tx tray below or behind the camera in
   the cycle-5 lighter carrier?
4. **Forward offset.** The lens tip is 34.0 mm ahead of the pivot and 3.8 mm below it, and the pivot sits at least
   7.75 mm (the slot-floor radius) ahead of the mount's slot floor, so the lens is about 42 mm or more ahead of the
   mount. Section 6 step 4 and kill fact f take the optical centre about 20 mm ahead of the eyes (ASSUMED, M20). The
   coverage numbers should be rerun with this offset and the strap pad's thickness (M29).
5. **Width.** The inline RJ45 plug and the room for its boot put the saddle 105 mm from the camera axis, and the
   carrier is 124.8 mm wide. A right-angle or shorter plug, or a Tx tray turned so the plug leaves downward, would
   shorten it. That is for the cycle-5 lighter carrier.
6. **M8 scope.** Add the TELESIN mount (with a gauge print of the tab), the thumbscrew knob, the ribbon and a fit
   print to M8's row.
7. **Board thickness CONFLICT** (1.12 PDF vs 0.757 STEP). The pins stand 0.4 mm proud of 1.12, so they engage
   either board. But a 0.757 board rattles 0.36 mm between the seat and lid pads, and its rear connector would reach
   3.56-3.76 mm behind the board (the relief now allows for that). M8 sets `cm3_board_t` before the final print.
8. **Clip bore and grip.** The bore equals the 5.8 mm Cat6 OD (`clr_cable` 0), so the clips locate the cable with no
   radial preload. A 6.0-6.3 mm cable (Monoprice's sibling 24 AWG Cat6 family, extract) would be a tight press, and
   a 5.5 mm one loose. The saddle opens forward (`saddle_opening_dir`), so a pull toward the temple seats the cable
   and only axial slip releases the plug. Should the clips grip by deliberate interference (bore < OD)? The current
   acceptance test (bore ≥ Cat6 OD) forbids that, so it is a planner and designer decision for M10.
9. **Ribbon guard depth.** The guard under the ribbon's U-turn takes the carrier 16.84 mm below the pivot (14.35 mm
   without it). M29 checks the lower edge clears a D3 goggle's top frame; if it does not, the ribbon should leave
   through the back of the housing in the cycle-5 carrier.
10. **Thumbscrew knob.** A GoPro-style knob (8.75 mm radius, ridercz's default, ASSUMED) on the pivot axis clears
    the back plate by 3.75 mm. Whether the wearer can turn it there with gloves is an M29 try-on check.
11. **Head mass leaf.** `mass.head.carrier` is ASSUMED 8 g; the drawn head-worn printed parts estimate 25.97 g
    (DRYRUN, 1.27 g/cm³ x 1.0). Raise the ASSUMED leaf (its src stays ASSUMED until M9; never a build/ citation) or
    land the lighter carrier with an estimate at or below the leaf.
