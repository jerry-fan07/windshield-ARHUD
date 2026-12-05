# Scorecard after cycle 2

Generated 2026-12-05 by `python3 -m eval.score` from `requirements/requirements.yaml`, `designs/*/params.yaml`, `designs/*/bom.csv` and `eval/sim_*.json`. Do not edit by hand.

Score = credit weighted by the evidence behind each number; Claimed = credit if every number were true.

| Tier | Design | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|---|
| lofi | LoFi rev1.1: Even G2 A glasses + Camera Module 3 over a LAN extender + Pi 5 2 GB belt node (rev 1.1) | **65.5** | 92.1 | 53.7% (18/67 sourced) | none | $941 |
| hifi | HiFi rev1.1 Bench-Ramp: 2x DMGTX0068WUNA 50 deg array waveguide, AR-coated -/+2 D push-pull near focus, OAK-D SR tag tracking, J4012 belt, Uvex Z87.1 OTG goggle (rev 1.1) | **59.6** | 89.4 | 50.6% (15/79 sourced) | none | $9,414 |

## lofi: LoFi rev1.1: Even G2 A glasses + Camera Module 3 over a LAN extender + Pi 5 2 GB belt node

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 0 | >= 1 | 0.00 | 1.00 | 2 | connected_tools list |
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | no | == yes | 0.00 | 1.00 | 2 | design value |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | no | == yes | 0.00 | 0.50 | 1 | design value |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 63.8 | >= 75 | 0.25 | 0.50 | 2 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | yes | == yes | 1.00 | 0.00 | 1 | design value |
| R-WER-1 | Head-borne mass (g) | 132 | <= 130 | 0.98 | 0.36 | 4 | display_glasses 36 + protector 43 + camera 4 + tx_board 15 + mount 10 + cable_head_share 10 + retainers 14.2 |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.819 | >= 0.75 | 1.00 | 0.41 | 8 | simulator, 300 runs, seed 7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.7 | >= 0.6 | 1.00 | 0.41 | 8 | simulator, 300 runs, seed 7 |
| R-AI-6 | Simulated false alarms per hour of work | 0.91 | <= 2 | 1.00 | 0.41 | 6 | simulator, 300 runs, seed 7 |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.725 | >= 0.7 | 1.00 | 0.41 | 4 | simulator, 300 runs, seed 7 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 3.68 | <= 10 | 1.00 | 0.41 | 3 | simulator, 300 runs, seed 7 |
| R-WER-2 | Runtime per battery (h) | 9.03 | >= 3 | 1.00 | 0.43 | 3 | 73 Wh x 0.81 / 6.55 W |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.50 | 5 | design value |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.88 | >= 0.6 | 1.00 | 0.50 | 4 | clear state |
| R-AI-1 | Fast local check latency, event to alert (ms) | 543 | <= 600 | 1.00 | 0.50 | 3 | capture 70 + transfer 15 + ocr_detect 183 + ocr_recognize 67 + decide 5 + relay_to_phone 10 + ble_display 176 + display_frame 17 |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 3,476 | <= 4000 | 1.00 | 0.50 | 2 | capture 70 + cloud_roundtrip 3203 + relay_to_phone 10 + ble_display 176 + display_frame 17 |
| R-AI-3 | All safety-relevant checks run with no internet (on-device or on-prem) | no | == no | 1.00 | 0.50 | 1 | design value |
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 1.72 | <= 1.5 | 0.78 | 1.00 | 2 | |1/2 - 1/0.45| D |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 6.45 | >= 1.5 | 1.00 | 0.75 | 4 | 1 + 1200 / (250 x 0.88) |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 1.17 | >= 1.15 | 1.00 | 0.75 | 1 | 1 + 1200 / (8000 x 0.88) |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 941 | <= 1000 | 1.00 | 0.82 | 10 | 12 lines; 0 of it already owned |
| R-DSP-2 | Display angular resolution (pixels per degree) | 23.3 | >= 25 | 0.87 | 1.00 | 3 | 576 px / 24.7 deg |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.14 | <= 0.3 | 1.00 | 0.83 | 2 | 10 dps x 4 ms x 69.8 px/deg = 2.8 px / 20.0 px char |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 20 | >= 12 | 1.00 | 1.00 | 6 | 2.0 mm at 400 mm x 69.8 px/deg |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 1.00 | 4 | af=True, min focus 100 mm |
| R-DSP-1 | Diagonal field of view of the display | 27.5 | >= 20 | 1.00 | 1.00 | 3 | published diagonal |

Largest weighted gaps (weight x (1 - credit x confidence)): R-AI-4 3.5 (evidence); R-AI-5 3.5 (evidence); R-AI-6 2.6 (evidence); R-SNS-5 2.0 (performance); R-SAF-2 2.0 (performance); R-WER-1 2.0 (performance)

## hifi: HiFi rev1.1 Bench-Ramp: 2x DMGTX0068WUNA 50 deg array waveguide, AR-coated -/+2 D push-pull near focus, OAK-D SR tag tracking, J4012 belt, Uvex Z87.1 OTG goggle

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | no | == yes | 0.00 | 0.50 | 2 | design value |
| R-WER-1 | Head-borne mass (g) | 380 | <= 200 | 0.10 | 0.33 | 4 | optical_engines 50 + binocular_driver_board 20 + near_focus_lenses 12 + tracker_oak_d_sr 72 + world_camera_and_lan_adapter 15 + protector_goggle 96 + frame_and_strap 60 + head_cables 20 + audio_headset 35 |
| R-SAF-3 | Ingress protection of the head-worn parts (IP first digit + second digit, e.g. IP54 -> 54) | 54 | >= 54 | 1.00 | 0.00 | 2 | design value |
| R-WER-2 | Runtime per battery (h) | 2.22 | >= 3 | 0.61 | 0.38 | 3 | 99.75 Wh x 0.85 / 38.20 W |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.804 | >= 0.9 | 0.76 | 0.42 | 4 | simulator, 300 runs, seed 7 |
| R-AI-1 | Fast local check latency, event to alert (ms) | 479 | <= 250 | 0.70 | 0.50 | 3 | capture 111.1 + transfer 100.4 + infer 6.41 + ocr 130 + decide 3 + vote 111.1 + render 16.7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.781 | >= 0.85 | 0.85 | 0.42 | 8 | simulator, 300 runs, seed 7 |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.852 | >= 0.9 | 0.88 | 0.42 | 8 | simulator, 300 runs, seed 7 |
| R-DSP-7 | World-locked registration error at the work (degrees) | 0.504 | <= 0.3 | 0.80 | 0.50 | 8 | rss(pose 0.2, calib 0.16, lag 30dps x 46.7ms x 0.31) |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 88 | >= 90 | 0.90 | 0.50 | 3 | design value |
| R-AI-6 | Simulated false alarms per hour of work | 0.6 | <= 1 | 1.00 | 0.42 | 6 | simulator, 300 runs, seed 7 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 3.51 | <= 5 | 1.00 | 0.42 | 3 | simulator, 300 runs, seed 7 |
| R-DSP-1 | Diagonal field of view of the display | 47.6 | >= 45 | 1.00 | 0.50 | 6 | from 41.3x25.8 deg |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 1.62 | >= 1.4 | 1.00 | 0.50 | 5 | 1 + 686 / (8000 x 0.14) |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.50 | 5 | design value |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 4.88 | >= 2 | 1.00 | 0.50 | 4 | 1 + 686 / (250 x 0.71) |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.708 | >= 0.7 | 1.00 | 0.50 | 4 | clear state |
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 0.0505 | <= 0.6 | 1.00 | 0.50 | 4 | |1/0.44 - 1/0.45| D |
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 2 | >= 2 | 1.00 | 0.50 | 2 | connected_tools list |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | yes | == yes | 1.00 | 0.50 | 2 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | yes | == yes | 1.00 | 0.50 | 2 | design value |
| R-DSP-2 | Display angular resolution (pixels per degree) | 46.5 | >= 35 | 1.00 | 0.62 | 4 | 1920 px / 41.3 deg |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 1,184 | <= 1500 | 1.00 | 0.67 | 3 | capture 111.1 + transfer 130.2 + vit 77.4 + prefill 217.2 + decode 630.9 + render 16.7 |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 9,414 | <= 10000 | 1.00 | 0.68 | 10 | 32 lines; 1,452 of it already owned |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 0.75 | 4 | af=True, min focus 100 mm |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.14 | <= 0.2 | 1.00 | 0.83 | 3 | 10 dps x 4 ms x 70.5 px/deg = 2.8 px / 20.2 px char |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 20.2 | >= 16 | 1.00 | 1.00 | 5 | 2.0 mm at 400 mm x 70.5 px/deg |
| R-AI-3 | All safety-relevant checks run with no internet (on-device or on-prem) | yes | == yes | 1.00 | 1.00 | 4 | design value |

Largest weighted gaps (weight x (1 - credit x confidence)): R-AI-5 4.2 (performance); R-AI-4 4.0 (performance); R-DSP-7 4.0 (performance); R-WER-1 3.8 (performance); R-AI-6 2.6 (evidence); R-BUD-1 2.4 (evidence)
