"""Label matchers for live step attribution: does an OCR read name a given label?

This is glasses code. It copies the matcher semantics of bench/lookalike.py match() (the cycle-2 silent-confirm
bench, bench/LOOKALIKE.md) instead of importing bench/, which the glasses do not ship. A test checks that the two
agree on every pair bench.lookalike.label_pairs() yields (assistant/tests/test_live_attribution.py).

    exact   equal after removing whitespace; case-sensitive (bench: decode.norm_text equality)
    norm    equal after normalise(): casefold, '|' -> 1, o -> 0, i / l -> 1, keep only [0-9a-z]
    lev1    Levenshtein distance <= 1 between the normalised strings
    aware   lev1, and strictly closer (normalised Levenshtein) to the expected label than to its listed lookalike

An empty read is never accepted.

One extension beyond the bench, in the normalising matchers (norm, lev1, aware): a printed label often carries a lot
or expiry line under the name ("2x qPCR Master Mix\\nLOT 2611A EXP 2027-06"). strip_lot_lines() drops every line
after the first that starts with a lot, batch, expiry, use-by or manufacture-date word, or that is only a date. A
single-line read, which is all the bench renders, passes through unchanged, so the bench agreement holds. `exact`
keeps the bench's semantics with no stripping: it rejects such a read, and the attributor then drops it.

Default matcher: `exact` (DEFAULT_MATCHER), the most conservative matcher the bench supports, and the one both
designs declare (designs/lofi/params.yaml and designs/hifi/params.yaml ai.policy.label_matcher: exact). The simulator
(assistant/sim/live_run.py) uses the design's ai.policy.label_matcher when it declares one and DEFAULT_MATCHER
otherwise. Reasons, from bench/LOOKALIKE.md (Headline table and findings 1-3, full run 2026-12-05):
  - silent confirm of the listed lookalike at one edit, design sizes: exact 0.0 [0.0, 0.1] %, norm 0.0 [0.0, 0.1] %,
    aware 0.0 [0.0, 0.1] %, lev1 94.9 [94.3, 95.4] %. lev1 is excluded;
  - over every distinct label cell (86,832 lookalike frames) exact accepted 2 lookalike frames, norm 6 and aware 12
    (finding 2): exact silently confirms fewest;
  - `aware` guards only the listed lookalike: a wrong item one edit from the expected label that the procedure does
    not list (another tube `S4`, `GAPDH-R 1uM`) is accepted at the lev1 rate, 93-95 % per frame (LOOKALIKE.md,
    proposal 3);
  - exact's price is the highest false-alarm rate on the right item (21.3 % vs norm 13.5 % and aware 6.8 %, d = 1
    pairs, all sizes, finding 3). In the attributor a read the matcher rejects is dropped (R8), not alerted, so that
    price becomes fewer confirmations and more verify-gate ASKs, not ALERTs.
`norm` (and lev1 / aware) also read a case variant or a label with a lot line ('2x qPCR Master Mix\\nLOT ...'), which
exact rejects; acceptance (a) asks only for 0 ALERTs, which exact meets by dropping those reads. In the simulator,
which emits exact label strings, exact and norm give identical results (sim_<tier>_live.json matcher_sensitivity).
"""
from __future__ import annotations

import re
from functools import lru_cache

MATCHERS = ("exact", "norm", "lev1", "aware")
DEFAULT_MATCHER = "exact"

_FOLD = str.maketrans({"o": "0", "i": "1", "l": "1", "|": "1"})
_NON_ALNUM = re.compile(r"[^0-9a-z]")
_WS = re.compile(r"\s+")
# a line under the name that carries a lot / batch / expiry / manufacture field, or only a date
_LOT_LINE = re.compile(
    r"^\s*(?:lot|lot\s*no|l/n|batch|b/n|bn|exp|exp\.|expiry|expires|exp\s*date|use\s*by|use\s*before|best\s*before|"
    r"mfg|mfd|manufactured|ref|cat)\b"
    r"|^\s*\d{4}[-/.]\d{1,2}(?:[-/.]\d{1,2})?\s*$"
    r"|^\s*\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}\s*$",
    re.IGNORECASE)


def norm_text(s: str) -> str:
    """Whitespace removed (bench/decode.py norm_text)."""
    return _WS.sub("", s or "")


def strip_lot_lines(s: str) -> str:
    """Drop the lot, batch, expiry and date lines printed under a label's first line. A one-line read is unchanged."""
    lines = (s or "").splitlines()
    if len(lines) <= 1:
        return s or ""
    return "\n".join([lines[0]] + [ln for ln in lines[1:] if not _LOT_LINE.search(ln)])


@lru_cache(maxsize=65536)  # bounded: the glasses read new strings all shift
def normalise(s: str) -> str:
    """Casefold, fold o -> 0 and i / l / '|' -> 1, then keep only [0-9a-z] (bench/lookalike.py normalise)."""
    return _NON_ALNUM.sub("", (s or "").casefold().translate(_FOLD))


@lru_cache(maxsize=65536)  # bounded: the glasses read new strings all shift
def levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


@lru_cache(maxsize=65536)  # bounded: the glasses read new strings all shift
def match(read: str, expected: str, lookalike: str, matcher: str = DEFAULT_MATCHER) -> bool:
    """Does `matcher` accept OCR output `read` as the `expected` label (with `lookalike` its listed lookalike, '' if
    none)? Same results as bench/lookalike.py match() for every one-line read."""
    if not norm_text(read):
        return False
    if matcher == "exact":
        return norm_text(read) == norm_text(expected)
    r, e = normalise(strip_lot_lines(read)), normalise(expected)
    if matcher == "norm":
        return r == e
    d = levenshtein(r, e)
    if matcher == "lev1":
        return d <= 1
    if matcher == "aware":
        return d <= 1 and d < levenshtein(r, normalise(lookalike or ""))
    raise ValueError(f"unknown matcher {matcher!r}; one of {MATCHERS}")
