# build/lofi: LoFi build, software slot

This folder holds the code that runs the LoFi design (`designs/lofi/design.md`) on the Raspberry Pi 5. The first
pieces come from cycle 3 (item `lofi-gateway-runtime`, backlog B-11 gateway half and the bring-up part of B-8):

- a runtime that replays a session through the engine (`assistant/`) and posts each cue to the G2 through the
  community gateway on the Pi (`research/g2-display-path.md`, route 4a);
- a dry-run bring-up check for the gateway path (camera -> Pi 5 -> gateway -> G2);
- the M28 RAM logger.

Cycle 4 (item `lofi-route-c-cad`, the CAD part of B-8) adds two more pieces:

- the route-C printed parts in build123d, with STL notes and dimension tests: the camera carrier and its lid, two
  strap cable clips and a collar clip (`cad/`);
- the connection list and wiring diagram (`wiring/`).

What is not here yet: the Android enterprise-SDK relay backend, and with it the phone leg of B-8's bring-up chain
(Pi 5 -> phone socket -> Android app -> G2), which stays with B-11. See "Remainders" below.

Everything here runs without hardware. **A dry run is not a measurement** (CYCLE.md):

- Every file a dry run, a mock run or a replay writes begins with the line `DRYRUN`.
- Output goes only to `--out DIR` or `$ARGLASSES_OUT`, never into the repository or any `measurements/` folder.
- Mock timings are this host's software overhead. They are never G2 latency.

## Index

| Path | What | Who writes it |
|---|---|---|
| `runtime/lofi_runtime.py` | Replay CLI: a session JSONL → `assistant.session.run` → cue renderer → display backend (`mock`, `gateway`, `console`). Writes `cues.jsonl`, `events.jsonl`, `session.jsonl`, `frames.csv` and `mock_gateway.jsonl`. | this item |
| `runtime/lofi_cue_render.py` | Alert → G2 text: CUE/ASK/ALERT prefixes, glyph fallback, line and byte limits. Held ALERT/ASK blocks stay on later screens while they fit in 10 lines; ASKs of one gate merge into one block; a held block that does not fit is logged (`held_block_dropped`), never silent. `assistant.guard.check` runs on the final string. | this item |
| `runtime/lofi_g2_gateway.py` | HTTP client for men-g2-ble-gateway (urllib only, never through an HTTP proxy), gateway and console backends, and the cue dispatcher. The dispatcher gives the engine a 50 ms budget, with bounded timeout, retries and POST spacing (an ALERT is never spaced). | this item |
| `runtime/lofi_mock_gateway.py` | A stdlib stand-in for the gateway's HTTP API. It binds to loopback only and records every request. | this item |
| `runtime/lofi_cue_inputs.py` | Inputs: voice words (next, confirm, repeat, back) and the HID foot switch (`struct input_event` reader) map to the engine's `step_start`. Also holds a pluggable recognizer and a fake one. | this item |
| `runtime/lofi_dryrun_io.py` | Output-folder rules and `DRYRUN`-headed writers and readers. | this item |
| `bringup/lofi_bringup.py` | `check` (host, camera, gateway status, HELLO render, throttling) and `m28` (MemAvailable share and swap-in). Each writes one record in P2(a) form. The `check` record's method is `none (bring-up check ...)`, not an M-id: it is not an M3 result and can never validate as one. | this item |
| `bringup/bringup.sh` | Wrapper. `--dry-run` runs both subcommands on the fixtures and exits 0. | this item |
| `bringup/fixtures/` | Recorded inputs for the dry run. The camera listing is the Raspberry Pi docs example. The M28 sequence is synthetic. | this item |
| `cad/lofi_params.py` | Every dimension of the route-C printed parts, each with its provenance: a data record field, a design.md section, a URL, or `ASSUMED: ... (M8/M9/M10/M20/M29)`. Pure Python. | lofi-route-c-cad (c4) |
| `cad/lofi_carrier.py` | build123d parts: the carrier (datum roof, 10° wedge, screwless CM3 pocket with printed pins and snap lid, screwless Tx tray, ribbon trough with a guard under the ribbon's U-turn, cable saddle, 2-prong tab on the lens axis whose thumbscrew bore is the only through-bore), two strap clips and a collar clip. CLI `--out DIR [--step]`: STL per part (header starts DRYRUN) and a DRYRUN manifest with bounding boxes, volumes and ESTIMATED masses. | lofi-route-c-cad (c4) |
| `cad/README.md` | STL notes: sourced PETG print settings, orientation and supports, infill, post-processing, the M8 caliper checks before the final print, M9 weighing, and the table of ASSUMED dimensions with their M-ids. | lofi-route-c-cad (c4) |
| `wiring/lofi_wiring.py` | Connection list C1-C5 (design.md section 4), the G2-Pi BLE link and the G2 Chums cord: endpoints, connectors, length, head or belt, bom.csv ref_id and item text, source. CLI `--out DIR`: text diagram, Graphviz `.dot` and JSON, each starting DRYRUN. | lofi-route-c-cad (c4) |
| `wiring/README.md` | The ASCII wiring diagram and notes. | lofi-route-c-cad (c4) |
| `tests/test_lofi_*.py` | Hardware-free tests: `python3 -m pytest -q build/lofi`. The CAD geometry tests need build123d and skip without it. | this item; `test_lofi_cad.py` and `test_lofi_wiring.py`: lofi-route-c-cad (c4) |
| `measure/lofi_m1.py` | M1 harness: `probe` (1,000 cue-size POSTs per queue interval 100/50/20/8 ms, host send and reply times, optional GPIO marker, `--ws-raw` raw-packet log), `analyse` (OpenHantek6022 CSV photodiode join: median, p95, bootstrap CIs, pass/fail at 260 / 250 ms) and `synth` (DRYRUN fixtures). | lofi-m1-m3-harness (c4) |
| `measure/lofi_m3.py`, `measure/lofi_m4.py` | M3 dropped-frame and fps counter (`rpicam-vid --save-pts`, `--metadata` JSON or Picamera2 JSONL; 4608 x 2592 and 2304 x 1296, 10 min each). M4 decide-step timer (label compare, `Engine.observe`, cue render with the guard check, >= 10,000 cue events). | lofi-m1-m3-harness (c4) |
| `measure/README.md`, `measure/lofi_measure_*.py` | Run order on delivery, M1 wiring and scope capture, the DRYRUN rule, and what a record can back. Shared record writer, statistics, GPIO marker backends and the stdlib WebSocket logger. | lofi-m1-m3-harness (c4) |
| `safety/` | **Reserved. Only the user writes here (Rule 5).** No cycle item creates or edits it. | user only |

Other folders may appear here from other items.

## Run it here (no hardware)

```bash
cd arglasses
export ARGLASSES_OUT=$(mktemp -d)
python3 -m assistant.session --export WL-1 --design lofi --inject omit_probe --seed 3 --out "$ARGLASSES_OUT/wl1.jsonl"
python3 build/lofi/runtime/lofi_runtime.py --replay "$ARGLASSES_OUT/wl1.jsonl" --backend mock --out "$ARGLASSES_OUT/run" --dry-run
bash build/lofi/bringup/bringup.sh --dry-run --out "$ARGLASSES_OUT/bringup"
python3 build/lofi/cad/lofi_carrier.py --out "$ARGLASSES_OUT/cad"          # needs build123d (bash tools/setup.sh)
python3 build/lofi/wiring/lofi_wiring.py --out "$ARGLASSES_OUT/wiring"
python3 -m pytest -q build/lofi
```

`--inputs FILE` adds scripted voice and switch inputs to a replay. Each line is `{"t": 3.0, "voice": "next"}` or
`{"t": 4.0, "switch": "press"}`. `--speed 1` replays in real time; the default 0 runs as fast as possible.

## Pi-side steps with the real gateway

The gateway is gpsnmeajp/men-g2-ble-gateway. These steps were read at commit
`ea00f2b56754368946d7cb53ff4f8c43b17745c8` (README.md, API.md and gateway_config.py). It runs as its own process with
its own dependencies (aiohttp, bleak, fastmcp, Pillow, PyYAML). The code here needs only the standard library,
numpy and pyyaml.

1. **Install the gateway** on the Pi 5 in its own venv: clone it at the commit above, then
   `pip install -r requirements.txt`. For this repository's code, install the two libraries from Debian:
   `sudo apt install python3-numpy python3-yaml` (Pi OS blocks system-wide pip installs, PEP 668).
2. **Free the glasses.** Power off the phone or turn its Bluetooth fully off, and force-close the Even app (gateway
   README, "Bluetooth preparation and recovery notes"). On Pi OS Lite there is no pairing dialog: keep
   `bluetoothctl` open with `agent on` and `default-agent` during the first connection (UNVERIFIED; record what works).
3. **Start the gateway on loopback:** `python gateway_server.py --no-gui --host 127.0.0.1`.
   - By default it listens on `0.0.0.0` with no API key, so always pass `--host` (or set `server.host` in the
     config file). The key is a separate setting (`--api-key`).
   - The first run creates `config/gateway.yaml`, relative to the working directory.
   - `ble.text_queue_interval_ms` defaults to 100. The gateway keeps only the newest text and sends it every
     interval. The runtime therefore composes each screen itself and spaces its non-ALERT POSTs at 2 x the interval.
   - Run M1 at the default 100 and at the lowest `text_queue_interval_ms` that stays stable (design.md M1 sweeps
     100/50/20/8 ms; research/g2-display-path.md F5 step 3), each timed from the host timestamp of the POST call.
4. **Bring-up check:**
   ```bash
   python3 build/lofi/bringup/lofi_bringup.py check --out "$ARGLASSES_OUT/check" --unit-id <Pi serial> \
       --gateway-config <gateway dir>/config/gateway.yaml --by <initials>
   ```
   It lists the cameras (`rpicam-hello --list-cameras`; it needs imx708 at 4608x2592), reads `GET /api/status`
   (`glasses.ready`), posts `HELLO` and reads `vcgencmd get_throttled`. `queued: true` is not proof of a draw, so
   look at the lens for HELLO. Wear the G2 (or turn wear detection off): stock firmware may skip a refresh when it is
   not worn (research/g2-display-path.md F5 step 3, UNVERIFIED), so a missing HELLO on an unworn unit is not yet a
   gateway failure. With no `--unit-id`, or on a host that is not a Pi 5, the record stays `DRYRUN`. Even a real
   record is not an M3 result: its method is `none (bring-up check ...)` (the camera list is a precondition of M3)
   and its `scope` says it covers the gateway path only.
5. **Replay a session to the glasses:**
   ```bash
   python3 build/lofi/runtime/lofi_runtime.py --replay <session.jsonl> --backend gateway \
       --gateway-config <gateway dir>/config/gateway.yaml --speed 1 --out "$ARGLASSES_OUT/replay"
   ```
   - Each cue record carries the engine time, the wall times at render, enqueue, POST send (first and final
     attempt) and HTTP response, the spacing wait, the response body (`queued`), the queue interval and the Alerts
     on screen, merged and dropped.
   - These are software timings, and the files stay `DRYRUN`. Photon latency needs M1's photodiode or 240 fps
     video. For R-AI-1, time a cue from `t_render_unix` (the engine emit): the POST spacing wait comes before
     `t_send_unix` and is in no latency.fast leaf.
   - Timer CUEs are emitted when the next observation arrives (`assistant.session.run` ticks only up to each
     observation's time), so at `--speed 1` they can be late by up to one observation gap.
6. **M28 (RAM):** start the full stack of the design.md M28 row yourself first: Picamera2 with two 4608 x 2592
   buffers, PP-OCRv5 at det 768 on real crops, zxing-cpp, Vosk with the grammar, the engine,
   `lofi_runtime.py --backend gateway`, and the gateway itself (`gateway_server.py --no-gui --host 127.0.0.1`, both
   temples connected, the mic streaming). On the gateway path the gateway replaces the phone socket. The gateway's
   Python runtime is not in design.md section 2d's sum (not published), so M28 is what measures it. Only this
   runtime and the gateway exist today; the camera, OCR and ASR pieces are not in this folder yet. Then run:
   ```bash
   python3 build/lofi/bringup/lofi_bringup.py m28 --out "$ARGLASSES_OUT/m28" --unit-id <Pi serial> \
       --instrument <data/ record id> --by <initials>      # default 30 min, one sample every 10 s
   ```
   - `pass_ram_criteria` is true when the minimum MemAvailable is at least 30% of MemTotal and `pswpin`, `zswpin`
     and `swpin_zero` do not rise.
   - The other half of M28, Picamera2's two full-resolution buffers configuring and starting without a dma-buf or
     CMA allocation error, is not seen by this logger (`not_checked` in the record): read the camera process's log.
   - A run shorter than 30 min, sampled less often than every 10 s, or with a pass line below 0.30 is not the M28
     protocol, and its record stays `DRYRUN`.

These tools never write into `measurements/`. You review a record and copy it there yourself.

## First on delivery (STATE.md order) and what this folder provides

| M | What (design.md section 8) | Command here | Not built yet |
|---|---|---|---|
| M27 | Display-path bring-up. Step 1 gateway; step 2 enterprise | Step 1, in part: `lofi_bringup.py check` (`glasses.ready`, a HELLO POST accepted; confirm the render by eye and record the firmware version by hand). Step 2: none (Android, Even SDK). | step 1: a `glasses.mic_audio` + liblc3 decode check and a `glasses.touch` event check; step 2: the Android enterprise-SDK relay backend |
| M1 | G2 text-update latency | `measure/lofi_m1.py probe` then `analyse` (see `measure/README.md` steps 1a-1b; non-DRYRUN only with `--unit-id` on a Pi 5). `lofi_runtime.py --backend gateway` stays a rehearsal | the other M1 cases (ALERT then CUE 20 ms apart, first cue after connect, dashboard visible); automated scope capture; a decoder for the G2's per-text response |
| M3 | Camera frame rate and drops | `lofi_bringup.py check` lists the cameras (a precondition); `measure/lofi_m3.py` counts drops and fps from the 10-minute runs at 4608 x 2592 and 2304 x 1296 | n/a |
| M4 | Engine decide-step time (not on the STATE.md list; needs no glasses) | `measure/lofi_m4.py` over >= 10,000 cue events from 10 exported sessions, on the Pi after M28 | whether a record from replayed simulator sessions may lose DRYRUN (integrator ruling) |
| M28 | RAM on the 2 GB board | `lofi_bringup.py m28` (the RAM and swap-in criteria) | the camera, OCR and ASR stack it watches; the dma-buf / CMA check is by eye |
| M23 | Retention and tether | none (mechanical) | n/a |
| M7-M10 | Masses, cable share and breakaway | none (scale, calipers). The M8 caliper checks before the final carrier print and the M9 weighing steps are in `cad/README.md`; the cable route and breakaway are in `wiring/README.md` | n/a |
| M12 | Protector fit over G2 A | none (calipers, try-on) | n/a |
| M26 | Z87+ marking | none (read the marks) | n/a |

## Assumed constants (replace from measurements)

- `CHARS_PER_LINE = 31` (`runtime/lofi_cue_render.py`). This comes from the @evenrealities/pretext 0.1.4 width
  tables, with margin: 568 px // 18 px against a worst advance of 17 px. Replace it from M14/M1 photographs.
  31 x 10 lines is about 310 characters; community notes put a full screen at "~400-500 characters" and say overflow
  "will be clipped" without `isEventCapture` (nickustinov/even-g2-notes docs/display.md L88, L91), so the bound is
  kept conservative until the photographs.
- Hold times for ALERT and ASK blocks: 10 s each. A new CUE keeps at least 2 lines (`MIN_CUE_LINES`) when held
  ALERT/ASK blocks need the room.
- Engine budget 50 ms, POST timeout 0.5 s, 2 retries, POST spacing 2 x the queue interval
  (`runtime/lofi_g2_gateway.py`). Replace these from the M1/M2 logs. POST spacing adds up to 2 x interval (200 ms at
  the default) to a non-ALERT cue that follows another, on top of the gateway's 0-100 ms queue wait; R-AI-1 budgets
  and the 583/633 ms gateway figures do not include it.
- Foot-switch key `KEY_B` (`runtime/lofi_cue_inputs.py`). Read the real code with `evtest`. No pedal is on
  `designs/lofi/bom.csv`; the design's confirm inputs are voice (Vosk) and a G2 temple tap.
- Newlines between blocks: community notes report "`\n` works for line breaks" (even-g2-notes docs/display.md L89,
  Even Hub text containers); UNVERIFIED on the stock BLE fast_text path the gateway uses. Check on the M14
  photographs. The renderer keeps each block on one line, and a newline separates blocks only.

## Remainders (not built here)

- Android enterprise-SDK relay backend (M27 step 2, the co-primary branch).
- Bring-up of the phone leg (Pi 5 -> phone socket -> Android relay -> G2): the last open part of B-8's camera -> Pi 5
  -> phone -> G2 chain (backlog.md B-8). It stays with B-11 and waits for the relay backend.
- Real speech recognizer. Only the interface and a fake exist. design.md (rev 1.2) names Vosk on the Pi, fed by
  the G2 microphones through the gateway (`glasses.mic_audio`) and liblc3.
- G2 touch -> `step_start`: the gateway publishes `glasses.touch` events on its WebSocket `/ws` (API.md, section
  "glasses.touch"); this needs a small WebSocket reader (aiohttp is not used here). The switch reader serves a pedal
  that is not on the BOM.
- Live camera / OCR `Source`. It waits for `assistant/live` (P4b).
- Live input loop. The switch reader and the voice mapper exist, but the runtime takes inputs only from a script
  during a replay.
- Bench verification of the M1 harness on the delivered unit: the G2's response per text update, the per-write time
  (ASSUMED 0 ms), the photodiode step and the send-log time base (cycles/c004/lofi-m1-m3-harness.md, issues left).
- Line counting from the pretext width table instead of 31 characters, once M14 photographs confirm the font.
- Wizard-of-Oz endpoint (research/pilot-protocol.md 5.4, "Wizard-of-Oz ASKs", logged only in the sidecar; feeds
  `p_notice` in 7.3).
- Default-deny egress wrapper.
