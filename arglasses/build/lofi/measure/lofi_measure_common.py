"""Shared pieces of the LoFi measurement harnesses (backlog B-86): paths, the DRYRUN rule, statistics and the
measurement-record writer used by lofi_m1.py (M1), lofi_m3.py (M3) and lofi_m4.py (M4).

Dry runs are not measurements (CYCLE.md). Every file these tools write goes to --out or $ARGLASSES_OUT (never into the
repository or a measurements/ directory: lofi_dryrun_io.resolve_out and LineWriter refuse both), and it begins with
the line DRYRUN unless the real-unit conditions of its tool hold. Even a record written without DRYRUN is only a
candidate: the user reviews it and copies it into measurements/lofi/ by hand (CYCLE.md "Dry runs are not
measurements"; designs/README.md, the MEASURED src form: the measurement record (P2(a))).

Record form (designs/README.md, the YAML list under "measurements/<tier>/<file>.yaml"): id, value, unit, stat,
readings (a list, or the name of a one-number-per-line file in the same directory), n, method (the M-id), instrument
(a data/ record id), unit_id, date, by, plus `backs:`, the one params leaf or data spec it would back (P15(c),
cycles/c004/rule-review/P15.md). Extra keys (tool, tool_sha256, dryrun_reason, ...) follow them.

Statistics. p95 is linear interpolation between closest ranks, numpy's default (Hyndman-Fan type 7), the rule
calc/sources.py _p95 applies when it checks stat(readings) against value. Bootstrap CIs resample with replacement
(percentile interval) from a seeded generator, so a rerun gives the same interval.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent          # build/lofi/measure
LOFI = HERE.parent                               # build/lofi
RUNTIME = LOFI / "runtime"
BRINGUP = LOFI / "bringup"
ARGLASSES = LOFI.parent.parent                   # build/lofi -> build -> arglasses
for _p in (str(ARGLASSES), str(RUNTIME), str(BRINGUP), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from lofi_bringup import host_is_pi5, is_dryrun  # noqa: E402,F401  (Pi 5 rule: build/lofi/bringup/lofi_bringup.py)
from lofi_dryrun_io import (DRYRUN, LineWriter, OutDirError, first_line, resolve_out,  # noqa: E402,F401
                            write_csv, write_jsonl)

DRY = "none (dry run)"
METHOD_IDS = ("M1", "M3", "M4")
# Instruments (P2(a) needs a data/ record id). The user may pass --instrument; these are the defaults of a real run.
INSTRUMENT_PI5 = "data/lofi-parts.yaml#rpi-5-2gb"  # the host clock (M1 probe, M3 sensor timestamps, M4 timer)
INSTRUMENT_SCOPE = "data/lofi-first-article-kit.yaml#kit-hantek-6022be"  # M1 photon interval (scope)
INSTRUMENT_PHOTODIODE = "data/lofi-first-article-kit.yaml#kit-thorlabs-det36a2"  # M1 photon onset sensor
READINGS_INLINE_MAX = 200  # more readings than this go to a readings file next to the record (designs/README.md)


class HarnessError(RuntimeError):
    """A run cannot go ahead (missing tool, bad input); the CLI prints it and exits 2."""


# ------------------------------------------------------------------------------------------------ statistics
def p95(xs) -> float:
    """95th percentile, numpy's default linear interpolation (the calc/sources.py _p95 rule)."""
    return float(np.percentile(np.asarray(xs, dtype=float), 95))


def median(xs) -> float:
    return float(np.median(np.asarray(xs, dtype=float)))


STAT_FUNCS = {"median": median, "p95": p95, "mean": lambda xs: float(np.mean(np.asarray(xs, dtype=float))),
              "min": lambda xs: float(np.min(xs)), "max": lambda xs: float(np.max(xs))}


def bootstrap_ci(xs, stat: str = "median", n_boot: int = 2000, seed: int = 7, level: float = 0.95) -> list[float]:
    """Percentile bootstrap CI of `stat` (median or p95) over `xs`, resampled with replacement."""
    x = np.asarray(xs, dtype=float)
    if len(x) < 2:
        return [float("nan"), float("nan")]
    rng = np.random.default_rng(seed)
    out = np.empty(n_boot)
    chunk = max(1, 2_000_000 // max(1, len(x)))  # bound memory: at most about 2M samples per block
    for s in range(0, n_boot, chunk):
        e = min(n_boot, s + chunk)
        idx = rng.integers(0, len(x), size=(e - s, len(x)))
        xs_b = x[idx]
        out[s:e] = np.median(xs_b, axis=1) if stat == "median" else np.percentile(xs_b, 95, axis=1)
    a = (1 - level) / 2
    lo, hi = np.percentile(out, [100 * a, 100 * (1 - a)])
    return [float(lo), float(hi)]


def summary_ms(xs) -> dict:
    x = np.asarray(xs, dtype=float)
    if not len(x):
        return {"n": 0}
    return {"n": int(len(x)), "median": round(median(x), 4), "p95": round(p95(x), 4), "mean": round(float(x.mean()), 4),
            "min": round(float(x.min()), 4), "max": round(float(x.max()), 4)}


# ------------------------------------------------------------------------------------------------ provenance
def tool_sha256() -> str:
    """sha256 over the harness code and the runtime/bring-up modules it imports, in sorted order (names the exact code
    that ran, tracked or not; the same idea as lofi_bringup.tool_sha256)."""
    h = hashlib.sha256()
    files = sorted([*HERE.glob("lofi_*.py"), *RUNTIME.glob("lofi_*.py"), BRINGUP / "lofi_bringup.py"])
    for p in files:
        h.update(p.name.encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def stamp() -> str:
    return dt.datetime.now().strftime("%Y%m%dT%H%M%S")


def input_is_dryrun(path) -> bool:
    """True if a file this harness reads begins with DRYRUN (a synthetic fixture or a dry-run log)."""
    try:
        return first_line(path).strip().lstrip("﻿").startswith(DRYRUN)
    except (OSError, UnicodeDecodeError):
        return False


# ------------------------------------------------------------------------------------------------ records
def dry_reasons(*, dry_run: bool, unit_id: str | None, need_pi5: bool = False, pi5: bool | None = None,
                dry_inputs: list[str] | None = None, off_protocol: list[str] | None = None,
                need_by: bool = False, by: str | None = None) -> list[str]:
    """Why a record must stay DRYRUN; [] means the real-unit conditions hold. With need_by, a record without --by
    stays DRYRUN too (designs/README.md record form: `by: <who took the readings>`)."""
    why = []
    if dry_run:
        why.append("--dry-run")
    if not unit_id:
        why.append("no --unit-id")
    if need_by and not (by or "").strip():
        why.append("no --by (designs/README.md: by names who took the readings)")
    if need_pi5 and not (host_is_pi5() if pi5 is None else pi5):
        why.append("this host is not a Raspberry Pi 5 (/proc/device-tree/compatible)")
    names = [Path(f).name for f in dry_inputs or []]
    if names:
        shown = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
        why.append(f"{len(names)} input file(s) begin with DRYRUN ({shown})")
    for o in off_protocol or []:
        why.append(f"not the protocol: {o}")
    return why


def write_readings(path, values, dry: bool) -> Path:
    """One number per line (designs/README.md readings file); first line DRYRUN when dry."""
    with LineWriter(path, dry) as w:
        for v in values:
            w.line(repr(float(v)))
    return Path(path)


def make_record(*, rec_id: str, value: float, unit: str, stat: str, readings, method: str, backs: str,
                dry: bool, unit_id: str | None, instrument: str | None, by: str | None, tool: str,
                extra: dict | None = None, readings_file: str | None = None, n: int | None = None,
                date: str | None = None, date_kind: str | None = None) -> dict:
    """A record in the designs/README.md measurement form plus `backs` (P15(c)). `readings` is the list; when
    readings_file is given, the record names that file instead (it must sit next to the record). `date` is the day the
    readings were taken (--date, or the capture day a tool can read from its input); without one the record carries
    the analysis day and says so in `date_kind`."""
    if method not in METHOD_IDS:
        raise ValueError(f"method {method!r} is not one of {METHOD_IDS}")
    if date is not None:
        date = dt.date.fromisoformat(str(date)).isoformat()  # ISO date or a clear error
    rec = {"id": rec_id, "value": float(value), "unit": unit, "stat": stat,
           "readings": readings_file if readings_file else [float(x) for x in readings],
           "n": int(n if n is not None else len(readings)), "method": method,
           "instrument": DRY if dry else (instrument or "not given: P2(a) needs a data/ record id (--instrument)"),
           "unit_id": DRY if dry else unit_id, "date": date or dt.date.today().isoformat(),
           "by": by or "not given (--by)", "backs": backs,
           "date_kind": date_kind or ("given" if date else "analysis day (no capture date given: --date)"),
           "tool": tool, "tool_sha256": tool_sha256()}
    rec.update(extra or {})
    return rec


def record_with_readings(out: Path, base: str, readings, dry: bool, **kw) -> tuple[dict, list[Path]]:
    """make_record, putting long readings in `<base>_readings.txt` next to the record."""
    files = []
    if len(readings) > READINGS_INLINE_MAX:
        rf = out / f"{base}_readings.txt"
        write_readings(rf, readings, dry)
        files.append(rf)
        rec = make_record(readings=readings, readings_file=rf.name, n=len(readings), dry=dry, **kw)
    else:
        rec = make_record(readings=readings, dry=dry, **kw)
    return rec, files


def record_comment(tool: str, dry_why: list[str]) -> str:
    if dry_why:
        return (f"Written by build/lofi/measure/{tool} as a DRY RUN ({'; '.join(dry_why)}).\nA dry run is not a "
                f"measurement (CYCLE.md 'Dry runs are not measurements'); never cite this file as a measurement "
                f"source.")
    return (f"Written by build/lofi/measure/{tool}. Not yet a measurement source: the user reviews it, copies it into "
            f"measurements/lofi/,\nlists the unit in measurements/lofi/units.yaml, and it counts only after the cycle "
            f"log lists it and the red team checks it\n(CYCLE.md 'Dry runs are not measurements'; designs/README.md "
            f"P2(a)).")


def write_record(path, rec: dict, dry: bool, comment: str) -> Path:
    """The record as a one-item YAML list (the measurements/<tier>/<file>.yaml form). With dry, the first line is
    DRYRUN, so the file does not even parse as YAML until that line is removed."""
    body = yaml.safe_dump([rec], sort_keys=False, allow_unicode=True, width=110)
    with LineWriter(path, dry) as w:
        for c in comment.splitlines():
            w.line("# " + c if c else "#")
        for ln in body.splitlines():
            w.line(ln)
    return Path(path)


def read_record(path) -> dict:
    """The one record of a file write_record wrote (DRYRUN first line skipped)."""
    text = Path(path).read_text(encoding="utf-8")
    if text.startswith(DRYRUN + "\n"):
        text = text[len(DRYRUN) + 1:]
    doc = yaml.safe_load(text)
    if not isinstance(doc, list) or len(doc) != 1:
        raise ValueError(f"{path}: expected a one-record YAML list")
    return doc[0]


def read_text_skip_dryrun(path) -> str:
    text = Path(path).read_text(encoding="utf-8", errors="replace").lstrip("﻿")
    head, sep, rest = text.partition("\n")
    return rest if head.strip() == DRYRUN else text
