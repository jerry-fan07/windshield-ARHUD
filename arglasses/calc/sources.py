"""Check the evidence chain: design params cite data records or URLs; data records cite URLs.

    python3 -m calc.sources            # lint designs, BOMs, sim model; exit 1 on errors (warnings do not fail it)

Accepted `src` forms in designs/<tier>/params.yaml, bom.csv and assistant/sim/model.yaml, and their grade (check();
leaf_grade() then applies the tag rules and the integration ladder):
  https://...                                   a web source (1.0); placeholders like https://... or example.com fail (0)
  data/<slug>.yaml#<id>                         a record exists (1.0). When it backs a number (a numeric param or a
                                                BOM price) it grades 0.5: it names no field, so no value is checked.
                                                Cite .<spec_key> or .price_usd instead
  data/<slug>.yaml#<id>.<spec_key>              the record has that spec and its value is not null (null fails, 0).
                                                A numeric value is checked against it: a number must match within 2%;
                                                a list of numbers must contain it within 2% (a two-number list is also
                                                read as a range); a mismatch fails (0). A number citing a spec that
                                                holds text or another non-number is not checked and grades at most
                                                0.5. Grade: the lower of that, the spec's tag grade and
                                                src_form_grade(the spec's own src)
  data/<slug>.yaml#<id>.price_usd               the record has a price and it matches this one within 5% (a mismatch
                                                fails, 0). Grade: src_form_grade(the record's price_src); none gives 0
  research/<slug>.md[#anchor]                   a research note exists (0.5: a note is not a primary source)
  MEASURED: measurements/<tier>/<file>.yaml#<id>
                                                a valid measurement record (1.0), checked by measurement() (P2(a),
                                                cycles/c003/rule-review/P2.md). In designs/<tier>/ the path's <tier>
                                                must be that tier. Every other MEASURED src fails (0), and the error
                                                names the clause: repo files such as README.md, bench/ outputs (cite
                                                those as derived:), a unit with no serial or not yet acquired, and any
                                                file marked DRYRUN (CYCLE.md "Dry runs are not measurements").
                                                model.yaml only: MEASURED: measurements/pilot/<tier>/<path> passes the
                                                form check and grades PILOT_FORM_GRADE (0.5) until B-46 / B-47 add
                                                its content check
  derived: <how>                                min(0.5, the lowest grade of the inputs it names); 0 if its text
                                                contains "ASSUMED". Naming no input: a lint WARN and 0.5 while
                                                STRICT_DERIVED is False, 0 once it is True (P11(c))
  UNVERIFIED: ...                               0.5 if it names an input, else 0 and a lint WARN (P11(c))
  ASSUMED: ...                                  0
Named inputs (P11(c)), found anywhere in a derived: or UNVERIFIED: text, each with its grade: a URL that passes
check() (1.0); a data/ reference that check() resolves without error (its check() grade, no value compared);
`MEASURED: <ref>` valid under measurement() (1.0; an invalid one fails the whole src, 0); an existing research/ note or
repo file (0.5); `params:<dotted.path>` naming a leaf of the same file (its leaf_grade). A reference that does not
resolve is not an input, and lint warns about it. P11(c) applies to params, BOM and model.yaml srcs only; data-record
srcs keep the rules below (B-26).

Integration ladder (P2(b)): leaf_grade caps the params leaves on LADDER_PREFIXES / LADDER_PATHS at LADDER_CAP (0.75),
whatever their src form, unless the leaf's src, or the data/ spec it cites, is a valid measurement of the leaf's own
tier's unit.

A cited record value grades no higher than the record's own source. src_form_grade(src) grades the src string stored
in a record (a spec's src, or price_src). The lowest rule that applies wins:
  empty or missing (a spec stored as a bare value has no src),
  ASSUMED..., not ... (e.g. "not published")                        0.0
  https://... (first token a URL; no placeholder anywhere)          1.0; 0.5 if the text after the URL mentions
                                                                    "recall"; a malformed or placeholder URL fails (0)
  MEASURED: <ref>                                                   as above: 1.0 if measurement() accepts it with the
                                                                    record's value, else fails (0)
  data/<slug>.yaml#<id>[.<key>]                                     the grade of check() on that reference, with the
                                                                    record's value checked against it (a bare
                                                                    reference backing a number: 0.5), following at most
                                                                    3 record-to-record hops; 0.5 if the text after the
                                                                    reference mentions "recall". A mismatch, a missing
                                                                    record, a cycle or a deeper chain fails (0)
  derived... that mentions an ASSUMED input                         0.0 (data/ tags such specs ASSUMED)
  derived..., UNVERIFIED..., or anything mentioning "recall"        0.5
  any other form                                                    0.5
A failure inside a record's own source is reported as an error on the citation, so the linter says why it grades 0.
Tag grades: none 1.0, UNVERIFIED 0.5, CONFLICT 0.5, ASSUMED 0.0, any other tag 0.5.
"""
from __future__ import annotations

import datetime as dt
import math
import re
import statistics
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import yaml

from .params import ROOT, Leaf, load_bom, load_params

URL = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/\S*)?$")
PLACEHOLDER = re.compile(r"example\.(com|org)|https?://\.\.\.|https?://x+(?![\w.-])|<url>|\bTODO\b", re.I)
TAG_GRADE = {None: 1.0, "": 1.0, "UNVERIFIED": 0.5, "CONFLICT": 0.5, "ASSUMED": 0.0}
DATA_SPEC = re.compile(r"^data/([\w.-]+\.yaml)#([\w.+-]+?)(?:\.([a-z][a-z0-9_]*))?$")
MAX_HOPS = 3  # record-to-record data/ hops src_form_grade follows before it gives up (grade 0)

# P11(c), cycles/c003/rule-review/P11.md. False in the landing cycle (cycle 3): a derived: src that names no input warns
# and grades 0.5. Flipping it to True is pre-approved by the P11 ruling once B-44 (HiFi) and B-57 (LoFi) re-cite; the
# flip needs only a Rule-changes line in the cycle log.
STRICT_DERIVED = False

# P2(b) integration ladder, cycles/c003/rule-review/P2.md. These leaves are integration quantities: a vendor or paper
# figure says little about our assembled unit, so without a valid measurement they grade at most LADDER_CAP.
# POLICY-ASSUMED: 0.75 sits midway between derived (0.5) and a valid measurement (1.0); no source can set it.
# Replacement rule (P2.md (b)): once >= 10 ladder leaves, pooled over both tiers, have both a vendor value and a valid
# measurement, replace it with clamp(1 - median(|vendor - measured| / measured), 0.5, 1.0), logged under Rule changes.
# A leaf joins the list only when a metric reads it and integration changes its value (not camera.fps, not
# display.luminance_eye_nits).
LADDER_CAP = 0.75
LADDER_PREFIXES = ("latency.fast.", "latency.vlm.", "mass.head.", "power.items.")
LADDER_PATHS = ("tracking.motion_to_photon_ms", "power.battery_wh", "power.conversion_eff", "audio.asr_noise_dba")

# P2(a) valid measurement, and P1's grader half (CYCLE.md "Dry runs are not measurements").
MEAS_TIERS = ("lofi", "hifi")
MEAS_FIELDS = ("value", "unit", "stat", "readings", "n", "method", "instrument", "unit_id", "date", "by")
# The method id of each tier's design.md: LoFi M7, M12-HF; HiFi FM-1. Per tier, so a HiFi "M2 screw" is no method.
METHOD_ID = {"lofi": re.compile(r"^M\d+(?:-[A-Za-z0-9]+)*$"), "hifi": re.compile(r"^FM-\d+(?:-[A-Za-z0-9]+)*$")}
STAT_TOL = 0.01  # stat(readings) must equal value within 1%
CITE_TOL = 0.02  # the citing params / data value must be within 2% of value
# A first line DRYRUN (or "# DRYRUN"), but not "dryrun: false". A JSON or YAML file may instead carry a truthy DRYRUN
# key (the build/ dry-run tools print {"DRYRUN": true, ...}); _dryrun_flag catches that.
DRYRUN = re.compile(r"^\s*#?\s*DRYRUN\b(?!\s*:\s*(?:false|no|off|0)\b)", re.I)
ISO_DAY = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
# An `acquired` text that says the unit is not in hand yet.
NOT_ACQUIRED = re.compile(r"\b(?:not|tbd|todo|pending|awaiting|expected|eta)\b", re.I)
# POLICY-ASSUMED: a model.yaml MEASURED src that passes the form check (under measurements/pilot/<tier>/, the file
# exists, no DRYRUN line) grades no more than a derived src until B-46 / B-47 add its content check, so a typed file
# there cannot earn more than the text "derived: ..." already can.
PILOT_FORM_GRADE = 0.5


def _p95(xs: list[float]) -> float:
    """95th percentile, linear interpolation between closest ranks (numpy's default, Hyndman-Fan type 7)."""
    s = sorted(xs)
    h = (len(s) - 1) * 0.95
    lo = math.floor(h)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (h - lo) * (s[hi] - s[lo])


STATS = {"mean": statistics.fmean, "median": statistics.median, "p95": _p95, "min": min, "max": max}


@lru_cache(maxsize=None)
def records() -> dict[str, dict]:
    out = {}
    for f in sorted((ROOT / "data").glob("*.yaml")):
        try:
            for r in yaml.safe_load(f.read_text()) or []:
                if isinstance(r, dict) and "id" in r:
                    out[f"{f.name}#{r['id']}"] = r
        except yaml.YAMLError:
            continue
    return out


def _spec_val(spec):
    if isinstance(spec, dict):
        tag = spec.get("tag") or None
        return spec.get("v"), (tag.upper() if isinstance(tag, str) else tag)
    return spec, None


def _spec_src(spec):
    return spec.get("src") if isinstance(spec, dict) else None


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


@dataclass(frozen=True)
class _Ctx:
    """What a check needs besides the src: the repo root, the scoring day, the leaves of the same file (for
    params:<path> inputs), where warnings go, the scope ('design' or 'model', for the MEASURED form) and the tier of
    the citing design (P2(a): a designs/<tier> value cites measurements/<tier>/; None when unknown or tier-neutral)."""
    root: Path
    today: dt.date
    params: dict | None = None
    warnings: list | None = None
    scope: str = "design"
    seen_params: frozenset = frozenset()
    tier: str | None = None

    def warn(self, msg: str) -> None:
        if self.warnings is not None and msg not in self.warnings:
            self.warnings.append(msg)


def _ctx(root=None, today=None, params=None, warnings=None, scope="design", tier=None) -> _Ctx:
    tier = tier or getattr(params, "tier", None)
    return _Ctx(Path(root) if root else ROOT, today or dt.date.today(), _leaf_map(params), warnings, scope,
                frozenset(), tier)


def _leaf_map(params):
    if params is None:
        return None
    return getattr(params, "leaves", params)


# ---------------------------------------------------------------------------------------------------------------------
# P2(a): one definition of a valid measurement


def _first_line_dryrun(f: Path) -> bool:
    try:
        with f.open(encoding="utf-8-sig", errors="replace") as fh:  # utf-8-sig: a byte-order mark hides nothing
            return bool(DRYRUN.match(fh.readline()))
    except OSError:
        return False


def _dryrun_flag(o) -> bool:
    """A mapping with a truthy DRYRUN key (any case), or a list holding one: how JSON dry-run output marks itself."""
    if isinstance(o, list):
        return any(_dryrun_flag(x) for x in o if isinstance(x, dict))
    if not isinstance(o, dict):
        return False
    for k, v in o.items():
        if str(k).strip().lower() != "dryrun":
            continue
        if isinstance(v, str) and v.strip().lower() in ("", "false", "no", "off", "0"):
            continue
        if v:
            return True
    return False


def _load_yaml(f: Path, max_bytes: int | None = None):
    """(parsed object, ok). ok is False when the file cannot be read or parsed (or is larger than max_bytes)."""
    try:
        if max_bytes is not None and f.stat().st_size > max_bytes:
            return None, False
        return yaml.safe_load(f.read_text(encoding="utf-8-sig")), True
    except (yaml.YAMLError, OSError, UnicodeDecodeError):
        return None, False


def _inside(f: Path, base: Path) -> bool:
    try:
        return f.resolve().is_relative_to(base.resolve())
    except OSError:
        return False


def _date(x):
    if isinstance(x, dt.datetime):
        return x.date()
    if isinstance(x, dt.date):
        return x
    try:
        return dt.date.fromisoformat(str(x).strip())
    except ValueError:
        return None


def _rid(ref) -> str:
    """The record id after any '<file>.yaml#' prefix (BOM ref_ids read 'lofi-parts.yaml#x' in LoFi, 'x' in HiFi)."""
    s = str(ref or "").strip()
    return s.split("#", 1)[1] if "#" in s else s


def _yaml_records(d):
    """Records from a parsed YAML file: a list of mappings with `id`, or a mapping id -> record."""
    if isinstance(d, list):
        return {str(r["id"]): r for r in d if isinstance(r, dict) and "id" in r}
    if isinstance(d, dict):
        return {str(k): v for k, v in d.items() if isinstance(v, dict)}
    return {}


def _instrument_ok(x) -> bool:
    s = str(x or "").strip()
    if s.startswith("data/"):
        s = s[len("data/"):]
    if "#" in s:
        return s in records()
    return bool(s) and any(k.endswith(f"#{s}") for k in records())


def _method_in_design(method: str, design: Path) -> bool:
    try:
        text = design.read_text(errors="replace")
    except OSError:
        return False
    return re.search(r"(?<![\w-])" + re.escape(method) + r"(?!\w)", text) is not None


def _readings(rec: dict, folder: Path):
    """(list of numbers, error)."""
    r = rec.get("readings")
    if isinstance(r, list):
        if not r or not all(_is_num(x) and math.isfinite(x) for x in r):
            return None, "readings must be a non-empty list of numbers"
        return [float(x) for x in r], None
    if isinstance(r, str) and r.strip():
        name = r.strip()
        if "/" in name or "\\" in name or name.startswith("."):
            return None, f"readings file {name!r} must sit in the record's own directory"
        f = folder / name
        if not f.is_file():
            return None, f"readings file {name!r} not found next to the record"
        if not _inside(f, folder):  # a symlink out of the record's directory
            return None, f"readings file {name!r} must sit in the record's own directory (it links outside)"
        if _first_line_dryrun(f):
            return None, "DRYRUN"
        xs = []
        for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            t = line.strip()
            if not t or t.startswith("#"):
                continue
            try:
                x = float(t)
            except ValueError:
                return None, f"readings file {name!r} line {i} is not one number: {t[:40]!r}"
            if not math.isfinite(x):
                return None, f"readings file {name!r} line {i} is not finite"
            xs.append(x)
        if not xs:
            return None, f"readings file {name!r} holds no numbers"
        return xs, None
    return None, "readings must be a list of numbers or a one-number-per-line file in the same directory"


def measurement(src, value=None, *, root=None, today=None, cite=True, scope="design",
                tier=None) -> tuple[float, str | None]:
    """(grade, error) of a MEASURED src: P2(a) (cycles/c003/rule-review/P2.md) plus P1's grader half (CYCLE.md "Dry
    runs are not measurements").

    Valid (1.0) only as `MEASURED: measurements/<tier>/<file>.yaml#<id>` where record <id> has value, unit, stat
    (mean | median | p95 | min | max), readings (a list, or a one-number-per-line file in the same directory),
    n = len(readings), method (the tier's method id, LoFi M<n> or HiFi FM-<n>, appearing in designs/<tier>/design.md),
    instrument (a data/ record id that resolves), unit_id, date (ISO, not after today) and by; stat(readings) equals
    value within 1%; unit_id is listed in measurements/<tier>/units.yaml with a `serial` (P1), an `acquired` field
    ('<vendor and order> <ISO date>' not after today, or 'owned') and a `bom_ref` equal to a ref_id of
    designs/<tier>/bom.csv (ids compared after any '<file>.yaml#' prefix); the record is not dated before that
    acquired date (P1: measured after delivery); and, if cite, the citing value is within 2% of value (pass
    cite=False to check the record alone, as a derived: input does). tier: the citing design's tier; when given, the
    path's <tier> must equal it (P2(a)). A record, units or readings file whose first line is DRYRUN, or a record file,
    record, units file or unit entry with a truthy DRYRUN key, grades 0. Every other MEASURED src grades 0 and the
    error names the failed clause.

    scope='model' (assistant/sim/model.yaml): the src must sit under measurements/pilot/<tier>/ (a form check only; the
    content check belongs to B-46 / B-47). A passing src grades PILOT_FORM_GRADE.
    root defaults to the repo; tests pass a tmp_path. today defaults to the scoring day.

    Not checked here, so the integrity red team checks it on every new record: that the file was first committed after
    STATE.md "Build status" records delivery (CYCLE.md), and that the readings are honest (P2(a) Review)."""
    root = Path(root) if root else ROOT
    today = today or dt.date.today()
    s = str(src or "").strip()
    m = re.match(r"^MEASURED:\s*(\S+)\s*$", s, re.I)
    if not m:
        return 0.0, (f"MEASURED (a) form: {s[:80]!r} must read exactly "
                     "'MEASURED: measurements/<tier>/<file>.yaml#<id>' (notes go in the leaf's note)")
    ref = m.group(1)
    path, _, rid = ref.partition("#")
    pilot = re.match(r"^measurements/pilot/(lofi|hifi)/[\w.-]", path)
    if scope == "model":
        if not pilot:
            return 0.0, (f"MEASURED (a) model.yaml clause: {ref!r} must sit under measurements/pilot/<tier>/ "
                         "(cycles/c003/rule-review/P2.md)")
        f = root / path
        if not f.is_file() or not _inside(f, root / "measurements" / "pilot"):
            return 0.0, f"MEASURED (a) model.yaml clause: pilot log {path!r} not found inside measurements/pilot/"
        if _first_line_dryrun(f) or _dryrun_flag(_load_yaml(f, max_bytes=5_000_000)[0]):
            return 0.0, f"MEASURED P1 DRYRUN: {path} is marked DRYRUN; a dry run, mock or replay is not a measurement"
        return PILOT_FORM_GRADE, None
    if pilot:
        return 0.0, (f"MEASURED (a) form: {ref!r} is a pilot log; measurements/pilot/ backs assistant/sim/model.yaml "
                     "only. A design or data value cites measurements/<tier>/<file>.yaml#<id>")
    fm = re.match(r"^measurements/(lofi|hifi)/([\w.-]+\.yaml)$", path)
    if not fm or not rid or not re.match(r"^[\w.+-]+$", rid):
        why = (" (bench/ and software outputs are cited as derived:, never MEASURED)" if path.startswith("bench/")
               else "")
        return 0.0, f"MEASURED (a) form: {ref!r} is not measurements/<tier>/<file>.yaml#<id>{why}"
    mtier = fm.group(1)
    if tier and mtier != tier:
        return 0.0, (f"MEASURED (a) tier: {ref!r} is a {mtier} measurement; a designs/{tier} value cites "
                     f"measurements/{tier}/ (a measurement of that tier's own unit)")
    tdir = root / "measurements" / mtier
    f = tdir / fm.group(2)
    if not f.is_file() or not _inside(f, tdir):
        return 0.0, f"MEASURED (a) record: {path} not found"
    if _first_line_dryrun(f):
        return 0.0, f"MEASURED P1 DRYRUN: {path} begins with DRYRUN; a dry run, mock or replay is not a measurement"
    raw, ok = _load_yaml(f)
    if not ok:
        return 0.0, f"MEASURED (a) record: {path} does not parse as YAML"
    if _dryrun_flag(raw):
        return 0.0, f"MEASURED P1 DRYRUN: {path} carries a DRYRUN flag; a dry run, mock or replay is not a measurement"
    rec = _yaml_records(raw).get(rid)
    if rec is None:
        return 0.0, f"MEASURED (a) record: no record {rid!r} in {path}"
    where = f"{path}#{rid}"
    missing = [k for k in MEAS_FIELDS if rec.get(k) in (None, "", [])]
    if missing:
        return 0.0, f"MEASURED (a) fields: {where} lacks {', '.join(missing)}"
    v = rec["value"]
    if not _is_num(v) or not math.isfinite(v):
        return 0.0, f"MEASURED (a) value: {where} value {v!r} is not a number"
    stat = str(rec["stat"]).strip().lower()
    if stat not in STATS:
        return 0.0, f"MEASURED (a) stat: {where} stat {rec['stat']!r} is not one of {', '.join(STATS)}"
    xs, err = _readings(rec, f.parent)
    if err == "DRYRUN":
        return 0.0, f"MEASURED P1 DRYRUN: the readings file of {where} begins with DRYRUN"
    if err:
        return 0.0, f"MEASURED (a) readings: {where}: {err}"
    n = rec["n"]
    if not isinstance(n, int) or isinstance(n, bool) or n != len(xs):
        return 0.0, f"MEASURED (a) n: {where} n = {n!r} but there are {len(xs)} readings"
    st = STATS[stat](xs)
    if abs(st - v) > STAT_TOL * max(abs(v), 1e-9):
        return 0.0, f"MEASURED (a) stat: {where} {stat}(readings) = {st:.6g}, value says {v:g} (over 1% apart)"
    method = str(rec["method"]).strip()
    if not METHOD_ID[mtier].match(method):
        want = "M<n> (LoFi)" if mtier == "lofi" else "FM-<n> (HiFi)"
        return 0.0, f"MEASURED (a) method: {where} method {method!r} is not a {want} method id"
    if not _method_in_design(method, root / "designs" / mtier / "design.md"):
        return 0.0, f"MEASURED (a) method: {method} does not appear in designs/{mtier}/design.md"
    if not _instrument_ok(rec["instrument"]):
        return 0.0, f"MEASURED (a) instrument: {where} instrument {rec['instrument']!r} is not a data/ record id"
    d = _date(rec["date"])
    if d is None:
        return 0.0, f"MEASURED (a) date: {where} date {rec['date']!r} is not an ISO date"
    if d > today:
        return 0.0, f"MEASURED (a) date: {where} date {d} is after today ({today})"
    if not str(rec["by"]).strip():
        return 0.0, f"MEASURED (a) fields: {where} lacks by"
    if not str(rec["unit"]).strip():
        return 0.0, f"MEASURED (a) fields: {where} lacks unit"
    if _dryrun_flag(rec):
        return 0.0, f"MEASURED P1 DRYRUN: {where} carries a DRYRUN flag"
    uf = tdir / "units.yaml"
    if not uf.is_file():
        return 0.0, f"MEASURED (a) unit_id: measurements/{mtier}/units.yaml not found"
    if _first_line_dryrun(uf):
        return 0.0, f"MEASURED P1 DRYRUN: measurements/{mtier}/units.yaml begins with DRYRUN"
    uraw, ok = _load_yaml(uf)
    if not ok:
        return 0.0, f"MEASURED (a) unit_id: measurements/{mtier}/units.yaml does not parse as YAML"
    if _dryrun_flag(uraw):
        return 0.0, f"MEASURED P1 DRYRUN: measurements/{mtier}/units.yaml carries a DRYRUN flag"
    uid = _rid(rec["unit_id"])
    unit = _yaml_records(uraw).get(uid)
    if unit is None:
        return 0.0, f"MEASURED (a) unit_id: {uid!r} is not listed in measurements/{mtier}/units.yaml"
    if _dryrun_flag(unit):
        return 0.0, f"MEASURED P1 DRYRUN: unit {uid!r} in measurements/{mtier}/units.yaml carries a DRYRUN flag"
    serial = unit.get("serial")
    if isinstance(serial, bool) or not str(serial if serial is not None else "").strip():
        return 0.0, (f"MEASURED P1 serial: unit {uid!r} in measurements/{mtier}/units.yaml names no serial "
                     "(CYCLE.md: the log names the unit serial)")
    acq = unit.get("acquired")
    acq_s = acq.strip() if isinstance(acq, str) else ""
    if not re.fullmatch(r"owned\b.*", acq_s, re.I | re.S):
        dm = ISO_DAY.search(acq_s)
        acq_d = _date(dm.group(1)) if dm else None
        vendor = re.search(r"[A-Za-z]{2,}", ISO_DAY.sub(" ", acq_s))
        if acq_d is None or not vendor or NOT_ACQUIRED.search(acq_s):
            return 0.0, (f"MEASURED (a) acquired: unit {uid!r} in measurements/{mtier}/units.yaml must read "
                         f"'<vendor and order> <ISO date>' or 'owned', not {acq!r}")
        if acq_d > today:
            return 0.0, f"MEASURED (a) acquired: unit {uid!r} acquired {acq_d}, after today ({today})"
        if d < acq_d:
            return 0.0, (f"MEASURED P1 delivery: {where} is dated {d}, before unit {uid!r} was acquired ({acq_d}); "
                         "a measurement follows delivery")
    bom_ref = _rid(unit.get("bom_ref"))
    bf = root / "designs" / mtier / "bom.csv"
    try:
        bom_ids = {_rid(b.ref_id) for b in load_bom(mtier, bf)} if bf.is_file() else set()
    except (OSError, ValueError):
        bom_ids = set()
    if not bom_ref or bom_ref not in bom_ids:
        return 0.0, (f"MEASURED (a) bom_ref: unit {uid!r} bom_ref {unit.get('bom_ref')!r} is not a ref_id in "
                     f"designs/{mtier}/bom.csv")
    if cite:
        if not _is_num(value):
            return 0.0, (f"MEASURED (a) citing value: {value!r} is not a number to compare with {where} value {v:g} "
                         "(a true/false leaf cannot cite MEASURED; see designs/README.md)")
        if abs(value - v) > CITE_TOL * max(abs(v), 1e-9):
            return 0.0, f"MEASURED (a) citing value: {value:g} is over 2% from {where} value {v:g}"
    return 1.0, None


def _measured(s: str, value, ctx: _Ctx, cite: bool = True) -> tuple[float, str | None]:
    return measurement(s, value, root=ctx.root, today=ctx.today, cite=cite, scope=ctx.scope, tier=ctx.tier)


# ---------------------------------------------------------------------------------------------------------------------
# record srcs (unchanged rules; MEASURED goes through measurement())


def _value_check(s: str, v, value) -> tuple[float, str | None]:
    """(cap, error) for a numeric param or BOM value checked against the cited record spec's value v."""
    if not _is_num(value):
        return 1.0, None  # text, lists, null: compared by a person, not here (unchanged)
    near = lambda x: abs(value - x) <= 0.02 * max(abs(x), 1e-9)
    if isinstance(v, (int, float)):
        return (1.0, None) if near(v) else (0.0, f"{s} says {v}, param says {value}")
    if isinstance(v, list) and v and all(_is_num(x) for x in v):
        lo, hi = min(v), max(v)
        if any(near(x) for x in v) or (len(v) == 2 and lo - 0.02 * abs(lo) <= value <= hi + 0.02 * abs(hi)):
            return 1.0, None
        return 0.0, f"{s} says {v}, param says {value}"
    return 0.5, None  # a number citing text or another non-number: not checked


def src_form_grade(src, depth: int = 0, value=None) -> float:
    """Grade of the src string stored in a data record (a spec's src or a record's price_src), by its form.

    The cap on what citing that record can earn: see the module docstring. depth counts the record-to-record data/
    hops already followed; value, if given, is checked against a data/ reference's value as check() does."""
    return _form_grade(src, depth, value, frozenset(), _ctx())[0]


def _form_grade(src, depth: int, value, seen: frozenset, ctx: _Ctx) -> tuple[float, str | None]:
    """(grade, error) of a record's own src. error says why a broken source grades 0."""
    s = str(src).strip() if src is not None else ""
    if not s:
        return 0.0, None
    up, low = s.upper(), s.lower()
    if up.startswith("ASSUMED") or low.startswith("not "):
        return 0.0, None
    first = s.split()[0]
    is_url = re.match(r"https?://", low) is not None
    tail = low[len(first):] if is_url or s.startswith("data/") else low  # a URL or key may contain "recall"
    cap = 0.5 if "recall" in tail else 1.0
    if is_url:  # a web source; a malformed or placeholder URL fails, as in check()
        if not URL.match(first):
            return 0.0, f"malformed URL {first!r}"
        if PLACEHOLDER.search(s):
            return 0.0, f"placeholder URL {s!r}"
        return cap, None
    if up.startswith("MEASURED"):  # a record's value is a design/data value: the record form, never the pilot form.
        # Tier-neutral: data/ records serve both tiers. The ladder lift (_measured_backed) binds the tier.
        g, err = _measured(s, value, replace(ctx, scope="design", tier=None))
        return (0.0, err) if err else (min(cap, g), None)
    if s.startswith("data/"):
        if depth >= MAX_HOPS:
            return 0.0, f"data reference chain deeper than {MAX_HOPS} hops at {first}"
        g, err = _check(first, value, depth + 1, seen, ctx)
        return (0.0, err) if err else (min(cap, g), None)
    if low.startswith("derived") and "assumed" in low:
        return 0.0, None  # a derivation is no better than its ASSUMED input (data/ tags such specs ASSUMED)
    return 0.5, None  # derived..., UNVERIFIED..., a recall, or any other form


# ---------------------------------------------------------------------------------------------------------------------
# P11(c): derived: and UNVERIFIED: srcs must name an input

TRAIL = ".,;:)]}'\""
MEAS_MENTION = re.compile(r"MEASURED:\s*(\S+)")  # upper case only: prose "measured:" is not a citation
URL_MENTION = re.compile(r"https?://\S+")
DATA_MENTION = re.compile(r"data/[\w.-]+\.yaml#[\w.+-]+")
PARAMS_MENTION = re.compile(r"params:\s*([A-Za-z_][\w]*(?:\[\d+\])?(?:\.[A-Za-z_][\w]*(?:\[\d+\])?)*)")
PATH_MENTION = re.compile(r"(?<![\w/.@:#-])(\w[\w.-]*(?:/[\w.-]+)*)")


def _blank(text: str, span: tuple[int, int]) -> str:
    a, b = span
    return text[:a] + " " * (b - a) + text[b:]


def _inputs(s: str, ctx: _Ctx) -> tuple[list[tuple[str, float]], str | None]:
    """The named inputs of a derived: or UNVERIFIED: text: ([(input, grade)], error). error only for an invalid
    MEASURED citation, which fails the whole src (P2(a): any other MEASURED src grades 0)."""
    inputs, text = [], s
    for m in MEAS_MENTION.finditer(s):
        tok = m.group(1).rstrip(TRAIL)
        g, err = _measured(f"MEASURED: {tok}", None, replace(ctx, tier=None), cite=False)  # derived caps it at 0.5
        if err:
            return [], f"names an invalid measurement: {err}"
        inputs.append((tok, g))
        text = _blank(text, m.span())
    for m in URL_MENTION.finditer(text):
        tok = m.group(0).rstrip(TRAIL)
        g, err = _check(tok, None, 0, frozenset(), ctx)
        if err:
            ctx.warn(f"names {tok[:80]!r}, which is not an input: {err}")
        else:
            inputs.append((tok, g))
        text = _blank(text, m.span())
    for m in DATA_MENTION.finditer(text):
        tok = m.group(0).rstrip(TRAIL)
        g, err = _check(tok, None, 0, frozenset(), ctx)
        if err:
            ctx.warn(f"names {tok}, which is not an input: {err}")
        else:
            inputs.append((tok, g))
        text = _blank(text, m.span())
    for m in PARAMS_MENTION.finditer(text):
        path = m.group(1).rstrip(".")
        leaf = (ctx.params or {}).get(path)
        if leaf is None:
            ctx.warn(f"names params:{path}, which is not a leaf of the same file")
        elif path in ctx.seen_params:
            ctx.warn(f"params:{path} cites itself through a cycle")
        else:
            g, _ = _leaf_grade(leaf, replace(ctx, seen_params=ctx.seen_params | {path}))
            inputs.append((f"params:{path}", g))
        text = _blank(text, m.span())
    root = ctx.root.resolve()
    for m in PATH_MENTION.finditer(text):
        tok = m.group(1).rstrip(TRAIL)
        if "/" not in tok and not re.search(r"\.[A-Za-z]\w*$", tok):
            continue  # neither a path nor a file name
        f = ctx.root / tok
        try:
            ok = f.is_file() and f.resolve().is_relative_to(root)
        except OSError:
            ok = False
        if ok:
            inputs.append((tok, 0.5))  # a research note or repo file is not a primary source
        elif tok.startswith("research/"):
            ctx.warn(f"names {tok}, which does not exist")
    return inputs, None


def _named(s: str, ctx: _Ctx) -> tuple[float, str | None]:
    """P11(c) grade of a derived: or UNVERIFIED: src in params, BOM or model.yaml."""
    low = s.lower()
    inputs, err = _inputs(s, ctx)
    if err:
        return 0.0, err
    if low.startswith("derived"):
        if "assumed" in low:
            return 0.0, None  # no better than its ASSUMED input (as records are graded)
        if not inputs:
            ctx.warn(f"derived: names no input (P11(c)); grades {0.0 if STRICT_DERIVED else 0.5} while "
                     f"STRICT_DERIVED is {STRICT_DERIVED}. Name a URL, data/ record, research/ note, repo file or "
                     "params:<path>")
            return (0.0 if STRICT_DERIVED else 0.5), None
        return min(0.5, min(g for _, g in inputs)), None
    if not inputs:
        ctx.warn("UNVERIFIED: names no input (P11(c)); grades 0. Name the URL, data/ record or note it came from")
        return 0.0, None
    return 0.5, None


# ---------------------------------------------------------------------------------------------------------------------
# check() and leaf_grade()


def check(src: str | None, value=None, *, root=None, params=None, warnings: list | None = None,
          scope: str = "design", tier: str | None = None) -> tuple[float, str | None]:
    """(grade, error). error is None when the source is acceptable.

    params: the Params (or path -> Leaf mapping) of the file the src sits in, for params:<path> inputs. warnings: a list
    that collects lint WARN messages (P11(c)). scope: 'model' for assistant/sim/model.yaml srcs (the MEASURED form).
    tier: the tier of the design the src sits in (defaults to params.tier); a MEASURED src must then cite
    measurements/<that tier>/ (P2(a))."""
    return _check(src, value, 0, frozenset(), _ctx(root, None, params, warnings, scope, tier))


def _check(src, value, depth: int, seen: frozenset, ctx: _Ctx) -> tuple[float, str | None]:
    s = (src or "").strip()
    if not s:
        return 0.0, None
    up = s.upper()
    if up.startswith("ASSUMED"):
        return 0.0, None
    if up.startswith(("UNVERIFIED", "DERIVED")):
        return _named(s, ctx) if depth == 0 else (0.5, None)
    if up.startswith("MEASURED"):
        return _measured(s, value, ctx)
    if s.startswith("research/"):
        return (0.5, None) if (ctx.root / s.split("#")[0]).exists() else (0.0, f"no such note {s}")
    if s.startswith("data/"):
        m = DATA_SPEC.match(s)
        if not m:
            return 0.0, f"bad data reference {s!r} (want data/<file>.yaml#<id>[.<spec_key>])"
        key = f"{m.group(1)}#{m.group(2)}"
        rec = records().get(key)
        if rec is None:
            return 0.0, f"no record {key}"
        if m.group(3):
            ref = f"{key}.{m.group(3)}"
            if ref in seen:
                return 0.0, f"data reference cycle through {ref}"
            seen = seen | {ref}
        if m.group(3) == "price_usd":
            v = rec.get("price_usd")
            if v is None:
                return 0.0, f"record {key} has no price"
            if isinstance(value, (int, float)) and abs(value - v) > 0.05 * max(abs(v), 1e-9):
                return 0.0, f"{s} says ${v}, BOM says ${value}"
            g, err = _form_grade(rec.get("price_src"), depth, v, seen, ctx)
            return (0.0, f"{s}: the record's own price_src fails: {err}") if err else (g, None)
        if m.group(3):
            specs = rec.get("specs") or {}
            if m.group(3) not in specs:
                return 0.0, f"record {key} has no spec {m.group(3)}"
            v, tag = _spec_val(specs[m.group(3)])
            if v is None:
                return 0.0, f"{s}: record spec has no value"
            cap, err = _value_check(s, v, value)
            if err:
                return 0.0, err
            g, err = _form_grade(_spec_src(specs[m.group(3)]), depth, v, seen, ctx)
            if err:
                return 0.0, f"{s}: the record's own src fails: {err}"
            return min(TAG_GRADE.get(tag, 0.5), g, cap), None
        return (0.5, None) if _is_num(value) else (1.0, None)  # a bare record backs no particular number
    if URL.match(s.split()[0]):
        if PLACEHOLDER.search(s):
            return 0.0, f"placeholder URL {s!r}"
        return 1.0, None
    return 0.0, f"unrecognised source {s!r}"


def on_ladder(path: str) -> bool:
    """True for a params leaf on the P2(b) integration ladder."""
    return path in LADDER_PATHS or path.startswith(LADDER_PREFIXES)


def _measured_backed(src, value, depth: int, ctx: _Ctx) -> bool:
    """The src, or the data/ spec chain it cites, ends in a valid measurement (the ladder exemption, P2(b))."""
    s = str(src or "").strip()
    if s.upper().startswith("MEASURED"):
        return _measured(s, value, replace(ctx, scope="design"))[0] >= 1.0
    m = DATA_SPEC.match(s.split()[0]) if s.startswith("data/") else None  # the first token, as _form_grade follows it
    if not m or not m.group(3) or m.group(3) == "price_usd" or depth >= MAX_HOPS:
        return False
    spec = ((records().get(f"{m.group(1)}#{m.group(2)}") or {}).get("specs") or {}).get(m.group(3))
    if spec is None:
        return False
    v, _ = _spec_val(spec)
    return _measured_backed(_spec_src(spec), v, depth + 1, ctx)


def _leaf_grade(l: Leaf, ctx: _Ctx) -> tuple[float, str | None]:
    tag = (l.tag or "").upper()
    g, err = _check(l.src, l.v, 0, frozenset(), ctx)
    if tag in ("ASSUMED",):
        g = 0.0
    elif tag in ("UNVERIFIED", "CONFLICT"):
        g = min(g, 0.5)
    if g > LADDER_CAP and on_ladder(l.path) and not _measured_backed(l.src, l.v, 0, ctx):
        g = LADDER_CAP  # P2(b): an integration quantity not yet measured on our unit
    return g, err


def leaf_grade(l: Leaf, *, params=None, root=None, warnings: list | None = None,
               tier: str | None = None) -> tuple[float, str | None]:
    """(grade, error) of a params or model.yaml leaf: check(), then the tag rules, then the integration ladder.

    params: the leaves of the same file (a Params or a path -> Leaf mapping), for params:<path> inputs. A leaf whose
    path is a top-level key of assistant/sim/model.yaml is graded in the model scope (the MEASURED pilot form), with no
    tier.
    tier: the design tier of a params leaf (P2(a): its MEASURED src must cite measurements/<tier>/, and only a
    measurement of that tier's own unit lifts the ladder). It defaults to params.tier; with no params it is found on
    disk, as the tier whose designs/<tier>/params.yaml holds a leaf with the same path and src (that file's leaves then
    serve params:<path> inputs). If both tiers hold one, the leaf is graded under each and the lower grade is kept, so
    the scorer (which calls leaf_grade(leaf) without params) never grades a leaf above what lint, which knows the tier,
    allows."""
    root = Path(root) if root else ROOT
    today, seen = dt.date.today(), frozenset({l.path})
    if _is_model_leaf(l, root):
        leaves = _leaf_map(params)
        if leaves is None and "params:" in str(l.src or ""):
            x = _model_leaves(root).get(l.path)
            leaves = _model_leaves(root) if x is not None and x.src == l.src else None
        return _leaf_grade(l, _Ctx(root, today, leaves, warnings, "model", seen, None))
    if params is not None:
        cands = [(tier or getattr(params, "tier", None), _leaf_map(params))]
    else:
        found = _design_files_of(l, root)
        if tier:
            found = [(t, lv) for t, lv in found if t == tier] or [(tier, None)]
        cands = found or [(None, None)]
    results = [_leaf_grade(l, _Ctx(root, today, lv, warnings, "design", seen, t)) for t, lv in cands]
    return min(results, key=lambda r: (r[0], r[1] is None))  # on a tie, keep the one that says why


def _mtime(f: Path) -> float:
    try:
        return f.stat().st_mtime
    except OSError:
        return -1.0


@lru_cache(maxsize=16)
def _model_leaves_cached(path: str, mtime: float) -> dict[str, Leaf]:
    if mtime < 0:
        return {}
    d = yaml.safe_load(Path(path).read_text()) or {}
    return {k: Leaf(k, v.get("v"), v.get("src"), v.get("tag")) for k, v in d.items() if isinstance(v, dict)}


def _model_leaves(root: Path) -> dict[str, Leaf]:
    f = root / "assistant" / "sim" / "model.yaml"
    return _model_leaves_cached(str(f), _mtime(f))


@lru_cache(maxsize=16)
def _params_leaves_cached(tier: str, path: str, mtime: float) -> dict[str, Leaf]:
    if mtime < 0:
        return {}
    try:
        return load_params(tier, Path(path)).leaves
    except (OSError, yaml.YAMLError, ValueError, TypeError, AttributeError):
        return {}


def _is_model_leaf(l: Leaf, root: Path) -> bool:
    return "." not in l.path and "[" not in l.path and l.path in _model_leaves(root)


def _design_files_of(l: Leaf, root: Path) -> list[tuple[str, dict[str, Leaf]]]:
    """[(tier, leaves)] of each designs/<tier>/params.yaml that holds a leaf with this path and src."""
    out = []
    for tier in MEAS_TIERS:
        f = root / "designs" / tier / "params.yaml"
        leaves = _params_leaves_cached(tier, str(f), _mtime(f))
        x = leaves.get(l.path)
        if x is not None and x.src == l.src:
            out.append((tier, leaves))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# lint


def _lint_all() -> tuple[list[str], list[str]]:
    errs, warns = [], []

    def collect(where: str, ws: list[str]):
        warns.extend(f"{where}: {w}" for w in ws)

    for tier in ("lofi", "hifi"):
        if not (ROOT / "designs" / tier / "params.yaml").exists():
            continue
        p = load_params(tier)
        for k, l in p.leaves.items():
            if l.src:
                ws: list[str] = []
                _, e = leaf_grade(l, params=p, warnings=ws)
                if e:
                    errs.append(f"designs/{tier}/params.yaml {k}: {e}")
                collect(f"designs/{tier}/params.yaml {k}", ws)
        for b in load_bom(tier):
            src = b.source
            if not src or src.upper().startswith("ASSUMED"):
                continue
            ws = []
            if src.upper().startswith(("UNVERIFIED", "DERIVED")):  # graded whole: its inputs are in the text
                _, e = check(src, b.unit_usd, warnings=ws, tier=tier)
            else:
                _, e = check(src.split()[0], b.unit_usd, warnings=ws, tier=tier)
            if e:
                errs.append(f"designs/{tier}/bom.csv {b.item}: {e}")
            collect(f"designs/{tier}/bom.csv {b.item}", ws)
    errs += lint_data()
    for key, r in records().items():  # a MEASURED src inside a data record must be a valid measurement (P2(a))
        cands = [(f"{k}", _spec_src(sp), _spec_val(sp)[0]) for k, sp in (r.get("specs") or {}).items()]
        cands.append(("price_src", r.get("price_src"), r.get("price_usd")))
        for k, src, v in cands:
            if str(src or "").strip().upper().startswith("MEASURED"):
                _, e = measurement(src, v)
                if e:
                    errs.append(f"data/{key}.{k}: {e}")
    model = yaml.safe_load((ROOT / "assistant" / "sim" / "model.yaml").read_text())
    mleaves = _model_leaves(ROOT)
    for k, v in model.items():
        ws = []
        _, e = check(v.get("src"), v.get("v"), params=mleaves, warnings=ws, scope="model")
        if e:
            errs.append(f"assistant/sim/model.yaml {k}: {e}")
        collect(f"assistant/sim/model.yaml {k}", ws)
    return errs, warns


def lint() -> list[str]:
    return _lint_all()[0]


def lint_warnings() -> list[str]:
    """WARN lines: srcs that grade lower than they look (P11(c): a derived: or UNVERIFIED: src naming no input, or
    naming a reference that does not resolve). They do not fail the lint."""
    return _lint_all()[1]


DATA_REF = re.compile(r"data/([\w.-]+\.yaml)#([\w.+-]+)")


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def lint_data() -> list[str]:
    """Data files: each parses, ids are unique across data/, and every data/<file>#<id> mentioned resolves."""
    errs, seen = [], {}
    for f in sorted((ROOT / "data").glob("*.yaml")):
        try:
            recs = yaml.safe_load(f.read_text()) or []
        except yaml.YAMLError as e:
            errs.append(f"data/{f.name}: does not parse ({str(e).splitlines()[0]})")
            continue
        for r in recs:
            if not isinstance(r, dict) or "id" not in r:
                errs.append(f"data/{f.name}: a record has no id")
                continue
            if r["id"] in seen:
                errs.append(f"data/{f.name}#{r['id']}: id already used in data/{seen[r['id']]}")
            seen.setdefault(r["id"], f.name)
    have = records()
    for key, r in have.items():
        for s in _strings(r):
            for m in DATA_REF.finditer(s):
                ref = f"{m.group(1)}#{m.group(2)}"
                if ref in have:
                    continue
                base = ref.rsplit(".", 1)[0]
                if base in have and base != ref:
                    continue
                errs.append(f"data/{key}: mentions data/{ref}, which does not exist")
    return errs


def main():
    errs, warns = _lint_all()
    for w in warns:
        print("WARN", w)
    for e in errs:
        print("ERROR", e)
    print(f"{len(errs)} source errors; {len(warns)} warnings; {len(records())} data records")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
