# LoFi measurement harnesses (M1, M3, M4)

Backlog B-86. Three tools for the first methods after delivery, in the designs/lofi/design.md section 8 forms:

| File | Method | What it does |
|---|---|---|
| `lofi_m1.py probe` | M1 | POSTs cue-size texts with sequence ids to men-g2-ble-gateway at queue intervals 100/50/20/8 ms, 1,000 per interval. Logs host monotonic and unix send and reply times, the reply body and, optionally, a GPIO marker edge per send. |
| `lofi_m1.py analyse` | M1 | Reads OpenHantek6022 CSV exports. Finds each marker edge, or maps the probe's send log onto the trace when there is no marker channel. Takes the first photodiode threshold crossing after each start. Reports median, p95 (numpy linear) and bootstrap 95% CIs, with pass/fail at 260 ms (Pi host) and 250 ms (phone). |
| `lofi_m1.py synth` | - | A DRYRUN fixture of scope CSVs and a send log with known latencies, for rehearsal and the tests. |
| `lofi_m3.py` | M3 | Counts dropped frames and the achieved fps from `rpicam-vid --save-pts` files, rpicam `--metadata` JSON or a Picamera2 JSONL log. Modes: 4608 x 2592 at 14.35 fps and 2304 x 1296 at 56.03 fps, 10 min each. |
| `lofi_m4.py` | M4 | Times the decide step: the label matcher's string compare, `Engine.observe` and the render of each cue with the guard check, over at least 10,000 cue events from 10 exported sessions. |
| `lofi_measure_common.py`, `lofi_measure_gpio.py`, `lofi_measure_ws.py` | - | The record writer, statistics, the DRYRUN rule, the GPIO marker backends (`none`, `mock`, libgpiod v2), and the standard-library WebSocket logger behind `probe --ws-raw`. |

Tests: `build/lofi/tests/test_lofi_measure.py`. They need no hardware: they use synthetic CSV and pts files, the loopback mock gateway, a mock GPIO, and a fake libgpiod and Picamera2.

## Rules for every run

- **A dry run is not a measurement** (CYCLE.md).
  - Output goes only to `--out DIR` or `$ARGLASSES_OUT`.
  - A directory inside the repository, or under any `measurements/` folder, is refused before anything is written.
- **Every file begins with the line `DRYRUN` unless all the real-unit conditions hold:**
  - `--unit-id` and `--by` are given;
  - the host is a Raspberry Pi 5 (`/proc/device-tree/compatible`, the `lofi_bringup.py` rule);
  - `--dry-run` is not set;
  - no input file begins with `DRYRUN`;
  - the run follows the protocol:
    - M1 probe: 1,000 sends against the real gateway, with `--gateway-config` read and its `ble.text_queue_interval_ms` equal to the run's interval.
    - M1 analyse: at least 1,000 paired events, no missed event, `--max-latency-ms` not below 1,000, a `--send-log` from a real probe run whose interval equals its gateway config, no sign of photodiode ripple (more crossings than starts) and a debounce below half the send spacing.
    - M3: at least 600 s, not `--synth`, and no `--fps` or `--gap-factor` override.
    - M4: at least 10,000 cue events.

  The record's `dryrun_reason` lists every condition that failed.
- **Record form.** Every record is a one-item YAML list in the designs/README.md measurement form:
  - `id, value, unit, stat, readings, n, method, instrument, unit_id, date, by`, then `backs:` (P15(c)).
  - `date` is the capture day where the tool can read it (the probe run, the probe log's first send for analyse, a live M3 or M4 run), or `--date`; otherwise it is the analysis day and `date_kind` says so. Give `--date` when you analyse files captured on another day.
  - After those come `date_kind`, `tool`, `tool_sha256` (the code that ran) and the run details.
  - More than 200 readings go to `<name>_readings.txt` next to the record, one number per line.
- **A record without `DRYRUN` is still only a candidate.** You review it, copy it into `measurements/lofi/` and list the unit in `measurements/lofi/units.yaml`. It counts only after the cycle log lists it and the red team checks it. These tools never write into `measurements/`.
- **Name the instrument** with `--instrument <data/ record id>`. Defaults on a real run:
  - M1 probe, M3 and M4: `data/lofi-parts.yaml#rpi-5-2gb` (the host clock).
  - M1 analyse: `data/lofi-first-article-kit.yaml#kit-hantek-6022be`, with `#kit-thorlabs-det36a2` listed under `instruments`.

```bash
export ARGLASSES_OUT=$HOME/arglasses-runs/$(date +%Y%m%d)   # outside the repository
```

## Setup on the Pi

- **libgpiod v2 bindings for `--gpio gpiod`.** The distro's `python3-libgpiod` may be the v1 API, which the tool refuses, and a plain `pip install` into the system Python can be blocked. Use a venv that keeps the system packages, so `python3-picamera2` stays importable for M3:
  ```bash
  python3 -m venv --system-site-packages ~/m1venv && ~/m1venv/bin/pip install 'gpiod>=2.1.0'
  ```
  PyPI `gpiod` 2.1.0 is the first 2.x (v2 API) release; 2.6.0 ships manylinux aarch64 wheels for Python >= 3.10 (https://pypi.org/pypi/gpiod/json, read 2026-12-05). Run the tools with `~/m1venv/bin/python3`.
- **The `gpio` group.** The user needs it for /dev/gpiochip* (`sudo usermod -aG gpio $USER`, then log in again).
- **`--ws-raw`** needs nothing extra: the logger is standard library only.

## Run order on delivery

This follows STATE.md "First on delivery": M27 (firmware first), M1, M3, M28, M23, M7-M10, M12-HF, M26. M4 is not on that list. It needs no glasses, so run it on the Pi any time after M28.

### 0. M27 step 1: the gateway draws

Follow build/lofi/README.md steps 1-4:
1. Install the gateway at commit ea00f2b.
2. Free the glasses from the phone.
3. Start the gateway with `--no-gui --host 127.0.0.1`.
4. Run `lofi_bringup.py check`.

Look at the lens for HELLO. Record the firmware version by hand. M1 is meaningless until HELLO draws.

### 1a. M1 probe sweep: HTTP stability at each queue interval

Run one gateway restart per interval:
1. Set `ble.text_queue_interval_ms` in `<gateway dir>/config/gateway.yaml`.
2. Restart `gateway_server.py --no-gui --host 127.0.0.1 --debug-raw-events` (the last flag feeds `--ws-raw`; it adds WebSocket traffic, so leave it off for the photon runs in 1b).
3. Run:

```bash
for I in 100 50 20 8; do      # edit the config and restart the gateway before each
  python3 build/lofi/measure/lofi_m1.py probe --interval-ms $I --gateway-config <gateway dir>/config/gateway.yaml \
      --ws-raw --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m1_probe"
done
```

- **Spacing.** The default is the runtime's spacing: the next POST leaves at least 2 x interval after the previous reply (`runtime/lofi_g2_gateway.py` CueDispatcher).
- **Pattern.** Even sequence ids are a dense ten-line screen. Odd ids are a one-line screen.
- **Each record** (`m1_probe_i<I>.yaml`, value = p95 of the HTTP round trip) holds:
  - the HTTP failures by kind;
  - whether the log order held;
  - `at_risk_of_replacement` and `expected_replaced_model`.
- **The limitation, stated in every record:** the gateway answers every POST with `{"accepted": true, "mode": "fast_text", "queued": true}` (men-g2-ble-gateway ea00f2b).
  - Its queue keeps only the newest pending text. It pops one text per interval plus the BLE write, and resends the last one once when nothing is pending (client.py L127, L993-998).
  - No endpoint or event reports a replacement or a draw. `GET /api/status` `page.current_text_content` is set when a text is queued, not sent (client.py L1031).
  - With `--debug-raw-events` the gateway broadcasts the glasses' raw response packets on `/ws` (`glasses.raw_packet`, API.md section 4; gateway_server.py L849). These time BLE traffic but carry no sequence id, and a resend draws a response too. Start the gateway with `--debug-raw-events` for the sweep and add `--ws-raw`: the probe logs them to `m1_probe_i<I>_raw.jsonl` (host monotonic time, hex, service byte; Even Hub is 0xE0) and counts them in the record's `ws_raw`. Whether the G2 answers each text update once is UNVERIFIED, so the probe still claims no replacement count.
  - So the probe counts HTTP failures and order, and estimates the sends at risk from the send gaps. The model's BLE write time is (n - 1) x 8 ms + n x an ASSUMED per-write time (0 ms), with n = ceil((text bytes + Even Hub framing) / 236) packets: 17 B of protobuf framing for a 128-byte-plus text, derived from the gateway's encoder (protocol/even_hub.py update_text_message, protobuf.py), and the gap only between packets (transport.py L21-34; client.py L1672-1673). The dense probe text (293 B) is 2 packets, so 8 ms.
  - At 8 ms the runtime's 2 x interval spacing (16 ms) equals the modelled drain period of a dense text (8 + 8 ms), so any per-write time puts every send at risk there; at 20 ms there is 32 ms of slack.
- **Seeing drops.** Only the photodiode or 240 fps video of the sequence ids shows that a cue was not drawn.
  - Run the same command with the scope wired (below) and `--gpio gpiod`.
  - Analyse the sweep captures with **`--debounce-ms 5`**: below half the shortest send spacing (16 ms at the 8 ms interval). The 20 ms default merges successive cues there and inflates the missed count; the analyser warns, and keeps the record DRYRUN, when the debounce is at least half the median start spacing.
  - A spacing under two G2 frames (33 ms; `data/cots-display-glasses.yaml#even-realities-g2.refresh_hz` 60) can merge cues on the display itself, so a deficit at 8 ms may be the display, not the gateway.
  - Then compare `starts` and `pd_crossings` per file in the analyse record's `files` list. A deficit means cues were not drawn.
  - At this spacing more than one cue is in flight, so the per-event pairing is not a latency figure. The analyser prints that warning.
- **"Stable"** (design.md M1) means no dropped and no reordered cue in 1,000 sends. The minimum stable interval is the lowest one that meets this.

### 1b. M1 photon runs: at 100 ms and at the minimum stable interval

```bash
python3 build/lofi/measure/lofi_m1.py probe --interval-ms 100 --gateway-config <gateway dir>/config/gateway.yaml \
    --gpio gpiod --marker-mode toggle --spacing-ms 600 --n 3000 --unit-id <Pi serial> --by <initials> \
    --out "$ARGLASSES_OUT/m1_100"
# capture and export the scope CSVs while it runs (below), then:
python3 build/lofi/measure/lofi_m1.py analyse --csv "$ARGLASSES_OUT"/m1_100/scope_*.csv \
    --send-log "$ARGLASSES_OUT"/m1_100/m1_probe_i100_sends.jsonl --time-base marker \
    --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m1_100/analyse"
```

**`--n 3000`.** OpenHantek captures only the 10 s frame you export, so the sends made while each export dialog is open are in no file. Run about 3,000 sends (about 30 min at 600 ms) and keep exporting until analyse reports at least 1,000 paired events; the record stays DRYRUN below that.

**`--send-log` with `--time-base marker`** ties the record to the probe run: it copies the run's interval and gateway config into `probe_run` and takes the capture date from the first send. Without it the record stays DRYRUN.

**`--spacing-ms 600`** keeps one cue in flight, so each photodiode step pairs with its own send.
- It is a tool setting: about 2 x the 293 ms on-paper worst at the default interval (design.md section 2a, M1 convention).
- Raise it if the analyser warns that the median latency exceeds the start spacing.

**Marker.** The GPIO line toggles just before each POST, so every edge on CH1 is a send. A rising edge is a dense screen, so the photodiode should brighten (`--pd-polarity same`).
- The log keeps the marker write times before and after each send (`marker_to_send_us`).
- The write latency of libgpiod v2 from Python on a Pi 5 is not published. The logged gap is the evidence.

**Second time base (no marker channel), `--time-base sendlog`.**
1. Run the probe with `--gpio gpiod --marker-mode none --anchor-every 8`. The line then drives an LED placed where the photodiode sees it, and pulses it with 1 s of quiet before and after, every 8 sends: an anchor period of about 2 s + 8 x (0.6 s + round trip), about 6.9 s at `--spacing-ms 600`, so every 10 s file holds at least one. (`--anchor-every 16` gives about 11.7 s, longer than a file.) `--anchor-every` needs a GPIO line: with `--gpio none` the probe refuses it.
2. Analyse with `--send-log <..._sends.jsonl>`.

The analyser finds the anchor pulses on the photodiode channel. Each anchor's width codes its index: 5, 6.5, 8 or 9.5 ms for index mod 4 (three samples per step at 2 kS/s), logged as `pulse_ms`. Each file is matched to the first send-log anchor at or after the previous file's whose widths fit, so exports need not be contiguous, but they must be under 4 anchor periods (about 28 s) apart; otherwise pass `--anchor-start` with one index per file. The analyser then maps the host send times onto the file with a linear fit (offset only when a file holds one anchor), and notes any file where fewer than 90% of the whole-window starts pair (cues not drawn, or the wrong anchor). This path is UNVERIFIED on the bench: the LED, its series resistor and its placement are not designed.

**Pass.** p95 <= **260 ms** on the Pi-host branch (`--branch pi-host`, the default), or <= **250 ms** on the phone branches (`--branch phone`), with no missed event.
- 260 ms: `data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch.photon_budget_pi_host_ms` = 600 - (543 - 176 - 17 - 10).
- 250 ms: `...#...photon_budget_with_relay_ms`.
- design.md section 2a and the section 8 M1 row set the pass on p95. The data record's notes say "Compare the median; report p95". design.md governs; the record also reports the median verdicts (`pass_median_pi_host_260`, `pass_median_phone_250`), informational only.
- All verdicts are printed and kept in `report` (`pass_pi_host_260`, `pass_phone_250`); every verdict is false while any event is missed.
- The exit code is 0 only on a pass.
- A missed event, `--max-latency-ms` below 1,000, photodiode ripple (more crossings than starts) or a debounce of half the send spacing or more keeps the record DRYRUN: each would make the paired p95 optimistic.

**Not built: the other M1 cases.** design.md M1 also asks for:
- an ALERT then a CUE posted 20 ms apart;
- the first cue after connecting;
- a cue sent while the G2 dashboard is visible;
- every run under full load: `glasses.mic_audio` streaming and a crop upload every 5 s over 2.4 GHz Wi-Fi.

Start the load yourself and name it in the review. The records say these conditions are `conditions_not_checked`. The probe's warm-up POST (sparse, 1 s before the first timed send) keeps the page rebuild out of the timed sends. It is not a timing of the first cue.

### 2. M3: frame rate and drops through the LAN kit

On the Pi 5, with the Camera Module 3 through the LAN extender:

```bash
rpicam-vid --version          # record it: v1.8.0+ stamps --save-pts from FrameWallClock
python3 build/lofi/measure/lofi_m3.py --mode full   --run --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m3"
python3 build/lofi/measure/lofi_m3.py --mode binned --run --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m3"
```

- **What `--run` executes:** `rpicam-vid -t 605000 -n --width W --height H --framerate F --codec yuv420 -o /dev/null --save-pts ... --metadata ... --metadata-format json --flush`.
  - `-t` is the run plus 5 s, because rpicam-vid counts the timeout from camera start (apps/rpicam_vid.cpp), so the frame span is always shorter than `-t`; with `-t 600000` every record would stay DRYRUN as shorter than 600 s. `--picamera2` runs the same 5 s longer.
  - It counts from the metadata's SensorTimestamp when that parses, and falls back to the pts file.
  - `--framerate` is passed because rpicam-apps otherwise fixes 30 fps (core/options.hpp DEFAULT_FRAMERATE).
  - If rpicam-vid is not installed, the tool exits 2 and writes nothing.
- **Picamera2 path.** `--picamera2` logs per-frame metadata with two buffers, as in design.md. Its JSONL, live or read back with `--input`, is the only input that carries arrival times, so it is the only one that also writes the hand-off record (`m3_<mode>_transfer_record.yaml`).
  - Only a **full-mode** run at the nominal 14.35 fps backs `latency.fast.transfer`: the leaf follows one full-resolution frame period (`latency.fast.capture`). A binned or `--fps` run's hand-off record backs `none: ...`.
  - SensorTimestamp is the start of exposure of the first row (raspberrypi/libcamera control_ids_core.yaml), so the hand-off figure also holds ExposureTime. The record gives the values with ExposureTime subtracted too (`minus_exposure_ms`), for a designer to choose.
- **Existing files.** `--input FILE` reads a pts file, a metadata JSON or a JSONL log.
- **Drops.** A drop is a gap longer than 1.5 nominal frame periods. Each gap counts once; round(gap / period) - 1 estimates the frames lost. `--fps` or `--gap-factor` overrides keep the record DRYRUN.
- **Achieved fps** is (N - 1) / span. The record's readings are the fps of each whole 60 s window, with stat `mean`.
- **Backs:**

  | Mode | Record backs |
  |---|---|
  | full | `camera.fps` |
  | binned | `data/sensing-compute-power.yaml#rpi-camera-module-3.camera_fps` |

### 3. M28 (RAM)

See build/lofi/README.md step 6 (`lofi_bringup.py m28`).

### 4. M4: decide step (any time on the Pi)

```bash
python3 build/lofi/measure/lofi_m4.py --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m4"
```

- **Input.** It exports 10 WL-1 sessions (seeds 3-12, `--seed`, `--seeds`) with `python3 -m assistant.session --export`, or replays `--session FILE ...`.
- **What it times,** per observation, with `time.perf_counter_ns`: the engine thread's work from a read observation to a cue ready to POST, where M1 starts:
  - the design's label matcher (`ai.policy.label_matcher`, `exact`) on object observations;
  - `Engine.observe`;
  - `CueRenderer.render` of each alert, with `assistant.guard`'s check (the runtime does it on the engine thread, `lofi_g2_gateway.py` CueDispatcher.submit, and no other latency.fast leaf holds it).
- **Readings** are the cue events: observations that returned an alert (the fast path's decide). Every observation and the object (label) observations are reported in `all_events_ms` and `object_events_ms`. On this x86 host the cue events' p95 is about 0.15 ms against 0.004 ms over every observation: rendering dominates.
- Passes over all sessions repeat until 10,000 cue events are timed; the record gives `passes`, `distinct_observations` and `distinct_cue_events`. Timer ticks are timed separately (first pass) and are not in the readings.
- **Output.** It prints the median and p95 in ms. The record (value = p95) backs `latency.fast.decide`. design.md's M4 row says "engine step plus string compare"; the render and guard are added because they sit on the same path before M1's start.
- The exported sessions are simulator output and begin with DRYRUN; each session's `input_provenance` says so. That alone does not make the M4 record DRYRUN: the quantity is this host's compute time. CYCLE.md says every file a replay writes begins with DRYRUN, so the integrator rules on this.

## Wiring for M1

The Pi pins are the standard 40-pin header: pin 1 and 17 3V3, 13 GP27, 14 GND, 15 GP22 (https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/raspberry-pi/gpio-on-raspberry-pi.adoc, 'Pin names, types, and typical functions', read 2026-12-05). RP1 outputs: V_OL max 0.4 V, V_OH min 2.9 V (same page, 'Voltage specifications for GPIO pins on RP1 products'), so the 1.65 V marker threshold sits at least 1.25 V from either level. No LoFi GPIO is allocated elsewhere in designs/ or build/. The P8 confirm switch, if wired, needs another pin.

**Probe attenuation.** Set the CH1 probe switch and OpenHantek's probe setting to the same factor (x1). The analyser expects volts at the tip: a x10 probe read as x1 puts the 3.3 V marker at 0.33 V, below the 1.65 V threshold, and no edge is found.

**Parts not in the kit record** (`data/lofi-first-article-kit.yaml`), unpriced: a BNC male-male cable, a BNC tee or feed-through and the photodiode load resistor, two jumper wires to the header, the anchor LED and its series resistor (send-log base only), an eyebox holder for the photodiode, and the opaque shroud.

| Signal | Pi 5 header | To |
|---|---|---|
| Marker (time reference) | **GPIO27, pin 13** (no typical function in the Raspberry Pi pin table; its alternates are SD, DPI, JTAG and SPI6, none on by default) | Scope CH1 probe tip, 1 V/div (kit record note) |
| Ground | **GND, pin 14** | Scope CH1 and CH2 ground clips |
| Anchor LED (send-log base only) | GPIO27, pin 13, through a series resistor (ASSUMED value, not designed) | An LED that the photodiode sees |
| Optional loopback input | GPIO22, pin 15 | Not used by these tools |
| Bias for a bare photodiode (alternative only) | 3V3, pin 1 or pin 17 | Cathode of the photodiode |

**Photodiode.** The kit's Thorlabs DET36A2 (`data/lofi-first-article-kit.yaml#kit-thorlabs-det36a2`) is a biased Si detector (the kit record's name for it).
- Place it at the G2 eyebox behind the lens. Run in a dark room or under an opaque shroud, so room light through the see-through lens does not swamp the signal (kit record, ASSUMED).
- Its BNC output goes to scope CH2 across a load resistor.
- The load is sized on the bench (kit record: the G2's luminance is unmeasured until M24).
- Estimate, derived and UNVERIFIED: photocurrent I = L x Omega x (W per lm at the G2 green) x A x R, where L is 1,200 nits, Omega about 0.092 sr is the 27.5 degree canvas (2:1), A is the 13 mm2 active area (`#kit-thorlabs-det36a2.active_area_mm2`, UNVERIFIED), and the responsivity R at the G2 green (about 0.3 A/W; the kit record has only 0.65 A/W near 970 nm) and the wavelength (525 nm, about 540 lm/W) are ASSUMED. That is about 110 lx at the eyebox and about 0.8 uA for a **full-white canvas**.
  - Into 100 kOhm in parallel with the scope's 1 MOhm (90.9 kOhm), about 74 mV (81 mV without the scope's input).
  - The probe's dense screen is ten lines of `#`, not a full-white canvas, so the step is that times the lit-pixel fraction (ASSUMED about 0.2: measure on the bench), about 16 mV at 100 kOhm, about 4 LSB at 3.9 mV/LSB (`data/lofi-first-article-kit.yaml#kit-hantek-6022be.lsb_mv_at_500mv_range`). Threshold detection would be marginal there.
  - So start with the scope's 1 MOhm alone (about 160 mV step on this estimate) and lower the load only if the bright level clips at +-500 mV.
  - The 6022BE input of 1 MOhm || 25 pF is UNVERIFIED (no allowed host carries it).
- Pick CH2 volts/div so the bright level stays on screen.

**Bare-photodiode alternative** (not in the kit, UNVERIFIED): a BPW34 with its cathode to 3V3 and its anode to CH2, plus a load to ground. This is adapted from the Google WALT latency tester's screen sensor: two BPW34 "bundled as a couple to produce more current", where "a single photodiode with 1.5M resistor should provide the same result" (https://raw.githubusercontent.com/google/walt/master/hardware/README.md, read 2026-12-05). WALT's own load value is in its schematic image, not read: UNVERIFIED.

**Screen content.** Even sequence ids draw ten lines of `#` and odd ids draw one line, so the eyebox light steps once per drawn cue.
- The G2 refreshes at 60 Hz (`data/cots-display-glasses.yaml#even-realities-g2.refresh_hz`), so expect up to one 16.7 ms frame of real jitter.
- Its microLED PWM or flicker is not published. Ripple on the bright level produces extra threshold crossings that pair early and make the latencies optimistic. The analyser counts them: more photodiode crossings than 1.1 x starts + 2 per file keeps the record DRYRUN with a warning. Then smooth with `--pd-smooth-ms` (a centred moving average, which keeps a step's crossing time) or add an RC low-pass at the load, and rerun.

## Scope capture (OpenHantek6022 on the laptop)

- **Run OpenHantek on the design.md section 6 laptop, not on the Pi under test.** GUI load would perturb M1 and M28 (kit record).
- **Start it with `LC_ALL=C openhantek`**, so the CSV uses `,` separators and decimal points. The analyser also reads the `;` and decimal-comma form, U+2212 minus and empty fields.
- **Channels.** CH1 (marker) and CH2 (photodiode) on, with MATH and spectrum off. A channel that is off has no column, and the analyser stops at the first `f / Hz` column.
- **Timebase.** 500 ms/div gives 2 kS/s and a 20,000-sample record, about 10 s per export. This is derived from the OpenHantek6022 source (`SAMPLESIZE = 20000`, 10 divisions).
  - Use Normal or Single trigger on the CH1 edge.
  - Roll mode, untriggered at 200 ms/div and slower, keeps a 10,240-sample buffer. The analyser reads that too, with fewer events per file.
- **Export each capture with File > Export > CSV.** The exporter saves one frame per dialog and has no automatic naming.
  - Name the files `scope_001.csv`, `scope_002.csv` ... in capture order.
  - At 600 ms spacing a 10 s file holds about 16 sends, so 1,000 paired events need at least 60 exports (about 70, with the truncated tail of each file).
  - A file exported twice (same data) is refused.
- **Partial events.** A start whose `--max-latency-ms` window (1,000 ms) runs past the end of its file is `truncated` and is not counted, whether or not its step is in the file: keeping the ones that drew in time would drop only the slow ones. A start with no photodiode step within the window is `missed`. Any missed event fails the run.

Analyser defaults (all CLI options):

| Option | Default | Source |
|---|---|---|
| `--marker-threshold-v` | 1.65 V | derived: midpoint of the 0-3.3 V GPIO swing |
| `--marker-hysteresis-v` | 0.3 V | tool setting |
| `--pd-threshold` | auto: midpoint of the channel's p1 and p99, per file (each level needs about 1% of the samples) | tool setting |
| `--pd-hysteresis` | 0.2 x (p99 - p1) | tool setting |
| `--debounce-ms` | 20 ms | derived: at least one 16.7 ms G2 frame (60 Hz); use 5 ms for the sweep (section 1a) |
| `--pd-smooth-ms` | 0 (off) | tool setting; for ripple or PWM on the photodiode |
| `--max-latency-ms` | 1,000 ms | tool setting; lower keeps the record DRYRUN |
| `--anchor-start` | 0, then by width code | tool setting; one index per file overrides |
| `--bootstrap` | 2,000 resamples, seed 7 | tool setting (percentile CI; a rerun gives the same interval) |

## Rehearsal without hardware (all DRYRUN)

```bash
python3 build/lofi/measure/lofi_m1.py probe --mock --interval-ms 100 50 20 8 --gpio mock --spacing-ms 1 --out "$ARGLASSES_OUT/r/probe"
python3 build/lofi/measure/lofi_m1.py synth --out "$ARGLASSES_OUT/r/synth"
python3 build/lofi/measure/lofi_m1.py analyse --csv "$ARGLASSES_OUT"/r/synth/m1_synth_marker_*.csv --out "$ARGLASSES_OUT/r/a1"
python3 build/lofi/measure/lofi_m1.py analyse --csv "$ARGLASSES_OUT"/r/synth/m1_synth_pd_*.csv \
    --send-log "$ARGLASSES_OUT"/r/synth/m1_synth_sends.jsonl --out "$ARGLASSES_OUT/r/a2"
python3 build/lofi/measure/lofi_m3.py --mode full --synth 7 --out "$ARGLASSES_OUT/r/m3"
python3 build/lofi/measure/lofi_m4.py --out "$ARGLASSES_OUT/r/m4"
python3 -m pytest -q build/lofi/tests/test_lofi_measure.py
```

`m1_synth_truth.json` holds the true median and p95. Both time bases recover them within 1 ms (the tests check this).

## What a record can back, and what it cannot

- **M1 probe** (`backs: none: ...`). Its value is the HTTP round trip (enqueue, not draw), so it backs no leaf; graded as a MEASURED src at any site it gets 0. The sweep's minimum stable interval feeds `latency.fast.gateway_queue` (half that interval, the leaf's own rule) through a `derived:` src that may name the probe records.
- **M1 analyse** (`backs: latency.fast.ble_display`). The measured interval holds `gateway_queue`, `ble_display` and `display_frame` together (the design.md M1 row replaces all three). The data record's notes allow the photon figure to replace `ble_display` alone with `display_frame` kept, "conservative by up to one 17 ms frame" (and by `gateway_queue`, which is also inside it). Replacing all three needs a designer's photon leaf; then pass `--backs <that leaf>`.
- **M3** backs `camera.fps` (full) or the CM3 binned-mode spec; its hand-off record backs `latency.fast.transfer` only from a full-mode run at the nominal rate.
- **M4** backs `latency.fast.decide`.
