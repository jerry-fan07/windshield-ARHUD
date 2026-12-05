# build/lofi: LoFi build, software slot

This folder holds the code that runs the LoFi design (`designs/lofi/design.md`) on the Raspberry Pi 5. The first
pieces come from cycle 3 (item `lofi-gateway-runtime`, backlog B-11 gateway half and B-8):

- a runtime that replays a session through the engine (`assistant/`) and posts each cue to the G2 through the
  community gateway on the Pi (`research/g2-display-path.md`, route 4a);
- a dry-run bring-up check;
- the M28 RAM logger.

Everything here runs without hardware. **A dry run is not a measurement** (CYCLE.md):

- Every file a dry run, a mock run or a replay writes begins with the line `DRYRUN`.
- Output goes only to `--out DIR` or `$ARGLASSES_OUT`, never into the repository or any `measurements/` folder.
- Mock timings are this host's software overhead. They are never G2 latency.

## Index

| Path | What | Who writes it |
|---|---|---|
| `runtime/lofi_runtime.py` | Replay CLI: a session JSONL → `assistant.session.run` → cue renderer → display backend (`mock`, `gateway`, `console`). Writes `cues.jsonl`, `events.jsonl`, `session.jsonl`, `frames.csv` and `mock_gateway.jsonl`. | this item |
| `runtime/lofi_cue_render.py` | Alert → G2 text: CUE/ASK/ALERT prefixes, glyph fallback, line and byte limits, held ALERT/ASK blocks. `assistant.guard.check` runs on the final string. | this item |
| `runtime/lofi_g2_gateway.py` | HTTP client for men-g2-ble-gateway (urllib only), gateway and console backends, and the cue dispatcher. The dispatcher gives the engine a 50 ms budget, with bounded timeout, retries and POST spacing. | this item |
| `runtime/lofi_mock_gateway.py` | A stdlib stand-in for the gateway's HTTP API. It binds to loopback only and records every request. | this item |
| `runtime/lofi_cue_inputs.py` | Inputs: voice words (next, confirm, repeat, back) and the HID foot switch (`struct input_event` reader) map to the engine's `step_start`. Also holds a pluggable recognizer and a fake one. | this item |
| `runtime/lofi_dryrun_io.py` | Output-folder rules and `DRYRUN`-headed writers and readers. | this item |
| `bringup/lofi_bringup.py` | `check` (host, camera, gateway status, HELLO render, throttling) and `m28` (MemAvailable share and swap-in). Each writes one record in P2(a) form. | this item |
| `bringup/bringup.sh` | Wrapper. `--dry-run` runs both subcommands on the fixtures and exits 0. | this item |
| `bringup/fixtures/` | Recorded inputs for the dry run. The camera listing is the Raspberry Pi docs example. The M28 sequence is synthetic. | this item |
| `tests/test_lofi_*.py` | Hardware-free tests: `python3 -m pytest -q build/lofi`. | this item |
| `safety/` | **Reserved. Only the user writes here (Rule 5).** No cycle item creates or edits it. | user only |

Other folders may appear here from other items, for example mount CAD after the route C redesign (B-57).

## Run it here (no hardware)

```bash
cd arglasses
export ARGLASSES_OUT=$(mktemp -d)
python3 -m assistant.session --export WL-1 --design lofi --inject omit_probe --seed 3 --out "$ARGLASSES_OUT/wl1.jsonl"
python3 build/lofi/runtime/lofi_runtime.py --replay "$ARGLASSES_OUT/wl1.jsonl" --backend mock --out "$ARGLASSES_OUT/run" --dry-run
bash build/lofi/bringup/bringup.sh --dry-run --out "$ARGLASSES_OUT/bringup"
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
   `pip install -r requirements.txt`.
2. **Free the glasses.** Power off the phone or turn its Bluetooth fully off, and force-close the Even app. Accept
   the pairing dialog if one appears (gateway README, "Bluetooth preparation and recovery notes").
3. **Start the gateway on loopback:** `python gateway_server.py --no-gui --host 127.0.0.1`.
   - By default it listens on `0.0.0.0` with no API key, so always pass `--host`.
   - The first run creates `config/gateway.yaml`, relative to the working directory.
   - `ble.text_queue_interval_ms` defaults to 100. The gateway keeps only the newest text and sends it every
     interval. The runtime therefore composes each screen itself and spaces its POSTs at 2 x the interval.
   - Lower the interval only after M1 shows that a lower value is stable.
4. **Bring-up check:**
   ```bash
   python3 build/lofi/bringup/lofi_bringup.py check --out "$ARGLASSES_OUT/check" --unit-id <Pi serial> \
       --gateway-config <gateway dir>/config/gateway.yaml --by <initials>
   ```
   It lists the cameras (`rpicam-hello --list-cameras`; it needs imx708 at 4608x2592), reads `GET /api/status`
   (`glasses.ready`), posts `HELLO` and reads `vcgencmd get_throttled`. `queued: true` is not proof of a draw, so
   look at the lens for HELLO. With no `--unit-id`, or on a host that is not a Pi 5, the record stays `DRYRUN`.
5. **Replay a session to the glasses:**
   ```bash
   python3 build/lofi/runtime/lofi_runtime.py --replay <session.jsonl> --backend gateway \
       --gateway-config <gateway dir>/config/gateway.yaml --speed 1 --out "$ARGLASSES_OUT/replay"
   ```
   - Each cue record carries the engine time, the wall times at render, enqueue, POST send and HTTP response, the
     response body (`queued`) and the queue interval.
   - These are software timings, and the files stay `DRYRUN`. Photon latency needs M1's photodiode or 240 fps
     video.
6. **M28 (RAM):** start the full stack yourself first: Picamera2 with two 4608 x 2592 buffers, PP-OCRv5 ncnn,
   zxing-cpp, the engine and the phone socket. None of these are in this folder yet. Then run:
   ```bash
   python3 build/lofi/bringup/lofi_bringup.py m28 --out "$ARGLASSES_OUT/m28" --unit-id <Pi serial> \
       --instrument <data/ record id> --by <initials>      # default 30 min, one sample every 10 s
   ```
   It passes when the minimum MemAvailable is at least 30% of MemTotal and `pswpin` plus `zswpin` do not rise.

These tools never write into `measurements/`. You review a record and copy it there yourself.

## First on delivery (STATE.md order) and what this folder provides

| M | What (design.md section 8) | Command here | Not built yet |
|---|---|---|---|
| M27 | Enterprise enablement of a retail G2 A | none. M27 runs on Android with the Even SDK. | Android enterprise-SDK relay backend |
| M1 | G2 text-update latency | `lofi_runtime.py --backend gateway`: host-side send and response times for each cue | photodiode / 240 fps analysis harness |
| M3 | Camera frame rate and drops | `lofi_bringup.py check` (the `rpicam-hello --list-cameras` part) | 10-minute frame-drop counter |
| M28 | RAM on the 2 GB board | `lofi_bringup.py m28` | the OCR and camera stack it watches |
| M23 | Retention and tether | none (mechanical) | n/a |
| M7-M10 | Masses, cable share and breakaway | none (scale, calipers) | n/a |
| M12 | Protector fit over G2 A | none (calipers, try-on) | n/a |
| M26 | Z87+ marking | none (read the marks) | n/a |

## Assumed constants (replace from measurements)

- `CHARS_PER_LINE = 31` (`runtime/lofi_cue_render.py`). This comes from the @evenrealities/pretext 0.1.4 width
  tables, with margin: 568 px // 18 px against a worst advance of 17 px. Replace it from M14/M1 photographs.
- Hold times for ALERT and ASK blocks: 10 s each.
- Engine budget 50 ms, POST timeout 0.5 s, 2 retries, POST spacing 2 x the queue interval
  (`runtime/lofi_g2_gateway.py`). Replace these from the M1/M2 logs.
- Foot-switch key `KEY_B` (`runtime/lofi_cue_inputs.py`). Read the real code with `evtest`.
- Newline handling on stock firmware is unverified. The renderer keeps each block on one line, and a newline
  separates blocks only.

## Remainders (not built here)

- Android enterprise-SDK relay backend (M27 route).
- Real speech recognizer. Only the interface and a fake exist.
- Live camera / OCR `Source`. It waits for `assistant/live` (P4b).
- Live input loop. The switch reader and the voice mapper exist, but the runtime takes inputs only from a script
  during a replay.
- Carrier and mount CAD. It waits for B-57 route C.
- M1-M4 analysis harnesses.
- Wizard-of-Oz endpoint (research/pilot-protocol.md 7.3).
- Default-deny egress wrapper.
