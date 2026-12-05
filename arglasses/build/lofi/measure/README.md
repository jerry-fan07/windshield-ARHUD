# LoFi measurement harnesses (M1, M3, M4)

Backlog B-86. Three tools for the first methods after delivery, in the designs/lofi/design.md section 8 forms:

| File | Method | What it does |
|---|---|---|
| `lofi_m1.py probe` | M1 | POSTs cue-size texts with sequence ids to men-g2-ble-gateway at queue intervals 100/50/20/8 ms, 1,000 per interval. Logs host monotonic and unix send and reply times, the reply body and, optionally, a GPIO marker edge per send. |
| `lofi_m1.py analyse` | M1 | Reads OpenHantek6022 CSV exports. Finds each marker edge, or maps the probe's send log onto the trace when there is no marker channel. Takes the first photodiode threshold crossing after each start. Reports median, p95 (numpy linear) and bootstrap 95% CIs, with pass/fail at 260 ms (Pi host) and 250 ms (phone). |
| `lofi_m1.py synth` | - | A DRYRUN fixture of scope CSVs and a send log with known latencies, for rehearsal and the tests. |
| `lofi_m3.py` | M3 | Counts dropped frames and the achieved fps from `rpicam-vid --save-pts` files, rpicam `--metadata` JSON or a Picamera2 JSONL log. Modes: 4608 x 2592 at 14.35 fps and 2304 x 1296 at 56.03 fps, 10 min each. |
| `lofi_m4.py` | M4 | Times the decide step: the label matcher's string compare plus `Engine.observe`, over at least 10,000 events from an exported session. |
| `lofi_measure_common.py`, `lofi_measure_gpio.py` | - | The record writer, statistics, the DRYRUN rule, and the GPIO marker backends (`none`, `mock`, libgpiod v2). |

Tests: `build/lofi/tests/test_lofi_measure.py`. They need no hardware: they use synthetic CSV and pts files, the loopback mock gateway, a mock GPIO, and a fake libgpiod and Picamera2.

## Rules for every run

- **A dry run is not a measurement** (CYCLE.md).
  - Output goes only to `--out DIR` or `$ARGLASSES_OUT`.
  - A directory inside the repository, or under any `measurements/` folder, is refused before anything is written.
- **Every file begins with the line `DRYRUN` unless all the real-unit conditions hold:**
  - `--unit-id` is given;
  - the host is a Raspberry Pi 5 (`/proc/device-tree/compatible`, the `lofi_bringup.py` rule);
  - `--dry-run` is not set;
  - no input file begins with `DRYRUN`;
  - the run follows the protocol:
    - M1 probe: 1,000 sends against the real gateway, with `--gateway-config` read and its `ble.text_queue_interval_ms` equal to the run's interval.
    - M1 analyse: at least 1,000 paired events.
    - M3: at least 600 s and not `--synth`.
    - M4: at least 10,000 events.

  The record's `dryrun_reason` lists every condition that failed.
- **Record form.** Every record is a one-item YAML list in the designs/README.md measurement form:
  - `id, value, unit, stat, readings, n, method, instrument, unit_id, date, by`, then `backs:` (P15(c)).
  - After those come `tool`, `tool_sha256` (the code that ran) and the run details.
  - More than 200 readings go to `<name>_readings.txt` next to the record, one number per line.
- **A record without `DRYRUN` is still only a candidate.** You review it, copy it into `measurements/lofi/` and list the unit in `measurements/lofi/units.yaml`. It counts only after the cycle log lists it and the red team checks it. These tools never write into `measurements/`.
- **Name the instrument** with `--instrument <data/ record id>`. Defaults on a real run:
  - M1 probe, M3 and M4: `data/lofi-parts.yaml#rpi-5-2gb` (the host clock).
  - M1 analyse: `data/lofi-first-article-kit.yaml#kit-hantek-6022be`, with `#kit-thorlabs-det36a2` listed under `instruments`.

```bash
export ARGLASSES_OUT=$HOME/arglasses-runs/$(date +%Y%m%d)   # outside the repository
```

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
2. Restart `gateway_server.py --no-gui --host 127.0.0.1`.
3. Run:

```bash
for I in 100 50 20 8; do      # edit the config and restart the gateway before each
  python3 build/lofi/measure/lofi_m1.py probe --interval-ms $I --gateway-config <gateway dir>/config/gateway.yaml \
      --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m1_probe"
done
```

- **Spacing.** The default is the runtime's spacing: the next POST leaves at least 2 x interval after the previous reply (`runtime/lofi_g2_gateway.py` CueDispatcher).
- **Pattern.** Even sequence ids are a dense ten-line screen. Odd ids are a one-line screen.
- **Each record** (`m1_probe_i<I>.yaml`, value = p95 of the HTTP round trip) holds:
  - the HTTP failures by kind;
  - whether the log order held;
  - `at_risk_of_replacement` and `expected_replaced_model`.
- **The limitation, stated in every record:** the gateway answers every POST with `{"accepted": true, "mode": "fast_text", "queued": true}`.
  - Its queue keeps only the newest text and drains once per interval.
  - No endpoint or WebSocket event reports a send, a replacement or a draw (men-g2-ble-gateway ea00f2b).
  - So the probe cannot see a replaced cue. It counts HTTP failures and order only, and estimates the sends at risk from the send gaps. The model assumes an ASSUMED BLE write time of (ceil(bytes / 236) + 1) x 8 ms.
- **Seeing drops.** Only the photodiode or 240 fps video of the sequence ids shows that a cue was not drawn.
  - Run the same command with the scope wired (below) and `--gpio gpiod`.
  - Then compare `starts` and `pd_crossings` per file in the analyse record's `files` list. A deficit means cues were not drawn.
  - At this spacing more than one cue is in flight, so the per-event pairing is not a latency figure. The analyser prints that warning.
- **"Stable"** (design.md M1) means no dropped and no reordered cue in 1,000 sends. The minimum stable interval is the lowest one that meets this.

### 1b. M1 photon runs: at 100 ms and at the minimum stable interval

```bash
python3 build/lofi/measure/lofi_m1.py probe --interval-ms 100 --gateway-config <gateway dir>/config/gateway.yaml \
    --gpio gpiod --marker-mode toggle --spacing-ms 600 --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m1_100"
# capture and export the scope CSVs while it runs (below), then:
python3 build/lofi/measure/lofi_m1.py analyse --csv "$ARGLASSES_OUT"/m1_100/scope_*.csv \
    --unit-id <Pi serial> --by <initials> --out "$ARGLASSES_OUT/m1_100/analyse"
```

**`--spacing-ms 600`** keeps one cue in flight, so each photodiode step pairs with its own send.
- It is a tool setting: about 2 x the 293 ms on-paper worst at the default interval (design.md section 2a, M1 convention).
- Raise it if the analyser warns that the median latency exceeds the start spacing.

**Marker.** The GPIO line toggles just before each POST, so every edge on CH1 is a send. A rising edge is a dense screen, so the photodiode should brighten (`--pd-polarity same`).
- The log keeps the marker write times before and after each send (`marker_to_send_us`).
- The write latency of libgpiod v2 from Python on a Pi 5 is not published. The logged gap is the evidence.

**Second time base (no marker channel), `--time-base sendlog`.**
1. Run the probe with `--gpio gpiod --marker-mode none --anchor-every 16`. The line then drives an LED placed where the photodiode sees it, and pulses it for 5 ms with 1 s of quiet before and after, every 16 sends.
2. Analyse with `--send-log <..._sends.jsonl>`.

The analyser finds the anchor pulses on the photodiode channel. It maps the host send times onto each file with a linear fit (offset only when a file holds one anchor). Pass `--anchor-start K` if the first file does not start at anchor 0. This path is UNVERIFIED on the bench: the LED, its series resistor and its placement are not designed.

**Pass.** p95 <= **260 ms** on the Pi-host branch (`--branch pi-host`, the default), or <= **250 ms** on the phone branches (`--branch phone`), with no missed event.
- 260 ms: `data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch.photon_budget_pi_host_ms` = 600 - (543 - 176 - 17 - 10).
- 250 ms: `...#...photon_budget_with_relay_ms`.
- Both verdicts are printed and kept in `report` (`pass_pi_host_260`, `pass_phone_250`).
- The exit code is 0 only on a pass.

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

- **What `--run` executes:** `rpicam-vid -t 600000 -n --width W --height H --framerate F --codec yuv420 -o /dev/null --save-pts ... --metadata ... --metadata-format json --flush`.
  - It counts from the metadata's SensorTimestamp when that parses, and falls back to the pts file.
  - `--framerate` is passed because rpicam-apps otherwise fixes 30 fps.
  - If rpicam-vid is not installed, the tool exits 2 and writes nothing.
- **Picamera2 path.** `--picamera2` logs per-frame metadata with two buffers, as in design.md. Its JSONL, live or read back with `--input`, is the only input that carries arrival times, so it is the only one that also writes the hand-off record (`m3_<mode>_transfer_record.yaml`, backing `latency.fast.transfer`).
- **Existing files.** `--input FILE` reads a pts file, a metadata JSON or a JSONL log.
- **Drops.** A drop is a gap longer than 1.5 nominal frame periods. Each gap counts once; round(gap / period) - 1 estimates the frames lost.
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

- **Input.** It exports WL-1 (seed 3) with `python3 -m assistant.session --export`, or replays `--session FILE ...`.
- **What it times,** per observation, with `time.perf_counter_ns`:
  - the design's label matcher (`ai.policy.label_matcher`, `exact`) on object observations;
  - `Engine.observe`.
- Passes repeat until 10,000 events are timed. Timer ticks are timed separately and are not in the readings.
- **Output.** It prints the median and p95 in ms. The record (value = p95) backs `latency.fast.decide`.
- The exported session is simulator output and begins with DRYRUN. That alone does not make the M4 record DRYRUN: the quantity is this host's compute time.

## Wiring for M1

The Pi pins are the standard 40-pin header. No LoFi GPIO is allocated elsewhere in designs/ or build/. The P8 confirm switch, if wired, needs another pin.

| Signal | Pi 5 header | To |
|---|---|---|
| Marker (time reference) | **GPIO27, pin 13** (no alternate function listed) | Scope CH1 probe tip, 1 V/div (kit record note) |
| Ground | **GND, pin 14** | Scope CH1 and CH2 ground clips |
| Anchor LED (send-log base only) | GPIO27, pin 13, through a series resistor (ASSUMED value, not designed) | An LED that the photodiode sees |
| Optional loopback input | GPIO22, pin 15 | Not used by these tools |
| Bias for a bare photodiode (alternative only) | 3V3, pin 1 or pin 17 | Cathode of the photodiode |

**Photodiode.** The kit's Thorlabs DET36A2 (`data/lofi-first-article-kit.yaml#kit-thorlabs-det36a2`) is self-biased.
- Place it at the G2 eyebox behind the lens. Run in a dark room or under an opaque shroud, so room light through the see-through lens does not swamp the signal (kit record, ASSUMED).
- Its BNC output goes to scope CH2 across a load resistor.
- The load is sized on the bench (kit record: the G2's luminance is unmeasured until M24).
- Starting point, derived and UNVERIFIED: about 81 mV into 100 kOhm. This was derived from 1,200 nits over the 27.5 degree canvas, with ASSUMED responsivity and wavelength, and uses the UNVERIFIED 6022BE input of 1 MOhm || 25 pF.
- Into the scope's 1 MOhm alone, the same estimate gives about 0.8 V, past the +-500 mV range.
- Pick CH2 volts/div so the bright level stays on screen.

**Bare-photodiode alternative** (not in the kit, UNVERIFIED): a BPW34 with its cathode to 3V3 and its anode to CH2, plus a 100-470 kOhm load to ground. This is adapted from the Google WALT latency tester's passive front end, which uses two BPW34 into 820 kOhm.

**Screen content.** Even sequence ids draw ten lines of `#` and odd ids draw one line, so the eyebox light steps once per drawn cue.
- The G2 refreshes at 60 Hz (`data/cots-display-glasses.yaml#even-realities-g2.refresh_hz`), so expect up to one 16.7 ms frame of real jitter.
- Its microLED PWM or flicker is not published. If the bright level ripples, raise `--debounce-ms` (default 20 ms, at least one frame) or `--pd-hysteresis`.

## Scope capture (OpenHantek6022 on the laptop)

- **Run OpenHantek on the design.md section 6 laptop, not on the Pi under test.** GUI load would perturb M1 and M28 (kit record).
- **Start it with `LC_ALL=C openhantek`**, so the CSV uses `,` separators and decimal points. The analyser also reads the `;` and decimal-comma form, U+2212 minus and empty fields.
- **Channels.** CH1 (marker) and CH2 (photodiode) on, with MATH and spectrum off. A channel that is off has no column, and the analyser stops at the first `f / Hz` column.
- **Timebase.** 500 ms/div gives 2 kS/s and a 20,000-sample record, about 10 s per export. This is derived from the OpenHantek6022 source (`SAMPLESIZE = 20000`, 10 divisions).
  - Use Normal or Single trigger on the CH1 edge.
  - Roll mode, untriggered at 200 ms/div and slower, keeps a 10,240-sample buffer. The analyser reads that too, with fewer events per file.
- **Export each capture with File > Export > CSV.** The exporter saves one frame per dialog and has no automatic naming.
  - Name the files `scope_001.csv`, `scope_002.csv` ... in capture order.
  - At 600 ms spacing a 10 s file holds about 16 sends, so 1,000 events take about 60 exports per interval.
- **Partial events.** An event cut off at the end of a file is `truncated` and is not counted. A start with no photodiode step within `--max-latency-ms` (1,000) is `missed`. Any missed event fails the run.

Analyser defaults (all CLI options):

| Option | Default | Source |
|---|---|---|
| `--marker-threshold-v` | 1.65 V | derived: midpoint of the 0-3.3 V GPIO swing |
| `--marker-hysteresis-v` | 0.3 V | tool setting |
| `--pd-threshold` | auto: midpoint of the channel's p5 and p95, per file | tool setting |
| `--pd-hysteresis` | 0.2 x (p95 - p5) | tool setting |
| `--debounce-ms` | 20 ms | derived: at least one 16.7 ms G2 frame (60 Hz) |
| `--max-latency-ms` | 1,000 ms | tool setting |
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

- **M1 probe** (`backs: latency.fast.gateway_queue`). Its value is the HTTP round trip, not the leaf's value. It backs the leaf only as a named input of a `derived:` src: the leaf is half the minimum stable interval. Cited as MEASURED, it would fail the 2% value check.
- **M1 analyse** (`backs: latency.fast.ble_display`). The measured interval holds `gateway_queue`, `ble_display` and `display_frame` together (the design.md M1 row backs all three). A designer folds them into one leaf, or cites the record through a `derived:` src, before it can back `ble_display` alone.
- **M3 and M4** back their leaves directly: `camera.fps` or the CM3 binned-mode spec, `latency.fast.transfer`, and `latency.fast.decide`.
