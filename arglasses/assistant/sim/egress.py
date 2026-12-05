"""Egress-off report (unscored; cycles/c003/rule-review/P6.md, rules 2 and 3).

    python3 -m assistant.sim.egress --runs 100        # both tiers, seed 7 -> out_dir()/egress_off.json
    python3 -m assistant.sim.egress --runs 100 --also-offsite voice   # adds a labelled what-if run (not rule 2)

What a design loses if nothing may leave the site. A tier's off-site channels are:
  - the channels the simulator routes on the vlm latency path (sim/perception.py: count and detail always, step when
    its `path` is vlm, the default), when any `latency.vlm.*` leaf has "cloud" in its key or cites a
    data/software-platforms.yaml cloud-API record (anthropic-claude-*, google-gemini-*, openai-*) in its src;
  - voice, when an `audio.*` leaf cites such a record in its src.
The report reruns each tier on an in-memory copy of its params with the off-site channels removed from
`ai.channels`, through simulate(write=False, params=...) only, and gives recall, caught_before_commit, protected,
fa_per_hour and asks_per_hour beside the as-designed values (same runs and seed; removing a channel removes its draws,
so the two runs do not share random numbers draw for draw). Both runs use simulate's default step tag, run.STEP_TAG
("live" since the cycle-4 P4b 6 switch, the scored mode), at model.yaml's bg_read_per_min; the report records it as
step_tag.

Rule 2 reads only latency.vlm.* and audio.* leaves, so a channel those leaves do not mark counts as on-site whatever
the design text says. Each tier's on_site_assumptions lists what that rests on (for example a voice channel whose speech
recogniser no audio.* leaf names). --also-offsite CH[,CH] adds a what_if run with those channels removed as well,
for a reader who wants the cost if an assumption fails; it is labelled and is not the rule-2 egress_off value.

Rule 3 (enforced by assistant/tests/test_egress_off.py): in each design `ai.offline_capable` must equal "the off-site
set is empty". Nothing in calc/ or eval/ reads egress_off.json: it changes no score.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys

from calc.params import ROOT, Params, _walk, load_params, out_dir

from .perception import _v
from .run import STEP_TAG, simulate

# A citation of a cloud-API record of data/software-platforms.yaml (P6.md rule 2). Matched anywhere in a leaf's src.
CLOUD_RECORD = re.compile(r"data/software-platforms\.yaml#((?:anthropic-claude|google-gemini|openai)-[\w+-]*)")
# A citation of any data/software-platforms.yaml record (cloud or on-site), to tell a named engine from an unnamed one.
PLATFORM_RECORD = re.compile(r"data/software-platforms\.yaml#([\w+-]+)")
# Channels whose observations sim/perception.py times with the vlm latency path (_lat("vlm")): count and detail
# always; step when ai.channels.step.path is "vlm" (perception's default when the design gives no path).
VLM_ALWAYS = ("count", "detail")
KEYS = ("recall", "caught_before_commit", "protected", "fa_per_hour", "asks_per_hour")
SRC = ("cycles/c003/rule-review/P6.md rule 2 (egress-off report, unscored) and rule 3 (ai.offline_capable == off-site "
       "set empty, enforced by assistant/tests/test_egress_off.py). Nothing in calc/ or eval/ reads this file.")


def cloud_citations(src) -> list[str]:
    """Cloud-API record ids of data/software-platforms.yaml cited in a src string."""
    return CLOUD_RECORD.findall(str(src or ""))


def _src_text(path: str, leaf) -> str:
    """The text a leaf cites. A {v, src} dict with any extra key is not a leaf to calc.params._walk: it walks the
    children, so the citation lands in the value of a `<name>.src` leaf whose own src is None (the vlm path still sums
    `<name>.v`). That text counts too, so an extra key cannot hide a cloud citation."""
    parts = [leaf.src]
    if path.rsplit(".", 1)[-1] == "src" and isinstance(leaf.v, str):
        parts.append(leaf.v)
    return " ".join(str(p) for p in parts if p)


def _channels(params: Params) -> dict:
    return params.raw.get("ai", {}).get("channels", {}) or {}


def vlm_channels(params: Params) -> list[str]:
    """The design's channels the simulator times on the vlm latency path."""
    ch = _channels(params)
    out = [k for k in VLM_ALWAYS if k in ch]
    step = ch.get("step")
    if step is not None and _v((step if isinstance(step, dict) else {}).get("path", "vlm")) == "vlm":
        out.append("step")
    return sorted(out)


def offsite(params: Params) -> dict:
    """{channels: sorted off-site channels, evidence: [{leaf, why}]} by P6.md rule 2."""
    evidence = []
    vlm_off = False
    for path, leaf in sorted(params.subtree("latency.vlm").items()):
        why = []
        if "cloud" in path.lower():
            why.append("key contains 'cloud'")
        why += [f"src cites data/software-platforms.yaml#{r}" for r in cloud_citations(_src_text(path, leaf))]
        if why:
            vlm_off = True
            evidence.append(dict(leaf=f"latency.vlm.{path}", why=why))
    voice_off = False
    for path, leaf in sorted(params.subtree("audio").items()):
        cites = cloud_citations(_src_text(path, leaf))
        if cites:
            voice_off = True
            evidence.append(dict(leaf=f"audio.{path}", why=[f"src cites data/software-platforms.yaml#{r}" for r in cites]))
    chans = set(vlm_channels(params)) if vlm_off else set()
    if voice_off and "voice" in _channels(params):
        chans.add("voice")
    return dict(channels=sorted(chans), evidence=evidence)


def on_site_assumptions(params: Params, off: dict | None = None) -> list[str]:
    """What the on-site status of the remaining channels rests on. Rule 2 cannot see these; the report states them."""
    off = off if off is not None else offsite(params)
    chans = _channels(params)
    rest = sorted(set(chans) - set(off["channels"]))
    out = []
    if rest:
        out.append(f"{', '.join(rest)} count as on-site: P6.md rule 2 marks a channel off-site only from latency.vlm.* "
                   "keys and srcs and audio.* srcs, whatever the design text says")
    if "voice" in chans and "voice" not in off["channels"]:
        named = sorted({r for path, leaf in params.subtree("audio").items()
                        for r in PLATFORM_RECORD.findall(_src_text(path, leaf))})
        out.append(f"voice is on-site: its audio.* leaves cite {', '.join(named)}" if named else
                   "voice counts as on-site because no audio.* leaf names its speech recogniser by a "
                   "data/software-platforms.yaml record; if the recogniser is a cloud service, voice is off-site too "
                   "(--also-offsite voice gives that case)")
    return out


def offline_flag_check(params: Params) -> tuple[bool, str]:
    """P6.md rule 3: (ok, message). ok is True when ai.offline_capable == (the off-site set is empty)."""
    declared = bool(params.get("ai.offline_capable", False))
    off = offsite(params)
    ok = declared == (not off["channels"])
    msg = (f"{params.tier}: ai.offline_capable is {declared}; off-site channels {off['channels'] or 'none'}"
           + ("" if ok else " -> inconsistent (P6.md rule 3)"))
    return ok, msg


def without(params: Params, channels) -> Params:
    """An in-memory copy of params with these ai.channels removed (the design file is not touched)."""
    raw = copy.deepcopy(params.raw)
    ch = (raw.get("ai") or {}).get("channels") or {}
    for k in channels:
        ch.pop(k, None)
    leaves = {}
    _walk(raw, "", leaves)
    return Params(params.tier, raw, leaves)


def _pick(summary: dict) -> dict:
    return {k: summary.get(k) for k in KEYS}


def _delta(after: dict, before: dict) -> dict:
    return {k: (round(after[k] - before[k], 3) if None not in (after[k], before[k]) else None) for k in KEYS}


def tier_report(tier: str, runs: int, seed: int, params: Params | None = None, also_offsite=()) -> dict:
    """As-designed and egress-off values for one tier. Calls only simulate(write=False, params=<in-memory copy>).
    also_offsite: channels to remove as well in a separate, labelled what_if run (not rule 2)."""
    params = params if params is not None else load_params(tier)
    off = offsite(params)
    ok, msg = offline_flag_check(params)
    designed = _pick(simulate(tier, runs, seed, write=False, params=without(params, []))["summary"])
    egress = _pick(simulate(tier, runs, seed, write=False, params=without(params, off["channels"]))["summary"])
    out = dict(offline_capable=bool(params.get("ai.offline_capable", False)), off_site_channels=off["channels"],
               evidence=off["evidence"], on_site_assumptions=on_site_assumptions(params, off), consistent=ok, check=msg,
               as_designed=designed, egress_off=egress, delta=_delta(egress, designed))
    extra = sorted(set(also_offsite) & set(_channels(params)) - set(off["channels"]))
    if extra:
        removed = sorted(set(off["channels"]) | set(extra))
        vals = _pick(simulate(tier, runs, seed, write=False, params=without(params, removed))["summary"])
        out["what_if"] = dict(note="not P6.md rule 2: these channels are also treated as off-site at the caller's "
                                   "request (--also-offsite)", also_offsite=extra, channels_removed=removed,
                              values=vals, delta=_delta(vals, designed))
    return out


def report(tiers=("lofi", "hifi"), runs: int = 100, seed: int = 7, also_offsite=()) -> dict:
    out = dict(rule=SRC, runs=runs, seed=seed, step_tag=STEP_TAG, keys=list(KEYS))
    if also_offsite:
        out["also_offsite"] = sorted(also_offsite)
    for t in tiers:
        if (ROOT / "designs" / t / "params.yaml").exists():
            out[t] = tier_report(t, runs, seed, also_offsite=also_offsite)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tier", choices=["lofi", "hifi", "both"], default="both")
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--also-offsite", default="", metavar="CH[,CH]",
                    help="channels to remove as well in a labelled what_if run (not rule 2), e.g. voice")
    a = ap.parse_args(argv)
    also = tuple(c.strip() for c in a.also_offsite.split(",") if c.strip())
    rep = report(["lofi", "hifi"] if a.tier == "both" else [a.tier], a.runs, a.seed, also)
    f = out_dir() / "egress_off.json"
    f.write_text(json.dumps(rep, indent=1) + "\n")
    bad = 0
    for t in ("lofi", "hifi"):
        if t in rep:
            r = rep[t]
            bad += not r["consistent"]
            print(r["check"])
            print(f"  as designed {r['as_designed']}\n  egress off  {r['egress_off']}")
            if "what_if" in r:
                print(f"  what if {r['what_if']['channels_removed']} off-site: {r['what_if']['values']}")
    print(f"wrote {f}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
