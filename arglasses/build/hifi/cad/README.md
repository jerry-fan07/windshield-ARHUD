# HiFi head-unit frame: CAD and goggle fit check (critique c005 #15, B-87)

This folder models the printed frame of `designs/hifi/design.md` rev 2.1 build step 2 in build123d: frame v1 in MJF
PA12, with engine pockets on ±6 mm IPD slots, two separate full-rim lens carriers, a brow bar for the OAK-FFC 4P and
its three camera modules, and temple arms. It also checks whether the head unit fits inside the Uvex Stealth OTG
goggle that is worn over it.

Nothing here is a measurement, and nothing here may be cited as a src: CAD code is never a source, and the masses
are ESTIMATES. `mass.head.frame_and_strap` stays ASSUMED (60 g) until FM-2 weighs the print.

| File | What |
|---|---|
| `hifi_cad_params.py` | Every frame dimension with its provenance. A provenance is a data record field (the value is read from the record), a design.md section, a URL read on 2026-12-05, a scaled drawing value marked UNVERIFIED, `derived:` arithmetic, or `ASSUMED: ... (FM-n / B-53)`. It also holds the part list (`PART_SPECS`). Pure Python. |
| `goggle_envelope.yaml` | The goggle's inner envelope as worn: width, roof and floor about the pupil line, and lens-to-eye depth at three stations, each with a tolerance. **Every value is ASSUMED**, because no maker or reseller page gives an inside dimension. |
| `measure_goggle.md` | The calliper procedure the user follows on a delivered goggle (G1 to G8), with the tolerances and the conversion into the envelope. |
| `goggle_readings_template.yaml` | The reading sheet for `measure_goggle.md`. The user copies it outside the repository. |
| `hifi_frame.py` | The layout (every part as a box in the head frame), the pure-Python fit check, the build123d parts and reference solids, the solid interference check, the DRYRUN manifest, and the CLI. |
| `../tests/test_hifi_cad.py` | The checks. The geometry tests skip without build123d. The provenance, fit-check, readings and output-path tests run anywhere. |

```
python3 build/hifi/cad/hifi_frame.py --out DIR [--step]                 # STL (+ STEP) per part + manifest.json
python3 build/hifi/cad/hifi_frame.py --fit-only --out DIR               # fit_report.json only; no build123d needed
python3 build/hifi/cad/hifi_frame.py --readings FILE --fit-only --out DIR   # against a measured goggle
    [--engine-spacing 58..70] [--user-ipd MM] [--world-lens-top-z MM]   # slot setting, carrier spacing, lens cut
```

`DIR` may also come from `$ARGLASSES_OUT`. The CLI refuses a folder inside the repository or under any
`measurements/` folder.

Every file the CLI writes begins with `DRYRUN`. In an STL that is the 80-byte header, which the binary format leaves
as free text. In the JSON and STEP files it is the first line: strip it with `tail -n +2` before opening a STEP file.

The exit status is 0 for GO, 1 for NO-GO (the files are still written) and 2 for a refused directory or input.

## Head frame and the display module

The head frame is set in the `hifi_cad_params.py` docstring:

- The origin is midway between the corneal apices.
- X points to the wearer's right, Y forward and Z up.
- The pupils sit at (±32, 0, 0).

design.md section 7 gives its distances "from the eye". This frame measures them from the corneal apex, which puts
every part slightly further forward. That error is on the conservative side for the fit.

The DMGTX0068WUNA datasheet (PDF p.3, "top-down structure design"; p.11 drawing, read with curl 2026-12-05) puts the
engine **above** the waveguide. Placed with the waveguide at the 22 mm eye relief and the pupil 12.3 mm above the
waveguide's bottom edge, the parts sit as follows:

| Part | X | Y | Z |
|---|---|---|---|
| Each engine | 49 mm wide | 19.1 to 48.8 mm forward | 20.9 to 43.0 mm above the pupil |
| Each FPC (12.4 mm wide) | | in front of its engine | runs up to the driver board |

The 12.3 mm is scaled off the drawing (UNVERIFIED). The engine's Y range uses the scaled 25.3 mm world-side depth,
which is larger than the drawing's 26.85 mm top-view depth (CONFLICT); the larger is kept.

design.md section 8's clearance list says "two 47 x 22 x 19 mm engines at the temples", which is a CONFLICT with the
datasheet. Which way the engine body leans (toward the eye or the world) is not labelled on the drawing:
`dm_engine_world_side` is ASSUMED.

## Parts

Nothing attaches to the goggle. The goggle is worn over the whole head unit, and the temple arms pass under its face
seal and band, which press on them but hold nothing (CYCLE.md builder slot rule 3; `PART_SPECS` attach_to, which a
test checks).

| Part | Qty | Attaches to | Inside goggle | What |
|---|---|---|---|---|
| `chassis` | 1 | the wearer's nose, via the eye-side carrier | yes | Top rail over the engine sleds, with M2 slots for the IPD travel. Side posts take both lens carriers and the temple arms. Four standoffs carry the driver board. |
| `engine_sled_L`, `_R` | 2 | chassis (M2 in the rail slots) | yes | A pocket around the engine envelope, open below for the waveguide, with end ledges and an FPC slot. |
| `lens_carrier_eye` | 1 | chassis posts | yes | Full-rim carrier for the 30 x 25 mm −2.00 D lenses at 15 mm. |
| `lens_carrier_world` | 1 | chassis posts | yes | Full-rim carrier for the 54 x 45 mm +2.00 D lenses at 27 mm. |
| `brow_bar` | 1 | chassis (two legs at the rail ends) | yes | Tray over the driver board: the OAK-FFC 4P standing face forward, the IMX378 AF at the centre, and the OV9282 pair at the 64 mm baseline (ASSUMED). |
| `temple_arm_L`, `_R` | 2 | wearer's ears, via the chassis | no | Hinge block on the post, and a straight arm back over the ear. |

All parts are MJF PA12 (`data/hifi-parts.yaml#hifi-frame-mjf-pa12`). MJF needs no supports. The print orientation of
each part is in `PART_SPECS`.

## DRYRUN export of 2026-12-05

Command: `python3 build/hifi/cad/hifi_frame.py --out $(mktemp -d) --step`, at the nominal settings (64 mm engine
spacing, 64 mm carriers, full world lens). These are ESTIMATES, not a src.

| Part | Volume mm³ | Est. mass g at 1.01 g/cm³ | At 1.056 g/cm³ | Bounding box mm |
|---|---|---|---|---|
| chassis | 21,821.1 | 22.04 | 23.04 | 137.0 x 38.6 x 58.3 |
| engine_sled (each) | 8,116.7 | 8.20 | 8.57 | 52.6 x 33.3 x 25.6 |
| lens_carrier_eye | 2,717.5 | 2.74 | 2.87 | 129.0 x 4.0 x 28.0 |
| lens_carrier_world | 2,500.4 | 2.53 | 2.64 | 129.0 x 4.0 x 48.0 |
| brow_bar | 15,028.0 | 15.18 | 15.87 | 137.0 x 39.7 x 14.7 |
| temple_arm (each) | 3,092.6 | 3.12 | 3.27 | 6.5 x 120.0 x 8.0 |
| **Printed total** | | **65.13** | **68.10** | |

The densities:

- 1.01 g/cm³ is HP Jet Fusion 4200 PA12 parts (PMC10780423 Table 2, read through the PMC OAI API).
- 1.056 g/cm³ is a true-density figure from an UNVERIFIED search extract of a Springer article.

The printed total is about **5 g over** the frame's 60 g cap (`data/hifi-parts.yaml#hifi-frame-mjf-pa12.mass_g_cap`).
M2 screws and nuts are not counted. Swapping the 60 g `frame_and_strap` leaf for this estimate makes the
`designs/hifi/params.yaml` `mass.head` total 363.1 g instead of 358 g.

### Fit against the ASSUMED envelope: NO-GO

| Axis | Clearance mm | Needs mm | Binding part | Verdict |
|---|---|---|---|---|
| X (side walls) | 6.25 | 1.0 | chassis.upper | OK |
| Z+ (roof) | −65.96 | 1.0 | oak_ffc_4p | INTERFERENCE |
| Z− (floor) | 7.00 | 1.0 | lens_carrier_world | OK |
| Y (lens) | −32.34 | 3.0 | brow_bar | INTERFERENCE |

The envelope values are taken at their conservative ends. The ASSUMED margins are `gap_wall_min` and `gap_lens_min`.

Internal checks (independent of the goggle): the world lens and its rim reach 3.08 mm above the engine's lowest
point. The design lists a 54 x 45 mm lens at 27 mm (section 7). Behind the waveguide, that lens sits inside the
engine's Y span, and its top (22.5 mm) is above the engine bottom (20.92 mm).

The build123d check agrees. These pairs overlap:

- `lens_carrier_world` with each engine: 162.0 mm³
- each world lens with its engine: 63.3 mm³

`--world-lens-top-z 19.12`, a flat cut on the lens top (`world_lens_top_cut_needed()`), clears every internal check
and every solid overlap. Whether to cut is a question for the designer and the optical lab.

### Minimum interior each sub-assembly needs

These figures include the ASSUMED margins. Compare them with the user's readings.

| Groups | Inner width | Roof above pupil | Floor below pupil | Lens depth, flat lens | Lens depth at pupil, envelope wrap and tilt |
|---|---|---|---|---|---|
| display (engines, sleds, carriers, chassis) | 139.0 | 51.3 | −25.0 | 56.6 | 70.7 |
| display + driver board | 139.0 | 56.0 | −25.0 | 56.6 | 70.7 |
| all of build step 2 (adds brow bar, OAK, cameras) | 139.0 | 98.0 | −25.0 | 58.2 | 75.3 |

The ASSUMED envelope gives a roof at 32 mm and a lens depth of 40 mm at the pupil (30 mm at the temporal station).
design.md section 7 gives the goggle lens as "~35-45 mm (FM-1)".

The engines alone reach 48.8 mm forward of the cornea, or 46.0 mm if the drawing's 26.85 mm top-view depth is the
whole depth. Either way, the display group cannot fit a goggle whose lens is 35-45 mm from the eye, whatever the
other dimensions are. The brow stack (driver board, tray, OAK standing face forward) adds about 42 mm of height, against
the ASSUMED envelope's 32 mm roof.

### Other outputs in the manifest

| Output | Result | Note |
|---|---|---|
| `ffc_reach` | Each 15 cm FFC reaches its OAK socket: 54.7, 81.5 and 75.1 mm routes, with 10 mm fold allowances (ASSUMED). | |
| `camera_to_eye` | The OV9282 pair midpoint sits 70.96 mm above and 53.4 mm in front of the eyes' midpoint. | `build/hifi/registration/hifi_common.py` carries 30 mm and 20 mm, ASSUMED "until the frame CAD". These CAD values come from an ASSUMED brow-bar placement and are not a measurement (B-87). |

## Questions for the designer (B-77 rev 2.2, B-53)

1. **The engine position.** The datasheet's top-down engine contradicts section 8's "engines at the temples". Which way
   the engine body leans, and where the FPC exits, should be asked of DisplayModule with the driver-board quote.
2. **The goggle lens depth.** With top-down engines, the display alone needs about 57 mm from cornea to goggle lens.
   That is more than design.md's 35-45 mm. Options:
   - measure first (`measure_goggle.md`);
   - choose a deeper OTG goggle;
   - accept that the engines sit outside the protector, which needs a B-57(2) route.
3. **The brow stack.** The brow stack cannot be inside the goggle as drawn. design.md section 8's fallback, a brow
   plate that clamps the goggle frame, attaches to the rated protector. It is a §5.6 accessory and is out of scope for
   a builder.
4. **The world lens.** Either cut its top flat (about 3.4 mm), shrink the 54 x 45 mm blank, or move the lens to clear
   the engines.
5. **The IPD slots.** "±6 mm slotted engine mounts" (section 5 a5) is read here as the engine spacing 58-70 mm, which
   is ±3 mm per engine. If it means ±6 mm per engine (spacing 52-76 mm), the 52.6 mm sleds collide below a 52.9 mm
   spacing, and the chassis grows 3 mm a side.
6. **Mass.** The printed estimate is over the 60 g cap.
7. **The OAK-FFC 4P size.** The board drawing gives 65 x 38 mm, but the docs and the data record give 62 x 38
   (CONFLICT). The larger is used.

## ASSUMED dimensions

Every ASSUMED constant in `hifi_cad_params.py`, with the first measurement or decision that replaces it. A test keeps
this table in step with the code (`assumed_table_md()`). The goggle envelope's ASSUMED values are in
`goggle_envelope.yaml`.

<!-- ASSUMED-TABLE:BEGIN -->
| Constant | Value | Unit | Replaced by | What would replace it |
|---|---|---|---|---|
| `dm_engine_world_side` | True | flag | B-53, FM-1 | the engine body and its FPC tail lean toward the world (+Y), as the drawing's eye side is not labelled and the eye side at 21-43 mm above the pupil is the wearer's brow; replace with DisplayModule's mechanical drawing requested with the driver-board quote (B-53) and the FM-1 try-on |
| `fpc_keepout_y` | 3.0 | mm | B-53, FM-1 | room in front of each engine sled for the FPC folded up to the driver board (its length and bend radius are not published); replace with DisplayModule's FPC drawing (B-53 quote) and the FM-1 fit |
| `fpc_margin` | 1.0 | mm | FM-1 | room each side of the FPC in its slot and keep-out; FM-1 fit with the delivered modules |
| `lens_seat_t` | 3.0 | mm | B-53, FM-2 | lens edge thickness envelope held in the rim groove (the -2.00 D lens is thicker at its edge than its 2.0 mm centre; edge thicknesses are not published); replace with Lensabl's written frame requirements (B-53) and FM-2 calipers on the edged lenses |
| `rim_wall` | 1.5 | mm | B-53, FM-2 | full-rim wall around each lens, MJF PA12; Lensabl's written yes to printed carriers (B-53) and the FM-2 print check replace it |
| `rim_depth` | 4.0 | mm | B-53 | rim depth along Y (lens edge plus a lip each side); Lensabl's frame requirements (B-53) replace it |
| `seat_lip` | 0.8 | mm | B-53 | how far each rim lip reaches over the lens edge; Lensabl's frame requirements (B-53) replace it |
| `cam_t` | 12.0 | mm | FM-2 | FFC module depth with its lens and the IMX378 AF actuator (not published on any page read; the STEP files are in luxonis/oak-hardware DM0260_OAK-FFC-CBA/3D_Models, not reachable); replace with FM-2 calipers on the delivered modules |
| `cam_baseline` | 64.0 | mm | FM-3 | the OV9282 pair sits above the pupils, at the engine spacing; design.md build step 2 says 'a fixed baseline' with no value; FM-3 checks the near limit of stereo depth at the chosen baseline |
| `ffc_fold_allow` | 10.0 | mm | FM-2 | FFC length used up by each fold and the connector ends; FM-2 fit with the delivered cables |
| `drv_l` | 95.0 | mm | B-53 | the quoted board's outline is not published; envelope = the larger length of two DisplayModule boards, DM-ADTTR-028 '95 × 19 mm' (https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1.js, store JSON read 2026-12-05) and DM-ADTTR-034 83.16 x 38.53 mm; replace with the quoted board's drawing (B-53) |
| `drv_w` | 38.53 | mm | B-53 | envelope width from DM-ADTTR-034 83.16 x 38.53 mm (https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-034_Datasheet.pdf PDF p.5 sec. 3.3, read with curl 2026-12-05); replace with the quoted board's drawing (B-53) |
| `drv_t` | 4.7 | mm | B-53 | envelope height from DM-ADTTR-034, 4.7 mm overall over a 1.2 mm board (https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-034_Datasheet.pdf PDF p.5 sec. 3.3); replace with the quoted board's drawing (B-53) |
| `drv_standoff` | 3.0 | mm | B-53 | standoff under the driver board for its back-side parts; replace with the quoted board's drawing (B-53) |
| `standoff_inset` | 3.0 | mm | B-53 | driver-board standoffs inset from the board outline; replace with the quoted board's mounting holes (B-53) |
| `standoff_w` | 3.0 | mm | B-53 | square standoff post side; replace with the quoted board's mounting holes (B-53) |
| `wall` | 1.5 | mm | FM-2, FM-15 | sled, tray and post walls in MJF PA12; FM-2 weighs the print, FM-15 checks it holds the parts through bend-over and head-shake |
| `clr_fit` | 0.3 | mm | FM-2 | per-side clearance of the engine pockets and part seats for MJF PA12; the FM-2 first print with the delivered parts replaces it |
| `rail_t` | 2.5 | mm | FM-15 | top rail thickness under the driver board; FM-15 (no flex in the engine spacing) |
| `post_w` | 4.0 | mm | FM-15 | side post thickness along X; FM-15 |
| `side_clr` | 1.0 | mm | FM-2 | clearance between the posts and the widest engine sled or world-lens rim; FM-2 first print |
| `ledge_w` | 3.0 | mm | B-53 | end ledges under the engine housing's side lugs (the drawing's lowest engine points sit at the module's X ends); replace with DisplayModule's mechanical drawing (B-53) |
| `m2_clear_d` | 2.2 | mm | FM-2 | 2.0 mm nylon screw (data/hifi-parts.yaml#seeed-grove-screw-nut-pack-114020101.contents: 'PM2.0xH5.0mm nylon screw') plus 0.2 mm print clearance; FM-2 first print |
| `tab_h` | 6.0 | mm | FM-15 | lens-carrier tab and bridge height; FM-15 |
| `post_bottom_z` | -8.0 | mm | FM-15 | lowest point of the side posts, below the carrier tabs; FM-15 |
| `brow_gap` | 2.0 | mm | FM-21 | air gap between the driver board and the brow bar floor (heat, FM-21) |
| `brow_floor_t` | 2.0 | mm | FM-15 | brow bar floor thickness; FM-15 |
| `pocket_wall_h` | 3.0 | mm | FM-2 | low pocket walls locating the OAK board and camera modules on the brow bar (their retention is not designed: the camera hole pattern is not published); FM-2 first print |
| `temple_half_spacing` | 72.0 | mm | FM-15, FM-1 | temple arms 144 mm apart, at the sides of the head; FM-15 try-on (the arms pass under the goggle's face seal, which FM-1 checks) |
| `arm_len` | 120.0 | mm | FM-15 | straight temple arm length behind the hinge block; FM-15 try-on |
| `arm_t` | 3.0 | mm | FM-15 | temple arm thickness along X; FM-15 |
| `arm_h` | 8.0 | mm | FM-15 | temple arm height along Z; FM-15 |
| `gap_wall_min` | 1.0 | mm | FM-1 | least gap from any head-unit part to the goggle body's inner walls, room for the elastomer body to flex while donning; FM-1 try-on replaces it |
| `gap_lens_min` | 3.0 | mm | FM-1 | least static gap from any head-unit part to the goggle lens; design.md section 11 FM-1 passes only a static gap larger than the measured lens deflection, and no deflection figure is published; FM-1 replaces it |
<!-- ASSUMED-TABLE:END -->
