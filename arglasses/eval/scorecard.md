# Scorecard after cycle 0

Generated 2026-12-04 by `python3 -m eval.score` from `requirements/requirements.yaml`, `designs/*/params.yaml`, `designs/*/bom.csv` and `eval/sim_*.json`. Do not edit by hand.

Score = credit weighted by the evidence behind each number; Claimed = credit if every number were true.

| Tier | Design | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|---|
| lofi | LoFi rev0 placeholder (waveguide glance display + clip camera + Pi 5 belt pack) (rev 0) | **24.1** | 96.3 | 0.0% (0/57 sourced) | none | $939 |
| hifi | HiFi rev0 placeholder (binocular waveguide, near focus, 6DoF, eye tracking, Orin NX belt pack) (rev 0) | **24.8** | 99.3 | 0.0% (0/65 sourced) | none | $9,560 |

## lofi: LoFi rev0 placeholder (waveguide glance display + clip camera + Pi 5 belt pack)

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 0 | >= 1 | 0.00 | 0.00 | 2 | connected_tools list |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | no | == yes | 0.00 | 0.00 | 1 | design value |
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 1.72 | <= 1.5 | 0.78 | 0.00 | 2 | |1/2 - 1/0.45| D |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 1.15 | >= 1.15 | 0.98 | 0.00 | 1 | 1 + 1000 / (8000 x 0.85) |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 939 | <= 1000 | 1.00 | 0.00 | 10 | 9 lines; 0 of it already owned |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.886 | >= 0.75 | 1.00 | 0.00 | 8 | simulator, 300 runs, seed 7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.812 | >= 0.6 | 1.00 | 0.00 | 8 | simulator, 300 runs, seed 7 |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 20 | >= 12 | 1.00 | 0.00 | 6 | 2.0 mm at 400 mm x 69.8 px/deg |
| R-AI-6 | Simulated false alarms per hour of work | 0.24 | <= 2 | 1.00 | 0.00 | 6 | simulator, 300 runs, seed 7 |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.00 | 5 | design value |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 5.71 | >= 1.5 | 1.00 | 0.00 | 4 | 1 + 1000 / (250 x 0.85) |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.85 | >= 0.6 | 1.00 | 0.00 | 4 | clear state |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 0.00 | 4 | af=True, min focus 100 mm |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.827 | >= 0.7 | 1.00 | 0.00 | 4 | simulator, 300 runs, seed 7 |
| R-WER-1 | Head-borne mass (g) | 113 | <= 130 | 1.00 | 0.00 | 4 | display_glasses 40 + camera_clip 18 + cable 10 + otg_safety_glasses 45 |
| R-DSP-1 | Diagonal field of view of the display | 27 | >= 20 | 1.00 | 0.00 | 3 | published diagonal |
| R-DSP-2 | Display angular resolution (pixels per degree) | 26.9 | >= 25 | 1.00 | 0.00 | 3 | 640 px / 23.8 deg |
| R-AI-1 | Fast local check latency, event to alert (ms) | 383 | <= 600 | 1.00 | 0.00 | 3 | capture 33 + transfer 15 + ocr_infer 180 + decide 5 + ble_display 150 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 2.7 | <= 10 | 1.00 | 0.00 | 3 | simulator, 300 runs, seed 7 |
| R-WER-2 | Runtime per battery (h) | 3.49 | >= 3 | 1.00 | 0.00 | 3 | 37 Wh x 0.85 / 9.00 W |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.279 | <= 0.3 | 1.00 | 0.00 | 2 | 10 dps x 8 ms x 69.8 px/deg = 5.6 px / 20.0 px char |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 75 | >= 75 | 1.00 | 0.00 | 2 | design value |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 2,983 | <= 4000 | 1.00 | 0.00 | 2 | capture 33 + upload 300 + cloud_vlm 2500 + ble_display 150 |
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | yes | == yes | 1.00 | 0.00 | 2 | design value |
| R-AI-3 | All safety-relevant checks run with no internet (on-device or on-prem) | no | == no | 1.00 | 0.00 | 1 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | yes | == yes | 1.00 | 0.00 | 1 | design value |

Largest weighted gaps (weight x (1 - credit x confidence)): R-BUD-1 7.5 (evidence); R-AI-4 6.0 (evidence); R-AI-5 6.0 (evidence); R-SNS-1 4.5 (evidence); R-AI-6 4.5 (evidence); R-SAF-1 3.8 (evidence)

## hifi: HiFi rev0 placeholder (binocular waveguide, near focus, 6DoF, eye tracking, Orin NX belt pack)

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 0.794 | <= 0.6 | 0.78 | 0.00 | 4 | |1/0.7 - 1/0.45| D |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 9,560 | <= 10000 | 1.00 | 0.00 | 10 | 13 lines; 900 of it already owned |
| R-DSP-7 | World-locked registration error at the work (degrees) | 0.251 | <= 0.3 | 1.00 | 0.00 | 8 | rss(pose 0.15, calib 0.15, lag 30dps x 15ms x 0.3) |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.947 | >= 0.9 | 1.00 | 0.00 | 8 | simulator, 300 runs, seed 7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.921 | >= 0.85 | 1.00 | 0.00 | 8 | simulator, 300 runs, seed 7 |
| R-DSP-1 | Diagonal field of view of the display | 50 | >= 45 | 1.00 | 0.00 | 6 | published diagonal |
| R-AI-6 | Simulated false alarms per hour of work | 0.17 | <= 1 | 1.00 | 0.00 | 6 | simulator, 300 runs, seed 7 |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 2.25 | >= 1.4 | 1.00 | 0.00 | 5 | 1 + 1500 / (8000 x 0.15) |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 16.4 | >= 16 | 1.00 | 0.00 | 5 | 2.0 mm at 400 mm x 57.1 px/deg |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.00 | 5 | design value |
| R-DSP-2 | Display angular resolution (pixels per degree) | 43.4 | >= 35 | 1.00 | 0.00 | 4 | 1920 px / 44.2 deg |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 8.5 | >= 2 | 1.00 | 0.00 | 4 | 1 + 1500 / (250 x 0.80) |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.8 | >= 0.7 | 1.00 | 0.00 | 4 | clear state |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 0.00 | 4 | af=True, min focus 100 mm |
| R-AI-3 | All safety-relevant checks run with no internet (on-device or on-prem) | yes | == yes | 1.00 | 0.00 | 4 | design value |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.928 | >= 0.9 | 1.00 | 0.00 | 4 | simulator, 300 runs, seed 7 |
| R-WER-1 | Head-borne mass (g) | 170 | <= 200 | 1.00 | 0.00 | 4 | frame_and_optics 120 + cameras 25 + eye_tracking 10 + cable 15 |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.14 | <= 0.2 | 1.00 | 0.00 | 3 | 10 dps x 4 ms x 57.1 px/deg = 2.3 px / 16.4 px char |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 95 | >= 90 | 1.00 | 0.00 | 3 | design value |
| R-AI-1 | Fast local check latency, event to alert (ms) | 102 | <= 250 | 1.00 | 0.00 | 3 | capture 17 + transfer 5 + infer 60 + decide 3 + render 17 |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 1,154 | <= 1500 | 1.00 | 0.00 | 3 | capture 17 + transfer 20 + onprem_vlm 1100 + render 17 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 1.75 | <= 5 | 1.00 | 0.00 | 3 | simulator, 300 runs, seed 7 |
| R-WER-2 | Runtime per battery (h) | 3.37 | >= 3 | 1.00 | 0.00 | 3 | 99 Wh x 0.85 / 25.00 W |
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 3 | >= 2 | 1.00 | 0.00 | 2 | connected_tools list |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | yes | == yes | 1.00 | 0.00 | 2 | design value |
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | yes | == yes | 1.00 | 0.00 | 2 | design value |
| R-SAF-3 | Ingress protection of the head-worn parts (IP first digit + second digit, e.g. IP54 -> 54) | 54 | >= 54 | 1.00 | 0.00 | 2 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | yes | == yes | 1.00 | 0.00 | 2 | design value |

Largest weighted gaps (weight x (1 - credit x confidence)): R-BUD-1 7.5 (evidence); R-DSP-7 6.0 (evidence); R-AI-4 6.0 (evidence); R-AI-5 6.0 (evidence); R-DSP-1 4.5 (evidence); R-AI-6 4.5 (evidence)
