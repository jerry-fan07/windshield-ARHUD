"""Site label lists: the exact label texts a site's items carry, their look-alikes and their smallest character size.

Live step attribution matches an OCR read against a step's `object.label` with the `exact` matcher by default
(assistant/live/match.py DEFAULT_MATCHER: equal after removing whitespace, case-sensitive), and lists one `lookalike`
per object step (assistant/live/attribute.py). So a site needs its real label strings, character for character, and
the labels on its bench or shelf that one misread away from each other. `enroll-labels` builds that list from

  - a CSV with the columns  text, lookalikes, char_mm, char_mm_src, src  (lookalikes separated by '|'; only `text`
    is required), or
  - a directory of photographed labels already OCR'd to text: one `<name>.txt` per label holding the OCR output.
    The label text is the first non-empty line (later lines are usually lot or expiry lines); the other lines are
    kept as `ocr_extra` for the reviewer. char_mm is left empty: a photo without a scale gives no size.

and writes a YAML list (sites/<site>/labels.yaml) or a CSV. Look-alikes found by `auto_lookalikes` are labels in the
same list within a small edit distance of each other (DEFAULT rule below); they are merged into the listed ones.
Every char_mm is a number and so needs a source (CYCLE.md Rule 2): a blank `char_mm_src` becomes
"ASSUMED: <how to measure it>". `collisions` reports labels the exact matcher cannot tell apart.
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from ..live.match import DEFAULT_MATCHER, levenshtein, norm_text, normalise

CSV_COLUMNS = ("text", "lookalikes", "char_mm", "char_mm_src", "src")
SEP = "|"
CHAR_MM_ASSUMED = ("ASSUMED: given without a source; replace with the cap height of the smallest characters on the "
                   "printed label, measured with a caliper or a scale in the photo")
CHAR_MM_NONE = ("ASSUMED: not measured yet (char_mm empty); measure the cap height of the smallest characters on the "
                "printed label with a caliper or a scale in the photo")
# Look-alike rule: Levenshtein distance between the normalised texts (assistant/live/match.py normalise: casefold,
# o->0, i/l->1, alphanumerics only) of at most 1 when either text is shorter than LONG characters, else at most 2.
# ASSUMED: a reviewer's rule of thumb; replace with the site's own confusion data or the bench (bench/LOOKALIKE.md).
LONG = 6


@dataclass
class Label:
    text: str
    lookalikes: list[str] = field(default_factory=list)
    char_mm: float | None = None
    char_mm_src: str = ""
    src: str = ""
    ocr_extra: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        d = {"text": self.text, "lookalikes": list(self.lookalikes), "char_mm": self.char_mm,
             "char_mm_src": self.char_mm_src}
        if self.src:
            d["src"] = self.src
        if self.ocr_extra:
            d["ocr_extra"] = list(self.ocr_extra)
        return d


def _num(s: str) -> float | None:
    s = (s or "").strip()
    return float(s) if s else None


def _split(s: str) -> list[str]:
    return [x.strip() for x in (s or "").split(SEP) if x.strip()]


def read_csv(path: str | Path) -> list[Label]:
    return parse_csv(Path(path).read_text(encoding="utf-8-sig"))


def parse_csv(text: str) -> list[Label]:
    rows = csv.DictReader(io.StringIO(text))
    if not rows.fieldnames or "text" not in rows.fieldnames:
        raise ValueError(f"label CSV needs a 'text' column (columns: {', '.join(CSV_COLUMNS)})")
    out = []
    for r in rows:
        t = (r.get("text") or "").strip()
        if not t:
            continue
        out.append(Label(text=t, lookalikes=_split(r.get("lookalikes", "")), char_mm=_num(r.get("char_mm", "")),
                         char_mm_src=(r.get("char_mm_src") or "").strip(), src=(r.get("src") or "").strip()))
    return out


def read_ocr_dir(path: str | Path) -> list[Label]:
    out = []
    for f in sorted(Path(path).glob("*.txt")):
        lines = [x.strip() for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not lines:
            continue
        out.append(Label(text=lines[0], ocr_extra=lines[1:], src=f"OCR text of {f.name}"))
    return out


def read_yaml(path: str | Path) -> list[Label]:
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    out = []
    for e in d.get("labels", []):
        out.append(Label(text=str(e["text"]), lookalikes=[str(x) for x in e.get("lookalikes") or []],
                         char_mm=e.get("char_mm"), char_mm_src=e.get("char_mm_src", ""), src=e.get("src", ""),
                         ocr_extra=list(e.get("ocr_extra") or [])))
    return out


def read_any(path: str | Path) -> list[Label]:
    p = Path(path)
    if p.is_dir():
        return read_ocr_dir(p)
    if p.suffix.lower() in (".yaml", ".yml"):
        return read_yaml(p)
    return read_csv(p)


def _fmt(x: float | None) -> str:
    return "" if x is None else f"{x:g}"


def to_csv(labels: list[Label]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for lb in labels:
        w.writerow([lb.text, SEP.join(lb.lookalikes), _fmt(lb.char_mm), lb.char_mm_src, lb.src])
    return buf.getvalue()


def to_yaml(labels: list[Label], site: str = "", origin: str = "") -> str:
    head = ("# Site label list written by `python3 -m assistant.authoring enroll-labels`"
            + (f" from {origin}" if origin else "") + ".\n"
            "# text: the label exactly as printed (live matching is exact by default: whitespace removed, case kept).\n"
            "# lookalikes: labels in this list one misread away; a procedure object step lists one as `lookalike`.\n"
            "# char_mm: height of the smallest characters, with its source (CYCLE.md Rule 2).\n")
    body = {"site": site or None, "matcher": DEFAULT_MATCHER, "labels": [lb.as_dict() for lb in labels]}
    return head + yaml.safe_dump(body, sort_keys=False, allow_unicode=True, width=120)


def similar(a: str, b: str) -> bool:
    na, nb = normalise(a), normalise(b)
    if not na or not nb or na == nb:
        return na == nb and bool(na)
    limit = 1 if min(len(na), len(nb)) < LONG else 2
    return levenshtein(na, nb) <= limit


def auto_lookalikes(labels: list[Label]) -> list[Label]:
    """Merge into each label's lookalikes every other label in the list that is `similar` to it (in list order)."""
    for lb in labels:
        for other in labels:
            if other is not lb and other.text not in lb.lookalikes and similar(lb.text, other.text):
                lb.lookalikes.append(other.text)
    return labels


def enroll(labels: list[Label], auto: bool = True) -> list[Label]:
    """Fill a blank char_mm_src with its ASSUMED text and, if `auto`, merge the computed look-alikes."""
    for lb in labels:
        if not lb.char_mm_src:
            lb.char_mm_src = CHAR_MM_ASSUMED if lb.char_mm is not None else CHAR_MM_NONE
    return auto_lookalikes(labels) if auto else labels


def collisions(labels: list[Label]) -> list[tuple[str, str, str]]:
    """(a, b, why) for label pairs a matcher cannot tell apart: equal under the exact matcher (an error: the list
    cannot work), or equal under the normalising matchers (a warning: the site must keep `exact`)."""
    out = []
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            if norm_text(a.text) == norm_text(b.text):
                out.append((a.text, b.text, "exact"))
            elif normalise(a.text) == normalise(b.text):
                out.append((a.text, b.text, "norm"))
    return out


def object_for(label: Label) -> dict:
    """The procedure `object` check dict for a step that picks this label (assistant/procedure.py)."""
    d = {"label": label.text}
    if label.char_mm is not None:
        d["char_mm"] = label.char_mm
    if label.lookalikes:
        d["lookalike"] = label.lookalikes[0]
    d["src"] = f"site label list: '{label.text}'" + (f" ({label.src})" if label.src else "")
    if label.char_mm is not None:
        d["sense_src"] = f"char_mm: {label.char_mm_src or CHAR_MM_ASSUMED}"
    return d
