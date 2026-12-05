"""Read SOP text: header fields, numbered steps, and the set values written in them.

This is the rule-based half of `draft` and the grounding half of the Claude path: every number a draft holds is parsed
here from SOP text, never taken from a model (research/aviation-mx-domain.md F10 rule 4: no generated values).

SOP text format (plain text, one file per SOP; sites/README.md shows an example):
  # comment                     ignored (use it for where and when the text was transcribed)
  Title: ...                    header lines, before the first step: Title, Id, Document (or Doc), Revision (or Rev),
  Document: SOP QC-017          Effective (or Date), Setting (lab_bench, bsc, hangar or ramp)
  ## Heading                    optional section heading; step numbers often restart under each heading
  10) [p.18] Dispense 15 uL ... a numbered step: "10)", "10.", "Step 10.", "3b)" or "q)". An optional [reference] at
                                the start gives the cited location (page, figure, ATA chapter-section-subject)
      continuation lines        are joined to the step; text from a line starting "NOTE" on is kept as the step's
                                note and is never read for values
Section of a step (the `section` of its source block): "<reference> step <n>" when a [reference] is given, else
"<heading> step <n>", else "step <n>".

Values: a number with a unit, optionally with a tolerance ("66 ± 8 pounds", "150 +/- 5 ft-lb") or a range
("12-15 in-lb", read as 13.5 +/- 1.5). Skipped and reported: a quantity that names a container ("1.5 mL
microcentrifuge tube"), a computed quantity ("N x 8.5 uL"), and every value after the first in a step (a step holds
one value check, assistant/procedures/real/README.md gap G7).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# (unit regex, value.kind, display unit). The kinds are the ones assistant/procedures/*.yaml use where one fits
# (calc/metrics.py and assistant/live/attribute.py match tool ranges and display history by kind); volume_ml is new and
# appears only in site files. A unit-to-kind mapping is a reading of the unit only: every drafted kind needs review.
UNITS: list[tuple[str, str, str]] = [
    (r"ft[-\s.·]?lbf?s?\.?|lbf?[-\s.·]?ft|foot[-\s]pounds?|pound[-\s]feet", "torque_ftlb", "ft-lb"),
    (r"in[-\s.·]?lbf?s?\.?|lbf?[-\s.·]?in\.?|inch[-\s]pounds?|pound[-\s]inch(?:es)?", "torque_inlb", "in-lb"),
    (r"°\s?C|deg(?:rees)?\s?C(?:elsius)?|degC", "temp_c", "°C"),
    (r"[µμu]L|microlit(?:er|re)s?", "pipette_volume", "uL"),
    (r"mL|ml|millilit(?:er|re)s?", "volume_ml", "mL"),
    (r"lbs?\.?|pounds?", "tension_lb", "lb"),
    (r"g|grams?", "mass_g", "g"),
    (r"°|deg(?:rees)?", "travel_deg", "deg"),
]
NUM = r"\d+(?:\.\d+)?"
PM = r"(?:±|\+\s*/\s*[-−]|\+[-−]|plus or minus)"
RANGE = r"(?:-|–|—|to)"
_UNIT_RX = "|".join(f"(?P<u{i}>{rx})" for i, (rx, _, _) in enumerate(UNITS))
QTY = re.compile(
    rf"(?<![\w.])(?P<a>{NUM})\s*(?:(?P<pm>{PM})\s*(?P<tol>{NUM})|{RANGE}\s*(?P<b>{NUM}))?\s*(?:{_UNIT_RX})(?![A-Za-z])"
    rf"(?:\s*{PM}\s*(?P<tol2>{NUM})(?:\s*(?:{_UNIT_RX.replace('?P<u', '?P<v')}))?(?![A-Za-z]))?")
PH = re.compile(rf"\bpH\s*(?:of\s*)?(?P<a>{NUM})(?:\s*{PM}\s*(?P<tol>{NUM}))?")
CONTAINER_WORDS = frozenset({"tube", "tubes", "microcentrifuge", "microtube", "conical", "flask", "flasks", "bottle",
                             "bottles", "vial", "vials", "plate", "plates", "reservoir", "beaker", "cylinder",
                             "syringe", "dish", "dishes", "bag", "container", "can", "jug", "drum"})
HEADER_KEYS = {"title": "title", "id": "id", "document": "doc", "doc": "doc", "revision": "revision",
               "rev": "revision", "effective": "date", "date": "date", "setting": "setting"}
_HEADER = re.compile(r"^\s*(?P<k>[A-Za-z]+)\s*:\s*(?P<v>.+?)\s*$")
_HEADING = re.compile(r"^\s*##\s+(?P<h>.+?)\s*$")
_STEP = re.compile(r"^\s*(?:step\s+)?(?P<n>\d{1,3}[a-z]?|[a-z])[.)]\s+(?P<t>\S.*)$", re.IGNORECASE)
_REF = re.compile(r"^\[(?P<r>[^\]]+)\]\s*")
_NOTE = re.compile(r"\bNOTE\b\s*:?|\bNote\s*:")  # "NOTE", "NOTE:" or "Note:", not the verb "note"
_SENT = re.compile(r"(?<!i\.e\.)(?<!e\.g\.)(?<=[.!?;:])\s+(?=[A-Z(\"“])")
NAME_MAX = 90


@dataclass
class Quantity:
    expected: float
    tol: float | None  # None: the text states no tolerance
    kind: str
    unit: str  # display unit ('' for pH)
    quote: str  # the exact SOP text the value was read from
    from_range: bool = False

    def describe(self) -> str:
        tol = f" +/- {self.tol:g}" if self.tol else ""
        return f"{self.expected:g}{tol}" + (f" {self.unit}" if self.unit else "")


@dataclass
class SopStep:
    number: str
    text: str  # the step text without its note
    heading: str = ""
    ref: str = ""
    note: str = ""
    line: int = 0  # 1-based line of the step in the SOP file

    @property
    def section(self) -> str:
        where = self.ref or self.heading
        return f"{where} step {self.number}" if where else f"step {self.number}"


@dataclass
class Sop:
    header: dict = field(default_factory=dict)  # title, id, doc, revision, date, setting (whatever is present)
    steps: list[SopStep] = field(default_factory=list)


def _unit_of(m: re.Match, prefix: str = "u") -> tuple[str, str] | None:
    for i, (_, kind, unit) in enumerate(UNITS):
        if m.group(f"{prefix}{i}"):
            return kind, unit
    return None


def parse_quantities(text: str) -> tuple[list[Quantity], list[str]]:
    """Every set value in `text`, in order, and a list of skipped quantities with the reason for each."""
    found: list[tuple[int, Quantity]] = []
    skipped: list[str] = []
    for m in QTY.finditer(text):
        kind, unit = _unit_of(m)
        quote = m.group(0).strip()
        nxt = re.match(r"\s*([A-Za-z]+)", text[m.end():])
        if nxt and nxt.group(1).lower() in CONTAINER_WORDS:
            skipped.append(f"'{quote}' names a container ({nxt.group(1)})")
            continue
        if re.search(r"[x×*]\s*$", text[:m.start()]):
            skipped.append(f"'{quote}' is a computed quantity (a multiple of another number)")
            continue
        a = float(m.group("a"))
        tol_s = m.group("tol") or m.group("tol2")
        if m.group("b") is not None:
            b = float(m.group("b"))
            lo, hi = min(a, b), max(a, b)
            q = Quantity(round((lo + hi) / 2, 6), round((hi - lo) / 2, 6), kind, unit, quote, from_range=True)
        else:
            q = Quantity(a, float(tol_s) if tol_s is not None else None, kind, unit, quote)
        found.append((m.start(), q))
    for m in PH.finditer(text):
        found.append((m.start(), Quantity(float(m.group("a")), float(m.group("tol")) if m.group("tol") else None,
                                          "ph", "", m.group(0).strip())))
    found.sort(key=lambda x: x[0])
    return [q for _, q in found], skipped


def sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT.split(text) if s.strip()]


def step_name(text: str, quote: str | None = None) -> str:
    """A display name for a step: the sentence holding the value quote (else the first sentence), cut at NAME_MAX
    characters on a word boundary, without a trailing period or colon."""
    ss = sentences(text) or [text.strip()]
    s = next((x for x in ss if quote and quote in x), ss[0])
    s = s.rstrip(" .:;")
    if len(s) > NAME_MAX:
        s = s[:NAME_MAX].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
    return s


def parse_sop(text: str) -> Sop:
    sop = Sop()
    heading = ""
    cur: SopStep | None = None
    in_note = False
    for ln, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#") and not _HEADING.match(line):
            continue
        h = _HEADING.match(line)
        if h:
            heading, cur, in_note = h.group("h"), None, False
            continue
        s = _STEP.match(line)
        if s:
            t = s.group("t").strip()
            ref = ""
            r = _REF.match(t)
            if r:
                ref, t = r.group("r").strip(), t[r.end():]
            cur = SopStep(number=s.group("n"), text="", heading=heading, ref=ref, line=ln)
            sop.steps.append(cur)
            in_note = False
            line = t
        elif cur is None:
            m = _HEADER.match(line)
            if m and m.group("k").lower() in HEADER_KEYS and not sop.steps:
                sop.header[HEADER_KEYS[m.group("k").lower()]] = m.group("v")
            continue
        piece = line.strip()
        nm = _NOTE.search(piece) if not in_note else None
        if nm:
            before, after = piece[:nm.start()].strip(), piece[nm.start():].strip()
            if before:
                cur.text = f"{cur.text} {before}".strip()
            cur.note = f"{cur.note} {after}".strip()
            in_note = True
        elif in_note:
            cur.note = f"{cur.note} {piece}".strip()
        else:
            cur.text = f"{cur.text} {piece}".strip()
    return sop


def ws(s: str) -> str:
    """Whitespace collapsed (for verbatim comparisons)."""
    return re.sub(r"\s+", " ", s or "").strip()


def label_in(label: str, text: str) -> bool:
    """Does `label` occur in `text` as a whole token run (case-sensitive; any whitespace between its words)?"""
    parts = [re.escape(p) for p in label.split()]
    if not parts:
        return False
    rx = r"(?<![A-Za-z0-9_])" + r"\s+".join(parts) + r"(?![A-Za-z0-9_])"
    return re.search(rx, text) is not None
