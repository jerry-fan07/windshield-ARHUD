"""Turn engine Alerts into the text the Even G2 shows through the men-g2-ble-gateway fast-text path (B-11).

What the screen is. The gateway's fast text path draws one full-screen text container: x 0, y 0, 576 x 288 px,
padding_length 4, border 0 (men-g2-ble-gateway mentraos/g2/client.py `_ensure_startup_page` / `_display_fast_text`,
commit ea00f2b56754368946d7cb53ff4f8c43b17745c8). Every POST replaces the whole screen, and the gateway's queue keeps
only the newest pending text. So one Alert per POST would let a CUE that the engine emits right after an ALERT (the
engine emits ALERT, then the gate ASKs, then the pre-cue in one `observe` call) wipe the ALERT within one queue
interval. The renderer therefore composes a screen: the newest Alert's block, plus the ALERT and ASK blocks still
inside their hold window (and CUEs of the same engine instant), while they fit in MAX_LINES and the byte cap. Each
Alert still produces exactly one POST.

Composition rules (cycle-3 fixer pass):
- Screen order is ALERT > ASK > CUE, newest first, except that a block that passes the guard only at the END of the
  string goes last. The engine's ASK "... I could not confirm '<step>' was done. Please check." for a step name such
  as AM-4's "Request the RII independent inspection" is exempt in assistant/guard.py only when "Please check." ends
  the whole text (`_UNCERTAIN_QUOTE` ends in `$`), so a CUE below it would void the exemption. At most one such
  block is on a screen.
- ASKs from one gate (same Alert.evidence['gate'], same engine time) are merged into one block, "Before '<gate>': I
  could not confirm A; B; C. Please check.", when the merged text fits MAX_LINES uncut and passes the guard; otherwise
  they stay separate blocks. A merged block lists every merged Alert's seq in Rendered.shown.
- Every held block is added only if the composed text, exactly as it would be posted, passes guard.check; a block
  skipped for the guard is logged as a 'compose' guard event.
- A held ALERT or ASK still inside its hold window that does not make it onto a screen (no room, the byte cap, the
  guard) is reported in Rendered.dropped, which the dispatcher logs as a 'held_block_dropped' event. Held blocks
  stay on screen while they fit in MAX_LINES lines; a dropped one is logged, never silent.

Limits (each constant below names its source):
- Text field: at most 1000 UTF-8 bytes at the gateway (API.md 2.5 "Any incoming text field must be 1000 bytes or
  fewer after UTF-8 encoding"; mentraos/g2/constants.py L36 INITIAL_TEXT_MAX_BYTES = 1000; longer text gets HTTP 400).
  The gateway's first POST also creates the page with that text, and the Even enterprise SDK caps text in
  createPage/rebuildPage at 999 bytes (enterprise-android-sdk.md L331, page/container schema "0-999 UTF-8 bytes").
  This renderer caps the whole JSON POST body, and so the text, at 999 bytes. The 1,999-byte figure in the item spec
  is the enterprise SDK's updateText limit (data/g2-display-path.yaml#g2path-enterprise-enablement
  .update_text_max_bytes), which the gateway path does not offer.
- Lines: floor((288 - 2 x 4) / 27) = 10, with the vendor's fixed 27 px line height (@evenrealities/pretext 0.1.4
  README "fixed line height of 27px"; dist/font_measure.js fontData.line_height = 27).
- Characters per line: 31. derived: the pretext tables give a worst-case rounded advance of 17 px per printable ASCII
  glyph including kerning ('@' 272/16 px; kern values -64..+16 in 1/16 px; LVGL rounding (adv + kern + 8) >> 4), so
  568 // 17 = 33; 31 = 568 // 18 keeps a two-glyph margin. ASSUMED: replace with M14/M1 photographs through the
  gateway on the delivered G2 (pretext says it targets Even Hub; the stock BLE path is not confirmed to use the same
  font tables). Text is proportional, so typical lines hold about 50 characters (community notes: "~400-500
  characters fill a full-screen (576x288) text container", https://raw.githubusercontent.com/nickustinov/
  even-g2-notes/HEAD/docs/display.md L91); 31 is a bound, not a layout. It is kept as a bound because the same notes
  say overflow in a container without isEventCapture "will be clipped" (L88): an over-full screen would lose text
  silently, an under-full one only loses room.
- Glyphs: characters outside the firmware font are skipped (community: even-g2-notes docs/display.md L114, "silently
  skipped (no placeholder glyph is shown)", tested on the Even Hub Simulator, "Real hardware may differ" (L116); pretext
  0.1.4 models a 4 px placeholder instead; vendor: hub.evenrealities.com/docs/guides/design-guidelines, "Unicode works
  as long as the glyph is in the firmware's font set", search extract, host not fetchable from this sandbox). Missing
  in the pretext 0.1.4 tables: U+00B5 MICRO SIGN (so '50 µL' would read '50 L'), the backtick, the check and cross
  marks (U+2713, U+2714, U+2715, U+2717, U+2718, U+274C) and U+26A0 / U+26D4. U+2705 is only in the 0.1.4 emoji
  font, whose firmware version is unpublished. The renderer maps all of these to ASCII and keeps only glyphs at most
  17 px wide (the cn-font shapes such as U+25CF are 20 px, so they map to ASCII too, keeping the 31-character bound
  valid).

Line breaks. The renderer never puts a newline inside one Alert's block; the firmware wraps at the container width
(hub.evenrealities.com/docs/guides/design-guidelines "Text wraps at container width", search extract; even-g2-notes
docs/display.md L85). This matters for the safety guard: the guard reads the engine's ASK template "I could not
confirm '<name>' was done. Please check." as an uncertainty only when "Please check." is intact and ends the text, so
a newline or a cut inside it turns "...the RII independent inspection was done" into a claimed closure
(assistant/guard.py `_UNCERTAIN_QUOTE`). Fitting never inserts or removes characters inside a word: a long
identifier (a lot or part number) is shown byte-identical, and a cut block ends with '...'. Blocks are separated by
"\n". Community notes report "`\n` works for line breaks" (even-g2-notes docs/display.md L89, Even Hub text
containers); UNVERIFIED on the stock BLE fast_text path the gateway uses: check on the M14 photographs.

Safety guard (CYCLE.md rule 5, B-35). assistant.guard.check runs on the FINAL string, exactly as posted, after the
glyph fallback, merging, composition, truncation and the byte cap. If the Alert's own block fails, it becomes the
level prefix plus guard.neutral_text(type, step), then the neutral text alone, then "Observation only." (each
candidate is fitted, capped and checked again). Composition adds a held block only if the composed string passes; a
final check on the posted string is the backstop (it falls back to the Alert's block alone). Every replacement or
skip is returned as a guard event for the runtime's log. OCR-read text in Alert.evidence (the 'seen' label of a
wrong_object read) is shown only if it passes guard.check on its own; if it does not, the whole cue becomes the
prefixed neutral text.
"""
from __future__ import annotations

import json
import re
import textwrap
import unicodedata
from dataclasses import dataclass, field

from assistant import guard

# ------------------------------------------------------------------------------------------------------ limits
CANVAS_W_PX = 576  # data/cots-display-glasses.yaml#even-realities-g2.res_h_px
CANVAS_H_PX = 288  # data/cots-display-glasses.yaml#even-realities-g2.res_v_px
PADDING_PX = 4  # men-g2-ble-gateway client.py _ensure_startup_page padding_length=4 (commit ea00f2b)
LINE_HEIGHT_PX = 27  # @evenrealities/pretext 0.1.4 fontData.line_height (README: "fixed line height of 27px")
MAX_LINES = (CANVAS_H_PX - 2 * PADDING_PX) // LINE_HEIGHT_PX  # derived: 280 // 27 = 10
CHARS_PER_LINE = 31  # ASSUMED: replace with M14/M1 photographs (derived bound 33 from pretext tables; see docstring)
GATEWAY_TEXT_MAX_BYTES = 1000  # men-g2-ble-gateway mentraos/g2/constants.py L36 INITIAL_TEXT_MAX_BYTES (ea00f2b)
MAX_POST_BYTES = 999  # derived: min(gateway 1000, enterprise createPage text 0-999 bytes); caps the whole JSON body
ELLIPSIS = "..."

LEVELS = ("ALERT", "ASK", "CUE")
RANK = {"ALERT": 3, "ASK": 2, "CUE": 1}
PREFIX = {"ALERT": "ALERT: ", "ASK": "ASK: ", "CUE": "CUE: "}
# How long a block stays on the composed screen after its Alert, in engine seconds. A CUE is held only for Alerts of
# the same engine instant. ASSUMED: replace with pilot glance and dwell data (research/pilot-protocol.md, M25).
HOLD_S = {"ALERT": 10.0, "ASK": 10.0, "CUE": 0.0}
# Lines a new CUE keeps when held ALERT/ASK blocks need the room (it is cut with "..."). ASSUMED: 2 lines show the
# step name and the first part of the cue; replace with pilot glance data (M25).
MIN_CUE_LINES = 2

# Glyph fallback: characters the G2 font lacks (pretext 0.1.4 tables) or that are wider than 17 px -> ASCII.
GLYPH_MAP = {
    "µ": "u",      # MICRO SIGN: missing (pretext; even-g2-notes) - '50 µL' -> '50 uL'
    "μ": "u",      # GREEK MU: only in pretext's table, unconfirmed on hardware
    "`": "'",           # backtick: missing in pretext's evenroster table
    "✓": "OK", "✔": "OK", "✅": "OK", "☑": "OK",          # check marks
    "✗": "X", "✘": "X", "✕": "X", "❌": "X", "✖": "X",  # cross marks
    "⚠": "!", "⛔": "NO",
    "≤": "<=", "≥": ">=",  # only in pretext's crylgrek table; unconfirmed on hardware
    "●": "*", "○": "o", "■": "#", "□": "o", "▲": "^", "▶": ">",  # cn font, 20 px
    "¨": "", "¯": "", "´": "'", "¸": "",  # missing Latin-1 spacing accents
    " ": " ",
}
# Non-ASCII glyphs kept: present in pretext's evenroster/crylgrek tables at <= 17 px advance.
KEEP = set("×→←↑↓•·…–—‘’“”°±")


def to_drawable(text: str) -> tuple[str, list[str]]:
    """Map `text` to glyphs the G2 can draw. Returns (text, replaced characters). Control characters (including
    newlines inside a message) become spaces; NUL and format characters are dropped; anything else outside printable
    ASCII and KEEP is decomposed to ASCII if it can be (accents dropped), else shown as '?' so the loss is visible."""
    out, replaced = [], []
    for ch in text:
        if ch in GLYPH_MAP:
            out.append(GLYPH_MAP[ch])
            replaced.append(ch)
        elif " " <= ch <= "~" or ch in KEEP:
            out.append(ch)
        elif ch == "\x00" or unicodedata.category(ch) == "Cf":
            replaced.append(ch)
        elif unicodedata.category(ch).startswith("C") or unicodedata.category(ch) == "Zs":
            out.append(" ")
            if ch not in "\n\t":
                replaced.append(ch)
        else:
            dec = unicodedata.normalize("NFKD", ch)
            asc = "".join(c for c in dec if " " <= c <= "~")
            out.append(asc if asc else "?")
            replaced.append(ch)
    return "".join(out), replaced


def body_bytes(text: str) -> int:
    """Size of the exact JSON body the gateway backend posts for `text`."""
    return len(json.dumps({"text": text}, ensure_ascii=False).encode("utf-8"))


def wrap_lines(text: str, width: int = CHARS_PER_LINE) -> list[str]:
    """Greedy word wrap at `width` characters: an upper bound on the firmware's own line count when every
    `width`-character run fits in one 568 px line (see CHARS_PER_LINE). Used only to COUNT lines and to find where a
    cut falls; the shown text is never rebuilt from these pieces (a word longer than `width` is split across them)."""
    return textwrap.wrap(text, width=width, break_long_words=True, break_on_hyphens=False) or [""]


def _line_spans(norm: str, lines: list[str]) -> list[tuple[int, int]]:
    """(start, end) of each wrapped line inside `norm`. textwrap's lines are substrings of a single-spaced text: a
    break at a space drops the space, a break inside a long word drops nothing."""
    spans, pos = [], 0
    for ln in lines:
        i = norm.find(ln, pos)
        if i < 0 or norm[pos:i].strip():
            raise ValueError("a wrapped line is not a substring of the text")
        spans.append((i, i + len(ln)))
        pos = i + len(ln)
    return spans


def fit_block(text: str, max_lines: int, width: int = CHARS_PER_LINE) -> tuple[str, int, bool]:
    """(block text, lines used, truncated). The block is the text with its whitespace runs collapsed to single spaces
    (no newline inside a block); nothing is inserted inside a word, so an identifier longer than a line stays
    byte-identical. If it needs more than max_lines, it is cut at a word boundary of the last kept line (or inside a
    word only if that line is one word) and ends with '...'."""
    norm = " ".join(text.split())
    lines = wrap_lines(norm, width)
    if len(lines) <= max_lines:
        return norm, len(lines), False
    keep = max(1, max_lines)
    spans = _line_spans(norm, lines)
    s0, e0 = spans[keep - 1]
    last = norm[s0:e0]
    while len(last) + len(ELLIPSIS) > width and " " in last:
        last = last.rsplit(" ", 1)[0]
    if len(last) + len(ELLIPSIS) > width:
        last = last[:max(0, width - len(ELLIPSIS))]
    out = (norm[:s0] + last).rstrip() + ELLIPSIS
    while len(wrap_lines(out, width)) > keep and len(out) > len(ELLIPSIS):  # never more lines than asked
        out = out[:-len(ELLIPSIS) - 1].rstrip() + ELLIPSIS
    return out, min(keep, len(wrap_lines(out, width))), True


@dataclass
class Block:
    seq: int
    t: float
    level: str
    text: str
    lines: int
    seqs: list[int] = field(default_factory=list)  # the Alerts this block shows (more than one after an ASK merge)
    gate: str | None = None       # ASK: the gate step id (Alert.evidence['gate']), for merging same-gate ASKs
    head: str | None = None       # ASK: "Before '<gate name>': I could not confirm "
    whats: list[str] = field(default_factory=list)  # ASK: what could not be confirmed, one per merged Alert
    needs_last: bool = False      # passes the guard alone but not with text after it: it must end the screen

    def __post_init__(self):
        if not self.seqs:
            self.seqs = [self.seq]


@dataclass
class Rendered:
    seq: int
    text: str                      # the exact string to post (the final string the guard checked)
    own: str                       # this Alert's block as shown (a merged ASK block if it merged)
    shown: list[int]               # seqs of the Alerts on the screen, in screen order
    truncated: bool
    glyphs_replaced: list[str]
    evidence_shown: str | None
    guard_events: list[dict] = field(default_factory=list)
    dropped: list[dict] = field(default_factory=list)  # held ALERT/ASK blocks in their hold window not on this screen
    merged: list[int] = field(default_factory=list)    # earlier seqs merged into this Alert's block

    @property
    def text_bytes(self) -> int:
        return len(self.text.encode("utf-8"))

    @property
    def body_bytes(self) -> int:
        return body_bytes(self.text)


# The engine's gate ASK (assistant/engine.py Engine._gate): "Before '<gate name>': I could not confirm <what>. Please
# check." The head is matched lazily up to the first "': I could not confirm ".
_ASK_TEMPLATE = re.compile(r"^(Before '.+?': I could not confirm )(.+)\. Please check\.$")
_STEP_WHAT = re.compile(r"^'.+' was done$")  # the 'step' check's <what>: the one the guard exemption is for
NEEDS_LAST_PROBE = "CUE: Next."  # any text after a block: if the block then fails the guard, it must end the screen


def _evidence_text(alert) -> str | None:
    """OCR-read text an Alert carries: the label read for a wrong_object ('seen', a string). Numbers are already in
    the engine's message. A neutralised message's original (evidence['guard']) is never shown."""
    ev = alert.evidence if isinstance(alert.evidence, dict) else {}
    seen = ev.get("seen")
    return seen if isinstance(seen, str) and seen.strip() else None


class CueRenderer:
    """Stateful: it remembers the blocks on screen so a later Alert does not wipe an earlier ALERT or ASK."""

    def __init__(self, max_lines: int = MAX_LINES, width: int = CHARS_PER_LINE, max_bytes: int = MAX_POST_BYTES,
                 hold_s: dict | None = None, check=None, neutral=None, prefixes: bool = True):
        self.max_lines, self.width, self.max_bytes = max_lines, width, max_bytes
        self.prefixes = prefixes  # level prefixes (CUE / ASK / ALERT); off only for tool text such as HELLO
        self.hold_s = dict(HOLD_S if hold_s is None else hold_s)
        self._check = check  # None -> assistant.guard.check, looked up per call so tests can patch it
        self._neutral = neutral
        self.blocks: list[Block] = []
        self.history: list[str] = []  # posted screens, for 'repeat' and 'back'
        self._seq = 0

    # -------------------------------------------------------------------------------------------- guard plumbing
    def check(self, text: str):
        return (self._check or guard.check)(text)

    def neutral(self, typ: str, step: str) -> str:
        return (self._neutral or guard.neutral_text)(typ, step)

    # -------------------------------------------------------------------------------------------- rendering
    def _own_block(self, alert, events: list) -> tuple[str, int, bool, list[str], str | None]:
        level = alert.level if alert.level in RANK else "CUE"
        msg, replaced = to_drawable(str(alert.message))
        shown_ev = None
        ev = _evidence_text(alert)
        if ev is not None and ev not in str(alert.message):
            v = self.check(ev)
            if v:
                events.append({"source": "evidence", "rules": [x.rule for x in v], "original": ev})
                msg, r2 = to_drawable(self.neutral(alert.type, alert.step))
                replaced += r2
            else:
                ev_d, r2 = to_drawable(ev)
                replaced += r2
                msg = f"{msg} Read: {ev_d}"
                shown_ev = ev
        prefix = PREFIX[level] if self.prefixes else ""
        text, lines, trunc = fit_block(prefix + msg.strip(), self.max_lines, self.width)
        return text, lines, trunc, replaced, shown_ev

    def _cap_bytes(self, text: str, max_lines: int) -> tuple[str, bool]:
        """Shorten one block until its JSON body fits max_bytes (only non-ASCII-heavy text can need this)."""
        truncated = False
        lines = max_lines
        while body_bytes(text) > self.max_bytes and lines > 1:
            lines -= 1
            text, _, _ = fit_block(text.removesuffix(ELLIPSIS), lines, self.width)
            truncated = True
        while body_bytes(text) > self.max_bytes and text:
            text = text[:-1]
            truncated = True
        return text, truncated

    def reserve_seq(self) -> int:
        """The next cue number (shared by Alert cues and display commands, so the log has one sequence)."""
        seq = self._seq
        self._seq += 1
        return seq

    def render(self, alert) -> Rendered:
        seq = self.reserve_seq()
        events: list[dict] = []
        level = alert.level if alert.level in RANK else "CUE"
        own, own_lines, trunc, replaced, shown_ev = self._own_block(alert, events)
        own, cut = self._cap_bytes(own, own_lines)
        trunc = trunc or cut
        t = float(alert.t)
        neutralised = False
        v = self.check(own)
        if v:  # the Alert's own block, after glyph fallback, fitting and the byte cap
            events.append({"source": "final_own", "rules": [x.rule for x in v], "original": own})
            own, own_lines, n_rep = self._neutral_block(alert, level, events)
            replaced += n_rep
            neutralised = True
        new = Block(seq, t, level, own, own_lines, needs_last=self._needs_last(own))
        if level == "ASK" and not neutralised and not trunc:
            self._ask_fields(new, alert)

        # blocks still inside their hold window (a CUE only for its own engine instant)
        held = [b for b in self.blocks if t <= b.t + self.hold_s.get(b.level, 0.0)]
        merged: list[int] = []
        if new.gate is not None:
            same = [b for b in held if b.level == "ASK" and b.gate == new.gate and b.t == t and b.head == new.head]
            m = self._merge(same + [new]) if same else None
            if m is not None:
                merged = [x for b in same for x in b.seqs]
                held = [b for b in held if b not in same]
                new = m

        # compose: the new block always; held blocks by priority while they fit and the composed text passes the guard
        chosen, dropped, c_events = self._compose(new, held)
        if new.level == "CUE" and any(d["reason"] == "lines" for d in dropped):
            # ALERT > ASK > CUE: shorten the new CUE (to no fewer than MIN_CUE_LINES) to make room for held blocks
            alt = self._shrunk_cue(new, held)
            if alt is not None:
                a_chosen, a_dropped, a_events = self._compose(alt, held)
                if sum(len(d["seqs"]) for d in a_dropped) < sum(len(d["seqs"]) for d in dropped):
                    new, chosen, dropped, c_events, trunc = alt, a_chosen, a_dropped, a_events, True
        events += c_events
        text = self._join(chosen)
        v = self.check(text)  # the final string, exactly as posted (every trial above was checked; this is the backstop)
        if v:
            events.append({"source": "final", "rules": [x.rule for x in v], "original": text})
            for b in chosen[1:]:
                if b.level in ("ALERT", "ASK"):
                    dropped.append({"seqs": list(b.seqs), "level": b.level, "reason": "guard"})
            chosen, text = [new], new.text
            if self.check(text):  # cannot happen (new.text passed above); a hard stop all the same
                events.append({"source": "final_hard_stop", "rules": [], "original": text})
                text = "Observation only."
                new = Block(seq, t, level, text, 1)
                chosen = [new]
        # blocks inside their hold window stay eligible for later screens; this Alert's block joins them
        self.blocks = held + [new]
        self.history.append(text)
        return Rendered(seq=seq, text=text, own=new.text, shown=[x for b in self._order(chosen) for x in b.seqs],
                        truncated=trunc, glyphs_replaced=sorted(set(replaced)), evidence_shown=shown_ev,
                        guard_events=events, dropped=dropped, merged=merged)

    def _compose(self, new: Block, held: list[Block]) -> tuple[list[Block], list[dict], list[dict]]:
        """(blocks on screen, dropped held ALERT/ASK blocks, guard events). Held blocks are offered a place by
        priority; each is added only if it fits MAX_LINES and the byte cap and the composed text passes the guard."""
        chosen, used, dropped, events = [new], new.lines, [], []
        for b in self._order(held, by_priority=True):
            reason = None
            if used + b.lines > self.max_lines:
                reason = "lines"
            elif b.needs_last and any(x.needs_last for x in chosen):
                reason = "guard_order"  # two blocks that must each end the screen cannot share one
            else:
                trial = chosen + [b]
                txt = self._join(trial)
                if body_bytes(txt) > self.max_bytes:
                    reason = "bytes"
                else:
                    vv = self.check(txt)
                    if vv:
                        reason = "guard"
                        events.append({"source": "compose", "rules": [x.rule for x in vv], "original": txt,
                                       "skipped": list(b.seqs)})
                    else:
                        chosen, used = trial, used + b.lines
            if reason and b.level in ("ALERT", "ASK"):
                dropped.append({"seqs": list(b.seqs), "level": b.level, "reason": reason})
        return chosen, dropped, events

    def _shrunk_cue(self, new: Block, held: list[Block]) -> Block | None:
        """The new CUE cut to the lines the held ALERT/ASK blocks leave (at least MIN_CUE_LINES), or None."""
        room, n = self.max_lines - MIN_CUE_LINES, 0
        for b in self._order(held, by_priority=True):
            if b.level in ("ALERT", "ASK") and n + b.lines <= room:
                n += b.lines
        lines = self.max_lines - n
        if lines >= new.lines:
            return None
        text, got, _ = fit_block(new.text.removesuffix(ELLIPSIS), lines, self.width)
        text, _ = self._cap_bytes(text, got)
        if self.check(text):
            return None
        return Block(new.seq, new.t, new.level, text, got, needs_last=self._needs_last(text))

    def _neutral_block(self, alert, level: str, events: list) -> tuple[str, int, list[str]]:
        """The prefixed neutral text, then the neutral text alone, then 'Observation only.' (hard stops)."""
        n_text, n_rep = to_drawable(self.neutral(alert.type, alert.step))
        prefix = PREFIX[level] if self.prefixes else ""
        own, own_lines = "Observation only.", 1
        for cand in (prefix + n_text, n_text, "Observation only."):
            own, own_lines, _ = fit_block(cand, self.max_lines, self.width)
            own, _ = self._cap_bytes(own, own_lines)
            if not self.check(own):
                break
            events.append({"source": "neutral_failed", "rules": [], "original": own})
        return own, own_lines, n_rep

    def _needs_last(self, text: str) -> bool:
        """True if `text` passes the guard alone but fails once anything follows it on the screen (the guard's ASK
        exemption is anchored at the end of the string, assistant/guard.py _UNCERTAIN_QUOTE)."""
        return not self.check(text) and bool(self.check(text + "\n" + NEEDS_LAST_PROBE))

    def _ask_fields(self, block: Block, alert) -> None:
        """Parse an engine gate ASK block into head and what, so ASKs of one gate can merge. Leaves the block as is
        if the text is not the engine template."""
        prefix = PREFIX["ASK"] if self.prefixes else ""
        ev = alert.evidence if isinstance(alert.evidence, dict) else {}
        gate = ev.get("gate")
        if not gate or not block.text.startswith(prefix):
            return
        m = _ASK_TEMPLATE.match(block.text[len(prefix):])
        if m:
            block.gate, block.head, block.whats = str(gate), m[1], [m[2]]

    def _merge(self, blocks: list[Block]) -> Block | None:
        """One block for several ASKs of one gate: 'Before <gate>: I could not confirm A; B. Please check.'. Tried
        in two forms; the first that fits MAX_LINES uncut, fits the byte cap and passes the guard wins. None if
        neither does (the ASKs then stay separate blocks)."""
        blocks = sorted(blocks, key=lambda b: b.seq)
        whats = [w for b in blocks for w in b.whats]
        head = blocks[-1].head
        prefix = PREFIX["ASK"] if self.prefixes else ""
        cands = [prefix + head + "; ".join(whats) + ". Please check."]
        step = [w for w in whats if _STEP_WHAT.match(w)]
        if len(step) == 1:  # the step check as its own closing sentence, so the guard's ASK exemption can apply
            rest = [w for w in whats if w is not step[0]]
            cands.append(prefix + head + "; ".join(rest) + ". I could not confirm " + step[0] + ". Please check.")
        last = blocks[-1]
        for c in cands:
            text, lines, cut = fit_block(c, self.max_lines, self.width)
            if cut or body_bytes(text) > self.max_bytes or self.check(text):
                continue
            return Block(last.seq, last.t, "ASK", text, lines, seqs=[x for b in blocks for x in b.seqs],
                         gate=last.gate, head=head, whats=whats, needs_last=self._needs_last(text))
        return None

    @staticmethod
    def _order(blocks: list[Block], by_priority: bool = False) -> list[Block]:
        """Screen order: ALERT > ASK > CUE, newest first; a block that must end the screen goes last. With
        by_priority, the order in which held blocks are offered a place (no end-of-screen move)."""
        if by_priority:
            return sorted(blocks, key=lambda b: (RANK[b.level], b.t, b.seq), reverse=True)
        return sorted(blocks, key=lambda b: (not b.needs_last, RANK[b.level], b.t, b.seq), reverse=True)

    def _join(self, blocks: list[Block]) -> str:
        return "\n".join(b.text for b in self._order(blocks))

    # -------------------------------------------------------------------------------------------- commands
    def screen(self, back: int = 0) -> str | None:
        """The screen posted `back` posts ago (0 = the current one), re-checked by the guard; None if none."""
        if len(self.history) <= back:
            return None
        text = self.history[-1 - back]
        return text if not self.check(text) else None


def render_text(message: str, level: str = "CUE", typ: str = "info", step: str = "", t: float = 0.0,
                prefix: bool = False, **kw) -> str:
    """Convenience for tools (the bring-up HELLO): render one stand-alone message through a fresh renderer, so it
    gets the same glyph fallback, limits and final guard check as an engine Alert (no level prefix by default)."""
    from assistant.events import Alert
    return CueRenderer(prefixes=prefix, **kw).render(Alert(t, level, typ, step, message)).text
