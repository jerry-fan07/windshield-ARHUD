"""Untagged simulator readings for live mode (rule P4b, cycles/c003/rule-review/P4.md; critique #2).

convert() turns the oracle Obs list that Perception(...).observe(tr) returns (called read-only, exactly as
run.run_once calls it) into the untagged Reads a live camera, display reader, tool link or microphone would return,
for assistant/live/attribute.py. It never reads an Obs's step: a reading's string comes from its own data, and where
the simulator wrote a sentinel, from the trace (the world model: what was really in front of the camera at the time
the frame was captured). A test replaces every work and voice Obs's step with a bogus id and checks that the Reads do
not change.

  - The step id is dropped (Read has no step field).
  - 'NEIGHBOUR ITEM' (perception.py, association error) becomes the real label of the neighbouring step's item: the
    nearest step with an object before or after the step under way, one of the two drawn at random. With no such
    step (AM-1 and AM-2 have one object step each), the step's declared lookalike stands in as the item next to it.
  - 'MISREAD' (a confirmed misread of the label in hand) becomes a one-edit variant of that label drawn from the
    bench's measured confusion classes (CONFUSIONS); if the label has no confusable character, one character is
    deleted (ASSUMED fallback: the bench lines report changed-length misreads but not which character). The
    declared lookalike is never used as a misread: an OCR confusion does not turn 'GAPDH-R' into 'GAPDH-F'.
  - A voice step_start becomes an untagged 'next'; the one at the trace's first step start becomes 'start' (the person
    opens the procedure at step 0, so it moves nothing).
  - step_seen (a recogniser's own claim of a step, not a work reading) is returned apart, for the engine directly.
  - Camera readings that perception.py emits only after its k-of-n frame vote (label text, 2D code, display digits on
    channel 'text', tip-over-well) become k_confirm agreeing frame reads at the reading's time, so the attributor's
    own vote passes exactly when the simulator's did. Event readings (tool, count, detail, zone) stay single reads;
    the attributor counts each as a full vote (assistant/live/attribute.py EVENT_CHANNELS).
  - Background reads: at bg_read_per_min[setting] (assistant/sim/model.yaml bg_read_per_min, ASSUMED; rule P4b 3,
    moved there at the cycle-4 P4b 6 switch; data/live-attribution.yaml#live-bg-read-rate is no longer read), uniform
    over the run, each the expected label of a procedure step other than the one under way at that moment (steps not
    yet done and steps omitted in the run included), drawn uniformly from those labels, timed on perception's 'fast'
    latency path, and read as k_confirm frames on channel 'text' (the glasses cannot tell a background read from a
    work read, and assistant/modality.py treats it as the text channel it came on). Only a design with a text channel
    reads labels. Two consequences of this model:
      * the pool excludes the current step's own label (rule P4b 2's wording), so the right item still in view while
        a wrong one is in hand, which would agree with the step and suppress its wrong_object verdict, is not
        modelled: live wrong_object recall is an upper bound in this respect. bg_include_current=True adds the
        current step's label to the pool (live_run reports it as one unscored sensitivity point, bg_include_current);
      * the rate is per setting, not per labelled item: in a procedure with one labelled step (AM-1 install, AM-2
        fastener_pick) every background read is that step's correct label, so its whole rate lands on one step.
  - Residue (not attributed, documented): a well read's 'expected' (the plate-map index the cue shows) and a detail
    read's 'ok' are computed by perception.py from the true step (trace s.wells, s.detail_ok) and passed through
    unchanged. The glasses would derive the expected well from the attributed step's plate map and their own dispense
    counter (a missed dispense read desyncs it), and would ask the VLM about the attributed step. test_d's leak test
    replaces only Obs.step, so it does not catch this. Both designs set well_alerts false, so today it only feeds the
    wells_ok gate.
  - Voice false accepts (stretch): extra untagged 'next' reads at false_accept_per_hour, uniform over the run, at
    the voice latency, on channel 'voice'. Only a design with a voice channel.
The background, false-accept and substitution streams each use their own generator seeded from (seed, procedure id,
run index, stream name), so the oracle generator's sequence is untouched and a sweep uses common random numbers. Each
stream's event count is the inverse Poisson CDF of one uniform (perception.poisson_quantile) and each event's draws
follow in a fixed order, so the events at a lower rate are the first events at a higher rate (nested).
"""
from __future__ import annotations

import zlib

import numpy as np

from ..events import Obs
from ..live.attribute import Read
from ..procedure import Procedure
from .perception import VOICE_LATENCY_S, poisson_quantile
from .trace import Trace

NEIGHBOUR, MISREAD = "NEIGHBOUR ITEM", "MISREAD"
SENTINELS = (NEIGHBOUR, MISREAD)
FRAME_CHANNELS = {"text", "barcode", "well"}  # readings perception.py emits after a k-of-n frame vote
# One-character OCR substitutions measured by the bench, source -> read, in the measured direction only: Tesseract
# confusions at cap height >= 16 px (bench/README.md, the six 'confusions at h >= 16 px' lines for sans and mono lot, pn
# and conf strings: 0->O/Q/9, O->0, I->1/T, 1->L/I, l->I/1/U, 5->S/3/9, T->I/W, Q->9, 3->8/2, 8->6/5/S, J->I, Z->2,
# 9->O, 7->/, 6->0, /->7, - ->5/2) and the label bench's 'q' read as 'g', 'S1' read as 'Sl' (1->l) and 'S2' read as
# 'SZ' (2->Z) (bench/LOOKALIKE.md finding 3). Drawn uniformly, not by count.
CONFUSIONS = {
    "0": "OQ9", "O": "0", "I": "1T", "1": "LIl", "l": "I1U", "5": "S39", "T": "IW", "Q": "9", "3": "82",
    "8": "65S", "J": "I", "Z": "2", "2": "Z", "9": "O", "7": "/", "6": "0", "/": "7", "-": "52", "q": "g",
}


def stream_rng(seed: int, proc_id: str, run: int, stream: str) -> np.random.Generator:
    """The generator of one side stream: seeded from (seed, procedure, run index, stream name), nothing else."""
    return np.random.default_rng([int(seed), zlib.crc32(proc_id.encode()), int(run), zlib.crc32(stream.encode())])


def step_at(tr: Trace, t: float):
    """The trace step under way at time t (the last one started at or before t)."""
    cur = None
    for s in tr.steps:
        if s.start <= t:
            cur = s
        else:
            break
    return cur


def neighbour_label(proc: Procedure, step_id: str, rng: np.random.Generator) -> str | None:
    i = proc.index(step_id)
    obj = [j for j, s in enumerate(proc.steps) if s.object and s.object.get("label")]
    before = [j for j in obj if j < i]
    after = [j for j in obj if j > i]
    cands = ([before[-1]] if before else []) + ([after[0]] if after else [])
    if not cands:
        return (proc.steps[i].object or {}).get("lookalike")
    j = cands[int(rng.integers(len(cands)))] if len(cands) > 1 else cands[0]
    return str(proc.steps[j].object["label"])


def misread(shown: str, rng: np.random.Generator) -> str:
    """A one-edit OCR variant of `shown` (module docstring)."""
    opts = [(i, c) for i, ch in enumerate(shown) for c in CONFUSIONS.get(ch, "")]
    if opts:
        i, c = opts[int(rng.integers(len(opts)))]
        return shown[:i] + c + shown[i + 1:]
    i = int(rng.integers(len(shown))) if shown else 0
    return shown[:i] + shown[i + 1:]


def convert(obs: list[Obs], tr: Trace, proc: Procedure, perc, *, seed: int, run: int, bg_per_min: dict | float = 0.0,
            false_accept_per_hour: float = 0.0, k: int | None = None,
            bg_include_current: bool = False) -> tuple[list[Read], list[Obs]]:
    """(reads for the attributor in time order, step_seen Obs for the engine). `perc` is the Perception that produced
    `obs` (its channels, latency model and k_confirm are read; its generator is not used)."""
    k = int(k if k is not None else perc.k)
    sub = stream_rng(seed, proc.id, run, "subst")
    reads: list[Read] = []
    direct: list[Obs] = []
    t0 = tr.steps[0].start if tr.steps else 0.0
    for o in obs:
        if o.kind == "step_seen":
            direct.append(o)
            continue
        if o.kind == "step_start":
            first = o.t_cap is not None and o.t_cap <= t0 + 1e-9
            reads.append(Read(o.t, "start" if first else "next", {}, o.channel, o.t_cap, o.conf))
            continue
        if o.kind == "object":
            text = o.data.get("label")
            if text in SENTINELS:
                s = step_at(tr, o.t_cap if o.t_cap is not None else o.t)
                st = proc.step(s.id) if s is not None else None
                if st is None or not st.object:
                    continue
                text = neighbour_label(proc, s.id, sub) if text == NEIGHBOUR else misread(s.object_label or "", sub)
                if not text:
                    continue
            kind, payload = "label", {"text": text}
        elif o.kind == "value":
            kind, payload = "value", {"kind": o.data["kind"], "value": float(o.data["value"])}
        elif o.kind == "well":
            kind, payload = "well", {"well": int(o.data["well"]), "expected": int(o.data["expected"])}
        elif o.kind == "count":
            kind, payload = "count", {"n": int(o.data["n"])}
        elif o.kind == "detail":
            kind, payload = "detail", {"ok": bool(o.data["ok"])}
        elif o.kind == "zone_breach":
            kind, payload = "zone_breach", {}
        else:
            raise ValueError(f"unknown Obs kind {o.kind!r}")
        n = k if o.channel in FRAME_CHANNELS else 1
        reads.extend(Read(o.t, kind, dict(payload), o.channel, o.t_cap, o.conf) for _ in range(n))
    reads += background_reads(tr, proc, perc, seed=seed, run=run, bg_per_min=bg_per_min, k=k,
                              include_current=bg_include_current)
    reads += false_accepts(tr, proc, perc, seed=seed, run=run, per_hour=false_accept_per_hour)
    reads.sort(key=lambda r: r.t)  # stable: the frames of one reading stay together
    return reads, direct


def rate_for(bg_per_min: dict | float, setting: str) -> float:
    return float(bg_per_min.get(setting, 0.0)) if isinstance(bg_per_min, dict) else float(bg_per_min)


def background_reads(tr: Trace, proc: Procedure, perc, *, seed: int, run: int, bg_per_min, k: int,
                     include_current: bool = False) -> list[Read]:
    """Confirmed reads of other steps' labels in view (module docstring); include_current adds the current step's own
    label to the pool (sensitivity only)."""
    rate = rate_for(bg_per_min, proc.setting)
    if "text" not in perc.ch or not tr.steps:
        return []
    rng = stream_rng(seed, proc.id, run, "background")
    n = poisson_quantile(float(rng.random()), rate * tr.duration / 60)
    labelled = [s for s in proc.steps if s.object and s.object.get("label")]
    out = []
    for _ in range(n):
        tc = float(rng.uniform(0, tr.duration))
        j = float(rng.random())
        lat = perc._lat("fast", rng)
        cur = step_at(tr, tc)
        pool = [s for s in labelled if include_current or cur is None or s.id != cur.id]
        if not pool:
            continue
        text = str(pool[min(int(j * len(pool)), len(pool) - 1)].object["label"])
        out.extend(Read(tc + lat, "label", {"text": text}, "text", tc) for _ in range(k))
    return out


def false_accepts(tr: Trace, proc: Procedure, perc, *, seed: int, run: int, per_hour: float) -> list[Read]:
    """Spurious voice 'next' reads (module docstring)."""
    if "voice" not in perc.ch or not tr.steps:
        return []
    rng = stream_rng(seed, proc.id, run, "voice-false-accept")
    n = poisson_quantile(float(rng.random()), float(per_hour) * tr.duration / 3600)
    out = []
    for _ in range(n):
        tc = float(rng.uniform(0, tr.duration))
        out.append(Read(tc + VOICE_LATENCY_S, "next", {}, "voice", tc))
    return out
