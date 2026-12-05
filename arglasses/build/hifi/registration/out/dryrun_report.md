DRYRUN
# HiFi rev 1.1 registration software: synthetic dry run (B-49, critique #12)

Generated 2026-12-05 by `python3 build/hifi/registration/hifi_dryrun.py` (seed 7). **Synthetic data, not a measurement**: no number here may back a MEASURED src, and nothing here changes a design value. FM-3, FM-4 and FM-5 (design.md section 11) measure the real errors.

## 1. AprilTag 36h11 pose (hifi_tags.py)

Camera: 1280 x 800, 80 x 55 deg (data/sensing-compute-power.yaml#luxonis-oak-d-sr (res_h_px, res_v_px, camera_hfov_deg, camera_vfov_deg); pinhole, square pixels ASSUMED, no distortion); fx = fy = 762.7 px (square pixels ASSUMED: the rounded 55 deg VFOV would give fy 768.4 px; square pixels imply 55.35 deg). Pixel density 16.0 px/deg as resolution over FOV, 13.3 px/deg at the image centre (fx x pi/180). The TopoTag camera behind the 0.20 deg term (1280 x 960, 98 deg diagonal, data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes) is, with the same pinhole model, 15.0 px/deg over its 85.2 deg HFOV and 12.1 px/deg at the centre. Tag 5 cm black-border edge (design.md FM-3; the black-edge reading is ASSUMED) at 0.40 m: about 95 px across. Render: 4x super-sampled warp, blur sigma 0.6 px, tilt 0-30 deg, centre within 15 deg of the axis (all ASSUMED). Pipeline: cv2.aruco detection, edge-line corner refinement, solvePnP SOLVEPNP_IPPE_SQUARE, then solvePnPRefineLM. Eyes at [0.032, 0.03, -0.02] m from the camera (all ASSUMED until the frame CAD).

Rotation error, degrees:

| Case | mean | median | p95 | max |
|---|---:|---:|---:|---:|
| noise-free, edge refinement + LM (n = 200; 0 above 0.05 deg) | 0.0056 | 0.0035 | 0.0200 | 0.0319 |
|   noise-free, tilt 0-10 deg (n = 53) | 0.0117 | 0.0102 | 0.0257 | 0.0319 |
|   noise-free, tilt 10-20 deg (n = 74) | 0.0044 | 0.0035 | 0.0083 | 0.0262 |
|   noise-free, tilt 20-30 deg (n = 73) | 0.0025 | 0.0017 | 0.0053 | 0.0142 |
| noise-free, edge refinement, IPPE_SQUARE without LM (10 above 0.05 deg) | 0.0135 | 0.0034 | 0.0460 | 0.4872 |
| noise-free, OpenCV CORNER_REFINE_SUBPIX only | 0.1657 | 0.1330 | 0.3826 | 0.8383 |
| 2 DN image noise, no corner noise | 0.0527 | 0.0368 | 0.1745 | 0.3359 |
| 0.05 px Gaussian corner noise (n = 200) | 0.232 | 0.174 | 0.605 | 0.997 |
| 0.1 px Gaussian corner noise (n = 200) | 0.510 | 0.356 | 1.366 | 3.050 |
| 0.25 px Gaussian corner noise (n = 200) | 1.285 | 0.930 | 3.594 | 6.658 |
| 0.5 px Gaussian corner noise (n = 200) | 2.732 | 2.051 | 7.516 | 15.234 |
| 1 px Gaussian corner noise (n = 200) | 5.967 | 3.803 | 18.518 | 38.579 |

Noise-free corner error of the detector: mean 0.0013 px; with 2 DN noise 0.0125 px.

Position error of the tag centre, by corner noise (single tag; every row also has the 2 DN image noise, so the 0 row is the detector alone). design.md section 6 reads TopoTag's 1.402 mm as a lateral error at 400 mm; both readings are given:

| Corner noise (px) | rotation mean / p95 (deg) | position mean / p95 (mm) | along sight mean (mm) | lateral mean (mm) | atan(lateral / 400 mm) mean / p95 (deg) | atan(position / 400 mm) mean / p95 (deg) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.053 / 0.175 | 0.02 / 0.06 | 0.02 | 0.00 | 0.000 / 0.001 | 0.004 / 0.008 |
| 0.05 | 0.232 / 0.605 | 0.15 / 0.36 | 0.15 | 0.02 | 0.002 / 0.004 | 0.022 / 0.051 |
| 0.1 | 0.510 / 1.366 | 0.31 / 0.68 | 0.31 | 0.04 | 0.005 / 0.010 | 0.045 / 0.097 |
| 0.25 | 1.285 / 3.594 | 0.86 / 2.02 | 0.85 | 0.08 | 0.012 / 0.024 | 0.123 / 0.290 |
| 0.5 | 2.732 / 7.516 | 1.63 / 3.78 | 1.61 | 0.18 | 0.025 / 0.051 | 0.234 / 0.541 |
| 1 | 5.967 / 18.518 | 3.28 / 7.53 | 3.22 | 0.38 | 0.054 / 0.106 | 0.470 / 1.079 |

Overlay error at the eye (deg, mean / p95; both eyes pooled), single tag. In-plane: points 0, 50 and 100 mm from the tag centre in the tag plane. Off-plane: points 50 and 100 mm from the centre along the tag normal, both sides (all ASSUMED geometry). FM-3 passes on the mean (design.md section 11):

| Corner noise (px) | in-plane 0 mm | in-plane 50 mm | in-plane 100 mm | off-plane 50 mm | off-plane 100 mm |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.000 / 0.001 | 0.001 / 0.003 | 0.003 / 0.007 | 0.006 / 0.020 | 0.013 / 0.041 |
| 0.05 | 0.003 / 0.007 | 0.006 / 0.013 | 0.012 / 0.030 | 0.028 / 0.073 | 0.057 / 0.158 |
| 0.1 | 0.007 / 0.013 | 0.012 / 0.026 | 0.025 / 0.062 | 0.061 / 0.183 | 0.126 / 0.377 |
| 0.25 | 0.017 / 0.034 | 0.030 / 0.066 | 0.065 / 0.156 | 0.154 / 0.453 | 0.317 / 0.992 |
| 0.5 | 0.033 / 0.069 | 0.060 / 0.136 | 0.132 / 0.332 | 0.327 / 0.962 | 0.674 / 2.032 |
| 1 | 0.070 / 0.137 | 0.125 / 0.291 | 0.279 / 0.757 | 0.713 / 2.203 | 1.473 / 4.504 |

ASSUMED 4-tag plate (tags at (+/-55, +/-35) mm, one PnP over all 16 corners), levers from the plate centre:

| Corner noise (px) | rotation mean / p95 (deg) |
|---:|---:|
| 0 | 0.006 / 0.012 |
| 0.25 | 0.206 / 0.425 |
| 1 | 0.758 / 1.618 |

| Corner noise (px) | in-plane 0 mm | in-plane 50 mm | in-plane 100 mm | off-plane 50 mm | off-plane 100 mm |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.001 | 0.001 / 0.002 | 0.001 / 0.003 |
| 0.25 | 0.007 / 0.014 | 0.008 / 0.017 | 0.012 / 0.026 | 0.025 / 0.058 | 0.051 / 0.124 |
| 1 | 0.026 / 0.054 | 0.031 / 0.066 | 0.048 / 0.100 | 0.093 / 0.210 | 0.188 / 0.435 |

## 2. SPAAM by DLT (hifi_spaam.py)

Display per eye 1920 x 1200, 41.3 x 25.8 deg (designs/hifi/params.yaml display.res_h_px/res_v_px/fov_h_deg/fov_v_deg), 44.5 px/deg at the centre; square pixels (fy = fx, see section 3). Alignments at 0.3-0.6 m (ASSUMED), tracker pitched 10 deg below the display axis (ASSUMED). Hartley-normalised DLT. 'Fit' is the reprojection angle on the alignment pairs; 'held-out' is the overlay error at 0.40 m on a 7 x 7 grid of points not used in the fit (mean per trial), which is what calib_err_deg (0.16 deg) stands for.

Screen-noise levels are ASSUMED sweep values (7 px is chosen to equal the 0.16 deg calib term per click, not a sourced click noise). Stylus-point noise (mm, per axis) is ASSUMED and stands in for the tag-pose error the stylus point inherits from the same tracker.

| Pairs | screen noise (px) | stylus noise (mm) | fit mean (deg) | held-out mean | held-out median | held-out p95 |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 7.12e-15 | 0.0000 | 0.0000 | 0.0000 |
| 6 | 1 | 0 | 5.29e-03 | 0.3491 | 0.1122 | 1.1498 |
| 6 | 3 | 0 | 1.60e-02 | 0.9026 | 0.3514 | 3.3928 |
| 6 | 7 | 0 | 3.77e-02 | 2.2681 | 0.8402 | 11.4753 |
| 9 | 0 | 0 | 7.42e-15 | 0.0000 | 0.0000 | 0.0000 |
| 9 | 1 | 0 | 1.64e-02 | 0.0449 | 0.0363 | 0.0996 |
| 9 | 3 | 0 | 4.93e-02 | 0.1352 | 0.1082 | 0.2956 |
| 9 | 7 | 0 | 1.15e-01 | 0.3184 | 0.2490 | 0.7163 |
| 12 | 0 | 0 | 7.74e-15 | 0.0000 | 0.0000 | 0.0000 |
| 12 | 1 | 0 | 2.01e-02 | 0.0264 | 0.0245 | 0.0455 |
| 12 | 3 | 0 | 6.04e-02 | 0.0792 | 0.0736 | 0.1352 |
| 12 | 7 | 0 | 1.41e-01 | 0.1847 | 0.1738 | 0.3235 |
| 20 | 0 | 0 | 7.78e-15 | 0.0000 | 0.0000 | 0.0000 |
| 20 | 1 | 0 | 2.34e-02 | 0.0166 | 0.0160 | 0.0257 |
| 20 | 3 | 0 | 7.02e-02 | 0.0498 | 0.0480 | 0.0773 |
| 20 | 7 | 0 | 1.64e-01 | 0.1164 | 0.1121 | 0.1810 |
| 6 (no Hartley) | 1 | 0 | 5.30e-03 | 0.3399 | 0.1143 | 1.2232 |
| 12 | 1 | 1 | 1.23e-01 | 0.1729 | 0.1504 | 0.3243 |
| 12 | 1 | 3 | 3.62e-01 | 0.5163 | 0.4515 | 0.9581 |
| 20 | 1 | 1 | 1.41e-01 | 0.1008 | 0.1003 | 0.1496 |
| 20 | 1 | 3 | 4.17e-01 | 0.2986 | 0.2930 | 0.4448 |

## 3. Side-by-side render (hifi_sbs_render.py)

Frame 3840 x 1200; per-eye fx = fy = 2547.3 px from 41.3 deg (designs/hifi/params.yaml display.res_h_px/res_v_px/fov_h_deg/fov_v_deg), square pixels (one 7.65 um pitch, data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.pixel_pitch_um). params.yaml's fov_h_deg 41.3 / fov_v_deg 25.8 are not a square-pixel pair: they imply fx / fy = 0.972 at 1920 x 1200; square pixels with fx 2547.3 give V 26.5 deg. Engines ASSUMED parallel (design.md a6 fixes neither parallel nor toed-in). Marker world-locked at 0.45 m.

| IPD | measured disparity (px) | analytic fx x IPD / Z (px) | error (px) |
|---|---:|---:|---:|
| 64 mm (vendor-recommended spacing, slot centre) | 362.285 | 362.281 | +0.0043 |
| 63 mm (ASSUMED) | 356.621 | 356.620 | +0.0006 |
| 64 mm, marker 50 mm right and 30 mm up | 362.284 | 362.281 | +0.0035 |

Per-eye offset of the marker 4.07 deg (design.md a6: 4.07 deg if one image were mirrored to both eyes). A 1 mm IPD error moves each eye's image by 0.064 deg at 0.45 m unless per-eye SPAAM absorbs it. World lock: after a 5 deg head yaw the marker centroid is within 0.0008 px of the re-projected point in both eyes (shift -222.2 / -223.5 px).

## 4. FM-5 motion-to-photon analysis (hifi_fm5.py)

Fixture `fm5_synthetic.csv`: 300 IMU events, flashes 30 ms (+/- 0.5 ms) later, photodiode sampled at 10000 Hz with a 0.2 ms rise, 2% dropped and 2% spurious flashes, half of them 2-8 ms after an event (all ASSUMED). Onsets found by threshold crossing (midway between the 1st and 99.9th percentiles), then matched in a 10-200 ms window (the 10 ms floor is ASSUMED). A spurious onset between the floor and the real flash would be taken as the response; the log cannot tell them apart.

Low-duty flashes (same fixture, flash held 16.7 ms and 8.3 ms): median 30.05 ms (true 29.93) and 30.05 ms (true 29.93).

Scope: latency only. The prediction residual (FM-5's predictor comparison) needs a pose log against platform-encoder ground truth, which is not implemented here; the R-DSP-7 rows below use the design's residual scalings, not a measured residual.

Matched 294, unmatched IMU 6, spurious onsets 6. Latency median **30.06 ms** (true median 29.93, error +0.12 ms), p95 30.88 ms, mean 30.06, min 28.72, max 31.40.

R-DSP-7 that the analysis reports at the median (pose 0.2, calib 0.16, 30 deg/s, design residual scalings; budget read from designs/hifi/params.yaml and requirements/requirements.yaml: params.yaml tracking.pose_err_deg, params.yaml tracking.calib_err_deg, params.yaml tracking.motion_to_photon_ms, params.yaml tracking.prediction_residual, requirements.yaml reference.head_rate_dps, requirements.yaml R-DSP-7 target.hifi):

| MTP | constant-rate residual | total (deg) | constant-acceleration residual | total (deg) |
|---|---:|---:|---:|---:|
| 30.1 ms (fixture median) | 0.200 | 0.313 | 0.117 | 0.277 |
| 46.7 ms (design) | 0.311 | 0.505 | 0.284 | 0.473 |

## 5. Finding for B-44 (not a design change)

- Tracker density: the OAK-D SR is 16.0 px/deg as resolution over FOV and 13.3 px/deg at the centre (pinhole), so 1 px is 0.075 deg there. The TopoTag camera behind the 0.20 deg term (1280 x 960, 98 deg diagonal; data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes) is 15.0 px/deg over its 85.2 deg HFOV and 12.1 px/deg at the centre: the OAK-D SR is not coarser, so tracker resolution is not a reason for the term to be optimistic.
- At 1 px Gaussian corner noise (n = 200, seed 7), one 5 cm tag at 0.40 m: rotation error mean 5.97 deg (p95 18.52); tag-centre position error mean 3.28 mm, 98% of it along the line of sight; lateral 0.38 mm. design.md section 6 reads TopoTag's 1.402 mm as a lateral error at 400 mm: the same reading here, atan(lateral / 400 mm), is 0.054 deg mean (p95 0.106). atan(total position / 400 mm) is 0.47 deg mean (p95 1.08), but the along-sight part moves an overlay only through the eye-camera offset.
- Overlay error at the eye at 1 px, mean (p95): in the tag plane 0.070 (0.137) deg at the tag centre, 0.125 (0.291) at 50 mm and 0.279 (0.757) at 100 mm; off the tag plane along its normal 0.713 (2.203) at 50 mm and 1.473 (4.504) at 100 mm. Tilt error moves in-plane points mostly along the line of sight, and off-plane points across it.
- Which corner noise the TopoTag AprilTag 36h11 figures correspond to in this harness depends on the metric (data/hifi-parts.yaml#topotag-apriltag-pose-benchmark.pose_position_err_mm_mean/pose_rotation_err_deg_mean/pose_rotation_jitter_deg_mean; position jitter 0.074 mm from its notes (arXiv 1908.01450 Table 4)): Table 3 mean position error 1.402 mm matches about 0.43 px; Table 4 mean position jitter 0.074 mm matches about 0.019 px; Table 4 mean rotation jitter 0.133 deg matches about 0.022 px; Table 3 mean rotation error 0.01 deg matches less than the detector-only row (0.0527 deg). Table 3 is the error between adjacent robot positions and Table 4 a frame-to-frame spread of a static tag, not absolute errors, so these are rough. 1 px is 2.4x the highest of them: a stress level, not the benchmark's level.
- Verdict (mean, the FM-3 pass statistic): at 1 px corner noise one 5 cm tag keeps the mean overlay error within 0.20 deg at in-plane 0 mm, in-plane 50 mm and exceeds it at in-plane 100 mm, off-plane 50 mm, off-plane 100 mm. Corner noise at which the mean reaches 0.20 deg: in-plane 0 mm: not reached up to 1 px; in-plane 50 mm: not reached up to 1 px; in-plane 100 mm: about 0.73 px; off-plane 50 mm: about 0.32 px; off-plane 100 mm: about 0.16 px. At the highest TopoTag-implied level (about 0.43 px) the term holds at in-plane 0 mm, in-plane 50 mm, in-plane 100 mm and is exceeded at off-plane 50 mm, off-plane 100 mm. Whether the term is optimistic for this build therefore depends on the real corner noise and on where the content sits relative to the tags, not on the tracker's pixel density. FM-3 measures the corner noise through the goggle lens; B-44 decides the tag layout and the lever arms it budgets for.
- An ASSUMED 4-tag plate fused in one PnP, at 1 px, mean (p95): 0.048 (0.100) deg 100 mm from the plate centre in its plane, 0.093 (0.210) at 50 mm and 0.188 (0.435) at 100 mm off it. A layout that spans the content cuts the lever-arm term, so B-44 could budget the pose term per layout and per lever arm (in-plane and off-plane) instead of one number.
- The synthetic detector's own corner error is 0.012 px at 2 DN noise; the real corner error (lens distortion residual through the goggle, print quality, motion blur) is unknown until FM-3.
- Noise-free renders (n = 200): rotation error mean 0.0056 deg, median 0.0035, p95 0.0200, max 0.0319; 0 of 200 above 0.05 deg. By tilt, p95 is 0.0257 deg at 0-10 deg, 0.0083 deg at 10-20 deg, 0.0053 deg at 20-30 deg. Without the LM refinement (IPPE_SQUARE's closed form alone) on the same renders and corners, the max is 0.4872 deg and 10 renders exceed 0.05 deg (by tilt bin: 10 at 0-10 deg, 0 at 10-20 deg, 0 at 20-30 deg): the difference is the solver's, not the geometry's.
- SPAAM: 6 pairs recover P exactly without noise, but at 1 px the held-out error is 0.349 deg mean, 1.150 deg p95 (12 equations for 11 unknowns); 12 pairs give 0.026 / 0.046. At an ASSUMED 7 px per click (0.157 deg at 44.5 px/deg, chosen to equal the calib term; rcICP Table 3 reports the resulting 2D reprojection error, not click noise) 20 pairs give 0.116 / 0.181 deg. With 12 pairs at 1 px plus ASSUMED stylus-point noise: 1 mm gives 0.173 / 0.324; 3 mm gives 0.516 / 0.958. The stylus point comes from the same tag tracker, so the calib and pose terms are correlated. FM-4 could collect at least 12 alignments per eye.
- FM-5 harness recovers the 30 ms fixture median within 0.12 ms (and within 0.12 ms with one- and half-frame flashes); at that median the design's arithmetic gives 0.313 deg (constant-rate) and 0.277 deg (constant-acceleration); design.md section 6 lists 0.31 and 0.277 deg for 30 ms. It measures latency only, not the prediction residual.

## 6. Running it on the J4012 (build steps 4, 6, 7)

- `python3 -m pytest -q build/hifi/registration` (no hardware).
- `python3 build/hifi/registration/hifi_dryrun.py` regenerates this report and `dryrun_results.json`.
- `hifi_tags.TagPoseEstimator(CameraConfig(dist=...)).estimate(frame)` on OAK-D SR frames once FM-3 has calibrated K and distortion through the goggle lens; `estimate_plate` for a tag plate.
- `hifi_spaam.dlt_projection(X_tracker, x_clicked)` per eye with at least 6 (better 12 or more) alignments; `reprojection_angles_deg` for the fit residual.
- `python3 build/hifi/registration/hifi_sbs_render.py --show` puts the 3840 x 1200 side-by-side frame on the HDMI output for the per-eye check (a6).
- `python3 build/hifi/registration/hifi_fm5.py fm5.csv` analyses an FM-5 event log (one clock for the IMU events and the photodiode).

