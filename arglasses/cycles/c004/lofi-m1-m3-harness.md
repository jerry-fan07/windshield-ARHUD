# Cycle 4 item lofi-m1-m3-harness: LoFi measurement harnesses (B-86): M1 gateway probe and latency analyser, M3 frame-drop counter, M4 engine-step timer

Fixer report, 2026-12-05. Builder item (backlog B-86), side lane. It retires STATE.md "Not ready: M1/M3 timing
harnesses".

## Summary

The worker built DRYRUN-safe harnesses for M1 (gateway probe, OpenHantek6022 photodiode/scope analyser, synthetic
fixture), M3 (frame-drop counter over rpicam pts, metadata JSON or a Picamera2 JSONL) and M4 (decide-step timer), with
hardware-free tests. Three red-team lenses found no fabricated numbers. They found three source facts misstated or
miscomputed:
- the gateway's opacity (it does broadcast the glasses' raw responses with `--debug-raw-events`);
- the BLE write-time model (it charged n + 1 packet gaps where the gateway sleeps n - 1);
- `gpiod>=2.0.2` (no such release on PyPI).

They also found several ways a delivery-day run would give a wrong or unqualified record:
- M3 `--run` could never be non-DRYRUN: rpicam-vid's `-t` counts from camera start.
- The send-log time base mis-mapped non-contiguous exports.
- PWM ripple, missed events, a short `--max-latency-ms` or edge truncation biased M1 latencies low without making the
  record DRYRUN.
- The 20 ms debounce merged cues in the 8 ms sweep.
- M4 timed mostly non-cue events and left out the render and guard that sit before M1's start.
- The probe record named a leaf it can only game.

I checked each against the primary source (gateway at ea00f2b, rpicam-apps, raspberrypi/documentation, PyPI, gpiozero,
Google WALT, the data records). All but five review points held. I applied the fixes inside the owned paths. That
included a stdlib `--ws-raw` logger, width-coded anchors, ripple, miss and truncation guards, the M3 run margin and an
M4 rewrite. The tests grew from 25 to 37 cases, all passing.

## Files

All under `arglasses/` and owned by this item:
- `build/lofi/measure/lofi_m1.py`: probe, analyser and synth (changed).
- `build/lofi/measure/lofi_m3.py` (changed).
- `build/lofi/measure/lofi_m4.py` (rewritten timing).
- `build/lofi/measure/lofi_measure_common.py`: `need_by` and `by` in `dry_reasons`; `date` and `date_kind` in records.
- `build/lofi/measure/lofi_measure_gpio.py`: gpiod version and GPIO27 note.
- `build/lofi/measure/lofi_measure_ws.py`: **new**, the standard-library WebSocket raw-packet logger for `probe --ws-raw`.
- `build/lofi/measure/README.md` (changed).
- `build/lofi/tests/test_lofi_measure.py`: 37 cases (was 25).

Nothing outside these paths was touched. An orchestrator snapshot commit (b379848, "WIP cycle 4: snapshot of the LoFi
measurement-harness lane in progress") already contains the edits, so `git status` shows no pending change in the owned
paths. `git diff 48cbf40 -- build/lofi/measure build/lofi/tests/test_lofi_measure.py` gives 8 files, +1096 / -238.

## Claims

Verdicts are listed as S (sources), E (engineering) and I (integrity). A dash means the lens did not rule.

| # | Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|---|
| 1 | M1 pass lines: p95 <= 260 ms (Pi host), <= 250 ms (phone) | data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch.photon_budget_pi_host_ms / .photon_budget_with_relay_ms; design.md 2a and the section 8 M1 row | confirmed (the record's note says "Compare the median") | confirmed | confirmed | README says design.md governs (p95). Report adds `pass_median_*` verdicts (informational) and `pass_rule`. Open question to reconcile. |
| 2 | Sweep 100/50/20/8 ms, 1,000 sends; "stable" = no dropped or reordered cue | design.md section 8 M1 row, section 2a | confirmed | confirmed | confirmed | none |
| 3 | Gateway reports no send, replacement or draw; the probe cannot see a replaced send | men-g2-ble-gateway ea00f2b | **refuted** | **refuted** | confirmed with omission | Restated in REPLACED_LIMITATION, the docstring and README 1a. With `--debug-raw-events`, `glasses.raw_packet` carries every non-audio packet from the glasses (gateway_server.py L849; client.py L1868-1872; API.md section 4), and each sent text is resent once on the next idle tick (client.py L127, L993-998). Read myself. New `probe --ws-raw` logs them (stdlib RFC 6455 client, `lofi_measure_ws.py`). `replaced_detectable` stays false: one response per text is UNVERIFIED. |
| 4 | BLE 236 B payload, 8 ms gap; write model (ceil(bytes/236) + 1) x 8 ms | constants.py L21; client.py L78 | confirmed (formula conflicts) | **refuted** (model) | confirmed | New model, derived from the gateway code: Even Hub framing computed from protocol/even_hub.py and protobuf.py (zeros written; 17 B for a 128 B+ text, 14 B below; container id 1 from state.py L52). Packets per transport.py L21-34 (CRC-only packet when the last chunk is exactly 236 B). Gap only between packets (client.py L1672-1673). Plus `PER_WRITE_MS` = 0, ASSUMED. Dense probe text 293 B: 310 B, 2 packets, 8 ms (was 24 ms). |
| 5 | OpenHantek6022 CSV format, 20,000 samples, 2 kS/s at 500 ms/div, roll 10,240 | exportcsv.cpp, dsosamples.h, hantekdsocontrol.cpp | confirmed | confirmed | confirmed | none |
| 6 | Analyser recovers synthetic median/p95 within 1 ms on both time bases | synth and analyse rehearsal; test | confirmed | confirmed | confirmed | Fixture changed (files end 1 s after their last send; width-coded anchors). Rerun, truth 227.281 / 292.240 ms: marker base 227.503 / 292.487, send-log base 227.565 / 292.575, 200/200 paired in both. Checked over 8 seeds x 2 bases: all 200 paired, all within 1 ms. |
| 7 | M3 modes 4608x2592 at 14.35 fps, 2304x1296 at 56.03 fps | data/sensing-compute-power.yaml#rpi-camera-module-3; cmio-camera.adoc | confirmed | confirmed | confirmed | "design.md section 1 kill fact b" corrected to "section 2" (`## 2. Kill facts`, design.md L188). |
| 8 | A drop is a gap > 1.5 nominal frame periods | item B-86 spec | confirmed | - | confirmed | `--gap-factor` or `--fps` overrides now keep the record DRYRUN. |
| 9 | rpicam-vid needs --framerate (30 fps default); v1.8.0+ stamps pts from FrameWallClock | rpicam-apps core/options.hpp, rpicam_encoder.hpp | confirmed | confirmed | confirmed (version boundary not checked by I) | Cite core/options.hpp DEFAULT_FRAMERATE. |
| 10 | M4 times the engine step + string compare over 10,000 events and backs latency.fast.decide | design.md M4 row; params latency.fast.decide | confirmed (problem: few compares) | confirmed | confirmed (problem: no render, mostly non-cue events, one session) | Rewritten; see Fixes. |
| 11 | Pi 5 header GPIOs: chip label pinctrl-rp1 (54 lines), PR #6144; line name GPIO27 | raspberrypi/linux PR #6144, pinctrl-rp1.c, bcm2712-rpi-5-b.dts | confirmed | - | unverifiable (gh api refused) | none (S read it) |
| 12 | Wiring: GPIO27 = pin 13, GND pin 14, GPIO22 pin 15, 3V3 pin 1/17 | scout 3 | confirmed | unverifiable | confirmed ("no alternate function listed" wrong) | Re-read myself: raspberrypi/documentation master gpio-on-raspberry-pi.adoc pin table. Cited in README and the gpio module. Wording now "no typical function in the pin table; alternates SD, DPI, JTAG, SPI6" (gpiozero pins/data.py PI4_GPIO27, PI5_J8 = PI4_J8; read myself). |
| 13 | Photodiode about 81 mV into 100 kOhm, 0.8 V into 1 MOhm; 6022BE 1 MOhm \|\| 25 pF | scout 3 derivation | unverifiable | unverifiable | unverifiable | README gives the formula and its ASSUMED inputs. The 13 mm2 area is now cited to the kit record (UNVERIFIED there). 74 mV with the scope's 1 MOhm in parallel (81 mV without). Lit-pixel fraction (ASSUMED about 0.2) gives about 16 mV, about 4 LSB, so the start is now the scope's 1 MOhm alone (about 160 mV). "self-biased" corrected to "biased Si detector" (kit record name). 6022BE input stays UNVERIFIED. |
| 14 | Debounce 20 ms covers one 16.7 ms G2 frame | data/cots-display-glasses.yaml#even-realities-g2.refresh_hz | confirmed | **refuted** (sweep at 8 ms) | confirmed | README 1a: analyse sweep captures with `--debounce-ms 5`. Analyser warns, and the record stays DRYRUN, when the debounce is >= half the median start spacing. Test reproduces the 16 ms case. |
| 15 | `--spacing-ms 600` is about 2 x the 293 ms on-paper worst | design.md 2a | confirmed | confirmed | confirmed | none |
| 16 | p95 is numpy linear (type 7), as calc/sources.py | calc/sources.py _p95 | confirmed | confirmed | confirmed | none |
| 17 | (gpio module) gpiod v2 = PyPI gpiod >= 2.0.2 | - | **refuted** | - | - | Re-read https://pypi.org/pypi/gpiod/json: 1.5.4 then 2.1.0, no 2.0.x. Now `>=2.1.0`; 2.6.0 has manylinux aarch64 wheels for Python >= 3.10. |
| 18 | (M3) transfer = (arrival - SensorTimestamp) - one period is params' split | libcamera control_ids_core.yaml | confirmed (holds ExposureTime; binned period wrong) | - | - | Hand-off record backs `latency.fast.transfer` only in full mode at the nominal fps, else `none: ...`. Values minus ExposureTime are reported too (`minus_exposure_ms`). |
| 19 | (M3) a 600 s `--run` gives a real record | rpicam_vid.cpp | - | **refuted** | - | Read rpicam_vid.cpp event_loop myself: start_time is taken after StartCamera and the loop stops once now - start_time > timeout. Added `RUN_MARGIN_S` = 5 s (`-t 605000`, Picamera2 sleeps the same). Test with a fake rpicam-vid whose first frame lands at 150 ms. |
| 20 | (README) 1,000 events = about 60 exports at 600 ms | exportcsv.cpp modal export | - | **refuted** | - | README 1b: `--n 3000`, keep exporting until >= 1,000 paired. |
| 21 | (M4) replays like assistant.session.run | assistant/session.py | - | confirmed | - | kept |
| 22 | (M3) binned nominal fps source "design.md section 1 kill fact b" | design.md L188/L193 | - | **refuted** | - | corrected (row 7) |

Counts over all lens verdicts: 38 confirmed, 8 refuted, 5 unverifiable.

## Rule changes

none

## Fixes made

M1 probe (`lofi_m1.py probe`):
1. **Limitation restated** (REPLACED_LIMITATION, docstring, README 1a). Facts read at ea00f2b:
   - the `glasses.raw_packet` debug channel;
   - the resend-once on the idle tick;
   - `current_text_content` is set at queue time.
2. **`--ws-raw` added** (new `lofi_measure_ws.py`, standard library only). It logs every `glasses.raw_packet` from
   `/ws` with host monotonic and unix receive times, the server seq and timestamp, the hex, and the service byte
   (packet[6]; 0xE0 = Even Hub).
   - It answers server pings, and records only counts (`ws_raw` in the summary).
   - It is refused with `--mock`. README 1a starts the gateway with `--debug-raw-events` for the sweep only.
3. **Write model rewritten from the gateway source** (`even_hub_text_bytes`, `ble_packets`, `write_estimate_ms`,
   `PER_WRITE_MS` ASSUMED 0). README now says that at 8 ms the runtime's 16 ms spacing equals the modelled drain of a
   dense text.
4. **`backs: none: ...`** for the probe record: the HTTP round trip backs no leaf. `backs_note` rewritten.
5. **`--anchor-every` without a GPIO line is refused**, and argument errors now come before the out dir is made, so
   nothing is written.
6. **`conditions_not_checked`** now says the gateway restart after the config edit is not seen (also printed).
7. **`--by`** is required for a non-DRYRUN record. The date is the first send's day (`date_kind`).

M1 analyser (`lofi_m1.py analyse`):
8. **Width-coded anchors.**
   - Anchor k pulses for 5 + 1.5 x (k mod 4) ms, logged as `pulse_ms`.
   - The analyser ties each file to the first send-log anchor whose widths match, so non-contiguous exports map
     right. Exports more than 3 anchor periods apart are noted.
   - `--anchor-start` takes one index per file as an override.
   - `ANCHOR_MAX_MS` is 12 ms. Old logs without codes fall back to sequence, with a note.
   - A file pairing under 90% of its whole-window starts is noted.
   - README: `--anchor-every 8`, about a 6.9 s period, shorter than a 10 s file.
9. **Ripple/PWM guard.**
   - `--pd-smooth-ms` adds a centred moving average.
   - More photodiode crossings than 1.1 x starts + 2 per file prints a WARNING and keeps the record DRYRUN.
   - Test: 480 Hz PWM gives a median of about 145 ms against a true 250 ms; `--pd-smooth-ms 5` restores 250 ms.
10. **Missed events and short windows.**
    - Missed events, and `--max-latency-ms` below 1,000, keep the record DRYRUN.
    - `pass_pi_host_260` and `pass_phone_250` are false while any event is missed.
    - Median verdicts are added as informational.
11. **Truncation decided before pairing:** a start whose window runs past the file end is `truncated` even if it drew.
    The synthetic fixture now leaves a 1 s tail.
12. **Debounce warning and DRYRUN reason** when the debounce is >= half the median start spacing. README 1a uses
    `--debounce-ms 5` for the sweep.
13. **Tied to the probe run.**
    - Without `--send-log` the record stays DRYRUN.
    - With it, `probe_run` copies the interval, gateway config, mock and dryrun state.
    - An interval that differs from its config, or a dryrun, mock or synthetic probe log, is off-protocol.
    - The capture date comes from the first send.
    - A CSV with the same data as another, a frame exported twice, is refused.
14. **Auto photodiode levels** are now p1/p99, not p5/p95, so a short last file still finds both levels. Found while
    re-running the rehearsal: with the new fixture, the 2-event last file lost its anchor at p5/p95. Verified over 8
    seeds x 2 time bases.
15. **`MARKER_THRESHOLD_V`** is now cited to the RP1 table I read (V_OL max 0.4 V, V_OH min 2.9 V).

M3 (`lofi_m3.py`):
16. **Run margin:** `RUN_MARGIN_S` = 5 s for rpicam-vid `-t`, its timeout, and the Picamera2 logger.
17. **Kill-fact citation** corrected to section 2. DEFAULT_FRAMERATE is cited to core/options.hpp.
18. **Hand-off record.**
    - It backs `latency.fast.transfer` only in full mode without `--fps`, else `none: ...`.
    - ExposureTime is parsed from the JSONL, and values minus exposure are reported, with the SensorTimestamp note.
19. **Overrides:** `--fps` and `--gap-factor` keep the record DRYRUN.
20. **`--by` and `--date`:** `--by` is required for a non-DRYRUN record; `--date` is added, and the capture day is used
    for live runs.

M4 (`lofi_m4.py`):
21. **Timed window:** compare + `Engine.observe` + `CueRenderer.render`, with `assistant.guard`'s check, for each alert.
    That is the engine thread's work up to M1's start (lofi_g2_gateway.py CueDispatcher.submit).
22. **Readings are cue events.** Readings are the observations that returned an alert. `all_events_ms` and
    `object_events_ms` are reported apart.
    - On this x86 host: cue events median 0.041 ms and p95 0.148 ms, against p95 0.0039 ms over every observation.
      Rendering dominates.
23. **Input:** 10 distinct exported sessions (seeds 3-12, `--seeds`).
    - The record gives `passes`, `distinct_observations` and `distinct_cue_events`, and `input_provenance` per session.
    - Tick timing is first pass only, for runtime.
    - `--by` is required for a non-DRYRUN record; `--date` is added.

Other:
24. **gpio module:** gpiod `>=2.1.0`. The GPIO27 comment is cited to the pin table and gpiozero.
25. **README additions:**
    - "Setup on the Pi" (venv with system site packages, gpiod 2.1.0+, the gpio group);
    - probe attenuation x1;
    - parts outside the kit record, listed as unpriced;
    - photodiode derivation;
    - WALT quote with URL (820 kOhm dropped as unread);
    - "What a record can back" rewritten;
    - analyser defaults table extended.
26. **Tests:** 12 new cases.
    - Coverage: anchors over non-contiguous exports and the override; anchor-every without GPIO; PWM ripple; missed and
      short window; edge truncation; duplicate CSV; debounce at 16 ms; the WebSocket logger against a loopback RFC 6455
      server; the write model; the M3 run margin with a fake rpicam-vid; M3 overrides; M4 render inside the window.
    - Updated: the probe backs, the at-risk model, M3 transfer backs (binned `none:`, full leaf, exposure), M4 cue
      events.

## Rejected review points

1. **E problem 8 and I problem 10** ask that `MARKER_THRESHOLD_V`'s RP1 levels be marked ASSUMED or UNVERIFIED.
   - Rejected: I read them on raspberrypi/documentation master, gpio-on-raspberry-pi.adoc, "Voltage specifications for
     GPIO pins on RP1 products": V_OL max 0.4 V, V_OH min 2.9 V.
   - They are now cited with the URL, as S proposed.
2. **E problem 5** asks for a HarnessError when under 90% of a file's mapped starts pair.
   - Changed to a per-file note. Missed cues are what M1 must report, and an exception would stop the analysis of
     exactly the bad runs.
   - Missed events already keep the record DRYRUN.
   - The width code now catches the wrong-anchor case directly, except for exports more than 3 anchor periods apart,
     which is noted.
3. **I problem 5(c)** asks for an off-protocol reason whenever M4 replays a session (passes > 1), or for 10,000
   distinct cue events.
   - Rejected: WL-1 yields about 7 cue events per session, so that would need about 1,400 exported sessions.
   - design.md M4 asks for 10,000 events of compute time, not 10,000 distinct inputs.
   - Mitigated with 10 distinct seeds and recorded `passes`, `distinct_observations` and `distinct_cue_events`.
4. **I problem 8** proposes asserting `at_risk_of_replacement == 19` at 8 ms with the default write estimate.
   - That figure came from the refuted (n + 1)-gap model.
   - Under the source-derived model the runtime's 16 ms spacing equals the dense text's 16 ms drain, so 0 sends are at
     risk with the ASSUMED 0 ms per write.
   - The test asserts that, and asserts 19 with any write time on top (`--write-ms 50`). The docstring is fixed as asked.
5. **E problem 12 (analyse half)** says the analyse record's default `backs: latency.fast.ble_display` "can never pass"
   and should name no current leaf. Kept, with a corrected note:
   - data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch notes explicitly allow the M1 photon figure to replace
     `ble_display` alone with `display_frame` kept, "conservative by up to one 17 ms frame" (and by gateway_queue).
   - A designer may set `ble_display.v` to the M1 figure: conservative, not gaming.
   - The old note's "would fail the 2% check" was wrong and is removed.
   - The probe half (I problem 3) is applied: `backs: none: ...`.
6. **S problem 2's constants** (`EVENHUB_OVERHEAD_B = 16` ASSUMED, `PER_WRITE_MS = 1.0` ASSUMED) were partly replaced.
   - The framing is now derived from the encoder: 17 B (or 14 B), not an assumption.
   - The per-write time stays ASSUMED but is 0 ms: neither 0 nor 1 ms has a source, and 0 keeps the model to what the
     gateway code states.
   - The README shows the effect of any per-write time at 8 ms.

## Checks

- `python3 -m pytest -q build/lofi/tests/test_lofi_measure.py`: **37 passed** (38.6 s on the final re-run after the last README edit; the M4 test takes about 19 s).
  None needs hardware.
- `python3 -m pytest -q build/lofi`: **127 passed** (90.5 s).
- `python3 -m pytest -q` (full suite, on the shared tree while other lanes landed): **1396 passed, 1 skipped, 1 failed**
  (815.7 s). The failure, `bench/tests/test_realtext.py::test_vertical_quads_are_excluded_and_reported` (`KeyError:
  'w_quad'` at bench/realtext.py:781), is not in this item's files. It passes when re-run alone at HEAD (0b53e03, which
  changed bench/realtext.py during the run), so it was a mid-run edit by another lane, not a regression from this item.
- `python3 -m calc.sources`: **0 source errors**, 1 warning (`assistant/sim/model.yaml inject_p`, not this item's file),
  749 data records.
- YAML: the item writes no YAML into the repository. Tool records are DRYRUN-first YAML in the out dir, and the tests
  parse every one after the DRYRUN line (`check_record`).
- Private sim/score check: **not applicable**. No design, params, procedure or sim model file changed; the score effect
  is none, as the item spec expects.
- README rehearsal, run in the scratchpad with `ARGLASSES_OUT`; every output file's first line is DRYRUN (82 of 82 over two runs: the first, 52 files, did all steps; the second, 30 files, re-ran synth and analyse after the p1/p99 fix):
  - probe `--mock` at 4 intervals x 1,000 sends: all accepted, in order;
  - synth: 200 events in 12 file pairs, truth 227.281 / 292.240 ms;
  - analyse: marker base 227.503 / 292.487 ms; send-log base 227.565 / 292.575 ms; 200/200 paired in both;
  - M3 `--synth 7`: 7 drops in full and binned mode;
  - M4: 10,010 cue events, 10 sessions, 143 passes; median 0.0407 ms, p95 0.148 ms on x86.
- Robustness: synth seeds 1-8 x both time bases: 200/200 paired and median and p95 within 1 ms every time.
- Grep for a MEASURED-colon literal in the owned files: none.
- Web: about 14 curls to allowed hosts (raw.githubusercontent.com for the gateway, rpicam-apps, raspberrypi/documentation,
  gpiozero and WALT; pypi.org). 0 search queries.

## Issues left

1. **Bench: what the G2 answers per text update** (B-86 remainder). Acceptance:
   - On the delivered unit, with the gateway started `--debug-raw-events`, a probe at `--interval-ms 100 --spacing-ms
     600 --n 100 --ws-raw` shows how many Even Hub (0xE0) responses arrive per text, resends included.
   - A decoder of the response field then sets `replaced_detectable` true, with a test on the recorded hex.
2. **Replace `PER_WRITE_MS` (ASSUMED 0 ms).** Acceptance: a value cited from the `--ws-raw` response timing or the
   photodiode on the bench, and the 8 ms at-risk figure rechecked.
3. **Designer: reconcile the M1 pass statistic.** The data record's note says "Compare the median; report p95";
   design.md says p95. Acceptance: one rule in both, and the harness's `pass_rule` updated to it.
4. **Designer: a photon leaf for M1** (for example `latency.fast.display_photon` in place of gateway_queue + ble_display
   + display_frame), or a derived: src naming the M1 records. Acceptance: the leaf exists, calc.sources passes, and
   `BACKS_ANALYSE` moves to it.
5. **Designer: the design.md M4 row should name the render and guard check** that M4 now times. Acceptance: the row
   reads "engine step, string compare and cue render with the guard check".
6. **Integrator ruling: may an M4 record from simulated input lose DRYRUN?** CYCLE.md says every file a replay writes
   begins with DRYRUN. Acceptance: a cycle-log ruling, or a CYCLE.md exception for compute-time records.
7. **Kit-record owner: price the parts M1 needs that are not in data/lofi-first-article-kit.yaml.** These are a BNC
   cable, a BNC tee or feed-through with the load resistor, jumpers, the anchor LED and its resistor, an eyebox holder
   and a shroud. Acceptance: records with sourced prices, or a design.md note that they are owned.
8. **Bench: the photodiode step.** Lit-pixel fraction of the dense screen (ASSUMED 0.2) and responsivity at the G2 green
   (ASSUMED 0.3 A/W). Acceptance: the measured step on CH2 at 1 MOhm, and the README estimate replaced.

## Follow-ups

- **Update build/lofi/README.md** (owner lofi-route-c-cad).
  - Index row: `| measure/ | M1 probe (with --ws-raw raw-packet log) and analyser (lofi_m1.py), M3 frame-drop counter
    (lofi_m3.py), M4 decide-step timer (lofi_m4.py); procedure, wiring and the 260/250 ms pass lines in
    measure/README.md. Records stay DRYRUN without --unit-id and --by on a Pi 5. | lofi-m1-m3-harness (B-86) |`.
  - "First on delivery", M1 row: `measure/lofi_m1.py probe` (sweep 100/50/20/8 ms with --ws-raw, one gateway restart
    each; photon runs --spacing-ms 600 --n 3000) and `measure/lofi_m1.py analyse`. Not built: the ALERT-then-CUE,
    first-cue and dashboard cases, and a full-load driver.
  - M3 row: `measure/lofi_m3.py --mode full|binned --run` or `--picamera2`.
  - M4: a row or note for `measure/lofi_m4.py`.
  - Remainders: replace "M1 probe and the M1-M4 analysis harnesses." with "M1 extra cases (ALERT then CUE 20 ms apart,
    first cue after connecting, dashboard visible), a full-load driver, an automated scope capture, and decoding the
    G2's raw responses (--ws-raw)."
  - Acceptance: the index lists measure/, and no remainder claims the M1 probe is unbuilt.
- **Add the other M1 cases to `lofi_m1.py probe`.** Acceptance: a mock-gateway test logs each case's sends with distinct
  case tags, in order.
- **Automate the M1 scope capture.** Acceptance: 1,000 events at one interval are captured without manual export, and
  the analyser reads them.
- **Bench-verify the send-log time base** (anchor LED and series resistor sourced or measured). Acceptance: on a real
  capture, both time bases agree within 1 ms in median and p95.
- **After delivery, run M1 (sweep plus photon runs), M3 (both modes) and M4 on the Pi 5** with --unit-id and --by.
  Acceptance: non-DRYRUN candidate records in $ARGLASSES_OUT, which the user reviews and copies into measurements/lofi/.

## Open questions

- Does the G2 send exactly one Even Hub response per text update, and which response field (4/6/8/10) is the text
  update's? This decides whether `--ws-raw` can count replaced sends.
- The data record says "Compare the median", design.md says p95: which rule decides M1?
- No LoFi GPIO pin is allocated in designs/ or build/. Is GPIO27 (pin 13) acceptable for the M1 marker, given that the P8
  confirm switch needs a pin too?
- Which rpicam-apps version is on the delivered Pi OS image? From v1.8.0, --save-pts uses FrameWallClock; the tool
  prefers SensorTimestamp from --metadata.
- The write latency of libgpiod v2 from Python on a Pi 5, the per-write BLE time and the G2's PWM/flicker are all
  unpublished. Each needs a bench check: the logged `marker_to_send_us`, the `--ws-raw` timing, and the CH2 ripple with
  the analyser's crossing count.
- May an M4 compute-time record from replayed simulator sessions lose DRYRUN (CYCLE.md "Dry runs are not
  measurements")?
