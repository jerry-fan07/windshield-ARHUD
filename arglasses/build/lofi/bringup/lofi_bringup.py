#!/usr/bin/env python3
"""LoFi bring-up (B-8, bring-up half): first checks on the delivered Pi 5, and the M28 RAM logger.

    python3 build/lofi/bringup/lofi_bringup.py check --out DIR [--gateway-url URL] [--unit-id SERIAL] [--dry-run]
    python3 build/lofi/bringup/lofi_bringup.py m28   --out DIR [--duration-s 1800] [--unit-id SERIAL] [--dry-run]
    bash build/lofi/bringup/bringup.sh --dry-run        # both, on recorded fixtures

`check` (designs/lofi/design.md section 6 steps 1-3, plus the gateway path of research/g2-display-path.md F5 step 3):
- host: /proc/device-tree/compatible lists 'raspberrypi,5-model-b' (the documented model check; revision-codes.adoc);
  /proc/device-tree/model, /etc/os-release and MemTotal are printed for the record;
- camera: `rpicam-hello --list-cameras` lists imx708 (Camera Module 3) with a 4608x2592 mode (design.md step 3; M3);
- gateway: GET /api/status answers, and glasses.ready is true; then POST /api/display {"text": "HELLO"} is accepted.
  The reply says the text was queued, not drawn: look at the lens to confirm HELLO (M1 measures the photon time);
- throttling: `vcgencmd get_throttled` has no current flag (bits 0-3); a past flag (bits 16-19, "has occurred") is a
  WARN. The FAIL/WARN split is this tool's choice; the docs do not state when the past bits reset.
The check covers the gateway path only (camera -> Pi 5 -> gateway -> G2). The phone leg of the co-primary
enterprise-SDK branch (Pi -> phone socket -> Android app -> G2) is not built (backlog B-8 names camera -> Pi 5 ->
phone -> G2). The record is not an M3 result: its method is 'none (bring-up check ...)', which no P2(a) method id
matches (calc/sources.py METHOD_ID), so it can never validate as a measurement; the camera list is a precondition of
M3, whose result is a 10-minute frame-rate and drop count (design.md M3).

`m28` (design.md M28): samples /proc/meminfo (what `free -m` reads) and /proc/vmstat every --interval-s (10 s) for
--duration-s (default 1800 s = 30 min). Pass of the RAM criteria: the minimum MemAvailable / MemTotal is at least
0.30, and no swap-in: the pswpin delta is 0, and so are zswpin and swpin_zero where the kernel has them (a zswap load
and a zero-filled swap-in each skip PSWPIN: Linux mm/page_io.c swap_read_folio, swap_read_folio_zeromap counts
SWPIN_ZERO; mm/vmstat.c names "pswpin", "swpin_zero", "zswpin"). Run it while the full stack of the design.md M28 row
runs (two 4608 x 2592 Picamera2 buffers, PP-OCRv5, zxing-cpp, Vosk, the gateway with both temples connected and the
mic streaming, the engine and this runtime); this tool only logs. It cannot see the other M28 condition (Picamera2's
two full-resolution buffers configure and start without a dma-buf or CMA allocation error), so the record's verdict
field is `pass_ram_criteria` and `not_checked` names that condition. A run shorter than 30 min, sampled less often
than every 10 s, or with a pass line below 0.30 is not the M28 protocol, and its record stays DRYRUN.

Records. Each subcommand writes one YAML record with the field names of cycles/c003/rule-review/P2.md (a): value,
unit, stat, readings, n, method, instrument, unit_id, date, by, plus tool_sha256 (sha256 of the tool's code: build/ is
git-ignored, so no commit names it). With --dry-run, without --unit-id, or on a host that is not a Raspberry Pi 5,
the record's first line is DRYRUN and instrument reads 'none (dry run)': such a file can never validate as a
measurement (CYCLE.md "Dry runs are not measurements"). Even a real record is written only to --out or
$ARGLASSES_OUT, never into the repository; it counts only after it is copied to measurements/, listed in the cycle
log and red-teamed (P2 (a) "Review").
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOFI = HERE.parent
RUNTIME = LOFI / "runtime"
ARGLASSES = LOFI.parent.parent
for _p in (str(ARGLASSES), str(RUNTIME)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from lofi_dryrun_io import DRYRUN, OutDirError, resolve_out, write_csv, write_record_yaml  # noqa: E402

FIXTURES = HERE / "fixtures"
FX_CAMERAS = FIXTURES / "list_cameras_imx708.txt"
FX_COMPATIBLE = FIXTURES / "device_tree_compatible_pi5.txt"
FX_THROTTLED = FIXTURES / "vcgencmd_get_throttled.txt"
FX_M28 = FIXTURES / "m28_sequence_synthetic.txt"

PI5_COMPATIBLE = "raspberrypi,5-model-b"  # revision-codes.adoc (raspberrypi/documentation dca9d9c), Pi 5 row
CAMERA_MODEL = "imx708"  # raspberrypi/documentation@dca9d9c documentation/asciidoc/computers/compute-module/cmio-camera.adoc: "imx708 refers to a Camera Module 3"
CAMERA_MODE = (4608, 2592)  # design.md section 6 step 3; data/sensing-compute-power.yaml#rpi-camera-module-3.res_h_px
THROTTLE_NOW = 0xF  # bits 0-3: under-voltage, frequency capped, throttled, soft temperature limit (now)
THROTTLE_PAST = 0xF0000  # bits 16-19: the same, "has occurred" (graphics-utilities.adoc L45-84; the docs do not state the reset point)
M28_MIN_SHARE = 0.30  # design.md M28 pass: minimum MemAvailable >= 30% of MemTotal
M28_INTERVAL_S = 10.0  # design.md M28: log every 10 s
M28_DURATION_S = 1800.0  # design.md M28: 30 min
M28_SWAPIN_KEYS = ("pswpin", "zswpin", "swpin_zero")  # /proc/vmstat names (Linux mm/vmstat.c); see module docstring
M28_NOT_CHECKED = ("Picamera2 two 4608x2592 buffers configure and start without a dma-buf or CMA allocation error "
                   "(design.md M28); this logger cannot see it")
CHECK_METHOD = "none (bring-up check; the camera list is a precondition of M3, not an M3 result)"
DRY = "none (dry run)"


# ------------------------------------------------------------------------------------------------ parsers
def _uncomment(text: str) -> str:
    return "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("#"))


@dataclass
class Camera:
    index: int
    model: str
    bracket: str
    id: str
    modes: list  # [(w, h, fps)]


_CAM = re.compile(r"^\s*(\d+)\s*:\s*(\S+)\s*\[([^\]]*)\]\s*\((.*)\)\s*$")
_MODE = re.compile(r"(\d+)x(\d+)\s*\[\s*([\d.]+)\s*fps")


def parse_list_cameras(text: str) -> list[Camera]:
    """`rpicam-hello --list-cameras` output -> cameras with their modes. Accepts '[4608x2592]' and the longer
    '[4608x2592 10-bit RGGB]' bracket of current rpicam-apps."""
    cams: list[Camera] = []
    for ln in _uncomment(text).splitlines():
        m = _CAM.match(ln)
        if m:
            cams.append(Camera(int(m[1]), m[2], m[3], m[4], []))
            continue
        if cams:
            for mm in _MODE.finditer(ln):
                cams[-1].modes.append((int(mm[1]), int(mm[2]), float(mm[3])))
    return cams


def camera_ok(cams: list[Camera]) -> tuple[bool, str]:
    for c in cams:
        if c.model == CAMERA_MODEL:
            full = [m for m in c.modes if (m[0], m[1]) == CAMERA_MODE]
            if full:
                return True, f"{c.model} index {c.index}: {CAMERA_MODE[0]}x{CAMERA_MODE[1]} at {full[0][2]:g} fps"
            return False, f"{c.model} index {c.index} has no {CAMERA_MODE[0]}x{CAMERA_MODE[1]} mode"
    seen = ", ".join(c.model for c in cams) or "no camera"
    return False, f"no {CAMERA_MODEL} ({seen})"


def parse_throttled(text: str) -> int | None:
    m = re.search(r"throttled\s*=\s*(0x[0-9a-fA-F]+)", text) or re.search(r"\b(0x[0-9a-fA-F]+)\b", _uncomment(text))
    return int(m[1], 16) if m else None


def throttle_result(v: int | None) -> tuple[str, str]:
    if v is None:
        return "FAIL", "no value read"
    if v & THROTTLE_NOW:
        return "FAIL", f"{v:#x}: a current flag is set (bits 0-3)"
    if v & THROTTLE_PAST:
        return "WARN", f"{v:#x}: a flag has occurred (bits 16-19; graphics-utilities.adoc, reset point not stated)"
    return "PASS", f"{v:#x}"


def parse_meminfo(text: str) -> dict[str, int]:
    """'MemTotal:       32858820 kB' -> {'MemTotal': 32858820} (kB)."""
    out = {}
    for m in re.finditer(r"^(\w+):\s+(\d+)\s*kB\s*$", text, re.M):
        out[m[1]] = int(m[2])
    return out


def parse_vmstat(text: str) -> dict[str, int]:
    out = {}
    for m in re.finditer(r"^([a-z_0-9]+) (\d+)\s*$", text, re.M):
        out[m[1]] = int(m[2])
    return out


def parse_m28_fixture(text: str) -> list[tuple[float, dict, dict]]:
    """'@t=<s>' blocks of meminfo + vmstat lines -> [(t, meminfo, vmstat)]."""
    out, t, buf = [], None, []
    for ln in _uncomment(text).splitlines() + ["@t=end"]:
        if ln.startswith("@t="):
            if t is not None:
                block = "\n".join(buf)
                out.append((t, parse_meminfo(block), parse_vmstat(block)))
            t = None if ln == "@t=end" else float(ln[3:])
            buf = []
        else:
            buf.append(ln)
    return out


def compatible_strings(raw: bytes | str) -> list[str]:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "replace")
    return [s.strip() for s in re.split(r"[\x00\n]", _uncomment(raw)) if s.strip()]


# ------------------------------------------------------------------------------------------------ host access
def _read(path: str, binary: bool = False):
    try:
        return Path(path).read_bytes() if binary else Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _run(cmd: list[str], timeout: float = 20.0) -> tuple[int | None, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except FileNotFoundError:
        return None, f"{cmd[0]}: not found"
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"{cmd[0]}: {e}"


def host_is_pi5() -> bool:
    raw = _read("/proc/device-tree/compatible", binary=True)
    return raw is not None and PI5_COMPATIBLE in compatible_strings(raw)


def is_dryrun(dry_run: bool, unit_id: str | None, pi5: bool) -> bool:
    """A record is a dry run unless all three hold: not --dry-run, a unit id, and a Raspberry Pi 5 host."""
    return bool(dry_run or not unit_id or not pi5)


def os_release() -> str:
    txt = _read("/etc/os-release") or ""
    m = re.search(r'^PRETTY_NAME="?([^"\n]*)"?', txt, re.M)
    return m[1] if m else "unknown"


# ------------------------------------------------------------------------------------------------ records
def tool_sha256() -> str:
    """sha256 over this tool's code (bring-up plus the runtime modules it imports), in sorted order."""
    h = hashlib.sha256()
    for p in sorted([Path(__file__).resolve(), *RUNTIME.glob("lofi_*.py")]):
        h.update(p.name.encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def _record(value, unit, stat, readings, method, dry, a, extra: dict) -> tuple[str, dict]:
    stamp = dt.datetime.now().strftime("%Y%m%dT%H%M%S")
    rec = {"value": value, "unit": unit, "stat": stat, "readings": readings, "n": len(readings), "method": method,
           "instrument": DRY if dry else (a.instrument or "not given: P2(a) needs a data/ record id (--instrument)"),
           "unit_id": DRY if dry else a.unit_id, "date": dt.date.today().isoformat(), "by": a.by or "unknown",
           "tool_sha256": tool_sha256()}
    rec.update(extra)
    return stamp, rec


def _comment(cmd: str, dry: bool, off_protocol: str = "") -> str:
    if dry:
        why = "--dry-run, no --unit-id, or not a Raspberry Pi 5 host" + (
            f"; or not the M28 protocol: {off_protocol}" if off_protocol else "")
        return (f"Written by build/lofi/bringup/lofi_bringup.py {cmd} as a DRY RUN ({why}).\nA dry run is not a "
                f"measurement (CYCLE.md 'Dry runs are not measurements'); never cite this file as a measurement "
                f"source.")
    return (f"Written by build/lofi/bringup/lofi_bringup.py {cmd}. Not yet a measurement source: it counts only after "
            f"it is copied to measurements/,\nlisted in the cycle log and red-teamed (cycles/c003/rule-review/P2.md (a)).")


# ------------------------------------------------------------------------------------------------ check
def cmd_check(a) -> int:
    out = resolve_out(a.out)
    pi5_host = host_is_pi5()
    dry = is_dryrun(a.dry_run, a.unit_id, pi5_host)
    rows: list[tuple[str, str, str]] = []  # (check, result, detail); INFO rows are not scored

    # host
    if a.dry_run:
        comp = compatible_strings(FX_COMPATIBLE.read_text(encoding="utf-8"))
        src = f"fixture {FX_COMPATIBLE.name}"
    else:
        raw = _read("/proc/device-tree/compatible", binary=True)
        comp = compatible_strings(raw) if raw is not None else []
        src = "/proc/device-tree/compatible" if raw is not None else "no /proc/device-tree/compatible"
    rows.append(("host_pi5", "PASS" if PI5_COMPATIBLE in comp else "FAIL", f"{', '.join(comp) or '-'} ({src})"))
    model = "(dry run: not read)" if a.dry_run else ((_read("/proc/device-tree/model") or "").strip("\x00\n ")
                                                     or "unknown")
    rows.append(("model", "INFO", model))
    rows.append(("os_release", "INFO", "(dry run: not read)" if a.dry_run else os_release()))
    mem = {} if a.dry_run else parse_meminfo(_read("/proc/meminfo") or "")
    rows.append(("mem_total", "INFO", "(dry run: not read)" if a.dry_run else
                 (f"{mem['MemTotal'] / 1024:.0f} MiB" if "MemTotal" in mem else "unknown")))

    # camera
    if a.dry_run:
        fx = Path(a.camera_fixture) if a.camera_fixture else FX_CAMERAS
        cam_text, cam_src = fx.read_text(encoding="utf-8"), f"fixture {fx.name}"
    else:
        rc, cam_text = _run(["rpicam-hello", "--list-cameras"])
        cam_src = "rpicam-hello --list-cameras" + ("" if rc == 0 else f" (exit {rc})")
    ok, detail = camera_ok(parse_list_cameras(cam_text))
    rows.append(("camera", "PASS" if ok else "FAIL", f"{detail} ({cam_src})"))

    # gateway
    from lofi_g2_gateway import DEFAULT_URL, GatewayClient, read_queue_interval
    mock = None
    url = a.gateway_url or DEFAULT_URL
    if a.dry_run:
        from lofi_mock_gateway import MockGateway
        mock = MockGateway().start()
        url = mock.url
    try:
        client = GatewayClient(url)
        code, body, err = client.status()
        glasses = body.get("glasses") if isinstance(body, dict) else None
        tag = " (in-process mock)" if mock else ""
        rows.append(("gateway_health", "PASS" if code == 200 and isinstance(glasses, dict) else "FAIL",
                     f"GET {url}/api/status -> {code if code is not None else err}{tag}"))
        ready = isinstance(glasses, dict) and glasses.get("ready") is True
        phase = glasses.get("phase") if isinstance(glasses, dict) else None
        rows.append(("glasses_ready", "PASS" if ready else "FAIL", f"phase {phase}{tag}"))
        from lofi_cue_render import render_text
        hello = render_text("HELLO")  # same glyph fallback, limits and final guard check as a cue
        res = client.post_display(hello)
        rows.append(("hello_render", "PASS" if res.accepted else "FAIL",
                     f"POST {url}/api/display {hello!r} -> {res.status} {res.body or res.error}; queued, not proof "
                     f"of a draw: confirm HELLO on the lens{tag}"))
    finally:
        if mock is not None:
            mock.stop()
    qi = read_queue_interval(a.gateway_config)
    rows.append(("queue_interval", "INFO", f"ble.text_queue_interval_ms = {qi}"
                 + ("" if a.gateway_config else " (give --gateway-config to read it)")))

    # throttling
    if a.dry_run:
        th_text, th_src = FX_THROTTLED.read_text(encoding="utf-8"), f"fixture {FX_THROTTLED.name}"
    else:
        _, th_text = _run(["vcgencmd", "get_throttled"])
        th_src = "vcgencmd get_throttled"
    res_t, det_t = throttle_result(parse_throttled(th_text))
    rows.append(("throttled", res_t, f"{det_t} ({th_src})"))
    if not a.dry_run:
        mt = _read("/sys/class/thermal/thermal_zone0/temp")
        rows.append(("soc_temp", "INFO", f"{int(mt) / 1000:.1f} C (thermal_zone0)" if mt and mt.strip().isdigit()
                     else "unknown"))

    scored = [r for r in rows if r[1] != "INFO"]
    passed = [r for r in scored if r[1] in ("PASS", "WARN")]
    overall = "PASS" if len(passed) == len(scored) else "FAIL"
    head = "DRYRUN bring-up check (fixtures and an in-process mock; not a measurement)" if a.dry_run else (
        "bring-up check" + (" (DRYRUN record: no --unit-id or not a Pi 5)" if dry else ""))
    print(head)
    w = max(len(r[0]) for r in rows)
    for name, res, det in rows + [("overall", overall, f"{len(passed)} of {len(scored)} scored checks pass")]:
        print(f"{name:<{w}}  {res:<4}  {det}")

    readings = [1 if r[1] in ("PASS", "WARN") else 0 for r in scored]
    stamp, rec = _record(round(sum(readings) / len(readings), 4), "fraction of scored bring-up checks passing",
                         "mean", readings, CHECK_METHOD, dry, a,
                         {"pass": overall == "PASS", "checks": [{"check": n, "result": r, "detail": d}
                                                                for n, r, d in rows],
                          "readings_order": [r[0] for r in scored],
                          "covers": "design.md section 6 steps 1-3 (the camera list, a precondition of M3), the "
                                    "gateway part of M27 step 1 (status ready, a HELLO POST accepted; render not "
                                    "photon-timed, confirm by eye) and a vcgencmd throttle snapshot (M22 uses the "
                                    "same flags)",
                          "scope": "gateway path only (camera -> Pi 5 -> gateway -> G2); the phone leg of the "
                                   "enterprise-SDK branch is not checked; not an M3 frame-rate or drop result"})
    path = out / "bringup_check.yaml"
    write_record_yaml(path, f"lofi-bringup-check-{stamp}", rec, dry, _comment("check", dry))
    print(f"wrote {path}" + (" (first line DRYRUN)" if dry else ""))
    return 0 if overall == "PASS" else 1


# ------------------------------------------------------------------------------------------------ m28
def _sample_host() -> tuple[dict, dict]:
    return parse_meminfo(_read("/proc/meminfo") or ""), parse_vmstat(_read("/proc/vmstat") or "")


def m28_summary(samples: list[tuple[float, dict, dict]], min_share: float = M28_MIN_SHARE) -> dict:
    shares = [mi["MemAvailable"] / mi["MemTotal"] for _, mi, _ in samples
              if mi.get("MemTotal") and "MemAvailable" in mi]
    if not shares:
        return {"pass": False, "reason": "no MemTotal/MemAvailable samples", "shares": [], "n": 0}
    first, last = samples[0][2], samples[-1][2]
    swap = {k: (last.get(k, 0) - first.get(k, 0)) if k in first or k in last else None
            for k in ("pswpin", "pswpout", "zswpin", "swpin_zero")}
    swapin = sum(swap[k] or 0 for k in M28_SWAPIN_KEYS)
    ok_mem, ok_swap = min(shares) >= min_share, swapin == 0
    return {"pass": ok_mem and ok_swap, "min_share": min(shares), "shares": shares, "n": len(shares),
            "swap_deltas_pages": swap, "swap_in_pages": swapin, "ok_mem": ok_mem, "ok_swap": ok_swap,
            "mem_total_kb": samples[0][1].get("MemTotal"),
            "min_mem_available_kb": min(mi["MemAvailable"] for _, mi, _ in samples if "MemAvailable" in mi),
            "reason": "; ".join(x for x in (
                "" if ok_mem else f"min MemAvailable share {min(shares):.3f} < {min_share}",
                "" if ok_swap else f"swap-in of {swapin} pages (pswpin + zswpin + swpin_zero)") if x) or "ok"}


def m28_off_protocol(duration_s: float, interval_s: float, min_share: float) -> str:
    """Why a run is not the design.md M28 protocol (30 min, a sample every 10 s, pass line 0.30), or ''."""
    why = []
    if duration_s < M28_DURATION_S:
        why.append(f"duration {duration_s:g} s < {M28_DURATION_S:g} s")
    if interval_s > M28_INTERVAL_S:
        why.append(f"interval {interval_s:g} s > {M28_INTERVAL_S:g} s")
    if min_share < M28_MIN_SHARE:
        why.append(f"pass line {min_share:g} < {M28_MIN_SHARE:g}")
    return "; ".join(why)


def cmd_m28(a) -> int:
    out = resolve_out(a.out)
    pi5_host = host_is_pi5()
    off_protocol = m28_off_protocol(a.duration_s, a.interval_s, a.min_share)
    dry = is_dryrun(a.dry_run, a.unit_id, pi5_host) or bool(off_protocol)
    if a.dry_run:
        fx = Path(a.fixture) if a.fixture else FX_M28
        samples = parse_m28_fixture(fx.read_text(encoding="utf-8"))
        source = f"fixture {fx.name} (synthetic test data, replayed without waiting)"
    else:
        samples, t0 = [], time.monotonic()
        n = int(a.duration_s // a.interval_s) + 1
        for k in range(n):
            target = t0 + k * a.interval_s
            if time.monotonic() < target:
                time.sleep(target - time.monotonic())
            mi, vm = _sample_host()
            samples.append((round(time.monotonic() - t0, 3), mi, vm))
            if a.verbose:
                share = mi.get("MemAvailable", 0) / mi["MemTotal"] if mi.get("MemTotal") else float("nan")
                print(f"t={samples[-1][0]:7.1f}s MemAvailable share {share:.3f} pswpin {vm.get('pswpin')}",
                      flush=True)
        source = "/proc/meminfo and /proc/vmstat on this host"
    s = m28_summary(samples, a.min_share)
    write_csv(out / "m28_samples.csv", ["t_s", "MemTotal_kB", "MemAvailable_kB", "share", "SwapTotal_kB",
                                        "SwapFree_kB", "pswpin", "pswpout", "zswpin", "swpin_zero"],
              [[t, mi.get("MemTotal"), mi.get("MemAvailable"),
                round(mi["MemAvailable"] / mi["MemTotal"], 4) if mi.get("MemTotal") and "MemAvailable" in mi else "",
                mi.get("SwapTotal"), mi.get("SwapFree"), vm.get("pswpin"), vm.get("pswpout"), vm.get("zswpin", ""),
                vm.get("swpin_zero", "")]
               for t, mi, vm in samples], dryrun=dry)
    verdict = "PASS" if s["pass"] else "FAIL"
    tag = "DRYRUN " if dry else ""
    print(f"{tag}M28 RAM log ({source}): {s['n']} samples")
    if off_protocol:
        print(f"  not the M28 protocol ({off_protocol}): the record stays DRYRUN")
    if s["n"]:
        print(f"  minimum MemAvailable share {s['min_share']:.3f} (pass line {a.min_share:.2f}); "
              f"swap-in delta {s['swap_in_pages']} pages (pswpin {s['swap_deltas_pages']['pswpin']}, "
              f"zswpin {s['swap_deltas_pages']['zswpin']}, swpin_zero {s['swap_deltas_pages']['swpin_zero']})")
    print(f"  {verdict} (RAM criteria only; not checked: dma-buf/CMA errors): {s['reason']}")
    stamp, rec = _record(round(s.get("min_share", 0.0), 4), "fraction (MemAvailable / MemTotal)", "min",
                         [round(x, 4) for x in s["shares"]], "M28", dry, a,
                         {"pass_ram_criteria": s["pass"], "not_checked": M28_NOT_CHECKED,
                          "off_protocol": off_protocol or None,
                          "criteria": f"min share >= {a.min_share}; pswpin, zswpin and swpin_zero deltas 0",
                          "swap_deltas_pages": s.get("swap_deltas_pages"), "swap_in_pages": s.get("swap_in_pages"),
                          "mem_total_kb": s.get("mem_total_kb"), "min_mem_available_kb": s.get("min_mem_available_kb"),
                          "interval_s": a.interval_s, "duration_s": samples[-1][0] if samples else 0,
                          "source": source, "samples_file": "m28_samples.csv"})
    path = out / "m28_record.yaml"
    write_record_yaml(path, f"lofi-m28-{stamp}", rec, dry, _comment("m28", dry, off_protocol))
    print(f"wrote {path} and {out / 'm28_samples.csv'}" + (" (first line DRYRUN)" if dry else ""))
    return 0 if s["pass"] else 1


# ------------------------------------------------------------------------------------------------ CLI
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="LoFi bring-up checks and the M28 RAM logger")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "m28"):
        p = sub.add_parser(name)
        p.add_argument("--out", help="output directory (default: $ARGLASSES_OUT)")
        p.add_argument("--dry-run", action="store_true", help="use recorded fixtures (and the in-process mock)")
        p.add_argument("--unit-id", help="serial of the unit under test (a record without one is DRYRUN)")
        p.add_argument("--instrument", help="data/ record id of the instrument (P2(a))")
        p.add_argument("--by", help="who ran it")
        if name == "check":
            p.add_argument("--gateway-url", help="men-g2-ble-gateway base URL (default http://127.0.0.1:8765)")
            p.add_argument("--gateway-config", help="the gateway's config YAML, to read ble.text_queue_interval_ms")
            p.add_argument("--camera-fixture", help="dry run: another `rpicam-hello --list-cameras` capture")
        else:
            p.add_argument("--duration-s", type=float, default=M28_DURATION_S)
            p.add_argument("--interval-s", type=float, default=M28_INTERVAL_S)
            p.add_argument("--min-share", type=float, default=M28_MIN_SHARE)
            p.add_argument("--fixture", help="dry run: another recorded sample sequence")
            p.add_argument("--verbose", action="store_true")
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return cmd_check(a) if a.cmd == "check" else cmd_m28(a)
    except OutDirError as e:
        print(f"lofi_bringup: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
