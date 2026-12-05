# Scorecard after cycle 4

Generated 2026-12-05 by `python3 -m eval.score` from `requirements/requirements.yaml`, `designs/*/params.yaml`, `designs/*/bom.csv` and `eval/sim_*.json`. Do not edit by hand.

Score = credit weighted by the evidence behind each number; Claimed = credit if every number were true.

| Tier | Design | Score | Claimed | Evidence | Hard fails | BOM |
|---|---|---|---|---|---|---|
| lofi | LoFi rev1.3: Even G2 A glasses + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node, nothing on the protector (rev 1.3) | **60.9** | 85.5 | 52.5% (10/46 sourced) | none | $952 |
| hifi | HiFi rev2.1 Bench-Ramp: 2x DMGTX0068WUNA 50 deg array waveguide, AR-coated -/+2 D push-pull near focus, OAK-FFC 4P tag tracking + IMX378 AF over USB, J4012 belt, Uvex Z87.1 OTG goggle, NorTronic + Picus 2 connected tools (rev 2.1) | **58.4** | 89.5 | 47.2% (8/56 sourced) | none | $8,619 |

Wear gate (the user's records in build/<tier>/safety/, CYCLE.md Rule 5; unscored, not a safety approval): lofi wear gate: closed: no build/lofi/safety/wear-gate.yaml; hifi wear gate: closed: no build/hifi/safety/wear-gate.yaml

## lofi: LoFi rev1.3: Even G2 A glasses + strap-borne Camera Module 3 over a LAN extender + Pi 5 2 GB belt node, nothing on the protector

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 0 | >= 1 | 0.00 | 0.00 | 2 | no connected_tools entries |
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | no | == yes | 0.00 | 1.00 | 2 | design value |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | no | == yes | 0.00 | 0.50 | 1 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | no | == yes | 0.00 | 0.50 | 1 | design value |
| R-WER-1 | Head-borne mass (g) | 219 | <= 130 | 0.26 | 0.46 | 4 | display_glasses 36 + protector 57.3 + camera 4 + tx_board 15 + carrier 8 + strap 80 + cable_head_share 10 + g2_retainer 8.5 |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 63.8 | >= 75 | 0.25 | 0.50 | 2 | design value |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.598 | >= 0.7 | 0.74 | 0.35 | 4 | simulator, 300 runs, seed 7 |
| R-AI-1 | Fast local check latency, event to alert (ms) | 664 | <= 600 | 0.95 | 0.28 | 3 | capture 70 + transfer 15 + crop_localise 0 + ocr_detect 264 + ocr_recognize 67 + decide 5 + gateway_queue 50 + ble_display 176 + display_frame 17 |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.716 | >= 0.75 | 0.92 | 0.35 | 8 | simulator, 300 runs, seed 7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.576 | >= 0.6 | 0.94 | 0.35 | 8 | simulator, 300 runs, seed 7 |
| R-AI-6 | Simulated false alarms per hour of work | 1.2 | <= 2 | 1.00 | 0.35 | 6 | simulator, 300 runs, seed 7 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 3.77 | <= 10 | 1.00 | 0.35 | 3 | simulator, 300 runs, seed 7; CaptainCook4D replay (DRYRUN, unscored): 12.99/h [12.34, 13.53] |
| R-WER-2 | Runtime per battery (h) | 9.03 | >= 3 | 1.00 | 0.47 | 3 | 73 Wh x 0.81 / 6.55 W |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.50 | 5 | marking mcr-safety-og110af.z87_plus of a head-worn BOM line (grade 0.5) |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.88 | >= 0.6 | 1.00 | 0.50 | 4 | clear state |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 3,516 | <= 4000 | 1.00 | 0.50 | 2 | capture 70 + cloud_roundtrip 3203 + gateway_queue 50 + ble_display 176 + display_frame 17 |
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 1.72 | <= 1.5 | 0.78 | 1.00 | 2 | |1/2 - 1/0.45| D |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 6.45 | >= 1.5 | 1.00 | 0.75 | 4 | 1 + 1200 / (250 x 0.88) |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 1.17 | >= 1.15 | 1.00 | 0.75 | 1 | 1 + 1200 / (8000 x 0.88) |
| R-DSP-2 | Display angular resolution (pixels per degree) | 23.3 | >= 25 | 0.87 | 1.00 | 3 | 576 px / 24.7 deg |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.14 | <= 0.3 | 1.00 | 0.83 | 2 | 10 dps x 4 ms x 69.8 px/deg = 2.8 px / 20.0 px char |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 952 | <= 1000 | 1.00 | 0.86 | 10 | 14 part lines; 0 of it already owned; landed est. $1,024.16 = parts $952.44 + shipping $0.00 (0 of 0 lines read) + tax $71.72 at 0.0753; tools (not in budget) $0.00 |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 20 | >= 12 | 1.00 | 1.00 | 6 | 2.0 mm at 400 mm x 69.8 px/deg |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 1.00 | 4 | af=True, min focus 100 mm |
| R-DSP-1 | Diagonal field of view of the display | 27.5 | >= 20 | 1.00 | 1.00 | 3 | published diagonal |

Largest weighted gaps (weight x (1 - credit x confidence)): R-AI-4 4.2 (performance); R-AI-5 4.1 (performance); R-WER-1 3.4 (performance); R-AI-6 2.9 (evidence); R-AI-8 2.5 (performance); R-SNS-5 2.0 (performance)

## hifi: HiFi rev2.1 Bench-Ramp: 2x DMGTX0068WUNA 50 deg array waveguide, AR-coated -/+2 D push-pull near focus, OAK-FFC 4P tag tracking + IMX378 AF over USB, J4012 belt, Uvex Z87.1 OTG goggle, NorTronic + Picus 2 connected tools

| Req | Requirement | Value | Target | Credit | Evidence | Weight | Derivation |
|---|---|---|---|---|---|---|---|
| R-SAF-2 | Wipe-down with 70% ethanol does not damage the head-worn parts | no | == yes | 0.00 | 0.50 | 2 | design value |
| R-WER-1 | Head-borne mass (g) | 358 | <= 200 | 0.21 | 0.37 | 4 | optical_engines 50 + binocular_driver_board 20 + near_focus_lenses 12 + tracker_oak_ffc_4p 41 + ffc_camera_modules 12 + ffc_cables 12 + protector_goggle 96 + frame_and_strap 60 + head_cables 20 + audio_headset 35 |
| R-SAF-3 | Ingress protection of the head-worn parts (IP first digit + second digit, e.g. IP54 -> 54) | 54 | >= 54 | 1.00 | 0.00 | 2 | design value |
| R-AI-8 | Simulated errors that never reach their commit point (prevented by a timely pre-cue, or caught before commit) | 0.747 | >= 0.9 | 0.62 | 0.37 | 4 | simulator, 300 runs, seed 7 |
| R-WER-2 | Runtime per battery (h) | 2.34 | >= 3 | 0.67 | 0.39 | 3 | 99.75 Wh x 0.85 / 36.20 W |
| R-AI-1 | Fast local check latency, event to alert (ms) | 413 | <= 250 | 0.78 | 0.33 | 3 | capture 66.7 + transfer 123.4 + infer 6.41 + ocr 130 + decide 3 + vote 66.7 + render 16.7 |
| R-AI-5 | Simulated errors caught before their commit point (fraction of injected errors) | 0.732 | >= 0.85 | 0.74 | 0.37 | 8 | simulator, 300 runs, seed 7 |
| R-AI-4 | Simulated error recall over all use cases (fraction of injected errors alerted) | 0.802 | >= 0.9 | 0.76 | 0.37 | 8 | simulator, 300 runs, seed 7 |
| R-DSP-7 | World-locked registration error at the work (degrees) | 0.301 | <= 0.3 | 1.00 | 0.25 | 8 | rss(pose 0.21, calib 0.16, lag 30dps x 33.3ms x 0.144) |
| R-AI-6 | Simulated false alarms per hour of work | 0.89 | <= 1 | 1.00 | 0.37 | 6 | simulator, 300 runs, seed 7 |
| R-AI-7 | Simulated confirmation prompts ("I could not see X, please confirm") per hour | 4.38 | <= 5 | 1.00 | 0.37 | 3 | simulator, 300 runs, seed 7; CaptainCook4D replay (DRYRUN, unscored): 11.50/h [11.07, 11.89] |
| R-SNS-4 | Voice input works in hangar noise (max noise level with usable ASR, dBA) | 88 | >= 90 | 0.90 | 0.50 | 3 | design value |
| R-DSP-1 | Diagonal field of view of the display | 47.6 | >= 45 | 1.00 | 0.50 | 6 | from 41.3x25.8 deg |
| R-DSP-4 | Overlay contrast ratio on the sunlit ramp (with dimming if fitted) | 1.62 | >= 1.4 | 1.00 | 0.50 | 5 | 1 + 686 / (8000 x 0.14) |
| R-SAF-1 | Eye protection to ANSI Z87.1 is kept (rated glasses, or worn with rated protection without gaps) | yes | == yes | 1.00 | 0.50 | 5 | marking uvex-stealth-otg-s3970hs.z87 of a head-worn BOM line (grade 0.5) |
| R-DSP-3 | Overlay contrast ratio at the lab bench, (overlay + background) / background | 4.88 | >= 2 | 1.00 | 0.50 | 4 | 1 + 686 / (250 x 0.71) |
| R-DSP-5 | See-through transmittance of the clear (undimmed) state | 0.708 | >= 0.7 | 1.00 | 0.50 | 4 | clear state |
| R-DSP-6 | Focus mismatch between the virtual image and the work at 45 cm (dioptres) | 0.0505 | <= 0.548 | 1.00 | 0.50 | 4 | |1/0.44 - 1/0.45| D |
| R-SNS-5 | Connected-instrument readings (torque wrench, pipette, balance) can feed the checker | 2 | >= 2 | 1.00 | 0.50 | 2 | 2 counted (priced part line, range covers a procedure value, live interface): norbar-nortronic-43536, sartorius-picus-2-lh-747041 |
| R-WER-3 | Battery can be swapped without a reboot (hot swap or external pack) | yes | == yes | 1.00 | 0.50 | 2 | design value |
| R-SAF-4 | Glasses are tethered or retained so they cannot become FOD | yes | == yes | 1.00 | 0.50 | 2 | design value |
| R-AI-2 | Scene-understanding (VLM) check latency (ms) | 1,155 | <= 1500 | 1.00 | 0.56 | 3 | capture 66.7 + transfer 146 + vit 77.4 + prefill 217.2 + decode 630.9 + render 16.7 |
| R-BUD-1 | Complete build cost within the tier budget (market price of every part) | 8,619 | <= 10000 | 1.00 | 0.70 | 10 | 30 part lines; 1,452 of it already owned; landed est. $9,267.90 = parts $8,618.90 + shipping $0.00 (0 of 0 lines read) + tax $649.00 at 0.0753; tools (not in budget) $0.00 |
| R-DSP-2 | Display angular resolution (pixels per degree) | 46.5 | >= 35 | 1.00 | 0.75 | 4 | 1920 px / 41.3 deg |
| R-SNS-3 | Motion blur while reading, as a share of a 2 mm label character's height | 0.14 | <= 0.2 | 1.00 | 0.83 | 3 | 10 dps x 4 ms x 58.8 px/deg = 2.4 px / 16.8 px char |
| R-SNS-1 | Pixels across a 2 mm label character at 40 cm (world camera, in focus) | 16.8 | >= 16 | 1.00 | 1.00 | 5 | 2.0 mm at 400 mm x 58.8 px/deg |
| R-SNS-2 | Camera can focus at the working distance (AF or near-fixed focus <= 350 mm) | yes | == yes | 1.00 | 1.00 | 4 | af=True, min focus 100 mm |
| R-AI-3 | All safety-relevant checks run with no internet (on-device or on-prem) | yes | == yes | 1.00 | 1.00 | 4 | design value |

Largest weighted gaps (weight x (1 - credit x confidence)): R-AI-5 4.9 (performance); R-AI-4 4.8 (performance); R-DSP-7 4.5 (performance); R-WER-1 3.6 (performance); R-AI-6 2.8 (evidence); R-AI-8 2.7 (performance)
