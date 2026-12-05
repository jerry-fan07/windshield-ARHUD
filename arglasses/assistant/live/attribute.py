"""Live step attribution: ties untagged reads to procedure steps, so the engine can run on a live camera.

A live camera, display reader, tool link or microphone returns a string or a value, never the step it belongs to.
The engine (assistant/engine.py) needs a step on every Obs: it drops a reading whose step is unknown (`observe`, the
`o.step not in self.s` test) and compares labels by exact string. The Attributor sits between the two. It takes
untagged Reads and emits engine Obs with an attributed step, or nothing. This is the module the glasses run (rule P4b
1, cycles/c003/rule-review/P4.md); it imports nothing from assistant.sim or bench.

Position. The attributor keeps its own position p, the step it believes is under way.
  - It starts at step 0. A 'start' read (the session start) emits step_start for step 0 and leaves p at 0.
  - An untagged voice 'next' moves p to p + 1 (never past the last step) and emits step_start for that step, except
    under resync (below).
  - A check read moves p forward only when k_confirm agreeing reads attribute it to a step at most max_jump ahead.
  - Every move of p clears the vote window: a verdict counts only reads made after p entered the step.
  - Recognitions (step_seen) are not reads: they are the recogniser's own claim and go to the engine directly.

Resync (DEFAULT_RESYNC = "late", cycle 4 item live-attribution-ii). A label in view can move p one step ahead
before the person gets there: a background read of the next step's item, which sits on the bench, confirms that step
early (R3; hold "skip" always lets a label move p to p + 1). The person's own 'next' for that same transition then
moved p one step too far, and the next step's real item read fell behind p and was dropped (R8): most of the live
wrong_object losses (cycles/c003/live-step-attribution.md, Where live mode loses catches).
  Provisional entry. p is provisional when a label read moved it forward from a step f that was not settled at the
  time (its object, value, count or detail check still due: the person was most likely still at f) and nothing has
  shown the person at p since: no work reading (value, count, detail, well) has agreed with p, and p's own item has
  not been confirmed again once f was settled. While p is provisional, f takes its own value, count and well
  readings first (PROVISIONAL_CHECKS), ahead of p's. Detail answers are excluded: with them included (100 runs
  seed 7), LoFi background-0 R-AI-4 fell 0.721 -> 0.717, below "never" (in the runs compared the answer that differed
  was mostly the step after p's, AM-3 cap, filed under f), though HiFi R-AI-4 at 0.5/min rose 0.785 -> 0.796.
  RESYNCS:
  "never"  no resync (the cycle-3 rule): 'next' always advances.
  "next"   a 'next' while p is provisional confirms the label move instead of advancing: it emits step_start for p,
           keeps p and opens a fresh vote window (votes and agreeing-read counts cleared, as if p were entered now),
           so a wrong item read at p after the 'next' is not suppressed by the early background read.
  "late"   the 'next' advances as usual, and the decision is deferred to the next label read: if k_confirm reads of
           the provisional step q's own item (or its listed lookalike) arrive after the 'next', before p moves again
           and before any reading is attributed to p, the person was still at q, so the 'next' was q's own. p moves
           back to q (no step_start; next:resync_late) and the reads are q's: its item agreed, or its lookalike a
           wrong_object (once per step). This holds whatever the string is at p, except p's own item (R1: the
           person at p): also when it is p's lookalike (R2; WL-1 GAPDH-F, mm_primer_f's item and mm_primer_r's
           lookalike) or a step ahead's item (R3; WL-2 S2, t2's lookalike and t3's item).
           A 'next' whose step's item is not read again stands; that is the missed-'next' case "next" gets wrong.
  Why "late" (private scratch runs, script not in the repo: assistant.sim.live_run.simulate_mode with
  DEFAULT_RESYNC set to "never" / "next" / "late", in a copy of the switched tree, 300 runs, both tiers, the final
  cycle-4 rules otherwise; background 0 / 0.5 / 2 reads per minute; seed 7, the scored seed): R-AI-4 LoFi "never"
  0.706 / 0.668 / 0.603, "next" 0.704 / 0.680 / 0.616, "late" 0.707 / 0.682 / 0.615; HiFi "never" 0.865 / 0.762 /
  0.647, "next" 0.862 / 0.798 / 0.692, "late" 0.867 / 0.802 / 0.691. R-AI-5 at background 0: LoFi 0.552 / 0.550 /
  0.553, HiFi 0.804 / 0.799 / 0.804. wrong_object catches lost against oracle at 0.5/min: LoFi 242 / 206 / 206 of
  1,021, HiFi 307 / 174 / 175 of 1,044. Held-out seed 11 (same runs, background 0 / 0.5): R-AI-4 LoFi "never"
  0.706 / 0.663, "next" 0.704 / 0.677, "late" 0.707 / 0.679; HiFi 0.857 / 0.755, 0.854 / 0.793, 0.857 / 0.794;
  R-AI-5 at background 0 LoFi 0.563 / 0.559 / 0.564, HiFi 0.794 / 0.790 / 0.794: the same ordering. Criterion: a
  resync must not lose at background 0 (no background reads, nothing to resync) against "never" on either tier,
  R-AI-4 or R-AI-5; among those, the highest worst-tier R-AI-4 at the ASSUMED 0.5/min
  (data/live-attribution.yaml#live-bg-read-rate), sweeps monotone. "next" loses at background 0 on both tiers;
  "late" does not, and it has the higher worst-tier (LoFi) R-AI-4 at 0.5/min. The margins are 0.001-0.003, within
  run-to-run noise, and rest on the ASSUMED background model. Record:
  data/live-attribution-ii.yaml#live-attributor-ii-policy.resync_default.
What resync cannot tell: a person who picks the next item while the previous step's checks are still unread, and
whose 'next' for that transition is then missed, looks like a background read; the following 'next' is then taken
as the confirming one under "next" (p one step behind, until that step's work readings or label move it on: an
undershoot, which later readings repair), and under "late" only if that step's item is read again right after it.
The item just used is the one most likely still in view after a genuine 'next': under "late", k reads of it while
the step it belongs to was entered provisionally move p back one step (a documented limit pinned in
assistant/tests/test_live_attribution_ii.py). The simulator's background pool is uniform over the other steps'
labels and never favours the item just used, so it under-samples this false resync: the measured gain is an upper
bound.

Votes. Every check read casts a vote for a key (kind, step, verdict). When a key reaches k_confirm votes the
attributor emits one Obs and clears the key, so k_confirm further votes emit again. Camera frame reads (label text,
2D code, display digits, tip-over-well) cast one vote each. A reading from an event channel (EVENT_CHANNELS: a
connected tool's message, a VLM count or detail answer, a zone detection) is already one decided reading and casts
k_confirm votes.

Label reads. The read string is compared with the expected label E_j and the declared lookalike L_j of every step
with an object, by the matcher (match.py; DEFAULT_MATCHER). The first rule that applies decides:
  R1  E_p (the current step's label): agrees with p.
  R2  L_p (the current step's declared lookalike): wrong-object evidence for p.
  R3  E_j, p < j <= p + max_jump (nearest first): agrees with j. Emitting it moves p to j. Steps skipped between p
      and j are NOT marked ok: the engine opens their gates and asks about them.
  R4  E_{p-1}: late evidence for p-1 if p-1's object is not yet confirmed (a 'next' said before the item was read),
      else dropped as a completed step's item (the previous tube still in view).
  R5  L_j, p < j <= p + max_jump, not a label of any step in R1-R4: wrong-object evidence for j, and p moves to j.
      Without it a wrong item at a step the position has not reached (a missed 'next') would only be asked about.
  R6  L_{p-1} with p-1's object not yet confirmed: late wrong-object evidence for p-1.
  R7  E_j, j > p + max_jump, while step p has an object: another step's item at step p, wrong-object evidence for p.
  R8  anything else is dropped: an item of a step before p - 1 (completed), or a string that names no step (a
      non-step item, an unread lookalike, a read the matcher rejects).
  A wrong-object verdict for step j emits only if no read since p entered the step agreed with E_j, and at most once
  per step. It emits the read string, so the engine's exact compare raises the ALERT. An agreeing verdict emits E_j.
  What a label read cannot tell: k_confirm reads of an omitted step's item (the tube picked up, never used) confirm
  that step under R3 or R4, and its gate then does not ask (acceptance (c), assistant/tests/test_live_attribution.py).

Hold (DEFAULT_HOLD = "skip"). A label in view says the item is near, not that the steps before it were done. With
hold "skip", an R3/R5 label read may move p from p to j > p + 1 only if every step strictly between p and j is
settled (each of its object, value, count and detail checks confirmed or reported wrong); otherwise the read is held
(dropped, counted as label:held_<rule>). A move to p + 1 is always allowed. Work readings (value, well, count,
detail) still move p over unsettled steps: they are read from the work itself. "strict" also requires p itself to be
settled; "none" is the rule set above without a hold; "never" lets no label read move p (its evidence is still
emitted, so the engine's own position moves; p moves only on 'next' and work readings).
Why "skip" (assistant/sim/live_run.py hold_sensitivity, 300 runs seed 7, sim_<tier>_live.json; recall at
background 0 -> 0.5 -> 2 reads per minute): with "none", a background read of a label two or three steps ahead moved
p past steps whose own readings then fell outside the window or behind p, and 'next' then advanced from the wrong
place: LoFi 0.741 -> 0.553 -> 0.482, HiFi 0.860 -> 0.534 -> 0.434. "skip": LoFi 0.704 -> 0.667 -> 0.602, HiFi 0.863
-> 0.759 -> 0.643. "strict": LoFi 0.680 -> 0.664 -> 0.619, HiFi 0.858 -> 0.809 -> 0.727, and LoFi protected rises
0.547 -> 0.549 (not monotone). "never": LoFi 0.683 -> 0.630 -> 0.598, HiFi 0.860 -> 0.833 -> 0.809; it holds HiFi
best under background reads but costs LoFi, whose voice 'next' is unreliable over its ASR noise limit. Criterion:
the highest worst-tier R-AI-4 at the ASSUMED 0.5/min among holds monotone on both tiers. skip gives 0.667 (LoFi),
never 0.630, strict 0.664 but is not monotone on LoFi, none 0.534. skip is LoFi's best and the max-min choice; it
costs HiFi 0.050 recall against strict and 0.074 against never at 0.5/min. The choice rests on the ASSUMED
background model (data/live-attribution.yaml#live-bg-read-rate); a per-design hold is a follow-up.

Value and count reads ({kind, value} / {n}). A reading agrees with a step when it lies within that step's tolerance
(counts: equal). First the display history (values only, every channel; cycle 4): a value reading that agrees with
a confirmed step j < p (an earlier step, left since) is that step's value still on show only if the display has not
changed since j was confirmed: every reading of that kind since then showed the same number, with no gap longer than
the settle window (DEFAULT_SETTLE_S, data/live-attribution-ii.yaml#live-attributor-ii-policy.settle_s) between two
of them. Otherwise the display changed or was out of view long enough to be reset and set again, so the reading is a
new setting, and j no longer counts as a step it agrees with (it goes down the list below as a reading that agrees
with no step, or with the other steps it agrees with). Example (AM-1, a camera on the wrench display): 150 ft-lb
confirmed at torque_seat, 'next' to back_off, the 'next' to torque_final missed, then 150 again a minute later: that
is torque_final set to torque_seat's value (final_torque_wrong), not a repeat, and it raises wrong_value for
torque_final under the "ahead" rule. The same 150 read again within the settle window of the last 150 (a lingering
display) stays a repeat. A step that is still p keeps the plain repeat rule below: a new 150 at a confirmed
torque_seat is as likely a re-seat at that step. What the history cannot tell: a display not yet re-set for the next
step (an adjustable pipette's volume dial, a click wrench's setting, a peak-hold display), read more than settle_s
after its last reading, is taken as a new setting. If it equals a confirmed earlier step's spec, it raises
wrong_value for the step that takes it: WL-1 mm_water's 422 uL still dialled at mm_mix, mm_mix's 1056 uL still
dialled at mm_primer_f; AM-1 150 ft-lb still set and read at back_off, which also moves p to torque_final. The
cycle-3 rule dropped these as repeats (settle_s = inf restores it); documented limits pinned in
assistant/tests/test_live_attribution_ii.py. The simulator emits one value reading per value step, of the value set
there, and none before a re-set, so this false-alarm cost is not in the scored numbers, and the FA/h before/after
does not test this rule. Private sensitivity (100 runs seed 7, bg 0.5/min; item report
cycles/c004/live-attribution-ii.md): with an ASSUMED probability 0.5, per transition out of a camera-read value step,
of the display being read again 12 s into the next step still showing that value, live FA/h rises LoFi 1.28 -> 1.49
and HiFi 0.97 -> 1.22 with settle_s 10, against 1.28 -> 1.39 and 0.97 -> 1.07 with settle_s = inf.
Then, in order:
  - agrees with p, p not yet confirmed: agrees with p;
  - agrees with p, p already confirmed: dropped as a repeat (the display or tool still showing p's value). It never
    confirms a later step with the same spec (WL-1 mm_primer_f / mm_primer_r 84.5 uL, AM-4 tension_up / tension_dn
    80 lb): a read that matches a future step must not mark it ok;
  - agrees with the nearest unconfirmed j ahead within max_jump: agrees with j and p moves, except under `due`
    (below);
  - agrees with an unconfirmed p-1: late evidence for p-1;
  - agrees only with a confirmed step in [p-1, p+max_jump]: dropped as a repeat;
  - agrees only with a step outside [p-1, p+max_jump]: a wrong reading for p if p has that check (as R7), else
    dropped; it is not blamed on a nearer step (an omitted step's neighbour reading its own value further on);
  - agrees with no step: a wrong reading for p if p has that check still unconfirmed; else for the nearest
    unconfirmed step ahead that takes it (p moves: p's reading is done, so a new reading belongs to the next step);
    else for p again; else for an unconfirmed p-1.
A wrong reading emits only if no agreeing reading for that step came since p entered it, and once per step.
Due (DEFAULT_DUE = "tool"). A reading that misses p's still-due value but equals a later step's spec is either p's
wrong value (the next step's spec applied at p: AM-1 torque_seat 150 ft-lb wrenched to torque_final's 40) or the later
step's right value (p's own reading missed and 'next' not said). With due "tool", a connected tool's reading takes
the first meaning (wrong_value for p, no move; unless the reading also agrees with an unconfirmed p-1, a late
reading): it is a decided event tied to the action in hand. A camera reading takes the second (agrees with j, p moves,
no ALERT): what a camera value read cannot tell (test_camera_value_equal_to_a_later_spec_jumps_documented_limit).
"always" applies the first to every channel ("never" to none). The simulator never injects a wrong value equal to a
later step's spec (the one wrong value equal to another step's spec, AM-1 final_torque_wrong's 150, is the earlier
torque_seat's: see the display history above). With the cycle-4 rules, "tool" fires 5 times in HiFi and
0 in LoFi (300 runs seed 7, bg 0.5/min, value:emit_wrong_due), and "always" costs LoFi FA/h 1.03 -> 1.09 at
background 0 and 1.28 -> 1.33 at 0.5/min, with LoFi R-AI-4 at 0.5/min 0.688 -> 0.685 (100 runs seed 7, resync
"late", the cycle-4 worker's pre-final rules; HiFi the same at 0.5 and 2/min, FA/h 0.59 -> 0.60 at background 0).
Cycle 3 measured "always" against "tool" at FA/h LoFi 1.26 -> 1.33, HiFi 0.94 -> 0.96 (300 runs, cycle-3 rules).
Well reads ({well}): to p if p has wells, else the nearest wells step ahead (p moves), else p-1. The plate-map index
the engine compares with (Obs data 'expected') is the attributor's own (cycle 4; a Read's 'expected', if any, is
ignored): the attributed step's plate map (`wells.map`, a list of well indices in dispense order, else 0..n-1 in
order) at that step's dispense counter c. The counter starts at 0. An emitted dispense whose well sits at place q >= c
in the map moves it to q + 1 when q - c <= WELL_MAX_SKIP (dispenses between not seen); further ahead, it moves only
when the previous emitted dispense of that step sat at most WELL_MAX_SKIP + 1 places before q (two dispenses in a row
agree on the new place: the camera missed the ones between, and this dispense is compared at q, a match;
well:jump_confirmed); otherwise the dispense is place c's, into a wrong well (a mismatch), and the counter moves to
c + 1 (well:far_unconfirmed). A well behind the counter (a second dispense into a well, a misread one behind) leaves
it. So a single wrong well far ahead costs one mismatch (WL-1 dispense_mm wells 0, 1, 50, 3, 4: only 50), and a run
of missed dispenses costs one mismatch, not every later well. A dispense once the map is used up is dropped
(well:drop_map_done). expected_well() gives the cue for the current attributed step: after a missed dispense it
still shows the missed (already filled) well until the next seen dispense moves the counter.
What the counter cannot tell (documented limits pinned in assistant/tests/test_live_attribution_ii.py): a plate
shifted by one well (every dispense one place late: wells 1..95, then 0) costs one mismatch and then matches, so
add_template's wells_ok reaches 94 >= well_evidence_frac x 96 and the gate does not ask; a misread one well ahead
costs two mismatches. In live mode (300 runs seed 7, bg 0.5/min) 15,054 of 28,373 emitted LoFi dispenses and
9,456 of 48,828 HiFi dispenses mismatch the counter: mostly a dispense ahead of it (a missed dispense or a misread
one ahead: LoFi 11,634, HiFi 5,938) and the rest behind it (LoFi 3,420, HiFi 3,518: a misread one behind, the
second half of a misread pair, or another wells step's dispense attributed here). The simulator injects only
single wrong wells one place off and misreads one place off (assistant/sim/trace.py, perception.py), so neither a
far wrong well nor a plate shift is measured; with well_alerts false in both designs, mismatches only lower the
wells_ok gate's evidence (more ASKs), they raise no ALERT.
Detail reads ({ok}, optionally {what}): the glasses ask the VLM about the step detail_question() names, the step the
attributor would attribute an answer to now. An answer that names its question's 'what' goes to the step in
[p-1, p+max_jump] whose detail check asks it (unconfirmed first, as the path below and detail_question(); then p, the
nearest, ahead before behind: WL-2 mix1, mix2 and mix3 all ask 'plunger mixing'); if only steps out of that reach
ask it, it is dropped (detail:drop_what), never filed under another step. One without 'what' (or with a 'what' no
step asks) goes to p if p has an unconfirmed detail check, else the nearest unconfirmed one ahead (p moves), else an
unconfirmed p-1, else p again. The simulator's detail answers carry no 'what' (assistant/sim/untagged.py), and
their 'ok' is computed from the true step (untagged.py, Residue), so scored live detail catches still carry that
residue until the simulator answers the question detail_question() names; the 'what' path and detail_question()
are covered by unit tests only and do not move the scored numbers.
Zone breaches: to p if p is a zone step, else the nearest zone step in [p-1, p+max_jump]; they never move p.

Every decision is counted in `stats` ("<kind>:<outcome>") for the simulator report.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from ..events import Obs
from ..procedure import Procedure
from .match import DEFAULT_MATCHER, MATCHERS, match

# hold: may a LABEL read move the position past a step whose own check is still due (module docstring, Hold)?
HOLDS = ("none", "skip", "strict", "never")
DEFAULT_HOLD = "skip"
# due: which readings that miss the current step's due value but agree with a later step are the current step's wrong
# reading, not the later step's (module docstring, Value and count reads)
DUES = ("never", "tool", "always")
DEFAULT_DUE = "tool"
# resync: may a voice 'next' confirm a label-driven forward move instead of advancing again (module docstring, Resync)?
RESYNCS = ("never", "next", "late")
DEFAULT_RESYNC = "late"
# settle window, s: the longest gap between two readings of one display that still counts as the display left
# unchanged (module docstring, Value and count reads; data/live-attribution-ii.yaml#live-attributor-ii-policy, ASSUMED)
DEFAULT_SETTLE_S = 10.0
SETTLE_CHECKS = ("object", "value", "count", "detail")
WORK_CHECKS = ("value", "count", "detail", "wells")  # readings from the work itself (they end a resync window)
PROVISIONAL_CHECKS = ("value", "count", "wells")  # readings a provisional entry's left step takes first (Resync)
# plate-map counter: the most places a dispense may land ahead of the counter and still move it there on its own
# (module docstring, Well reads; data/live-attribution-ii.yaml#live-attributor-ii-policy.well_max_skip, ASSUMED)
WELL_MAX_SKIP = 1
READ_KINDS = ("start", "next", "label", "value", "well", "count", "detail", "zone_breach")
# channels whose reading is one decided event, not a camera frame (module docstring, votes)
EVENT_CHANNELS = frozenset({"tool", "count", "detail", "zone"})


@dataclass
class Read:
    """One untagged reading. It carries no step: `payload` holds what the sensor returned.
        start / next   {}                          the session start; the person said "next"
        label          {text: str}                 a label or 2D-code string, as read (may span lines)
        value          {kind: str, value: float}   a display or tool value
        well           {well: int}                 a dispense into plate well `well`; the expected well is the
                                                   attributor's own (expected_well()); an `expected` key is ignored
        count          {n: int}                    a counted quantity
        detail         {ok: bool[, what: str]}     a fine visual check's answer; `what` is the question it answers
                                                   (detail_question())
        zone_breach    {}                          an open vessel or a hand left the aseptic zone
    """
    t: float
    kind: str
    payload: dict = field(default_factory=dict)
    channel: str = ""
    t_cap: float | None = None
    conf: float = 1.0


class Attributor:
    def __init__(self, proc: Procedure, matcher: str = DEFAULT_MATCHER, k_confirm: int = 2, max_jump: int = 3,
                 event_channels=EVENT_CHANNELS, hold: str = DEFAULT_HOLD, due: str = DEFAULT_DUE, *,
                 resync: str | None = None, settle_s: float | None = None):
        """resync None: DEFAULT_RESYNC; settle_s None: DEFAULT_SETTLE_S (both read when the attributor is built)."""
        resync = DEFAULT_RESYNC if resync is None else resync
        settle_s = DEFAULT_SETTLE_S if settle_s is None else float(settle_s)
        if matcher not in MATCHERS:
            raise ValueError(f"unknown matcher {matcher!r}; one of {MATCHERS}")
        if hold not in HOLDS:
            raise ValueError(f"unknown hold {hold!r}; one of {HOLDS}")
        if due not in DUES:
            raise ValueError(f"unknown due {due!r}; one of {DUES}")
        if resync not in RESYNCS:
            raise ValueError(f"unknown resync {resync!r}; one of {RESYNCS}")
        if settle_s < 0:
            raise ValueError("settle_s must be >= 0")
        self.hold, self.due, self.resync, self.settle_s = hold, due, resync, settle_s
        if k_confirm < 1 or max_jump < 1:
            raise ValueError("k_confirm and max_jump must be >= 1")
        self.p, self.matcher, self.k, self.max_jump = proc, matcher, int(k_confirm), int(max_jump)
        self.event_channels = frozenset(event_channels)
        self.n = len(proc.steps)
        self.pos = 0
        self.started = False
        self.votes: Counter = Counter()  # (kind, step, verdict) -> votes since p entered the current step
        self.agreed = defaultdict(int)  # (check, step) -> agreeing reads since p entered the current step
        self.confirmed: set = set()  # (check, step) with an emitted agreeing reading
        self.wrong_sent: set = set()  # (check, step) with an emitted wrong reading
        self.stats: Counter = Counter()
        # how p entered its step (Resync): why ('start' | 'next' | 'resync' | 'label' | 'check'), whether the step it
        # left was settled then, and whether a work reading has agreed with p since
        self.entry = dict(why="start", frm=None, unsettled=False, work=False)
        self.pending = None  # late resync: the label-entered step a 'next' just left (module docstring, Resync)
        # display history (Value and count reads): value kind -> [run id, value, time of the last reading]; a run is
        # one unbroken showing of one number. conf_run: value step -> the run that was on show when it was confirmed
        self.disp: dict = {}
        self._runs = 0
        self.conf_run: dict = {}
        self.well_next: dict = {}  # wells step -> its dispense counter (the next place in its plate map)
        self.well_last: dict = {}  # wells step -> map place of its last emitted dispense (at/after the counter) or None
        st = proc.steps
        self.obj = [j for j in range(self.n) if st[j].object and st[j].object.get("label")]
        self.E = {j: str(st[j].object["label"]) for j in self.obj}
        self.L = {j: str(st[j].object.get("lookalike") or "") for j in self.obj}

    # ------------------------------------------------------------------ position and votes
    def _move(self, j: int, why: str):
        if j != self.pos:
            self.stats[f"move:{why}"] += 1
            self.entry = dict(why=why, frm=self.pos, unsettled=j > self.pos and not self.settled(self.pos),
                              work=False)
            self.pending = None
            self.pos = j
            self.votes.clear()
            self.agreed.clear()

    def _weight(self, r: Read) -> int:
        return self.k if r.channel in self.event_channels else 1

    def _vote(self, key, r: Read) -> bool:
        """Add the read's votes to key; True (and the key cleared) when it reaches k_confirm."""
        self.votes[key] += self._weight(r)
        if self.votes[key] >= self.k:
            del self.votes[key]
            return True
        return False

    def _obs(self, r: Read, kind: str, j: int, data: dict) -> Obs:
        return Obs(r.t, kind, self.p.steps[j].id, data, r.t_cap, r.channel, r.conf)

    def _has(self, j: int, check: str) -> bool:
        if not 0 <= j < self.n:
            return False
        s = self.p.steps[j]
        return bool(s.zone) if check == "zone" else bool(getattr(s, check))

    def _ahead(self, check: str, unconfirmed: bool = True):
        for j in range(self.pos + 1, min(self.pos + self.max_jump, self.n - 1) + 1):
            if self._has(j, check) and not (unconfirmed and (check, j) in self.confirmed):
                return j
        return None

    def _agree(self, check: str, j: int, r: Read, data: dict, out: list, kind: str, move: bool = True,
               why: str = "check"):
        self.agreed[(check, j)] += 1
        if self._vote((kind, j, "ok"), r):
            out.append(self._obs(r, kind, j, data))
            self.confirmed.add((check, j))
            if check == "value":
                self.conf_run[j] = self.disp[data["kind"]][0]  # the showing that confirmed it (display history)
            self.stats[f"{kind}:emit_ok"] += 1
            if j == self.pos:
                self.pending = None  # a reading of p's: the 'next' into p was the person's (Resync, "late")
            if j == self.pos and (check in WORK_CHECKS or (check == "object" and self.entry["frm"] is not None and
                                                           self.settled(self.entry["frm"]))):
                # p's own work agreed with it, or p's item again once the step left is done: the person is at p,
                # so a 'next' now is p's own (Resync)
                self.entry["work"] = True
            if j > self.pos and move:
                self._move(j, why)

    def _wrong(self, check: str, j: int, r: Read, data: dict, out: list, kind: str, rule: str, move: bool = True,
               why: str = "check"):
        if self.agreed[(check, j)] or (check, j) in self.wrong_sent:
            self.stats[f"{kind}:drop_suppressed"] += 1
            return
        if self._vote((kind, j, "bad", rule), r):
            out.append(self._obs(r, kind, j, data))
            self.wrong_sent.add((check, j))
            self.stats[f"{kind}:emit_wrong_{rule}"] += 1
            if j == self.pos:
                self.pending = None
            if j > self.pos and move:
                self._move(j, why)

    # ------------------------------------------------------------------ API
    def feed(self, r: Read) -> list[Obs]:
        out: list[Obs] = []
        if r.kind not in READ_KINDS:
            raise ValueError(f"unknown read kind {r.kind!r}")
        self.stats[f"{r.kind}:reads"] += 1
        getattr(self, "_" + r.kind)(r, out)
        return out

    def _start(self, r: Read, out: list):
        if not self.started:
            self.started = True
            out.append(Obs(r.t, "step_start", self.p.steps[0].id, {}, r.t_cap, r.channel, r.conf))

    def provisional(self) -> bool:
        """Did a label read move p here from a step whose checks were still due, with nothing showing the person at
        p since (module docstring, Resync)?"""
        e = self.entry
        return self.resync != "never" and e["why"] == "label" and e["unsettled"] and not e["work"]

    def _from(self, check: str):
        """Under a provisional entry, the step it left if that step takes `check` (one of PROVISIONAL_CHECKS) and has
        not confirmed it."""
        f = self.entry.get("frm")
        if check in PROVISIONAL_CHECKS and self.provisional() and f is not None and self._has(f, check) and \
                (check, f) not in self.confirmed:
            return f
        return None

    def _next(self, r: Read, out: list):
        self.started = True
        if self.resync == "next" and self.provisional():
            self.stats["next:resync"] += 1
            self.entry = dict(why="resync", frm=None, unsettled=False, work=False)
            self.votes.clear()  # a fresh vote window, as if p were entered now
            self.agreed.clear()
            out.append(Obs(r.t, "step_start", self.p.steps[self.pos].id, {}, r.t_cap, r.channel, r.conf))
            return
        if self.pos + 1 >= self.n:
            self.stats["next:at_last_step"] += 1
            return
        left = self.pos if self.resync == "late" and self.provisional() else None
        self._move(self.pos + 1, "next")
        self.pending = left
        out.append(Obs(r.t, "step_start", self.p.steps[self.pos].id, {}, r.t_cap, r.channel, r.conf))

    def _late_resync(self, r: Read, out: list, q: int, hit: str, text: str):
        """k reads of the label-entered step q's own item (hit 'ok') or its lookalike ('wrong') since the 'next' that
        left it: the person was still at q, so that 'next' was q's own. p moves back to q and the verdict is q's."""
        self.stats[f"label:resync_{hit}"] += 1
        if not self._vote(("resync", q, hit), r):
            return
        self.stats["next:resync_late"] += 1
        self.pos, self.pending = q, None
        self.votes.clear()
        self.agreed.clear()
        self.entry = dict(why="resync", frm=None, unsettled=False, work=False)
        if hit == "ok":
            self.agreed[("object", q)] += 1
            out.append(self._obs(r, "object", q, {"label": self.E[q]}))
            self.confirmed.add(("object", q))
            self.stats["object:emit_ok"] += 1
        elif ("object", q) in self.wrong_sent:
            self.stats["object:drop_suppressed"] += 1
        else:
            out.append(self._obs(r, "object", q, {"label": text}))
            self.wrong_sent.add(("object", q))
            self.stats["object:emit_wrong_resync"] += 1

    def classify_label(self, text: str) -> tuple[str, int | None, str]:
        """(verdict, step index, rule) for a label string at the current position: verdict 'ok' | 'wrong' | 'drop'
        (module docstring, R1-R8)."""
        p, mj, m = self.pos, self.max_jump, self.matcher
        e_hit = {j for j in self.obj if match(text, self.E[j], self.L[j], m)}
        l_hit = {j for j in self.obj if self.L[j] and match(text, self.L[j], self.E[j], m)}
        if p in e_hit:
            return "ok", p, "R1"
        if p in l_hit:
            return "wrong", p, "R2"
        ahead = sorted(j for j in e_hit if p < j <= p + mj)
        if ahead:
            return "ok", ahead[0], "R3"
        if p - 1 in e_hit:
            if ("object", p - 1) in self.confirmed:
                return "drop", None, "completed"
            return "ok", p - 1, "R4"
        ahead = sorted(j for j in l_hit if p < j <= p + mj)
        if ahead:
            return "wrong", ahead[0], "R5"
        if p - 1 in l_hit and ("object", p - 1) not in self.confirmed:
            return "wrong", p - 1, "R6"
        if p in self.E and any(j > p + mj for j in e_hit):
            return "wrong", p, "R7"
        return "drop", None, ("completed" if any(j < p for j in e_hit) else "nonstep")

    def settled(self, i: int) -> bool:
        """Step i has no object, value, count or detail check still due (each confirmed or reported wrong)."""
        return all((c, i) in self.confirmed or (c, i) in self.wrong_sent for c in SETTLE_CHECKS if self._has(i, c))

    def may_pass(self, j: int) -> bool:
        """May a label read move the position from p to j > p under the hold setting (module docstring, Hold)?"""
        if self.hold == "never":
            return True  # evidence is emitted, the position does not move (_label)
        first = {"none": j, "skip": self.pos + 1, "strict": self.pos}[self.hold]
        return all(self.settled(i) for i in range(first, j))

    def _label(self, r: Read, out: list):
        text = str(r.payload.get("text", ""))
        verdict, j, rule = self.classify_label(text)
        q = self.pending
        # any read of q's item or lookalike decides the resync, unless it is p's own item (R1: the person at p); also
        # when that string is p's lookalike (R2) or a step ahead's item (R3), as in WL-1 GAPDH-F and WL-2 S2 (Resync)
        if q is not None and q == self.pos - 1 and q in self.E and rule != "R1":
            m = self.matcher
            hit = "ok" if match(text, self.E[q], self.L[q], m) else \
                "wrong" if self.L[q] and match(text, self.L[q], self.E[q], m) else None
            if hit:
                return self._late_resync(r, out, q, hit, text)
        if verdict != "drop" and j > self.pos and not self.may_pass(j):
            self.stats[f"label:held_{rule}"] += 1
            return
        move = self.hold != "never"
        if verdict == "drop":
            self.stats[f"label:drop_{rule}"] += 1
        elif verdict == "ok":
            self.stats[f"label:{rule}"] += 1
            self._agree("object", j, r, {"label": self.E[j]}, out, "object", move, why="label")
        else:
            self.stats[f"label:{rule}"] += 1
            self._wrong("object", j, r, {"label": text}, out, "object", rule, move, why="label")

    def _due(self, check: str, j: int, r: Read, steps: list) -> bool:
        """Is step j's own `check` still due, so that a reading on a `due` channel which does not agree with j is j's
        wrong reading even if it agrees with a later step (module docstring, Value and count reads)?"""
        return (self.due == "always" or (self.due == "tool" and r.channel == "tool")) and j in steps and \
            (check, j) not in self.confirmed

    def _numeric(self, r: Read, out: list, check: str, kind: str, data: dict, steps: list, agrees):
        """Values and counts (module docstring). steps: the steps whose check takes this reading; agrees(j) -> bool."""
        p, mj = self.pos, self.max_jump
        ok = [j for j in steps if agrees(j)]
        unconf = [j for j in ok if (check, j) not in self.confirmed]
        f = self._from(check)  # a provisional entry's unsettled step takes its own readings first (Resync)
        if f is not None and (f in unconf or not ok):
            return self._agree(check, f, r, data, out, kind) if f in unconf else \
                self._wrong(check, f, r, data, out, kind, "late")
        if p in unconf:
            return self._agree(check, p, r, data, out, kind)
        if p in ok:  # the confirmed current step's reading, still on show: it never confirms a later step
            self.stats[f"{kind}:drop_repeat"] += 1
            return
        ahead = [j for j in unconf if p < j <= p + mj]
        if ahead:
            if self._due(check, p, r, steps) and p - 1 not in unconf:
                return self._wrong(check, p, r, data, out, kind, "due")  # a later step's spec applied at p
            return self._agree(check, min(ahead), r, data, out, kind)
        if p - 1 in unconf:
            return self._agree(check, p - 1, r, data, out, kind)
        if any(p - 1 <= j <= p + mj for j in ok):
            self.stats[f"{kind}:drop_repeat"] += 1  # a confirmed nearby step's reading, still on show
            return
        if ok:  # agrees only with a step outside [p-1, p+max_jump]: wrong for p if p takes it (as R7), else dropped
            if p in steps:
                return self._wrong(check, p, r, data, out, kind, "far")
            self.stats[f"{kind}:drop_far"] += 1
            return
        if p in steps and (check, p) not in self.confirmed:
            return self._wrong(check, p, r, data, out, kind, "here")
        ahead = [j for j in steps if p < j <= p + mj and (check, j) not in self.confirmed]
        if ahead:  # p's reading is confirmed: a new wrong reading belongs to the next step that takes it
            return self._wrong(check, min(ahead), r, data, out, kind, "ahead")
        if p in steps:
            return self._wrong(check, p, r, data, out, kind, "here")
        if p - 1 in steps and (check, p - 1) not in self.confirmed:
            return self._wrong(check, p - 1, r, data, out, kind, "late")
        self.stats[f"{kind}:drop_nostep"] += 1

    def _show(self, kind: str, v: float, t: float) -> int:
        """Display history: add a reading of `kind` and return the id of the showing it belongs to. A reading
        continues the current showing when it shows the same number within settle_s of the last reading of that
        kind; otherwise a new showing starts (the display changed, or was out of view long enough to be set again)."""
        h = self.disp.get(kind)
        if h is None or h[1] != v or t - h[2] > self.settle_s:
            self._runs += 1
            h = self.disp[kind] = [self._runs, v, t]
        h[2] = t
        return h[0]

    def unchanged_since(self, j: int) -> bool:
        """Has the display of step j's value kind shown j's confirmed value without a change since j was confirmed?"""
        h = self.disp.get(self.p.steps[j].value["kind"])
        return h is not None and self.conf_run.get(j) == h[0]

    def _value(self, r: Read, out: list):
        kind, v = r.payload.get("kind"), float(r.payload["value"])
        st = self.p.steps
        steps = [j for j in range(self.n) if st[j].value and st[j].value["kind"] == kind]
        self._show(kind, v, r.t)
        p = self.pos

        def agrees(j):  # within tolerance, and not a confirmed earlier step whose display changed since (history)
            if abs(v - st[j].value["expected"]) > st[j].value["tol"]:
                return False
            if j < p and ("value", j) in self.confirmed and not self.unchanged_since(j):
                self.stats["value:new_setting"] += 1
                return False
            return True
        self._numeric(r, out, "value", "value", {"kind": kind, "value": v}, steps, agrees)

    def _count(self, r: Read, out: list):
        n, st = int(r.payload["n"]), self.p.steps
        steps = [j for j in range(self.n) if st[j].count]
        self._numeric(r, out, "count", "count", {"n": n}, steps, lambda j: st[j].count["expected"] == n)

    def plate_map(self, j: int) -> list[int]:
        """Step j's plate map: well indices in dispense order (`wells.map`, else 0..n-1)."""
        w = self.p.steps[j].wells or {}
        return [int(x) for x in w["map"]] if w.get("map") is not None else list(range(int(w.get("n", 0))))

    def _well_step(self):
        p = self.pos
        f = self._from("wells")
        if f is not None and not self._has(p, "wells"):
            return f  # a provisional entry: the unsettled step it left takes its own dispenses first (Resync)
        j = p if self._has(p, "wells") else self._ahead("wells", unconfirmed=False)
        if j is None and self._has(p - 1, "wells"):
            j = p - 1
        return j

    def expected_well(self) -> tuple[str, int] | None:
        """(step id, well) the plate-map cue shows now: the attributed wells step at its dispense counter."""
        j = self._well_step()
        if j is None:
            return None
        pm, c = self.plate_map(j), self.well_next.get(j, 0)
        return (self.p.steps[j].id, pm[c]) if c < len(pm) else None

    def _well(self, r: Read, out: list):
        j = self._well_step()
        if j is None:
            self.stats["well:drop_nostep"] += 1
            return
        w = int(r.payload["well"])
        if not self._vote(("well", j, w), r):
            return
        pm, c = self.plate_map(j), self.well_next.get(j, 0)
        if c >= len(pm):
            self.stats["well:drop_map_done"] += 1
            return
        q = pm.index(w, c) if w in pm[c:] else None  # the dispense's place in the map, at or after the counter
        last = self.well_last.get(j)
        if q is not None and q - c > WELL_MAX_SKIP and last is not None and 0 < q - last <= WELL_MAX_SKIP + 1:
            c = q  # two dispenses in a row agree on a place far ahead: the camera missed the ones between (Well reads)
            self.stats["well:jump_confirmed"] += 1
        data = {"well": w, "expected": pm[c]}
        if q is not None and q - c <= WELL_MAX_SKIP:  # near: resync to just after it (dispenses between not seen)
            self.well_next[j] = q + 1
        elif q is not None:  # far ahead and unconfirmed: taken as place c's dispense into a wrong well
            self.well_next[j] = c + 1
            self.stats["well:far_unconfirmed"] += 1
        else:
            self.stats["well:behind"] += 1  # behind the counter: the counter stays
        self.well_last[j] = q
        out.append(self._obs(r, "well", j, data))
        self.confirmed.add(("wells", j))
        if j == self.pos:
            self.pending = None
        self.stats[f"well:emit_{'ok' if w == pm[c] else 'wrong'}"] += 1
        if j > self.pos:
            self._move(j, "check")
        if j == self.pos and w == pm[c]:
            self.entry["work"] = True

    def _detail_step(self, what: str | None = None):
        p = self.pos
        if what is not None:
            cands = [j for j in range(max(p - 1, 0), min(p + self.max_jump, self.n - 1) + 1)
                     if self._has(j, "detail") and self.p.steps[j].detail.get("what") == what]
            if cands:
                # unconfirmed first (as the no-'what' path and detail_question()), then p, the nearest, ahead first
                return min(cands, key=lambda j: (("detail", j) in self.confirmed, abs(j - p), j < p))
            if any(self._has(j, "detail") and self.p.steps[j].detail.get("what") == what for j in range(self.n)):
                return None  # it answers a step out of reach: not another step's answer
        if self._has(p, "detail") and ("detail", p) not in self.confirmed:
            return p
        j = self._ahead("detail")
        if j is None and self._has(p - 1, "detail") and ("detail", p - 1) not in self.confirmed:
            j = p - 1
        if j is None and self._has(p, "detail"):
            j = p
        return j

    def _reported_bad(self, j: int):
        """A bad detail answer emitted for step j: its detail check is settled (reported wrong; settled())."""
        self.wrong_sent.add(("detail", j))

    def detail_question(self) -> dict | None:
        """The detail check the glasses should ask the VLM about now, {step, what}: the step a detail answer read now
        would be attributed to (module docstring, Detail reads). None if no step in reach has a detail check."""
        j = self._detail_step()
        return None if j is None else {"step": self.p.steps[j].id, "what": self.p.steps[j].detail.get("what")}

    def _detail(self, r: Read, out: list):
        what = r.payload.get("what")
        j = self._detail_step(None if what is None else str(what))
        if j is None:
            self.stats["detail:drop_nostep" if what is None else "detail:drop_what"] += 1
            return
        ok = bool(r.payload["ok"])
        if self._vote(("detail", j, ok), r):
            out.append(self._obs(r, "detail", j, {"ok": ok}))
            if ok:
                self.confirmed.add(("detail", j))
            else:
                self._reported_bad(j)
            self.stats[f"detail:emit_{'ok' if ok else 'bad'}"] += 1
            if j == self.pos:
                self.pending = None
            if j > self.pos:
                self._move(j, "check")
            if ok and j == self.pos:
                self.entry["work"] = True

    def _zone_breach(self, r: Read, out: list):
        p = self.pos
        cands = [j for j in range(max(p - 1, 0), min(p + self.max_jump, self.n - 1) + 1) if self._has(j, "zone")]
        if not cands:
            self.stats["zone_breach:drop_nostep"] += 1
            return
        j = min(cands, key=lambda j: (abs(j - p), j < p))  # p itself, then the nearest, ahead before behind
        if self._vote(("zone", j, r.t), r):
            out.append(self._obs(r, "zone_breach", j, {}))
            self.stats["zone_breach:emit"] += 1

