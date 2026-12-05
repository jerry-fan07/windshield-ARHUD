# Cycle 3 item hifi-registration-sw: HiFi registration software on synthetic data before any waveguide is bought: AprilTag pose, SPAAM DLT, side-by-side render, FM-5 analysis

Fixer report, 2026-12-05. Backlog B-49; targets R-DSP-7 (0.504 deg against 0.3), the HiFi pose term 0.20 deg
(`designs/hifi/params.yaml` tracking.pose_err_deg) and critique #12. Everything here is synthetic (DRYRUN). No
design value, data file, params file or src was changed, and no number below may back a MEASURED src.

## Summary

The worker's lane (`build/hifi/registration/`) holds four modules (AprilTag pose, SPAAM DLT, 3840 x 1200
side-by-side render, FM-5 latency analysis), a shared helper, a dry-run driver and their tests. Three red-team lenses
refuted the B-44 verdict ("the 0.20 deg term looks optimistic for a 16 px/deg tracker"). I checked it and they are
right. The TopoTag camera behind the term (1280 x 960, 98 deg diagonal) is 15.0 px/deg H and 12.1 px/deg at the
centre, so the OAK-D SR (16.0 / 13.3) is not coarser. The old verdict also compared p95 values with a mean term, and
it called atan(total position error / 400 mm) "the design's reading". design.md reads TopoTag's 1.402 mm as a
lateral error, and here 98 % of the total is along the line of sight.

The verdict is now worked out from the numbers and states its conditions. It uses the mean, because FM-3 passes on
"mean <= 0.20 deg".
- At 1 px corner noise one 5 cm tag keeps the mean overlay error within 0.20 deg at the tag centre (0.070) and 50 mm
  away in its plane (0.125). It exceeds 0.20 deg 100 mm away in plane (0.279) and at 50 / 100 mm off the tag plane
  (0.713 / 1.473). The off-plane points are new this round: the engineering lens found that every lever point had
  lain in the tag plane, the most favourable direction.
- The mean reaches 0.20 deg at about 0.73 px corner noise for the in-plane 100 mm point, 0.32 px for the off-plane
  50 mm point and 0.16 px for the off-plane 100 mm point.
- In this harness the TopoTag figures correspond to these corner-noise levels: Table 3's 1.402 mm mean position
  error to about 0.43 px, and Table 4's jitter to about 0.02 px. 1 px is therefore a stress level.

So the term holds for content in a tag's plane, and is exceeded for content 50 mm or more off it, at the corner
noise the benchmark implies. It depends on the real corner noise (FM-3) and on the tag layout and lever arms (B-44),
not on tracker density.

Other fixes:
- solvePnPRefineLM now runs after IPPE_SQUARE. Noise-free renders give max 0.032 deg and 0 of 200 renders above
  0.05 deg, against max 0.487 deg without the refinement. Acceptance 2 is now met on every render, not only in
  aggregate.
- FM-5 onset detection works with one-frame flashes (before: 7,423 false onsets and a 9.6 ms median).
- A minimum-latency floor rejects early glints.
- A crash on cv2.calibrateCamera's (1, 5) distortion array is fixed.
- The budget terms are read from params.yaml at run time.
- Pixels are square.
- Six source labels were corrected.

The item suite has 45 tests, all passing. The full suite is not green because of failures in other items' files
(see Checks). The repo-root `.gitignore` still hides the whole lane from git, and only the integrator can fix that.

## Files

All under `arglasses/build/hifi/registration/` (the item's only owned path), plus this report.

| File | State |
|---|---|
| `hifi_common.py` | edited: IPD and eye-offset comments, `EYE_X_HALF_SPACING_M` (ASSUMED), `load_budget()` / `BUDGET_DEFAULTS`, `intrinsics_from_fov(square_pixels=)`, `implied_vfov_deg()`, requirements key fixed |
| `hifi_tags.py` | edited: solvePnPRefineLM, `_undistort` takes arrays, `square_pixels` camera, `NORMAL_LEVER_ARMS_M` / `normal_points`, lateral reading, per-bin counts above 0.05 deg, TAG_SIZE_M labelled ASSUMED |
| `hifi_spaam.py` | edited: square-pixel display K, stylus-noise docstring |
| `hifi_sbs_render.py` | edited: square-pixel K, implied-VFOV outputs, "parallel engines" labelled ASSUMED, IPD wording |
| `hifi_fm5.py` | edited: 1st / 99.9th percentile threshold with a no-flash ValueError, `MIN_LATENCY_S` floor, in-window spurious flashes in the fixture, scope note, DRYRUN marker on CLI output |
| `hifi_dryrun.py` | edited: findings rewritten (mean throughout, two position readings, off-plane levers, TopoTag camera and equivalence, conditional verdict), 0.05 px sweep level, IPPE-only row, stylus-noise SPAAM rows, low-duty FM-5 rows, labels |
| `out/dryrun_report.md`, `out/dryrun_results.json`, `out/fm5_synthetic.csv` | regenerated (each begins with DRYRUN) |
| `tests/test_hifi_reg_tags.py` | edited: all-bins / p95 / max assertions, LM test, off-plane and lateral assertions, square-pixel and distortion-array tests |
| `tests/test_hifi_reg_fm5.py` | edited: design-input R-DSP-7 test, budget-load test, low-duty, flat-trace, min-latency, in-window spurious and CLI DRYRUN tests |
| `tests/test_hifi_reg_sbs.py` | edited: square-pixel / implied-VFOV test |
| `tests/test_hifi_reg_spaam.py`, `tests/test_hifi_reg_outputs.py` | unchanged |
| `cycles/c003/hifi-registration-sw.md` | this report (written as the fixer step instructs) |

## Claims

Lenses: S = sources, E = engineering, I = integrity. "c" confirmed, "R" refuted, "u" unverifiable. Numbers in
the claim column are the values after the fixes (seed 7, n = 200, `python3 build/hifi/registration/hifi_dryrun.py`,
2026-12-05). The old values are noted where they changed.

| # | Claim | Source | S / E / I | Fix |
|---|---|---|---|---|
| 1 | Tracker camera defaults: 1280 x 800, HFOV 80 deg, VFOV 55 deg | data/sensing-compute-power.yaml#luxonis-oak-d-sr (res_h_px, res_v_px, camera_hfov_deg, camera_vfov_deg); test_camera_defaults_are_the_oak_d_sr_record | c / c / c | K now uses square pixels, f from the 80 deg HFOV (ASSUMED: the record lists no pixel size). fy 762.7 instead of 768.4 px; implied VFOV 55.35 deg |
| 2 | OAK-D SR 16.0 px/deg as resolution over FOV, 13.3 px/deg at the centre (fx 762.7 px), 1 px = 0.075 deg | derived from #1, pinhole | c / c / c | none |
| 3 | Tag 5 cm black-border edge at 0.40 m | design.md section 11 FM-3; data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes | c / c / c | The black-edge reading is now labelled ASSUMED. FM-3 must print a 5 cm black-border edge |
| 4 | Noise-free renders: rotation error mean 0.0056, median 0.0035, p95 0.0200, max 0.0319 deg; 0 of 200 above 0.05 deg; tilt-bin p95 0.0257 / 0.0083 / 0.0053 (was mean 0.0128, max 0.2846, bin p95 0.159 / 0.012 / 0.008) | DRYRUN out/dryrun_results.json tags.noise_free | c / c / c (E refuted the sub-claim "near-frontal error is from geometry, not the pipeline") | solvePnPRefineLM added after IPPE_SQUARE. Same renders without LM: max 0.4872 deg, 10 above 0.05 deg, all in the 0-10 deg bin. The test now asserts aggregate p95, max and every bin |
| 5 | CORNER_REFINE_SUBPIX alone: mean 0.166, p95 0.383 deg (was 0.245 / 0.894) | DRYRUN tags.noise_free_opencv_subpix_only | c / c / c | values regenerated (LM and square pixels) |
| 6 | 1 px corner noise, single tag: rotation 5.97 / 18.52 deg (mean / p95); position 3.28 mm mean, 98 % along sight, lateral 0.38 mm; atan(lateral / 400 mm) 0.054 / 0.106 deg; atan(total / 400 mm) 0.47 / 1.08 deg (was 6.25 / 16.27, 3.65 mm, 0.52 / 1.34) | DRYRUN tags.corner_noise_sweep[1.0] | c / c / c (I: "the design's reading" is a loose attribution) | Both readings reported. design.md section 6 and the params note read 1.402 mm "as a lateral error at 400 mm", so the lateral reading is the comparable one |
| 7 | Overlay at the eye at 1 px, mean / p95. In plane: 0.070 / 0.137 (0 mm), 0.125 / 0.291 (50 mm), 0.279 / 0.757 (100 mm). Off plane: 0.713 / 2.203 (50 mm), 1.473 / 4.504 (100 mm) | DRYRUN tags.corner_noise_sweep registration_deg_by_lever_mm / _by_normal_lever_mm; eye offsets ASSUMED (hifi_common.py) | c / c / c (E: all levers were in plane) | Off-plane levers added (NORMAL_LEVER_ARMS_M, ASSUMED) to the single-tag and plate runs, with a test |
| 8 | Verdict for B-44 (restated). Mean throughout. At 1 px one 5 cm tag stays within 0.20 deg at in-plane 0 and 50 mm and exceeds it at in-plane 100 mm and off-plane 50 / 100 mm. Break-even corner noise: about 0.73 px (in-plane 100 mm), 0.32 px (off-plane 50 mm), 0.16 px (off-plane 100 mm). In-plane 0 and 50 mm do not reach 0.20 deg up to 1 px. At the highest TopoTag-implied level (about 0.43 px) the term holds in plane and is exceeded off plane. Not a tracker-density effect | derived from rows 6-7 and the TopoTag rows (#9a) against designs/hifi/params.yaml tracking.pose_err_deg 0.20 (read at run time); FM-3 pass "mean <= 0.20 deg" (design.md section 11). A finding, not a design change | R / R / R | findings() rewritten. One statistic (mean), p95 for information. Every sentence is computed from the JSON, including the "not coarser" clause and the holds / exceeded lists |
| 9a | TopoTag camera 1280 x 960, 98 deg D: 15.0 px/deg over its 85.2 deg HFOV, 12.1 px/deg at the centre. In this harness its Table 3 1.402 mm corresponds to about 0.43 px corner noise, its Table 4 jitter (0.074 mm, 0.133 deg) to about 0.019 / 0.022 px, and its Table 3 0.010 deg rotation error lies below the detector-only row (0.053 deg). 1 px is 2.4x the highest of these | data/hifi-parts.yaml#topotag-apriltag-pose-benchmark (specs read at run time; 0.074 mm from its notes, arXiv 1908.01450 Table 4); pinhole arithmetic | new (raised by S, E, I) | Added to report section 1 and the findings |
| 9 | ASSUMED 4-tag plate at 1 px: rotation 0.758 / 1.618 deg; overlay in-plane 100 mm 0.048 / 0.100, off-plane 50 mm 0.093 / 0.210, 100 mm 0.188 / 0.435 deg (was in-plane 100 mm 0.049 / 0.104, rotation 0.80 / 1.72) | DRYRUN tags.plate; layout ASSUMED until the tag-plate drawing (design.md section 10 step 2) | c / c / c | off-plane columns added |
| 10 | Detector corner error 0.0125 px at 2 DN (was 0.0130), 0.0013 px noise-free | DRYRUN tags.detector_noise_only; render constants ASSUMED | c / c / c | none |
| 11 | SPAAM DLT recovers P exactly from 6 / 7 / 9 / 12 noise-free pairs (fit about 7e-15 deg) | tests/test_hifi_reg_spaam.py; DRYRUN spaam.results | c / c / c | Display K now square-pixel; the test still passes |
| 12 | SPAAM held-out at 0.40 m, 1 px (mean / p95): 6 pairs 0.349 / 1.150; 9 pairs 0.045 / 0.100; 12 pairs 0.026 / 0.046; 20 pairs 0.017 / 0.026. ASSUMED 7 px per click (0.157 deg): 20 pairs 0.116 / 0.181. 12 pairs at 1 px plus ASSUMED stylus noise: 1 mm 0.173 / 0.324, 3 mm 0.516 / 0.958; 20 pairs: 0.101 / 0.150 and 0.299 / 0.445 | DRYRUN spaam.results; alignment depths, pitch, click and stylus noise ASSUMED | c / c / c (S: 7 px unlabelled; E: no stylus noise) | SPAAM_NOISE_PX labelled ASSUMED (7 px chosen to equal the calib term); stylus-noise rows added; the calib and pose terms are correlated (finding) |
| 13 | Display per eye fx = fy = 2547.3 px from fov_h_deg 41.3 at 1920 px; 44.5 px/deg. params.yaml's 41.3 / 25.8 are not a square-pixel pair (fx/fy 0.972); square pixels imply V 26.5 deg | designs/hifi/params.yaml display (read at run time); data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.pixel_pitch_um (7.65 um, one pitch) | c / c / c (S, E: K anisotropic 2.8 %) | `square_pixels` used for the display (SBS, SPAAM) and the tracker. Implied VFOV reported. Follow-up for designer-hifi |
| 14 | Default render IPD 64 mm, the vendor-recommended spacing and the centre of the +/-6 mm IPD slots. 63 mm ASSUMED is the second case | data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.ipd_recommended_mm; design.md a5, build step 2 | c / c / c for the value; S and I refuted "a5 fixes the engines at 64 mm" | Comment reworded: a5 analyses 64 mm; slots make it per user (FM-19). SBS row relabelled "vendor-recommended spacing, slot centre" |
| 15 | Eyes at (+/-32, 30, -20) mm from the tracker camera, all ASSUMED until the frame CAD | none (design.md section 7 puts the OAK-D SR "at the brow" and the IMX519 at the brow centre) | u (S) | x was labelled sourced; now ASSUMED (`EYE_X_HALF_SPACING_M`), and the report says "all ASSUMED" |
| 16 | SBS disparity at 0.45 m: 362.285 vs analytic 362.281 px (64 mm, +0.004), 356.621 vs 356.620 (63 mm), off-axis 362.284 (+0.0035) | DRYRUN sbs; 2547.3 x IPD / 0.45 | c / c / c (E: self-consistent, not independent) | none. The limitation is noted in Issues left |
| 17 | Per-eye marker offset 4.07 deg at 0.45 m (design.md a6); 1 mm IPD error = 0.064 deg per eye | atan(32/450), atan(0.5/450) | c / c / c | The docstring's "engines are parallel (a6)" is now ASSUMED: a6 analyses parallel and toed-in engines and fixes neither |
| 18 | FM-5 fixture (300 events, 2 % dropped, 2 % spurious with half of them 2-8 ms after an event): median 30.055 vs true 29.930 ms (+0.125), p95 30.875; 294 matched, 6 unmatched, 6 spurious. One-frame (16.7 ms) and half-frame (8.3 ms) flashes: median 30.054 ms | DRYRUN fm5; fixture constants ASSUMED | c / c / c (E: short flashes break the threshold; spurious flashes never exercised) | Threshold at the 1st / 99.9th percentile midpoint with a no-flash ValueError; MIN_LATENCY_S 10 ms (ASSUMED) floor; in-window spurious flashes in the fixture; tests for 16.7 / 8.3 ms, a flat trace, the floor and the documented limitation |
| 19 | R-DSP-7 restated: 0.313 (constant-rate) and 0.277 (constant-acceleration) at 30 ms; 0.505 at 46.7 ms; design.md section 6 gives 0.31 / 0.277 / 0.504 (it rounds the residual first) | designs/hifi/params.yaml tracking.* and requirements/requirements.yaml reference.head_rate_dps, R-DSP-7 target.hifi, read at run time (load_budget); calc/metrics.py registration_err | c / c / c (I: BUDGET hard-coded, test circular) | load_budget() reads params / requirements with a fallback and records `budget.source`. The design-arithmetic test uses explicit design inputs, and a separate test checks the run-time load |
| 20 | Repo-root `.gitignore` line 79 `build/` ignores all of `arglasses/build/`: git tracks 0 files there. `!arglasses/build/` after it re-includes the tree with `*.pyc` still ignored; `git add -f` would also stage `__pycache__/*.pyc` | `git check-ignore -v` -> `.gitignore:79:build/`; `git ls-files arglasses/build` = 0; scratch repo (re-checked by the fixer 2026-12-05) | c / c / c | Outside the item: integrator. The `git add -f` alternative is dropped |
| 21 | HiFi rev 2 (working tree) moves tracking to OAK-FFC 4P + 2x OV9282, the same 1280 px / 80 / 55 deg geometry | git diff designs/hifi/params.yaml; data/hifi-parts.yaml#luxonis-oak-ffc-ov9282 (working tree) | c / c / c | none (follow-up preset) |
| 22 | Full suite (fixer run, 2026-12-05 03:17 UTC): 765 passed, 1 failed (eval/test_sources.py::test_url_and_placeholders, from another item's calc/sources.py) | `python3 -m pytest -q -p no:cacheprovider` | R / c / c (S counted 685 passed, 2 failed) | Reported with date and every failing test, attributed |

## Rule changes

none

## Fixes made

1. **B-44 verdict** (all three lenses, refuted). `hifi_dryrun.findings()` is rewritten:
   - It uses the mean throughout (FM-3 passes on the mean) and shows p95 for information.
   - It gives both readings of the position error: lateral, the design's reading, is 0.054 deg at 1 px; total is
     0.47 deg, 98 % of it along the line of sight.
   - It adds the TopoTag camera's density (15.0 / 12.1 px/deg against 16.0 / 13.3), read from the record notes.
   - It adds the corner noise at which each TopoTag figure is matched, read from the record at run time.
   - It lists the corner noise at which each lever's mean reaches 0.20 deg.
   - It gives a conditional verdict that names the levers that hold and those that fail at the highest
     TopoTag-implied noise.
   - Every clause is computed. The old p95-vs-mean test (`g[lv]["p95"] > pose`, `["50"]["p95"] > pose`) is gone.
2. **Off-plane lever arms** (E). `NORMAL_LEVER_ARMS_M = (0.05, 0.10)` (ASSUMED) and `normal_points()` are added.
   Single-tag and plate runs report `registration_deg_by_normal_lever_mm`, and the report tables have off-plane
   columns. A test asserts off-plane 50 mm > in-plane 50 mm at 1 px.
3. **solvePnPRefineLM after IPPE_SQUARE** (E). Noise-free max fell from 0.285 to 0.032 deg, with 0 renders above
   0.05 deg (10 without LM on the same renders). The test asserts mean, median, p95, max, the count and all three
   tilt bins (I). An LM-vs-IPPE test and an IPPE-only report row are added. The open question about acceptance 2
   is closed.
4. **FM-5 threshold** (E). `detect_onsets` takes the midpoint of the 1st and 99.9th percentiles and raises
   ValueError when the span is under 10 robust sigmas. 16.7 and 8.3 ms flashes recover 30.05 ms; they gave 7,423
   onsets / 9.57 ms before.
5. **FM-5 spurious onsets** (E). `match_latencies(min_latency_s=0.010)` (ASSUMED, below the 30 ms floor) skips early
   glints. The fixture places half its spurious flashes 2-8 ms after an event. The limitation (an onset between
   10 ms and the real flash is taken) is stated in the docstring and the report and pinned by a test.
6. **Distortion array crash** (E). `_undistort` accepts `cv2.calibrateCamera`'s (1, 5) array.
   `CameraConfig.dist: tuple | np.ndarray | None`. A test runs zeros and k1 = -0.05 on a distorted render.
7. **Square pixels** (S, E). `intrinsics_from_fov(square_pixels=)` (default False for the bare helper) and
   `implied_vfov_deg()` are added. CameraConfig, SbsConfig and `hifi_spaam.display_K` default to square pixels,
   citing the single 7.65 um pitch. The report states that params.yaml's 41.3 / 25.8 deg imply fx / fy = 0.972 and
   that square pixels give V 26.5 deg. Tests are added.
8. **Budget read at run time** (E, I). `load_budget()` reads params.yaml tracking.* and requirements.yaml
   `reference.head_rate_dps` and R-DSP-7 `target.hifi`, falls back to `BUDGET_DEFAULTS`, and records `source`. The
   report prints the source. The R-DSP-7 test uses the design's explicit inputs (no longer circular), and a
   separate test covers the load and the fallback.
9. **Labels** (S, I).
   - IPD comment: a5 analyses 64 mm; the slots make the spacing per user.
   - Eye x is now ASSUMED; the report says "all ASSUMED until the frame CAD".
   - TAG_SIZE_M black-edge reading is ASSUMED.
   - "Engines parallel" is ASSUMED.
   - SPAAM_NOISE_PX is ASSUMED, with the 7 px rationale.
   - The SBS row label is "vendor-recommended spacing, slot centre".
   - `requirements.yaml ref.` is corrected to `reference.`.
10. **SPAAM stylus noise** (E). Rows are added for 12 and 20 pairs at 1 px with 1 and 3 mm (ASSUMED). The finding
    notes that the calib and pose terms are correlated.
11. **FM-5 scope and DRYRUN marker** (E, I). The docstring, report and JSON (`scope`) say the harness measures
    latency only. `main()` prints DRYRUN first and adds `"DRYRUN": true` when its input CSV is a DRYRUN file, and
    when it runs the built-in fixture. A test is added.
12. **Sweep** gained a 0.05 px level so the off-plane break-even can be interpolated.
13. `out/*` regenerated (deterministic, seed 7; 2 min 23 s).

## Rejected review points

- **E, problem "FM-5 spurious": place in-window spurious flashes at +5 to +20 ms with a 10 ms floor.** Partly
  rejected. Flashes between 10 and 20 ms would be matched as the response. With the fixture's 50 ms pulse they
  would also mask the real onset through `min_gap_s`. The "median within 1 ms" test would then pass while the
  matcher was wrong on those events. I placed them at 2-8 ms, which exercises the floor. The 10-30 ms case is
  pinned by a test as a stated limitation, not hidden in the median.
- **E, problem "B-44 verdict": the threshold "off-plane content needs corner noise below about 0.05 px".** Not
  adopted as worded. That threshold comes from the off-plane 50 mm p95. The sources and integrity lenses (and FM-3's
  "mean <= 0.20 deg") call for one statistic, the mean. On the mean the off-plane break-even is about 0.32 px
  (50 mm) and 0.16 px (100 mm). The p95 values are still printed in every table.
- **S, problem "square pixels": default `square_pixels=True` in `intrinsics_from_fov`.** I kept the bare helper's
  default at False (it is a generic FOV-to-K function) and set square pixels as the default in every config that
  uses it (CameraConfig, SbsConfig, display_K). The effect is what S asked for.
- **I, problem "B-44 verdict": "the term is optimistic for points 100 mm or more from a single tag".** Superseded,
  not wrong. With the off-plane points added, the 1 px failures also include 50 and 100 mm off the plane. At the
  benchmark-implied noise the in-plane 100 mm point holds and the off-plane points fail.
- No reviewer number was found wrong. The S / I figures for the old pipeline (Table 4 between the 0 and 0.1 px
  rows; 0.5 px about 1.51 mm) are superseded by the regenerated values in rows 6 and 9a.

## Checks

| Command | Result |
|---|---|
| `cd arglasses && python3 -m pytest -q -p no:cacheprovider build/hifi/registration` | 45 passed (about 29 s) |
| same with cv2 blocked (`sys.modules['cv2'] = None`) | 34 passed, 1 skipped (tag module skips; the dry run reports tags as skipped) |
| `ruff check --select F,E9,B build/hifi/registration` | All checks passed |
| `python3 build/hifi/registration/hifi_dryrun.py` | regenerated out/*; each file begins with DRYRUN; 2 min 23 s |
| `python3 -m calc.sources` | 0 source errors, 1 warning (assistant/sim/model.yaml, not this item), 707 data records; calc.sources does not scan build/ |
| YAML validation | not needed: no YAML written |
| `cd arglasses && python3 -m pytest -q -p no:cacheprovider` (full suite, 2026-12-05) | 765 passed, 1 failed in 4 min 38 s (finished 03:17 UTC). The failure is `eval/test_sources.py::test_url_and_placeholders` (`check("UNVERIFIED: forum post")` grades 0.0, the test expects 0.5), from another item's working-tree change to `calc/sources.py`. Not this item's file. The sources lens's second failure (`assistant/tests/test_net_benefit.py::test_calc_sources_output_unchanged_by_the_report_files`) did not fail in this run. Counts drift as concurrent items add tests |
| private ARGLASSES_OUT sim / score | not run: no design, params, data or sim-model change (no score effect possible from build/) |
| `git check-ignore -v arglasses/build/hifi/registration/hifi_tags.py` | `.gitignore:79:build/` (lane invisible to git; integrator) |
| scratch repo: `git add -f arglasses/build` vs `!arglasses/build/` after line 79 | `-f` stages `__pycache__/*.pyc`; the negation stages only the .py |
| `git status --short` outside build/hifi/registration | this item changed no other file (the other entries belong to concurrent items) |

## Issues left

1. **The lane is invisible to git (blocker, integrator).** Insert `!arglasses/build/` directly after line 79
   (`build/`) of the repo-root `.gitignore`. Do not use `git add -f`: it stages `__pycache__/*.pyc`.
   Acceptance: `git check-ignore arglasses/build/hifi/registration/hifi_tags.py` prints nothing, and
   `git status --short arglasses/build` lists the build files and no `__pycache__` entry.
2. **The full suite is not green, from another item (integrator, with the calc/sources.py item).**
   `eval/test_sources.py::test_url_and_placeholders` fails against the working-tree `calc/sources.py`, where
   UNVERIFIED now grades 0.0. Acceptance: `python3 -m pytest -q` passes before this item's acceptance 1 is marked met.
3. **FM-5 spurious onsets inside the 10-30 ms window are taken as the response.** This is a known limitation; the
   event log cannot tell them apart. Acceptance: once the FM-5 rig exists, its procedure states photodiode shielding
   and flash-on-event only, and a histogram check (onsets 10-25 ms below 1 %) runs before the median is reported.
4. **The SBS disparity check is self-consistent, not independent (E).** The blob is drawn at the projection the
   formula uses. Acceptance: a camera-based per-eye check on the J4012 (FM-5 a6 mode) reports disparity from a
   photographed frame, DRYRUN until measured.

## Follow-ups

- **B-44 (designer-hifi): budget the pose term per tag layout and per lever arm, in plane and off plane, instead of
  one 0.20 deg number.** Use `hifi_tags.monte_carlo_single` / `monte_carlo_plate`. Acceptance: design.md section 6
  may add the 0 / 50 / 100 mm in-plane and 50 / 100 mm off-plane synthetic means as a sensitivity row, with src
  "derived: DRYRUN synthetic harness at ASSUMED <sigma> px corner noise
  (build/hifi/registration/out/dryrun_results.json)" and tag ASSUMED until FM-3. pose_err_deg keeps its current src
  until FM-3 measures it. (Reworded per I: synthetic output never becomes a derived design value.)
- **FM-3 protocol (designer-hifi): measure the corner noise through the goggle lens and report the overlay error at
  off-plane points.** Acceptance: the FM-3 row in design.md section 11 adds "corner noise (px) and mean overlay
  error at 50 mm off the tag plane". Run hifi_dryrun.py with the measured noise; the result stays DRYRUN.
- **Tag-plate drawing (HiFi build step 2).** Replace the ASSUMED `PLATE_LAYOUT_M` with the drawing's tag positions
  and rerun hifi_dryrun.py. Acceptance: the plate rows in out/dryrun_report.md cite the drawing file.
- **Frame CAD (critique #15).** Replace the ASSUMED eye offsets (x 32, y 30, z 20 mm) and the "parallel engines"
  assumption with build/hifi/cad/ values. Acceptance: `EYE_*` constants cite a CAD dimension test, and the report
  is regenerated.
- **FM-4 protocol.** Require at least 12 SPAAM alignments per eye. With 6, the held-out error at 1 px is 0.349 deg
  mean / 1.150 p95. Record the stylus-point error, because the calib and pose terms are correlated: 12 pairs with
  3 mm stylus noise give 0.516 deg mean. Acceptance: the design.md FM-4 row states the pair count and the
  stylus-tracking method, and `hifi_spaam.monte_carlo` at the measured click and stylus noise gives a held-out mean
  of 0.16 deg or less.
- **Display FOV (designer-hifi).** params.yaml's fov_h_deg 41.3 / fov_v_deg 25.8 are not a square-pixel pair for
  1920 x 1200 at one 7.65 um pitch (fx / fy 0.972); square pixels with fx 2547.3 give V 26.5 deg. Acceptance:
  fov_v_deg is restated in tangent space for 16:10 square pixels, or its note says why not.
- **Critique #12 is only partly retired (integrator logs it so).** Registration, SPAAM, render and FM-5 latency
  analysis are done (synthetic). Still open:
  - NorTronic 43536 BLE reading parser (design.md section 10 step 8);
  - Sartorius Entris II SBI-over-RS232 client, only if rev 1.1 stays (rev 2 removes the Entris);
  - DepthAI VIO / late AprilTag pose adapter;
  - FM-5 prediction-residual analyser (pose log against the platform encoder).

  Acceptance: each has recorded-input or mock-device tests under build/hifi/ that pass without hardware.
- **J4012 bring-up.** Write a DepthAI capture adapter feeding OAK frames (OV9282 in rev 2) into
  `TagPoseEstimator`, with a mock-device test. Acceptance: pytest passes without hardware, and FM-3's calibration
  (K plus the (1, 5) distortion array) loads into `CameraConfig`.
- **If HiFi rev 2 lands.** Add a `CameraConfig` preset citing data/hifi-parts.yaml#luxonis-oak-ffc-ov9282 and
  regenerate. Acceptance: the report header cites the rev-2 record, and the B-44 finding is restated for it. The
  geometry is the same, so the numbers should not move.

## Open questions

- **Acceptance 1 ("the full suite is green")** cannot be met inside this item while other items' working-tree
  changes fail their own tests (see Checks). The item's own 45 tests pass.
- **Acceptance 6's `git status` check** is vacuous until the `.gitignore` fix lands: git cannot see the lane.
- **TopoTag "outer border".** Whether it is the black edge or the white outer edge is ambiguous in arXiv 1908.01450
  section 5.1. If it is the white edge, the comparable black edge is 4 cm and every synthetic pose error is somewhat
  larger. FM-3 avoids this by printing a 5 cm black edge.
- **TopoTag metrics.** Table 3 (adjacent-position error) and Table 4 (frame-to-frame jitter) are not absolute
  errors. The harness maps them to very different corner-noise levels (about 0.43 px against about 0.02 px), so no
  single "benchmark noise level" exists. Only FM-3 settles what this build's corner noise is.
