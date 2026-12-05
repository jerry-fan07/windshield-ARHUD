# LoFi belt Pi: headless provisioning (critique c005 #8)

This folder sets up the belt Raspberry Pi 5 with no screen or keyboard. Everything runs over SSH and comes back
after a reboot. **Nothing here has been run on a Pi.** The scripts, units and locks were checked only in the build
sandbox (x86_64, no systemd as PID 1), by the checks listed under "What was checked". The first real install is the
first test.

| File | What it is |
|---|---|
| `install.sh` | Set-up in stages, each safe to rerun (`--help`; `--dry-run` prints every command; `--root DIR` writes the files only into a staging tree) |
| `uninstall.sh` | Undoes `install.sh`. Keeps the key file, `live.yaml` and the session logs unless you pass `--purge`; never removes apt packages |
| `requirements.in`, `requirements.exclude`, `requirements.lock` | The runtime venv: 37 pins, each with sha256 hashes |
| `gateway-requirements.in`, `gateway-requirements.lock` | The gateway's own venv: 14 pins, hashed |
| `pins.env` | The OS release, the gateway and liblc3 commits, the Vosk model URL and hash, the apt versions the locks match |
| `systemd/` | `arglasses-gateway.service`, `arglasses-runtime.service`, and two root path/service pairs: `arglasses-poweroff.*` and `arglasses-procedure.*` |
| `lofi_procpick.py` | The procedure picker. A CLI (`arglasses-pick`) and a G2 menu class; it writes the top-level `procedure:` key of `/etc/arglasses/live.yaml` |
| `lofi_shutdown.py` | The safe-shutdown hook. A G2 gesture menu class and the root side that checks the request |

Tests: `build/lofi/tests/test_lofi_provision.py`. They need no hardware and no network.

## Set-up, step by step

1. Flash **64-bit Raspberry Pi OS Lite (Bookworm)** (`designs/lofi/design.md` section 6 step 1). In Raspberry Pi
   Imager, set the hostname, a user, Wi-Fi and SSH before you write the card.
2. Copy this `arglasses/` tree to the Pi (for example `rsync -a arglasses/ pi@<host>:arglasses/`), then:

   ```
   cd arglasses
   bash build/lofi/provision/install.sh --dry-run        # read what it will do
   sudo bash build/lofi/provision/install.sh             # every stage
   sudo bash build/lofi/provision/install.sh --set-key   # paste the Anthropic API key; it is read from stdin, no echo
   sudo bash build/lofi/provision/install.sh --set-model <id>   # a current Claude model id, chosen on the day
   sudo arglasses-pick list                              # the procedure ids
   sudo arglasses-pick set WL-2                          # writes procedure: "WL-2" into /etc/arglasses/live.yaml
   journalctl -u arglasses-gateway -u arglasses-runtime -f
   ```

3. Pair the G2 with the gateway, following the gateway's own README at the pinned commit.

`install.sh` stops on the first error, and each stage can be rerun alone (`--stage NAME`). The stages are
preflight, apt, user, app, venv, gateway, liblc3, vosk, config, units and enable. The `--help` text lists what each
one does. The runtime service is installed but **not enabled** until `/etc/arglasses/live.yaml` exists and
`lofi_runtime.py --help` lists `--live`. Both come from the live-loop item (lofi-live-loop), which had not landed
when this was written. `install.sh` copies `build/lofi/live/config.example.yaml` to `live.yaml` once that file
exists, and refuses one that turns egress on (P34(a)(6)).

### The key file

`/etc/arglasses/claude.env` is created as root:root, mode 0600, before anything is written into it. It is only ever
replaced by a mode-0600 temp file in the same directory followed by `mv`. It holds `ANTHROPIC_API_KEY` and
`ARGLASSES_CLAUDE_MODEL`, both commented out until set. systemd (PID 1, as root) reads it through
`EnvironmentFile=` before it starts the runtime, so the `arglasses` user never reads the file itself. The model id
lives only in this file or in `live.yaml` (`cloud.model`, where the example holds the placeholder
`<set to a current Claude model id>`). `build/lofi/live/config.py` lets the environment variable win and treats a
placeholder as "no model id", so the cloud checks report off rather than failing. Never type the key on a command
line: it would stay in the shell history and show up in `ps`.

### Picking a procedure

`arglasses-pick set <id>` (as root) edits only the `procedure:` line and keeps every other line and comment. It
rejects ids that are not in `assistant/procedures/` or `assistant/procedures/real/`. The running loop does not
re-read the file, so restart it: `sudo systemctl restart arglasses-runtime`.

On the glasses, `ProcedureMenu` (in `lofi_procpick.py`) works like this:

- swipe moves through the list;
- a tap picks;
- a double tap leaves the list unchanged;
- by voice, "next" moves and "confirm" picks.

The live loop writes the request to `/run/arglasses/procedure-request`. `arglasses-procedure.path` (root) then
applies it and restarts the runtime. The ids are checked against the same list on both sides. Gestures injected
through the gateway's HTTP touch endpoint (source `http`) are ignored.

## Safe shutdown

Never pull the power bank's cable while the Pi is running; that risks corrupting the SD card. Use one of these:

1. **The Pi 5's power button, one press.** Nothing to install. The button is a gpio-keys device that sends KEY_POWER
   (`bcm2712-rpi-5-b.dts`, `pwr_button`, `linux,code = <116>`, GPIO 20). systemd-logind's default
   `HandlePowerKey=poweroff` (logind.conf, systemd v252, Bookworm's version) turns that into a clean shutdown.
   Raspberry Pi's documentation says Pi OS Lite shuts down on "the power button a single time". **Do not hold the
   button**: holding it forces a hard power-off, and Raspberry Pi does not publish after how long.
2. **The G2 menu**, once the live loop calls `ShutdownHook` (`lofi_shutdown.py`). At the pinned commit the gateway
   sends only `single_tap`, `double_tap`, `swipe_up` and `swipe_down` (API.md, `glasses.touch`); there is no long
   tap. So the menu arms on **two swipe-downs within 2 s** and then shows a confirm screen:
   - tap = power off;
   - double tap or swipe up = cancel;
   - no answer for 10 s = cancel.

   The 2 s and 10 s are ASSUMED and are replaced after the M23 glove trials. The `arglasses` user cannot power the
   Pi off itself: polkit's `org.freedesktop.login1.power-off` asks for admin when there is no active session. So the
   hook writes `/run/arglasses/poweroff-request`, and the root unit `arglasses-poweroff.path` checks that request
   (`lofi_shutdown.py consume`) before it runs `systemctl poweroff`.
3. **Over SSH:** `sudo systemctl poweroff`.

Wait until the Pi has stopped (the SSH session drops and the board goes quiet) before you unplug the bank. Whether
to also set `POWER_OFF_ON_HALT=1` in the bootloader EEPROM (said to switch the board's supplies off after a halt;
UNVERIFIED, Raspberry Pi's bootloader page was not read here) is left to the user; `install.sh` does not touch the
EEPROM.

## Decisions and their sources

- **Bookworm, CPython 3.11, aarch64.** design.md section 6 step 1 says Bookworm. Its Python is 3.11 and its glibc is
  2.36, so the locks target `aarch64-manylinux_2_36` / cp311. `install.sh` preflight refuses any other release.
  Raspberry Pi's current image is Trixie (Debian 13, Python 3.13); moving to it means regenerating both locks and changing
  `pins.env`. That is an open question.
- **numpy 1.24.2 and Pillow 9.4.0 are pinned to the Bookworm apt versions** (Debian `numpy 1:1.24.2-1+deb12u1`,
  `pillow 9.4.0-1.1+deb12u1`, from the source-package pages read 2026-12-05). The venv uses
  `--system-site-packages` so that apt's `python3-picamera2` (built against apt numpy) stays visible, and pip
  installs nothing over those two. `install.sh` checks that `numpy.__file__` is under `/usr/lib/python3/`.
- **Hash-checked pip.** pip runs with `--require-hashes --no-deps --only-binary :all:`, `PIP_CONFIG_FILE=/dev/null`
  and `--index-url https://pypi.org/simple`. The Pi image's `/etc/pip.conf` points at piwheels, so it is ignored.
  Every pin of both locks was checked against `https://pypi.org/pypi/<name>/<version>/json` on 2026-12-05: every
  hash is a file of that release, and every pin has at least one wheel installable on cp311 / manylinux aarch64
  (0 bad pins). Packages already installed by apt are trusted by pip without a hash check: pip's documented
  behaviour.
- **What the locks leave out** (`requirements.exclude`). `srt` is sdist-only on PyPI, so it comes from apt
  `python3-srt` 3.5.2. `onnxocr` 4.0.0 is installed `--no-deps`, for its model files only (`bench/ppocr.py` MODELS
  pins their sha256); its unused deps `loguru`, `colorlog` and `omegaconf` are excluded, and `pip check` allows
  exactly those three. `fastmcp` is left out of the gateway lock (71 pins down to 14). The gateway imports it only
  when MCP is on, and the unit passes `--no-mcp`.
- **The gateway is local only:** `--host 127.0.0.1 --no-mcp --no-gui`. It runs at commit
  `ea00f2b56754368946d7cb53ff4f8c43b17745c8` (the one `build/lofi/README.md` was read at). liblc3 runs at that tree's
  submodule commit `ce2e41faf8c06d038df9f32504c61109a14130be` (`git ls-tree`), built with the gateway README's
  Linux `gcc` line.
- **The design's OCR step versus the live loop.** design.md section 6 step 4 says "PaddleOCR v5 ncnn (Qengineering
  build)". The live loop (`build/lofi/live/ocr.py`) runs PP-OCRv5 mobile on onnxruntime through `bench/ppocr.py`,
  so the lock installs onnxruntime and onnxocr, not ncnn. The design text should catch up (a followup for the design
  owner).
- **systemd 252 only.** Bookworm ships systemd 252, so the units use no directive added later (no `OpenFile=`,
  `RestartSteps=` or `RestartMode=`). Both services use `Restart=on-failure`, `RestartSec=5`,
  `StartLimitBurst=5` within 300 s, `User=arglasses`, `NoNewPrivileges=yes`, `ProtectSystem=full`,
  `ProtectHome=yes` and `PrivateTmp=yes`. The runtime adds `SupplementaryGroups=video input` for the camera and
  `RuntimeDirectory=arglasses` (0700) for the two request files. `systemd-analyze security --offline` rates the
  runtime 8.4 "EXPOSED", so hardening is a followup.
- **No network code here.** `lofi_shutdown.py` uses only the standard library, and `lofi_procpick.py` imports only
  `yaml` and the repository's own modules. Neither imports a network library (P34(a)(4)).

## Still open (TODO)

- **The Vosk model sha256 is TODO.** alphacephei.com was refused by this sandbox's proxy, and Alpha Cephei publishes
  no checksum. Until someone hashes the zip on a trusted machine and passes `--vosk-sha256`, the vosk stage skips
  the model and prints its URL (`pins.env`).
- `live.yaml` and `--live` come from lofi-live-loop. Until they land, the runtime unit stays disabled.
- The live loop still has to call `ShutdownHook` and `ProcedureMenu` from its gateway touch reader.
- Bookworm or Trixie: see the decisions above.
- Not run on a Pi: whether onnxruntime 1.32.0, shapely 2.1.2 and opencv-python-headless 4.11.0.86 import against apt
  numpy 1.24.2. The venv stage's import check will show it on the first install.

## Regenerating the locks

With uv (0.11.32 was used), from this folder:

```
uv pip compile requirements.in --excludes requirements.exclude --python-platform aarch64-manylinux_2_36 \
  --python-version 3.11 --generate-hashes --only-binary :all: --exclude-newer <UTC date> -o requirements.lock
uv pip compile gateway-requirements.in --python-platform aarch64-manylinux_2_36 --python-version 3.11 \
  --generate-hashes --only-binary :all: --exclude-newer <UTC date> -o gateway-requirements.lock
```

Then run `python3 -m pytest -q build/lofi/tests/test_lofi_provision.py`.

## What was checked (sandbox, 2026-12-05)

- `bash -n` and shellcheck 0.11 on both scripts.
- `systemd-analyze verify` on copies of the units, with their Exec paths stubbed: no warnings.
- `--root` staging runs under umask 000: the key file still came out at mode 0600, `--set-key` and `--set-model`
  wrote their lines, and a bad key and the apt stage under `--root` were both refused.
- The picker's set, request and apply round trip, and the shutdown menu's sequences, in the tests.

None of this checks the hardware, BLE pairing, the camera, or a real boot.
