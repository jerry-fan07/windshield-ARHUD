"""P11 grading hygiene (cycles/c003/rule-review/P11.md): (a) exact read sets, (b) the connected-tool predicate.

(a) The read sets in calc/metrics.py READS and assistant/sim/reads.py SIM_READS are checked against the code both ways.
Params and the ai.channels, ai.policy and connected_tools dicts are wrapped in recording proxies; compute_all, each
metric function and one fixed-seed episode of every procedure run for both tiers. A path read but not declared fails, and
so does a declared path read in neither tier. Fixture designs: the two current designs, plus HiFi with an entry range on
connected_tools[0] and no ref_id on connected_tools[1], so the optional range.<kind> and name reads are exercised.
"""
from __future__ import annotations

import copy
import re

import numpy as np
import pytest

from calc import metrics as M
from calc import sources
from calc.params import BomLine, Params, _is_leaf_dict, _walk, load_bom, load_params, load_requirements

REF = load_requirements()["reference"]
URL = "https://www.vendor-docs.org/datasheet.pdf"


# ------------------------------------------------------------------------------------------------- recording proxies

class Rec:
    def __init__(self):
        self.reads: set[str] = set()


def _wrap(val, path, rec):
    if isinstance(val, dict) and not _is_leaf_dict(val):
        return RecDict(val, path, rec)
    if isinstance(val, list) and val and all(isinstance(x, dict) for x in val):
        return RecList(val, path, rec)
    return None


class RecDict(dict):
    """A dict whose item reads are recorded as dotted params paths. A read that returns a container (a dict that is not a
    {v, src} leaf, or a list of dicts) is not recorded; the container comes back wrapped. items() / iteration copy, they
    do not read a value, and are not recorded."""

    def __init__(self, d, path, rec):
        super().__init__(d)
        self._path, self._rec = path, rec

    def _child(self, k):
        return f"{self._path}.{k}" if self._path else str(k)

    def __getitem__(self, k):
        v = dict.__getitem__(self, k)
        w = _wrap(v, self._child(k), self._rec)
        if w is None:
            self._rec.reads.add(self._child(k))
            return v
        return w

    def get(self, k, default=None):
        if k in self:
            return self[k]
        if isinstance(default, dict):  # a missing container read with a dict default: record what is read from it
            return RecDict(default, self._child(k), self._rec)
        self._rec.reads.add(self._child(k))
        return default


class RecList(list):
    def __init__(self, items, path, rec):
        super().__init__(items)
        self._path, self._rec = path, rec

    def _w(self, i, x):
        return RecDict(x, f"{self._path}[{i}]", self._rec) if isinstance(x, dict) else x

    def __iter__(self):
        for i, x in enumerate(list.__iter__(self)):
            yield self._w(i, x)

    def __getitem__(self, i):
        return self._w(i, list.__getitem__(self, i))


class RecParams(Params):
    def __init__(self, p: Params, rec: Rec):
        super().__init__(p.tier, RecDict(p.raw, "", rec), p.leaves)
        self._rec = rec

    def get(self, path, default=None):
        self._rec.reads.add(path)
        return super().get(path, default)

    def has(self, path):
        self._rec.reads.add(path)
        return super().has(path)

    def subtree(self, prefix):
        self._rec.reads.add(prefix.rstrip(".") + ".*")
        return super().subtree(prefix)


class RecPolicy:
    def __init__(self, pol, rec):
        object.__setattr__(self, "_pol", pol)
        object.__setattr__(self, "_rec", rec)

    def __getattr__(self, k):
        self._rec.reads.add(f"ai.policy.{k}")
        return getattr(self._pol, k)


# ------------------------------------------------------------------------------------------------- fixtures

def _params(tier, raw) -> Params:
    leaves = {}
    _walk(raw, "", leaves)
    return Params(tier, raw, leaves)


def _hifi_patched() -> Params:
    raw = copy.deepcopy(load_params("hifi").raw)
    tools = raw.setdefault("connected_tools", [])
    assert len(tools) >= 2, "the fixture needs two HiFi connected_tools entries"
    k0 = (M._v(tools[0].get("kinds")) or ["torque_ftlb"])[0]
    tools[0]["range"] = {k0: {"v": [20, 100], "src": URL}}
    tools[1].pop("ref_id", None)
    return _params("hifi", raw)


FIXTURES = {
    "lofi": lambda: (load_params("lofi"), load_bom("lofi")),
    "hifi": lambda: (load_params("hifi"), load_bom("hifi")),
    "hifi-patched": lambda: (_hifi_patched(), load_bom("hifi")),
}


def _pattern(decl_path: str) -> re.Pattern:
    s = re.escape(decl_path).replace(r"\[\*\]", r"\[\d+\]").replace("<kind>", r"[^.\[\]]+")
    return re.compile(f"^{s}$")


def _declared(p, decl) -> set[str]:
    return {path for path, _ in M.expand(p, decl)}


def _container(read: str, decl) -> bool:
    """A read of a container (ai, ai.channels, connected_tools...) is structural, not a leaf read."""
    return any(d.startswith(read + ".") or d.startswith(read + "[") for d, _, _ in decl)


def _undeclared(reads, p, decl) -> set[str]:
    have = _declared(p, decl)
    return {r for r in reads if r not in have and not _container(r, decl)}


def _calc_reads(p, bom):
    """name -> reads, one recorder per metric function; plus compute_all's reads as a whole."""
    per = {}
    for name, f in M.METRICS.items():
        rec = Rec()
        f(RecParams(p, rec), bom, REF)
        per[name] = rec.reads
    rec = Rec()
    M.compute_all(RecParams(p, rec), bom, REF)
    return per, rec.reads


@pytest.fixture
def sim_recording(monkeypatch):
    """Patch the simulator so Perception.ch and the engine's Policy record their reads into the current recorder."""
    from assistant.sim import perception as P
    from assistant.sim import run as R
    box = {}
    orig_init, orig_pf = P.Perception.__init__, R.policy_for

    def init(self, *a, **k):
        orig_init(self, *a, **k)
        self.ch = RecDict(self.ch, "ai.channels", box["rec"])

    monkeypatch.setattr(P.Perception, "__init__", init)
    monkeypatch.setattr(R, "policy_for", lambda params: RecPolicy(orig_pf(params), box["rec"]))
    return box


def _modes(proc) -> dict:
    """step id -> the error modes the procedure lists for it, in file order."""
    out: dict = {}
    for e in proc.errors:
        out.setdefault(e.step, []).append(e)
    return out


def _episode(box, p, seed_rng, procs, episode: int = 0):
    """One fixed-seed run of every procedure with one error mode injected per step: episode k injects each step's
    mode k mod (modes of that step), so max_modes() episodes inject every listed mode at least once."""
    from assistant.sim import perception as P
    from assistant.sim import run as R
    rec = Rec()
    box["rec"] = rec
    rp = RecParams(p, rec)
    for proc in procs:
        inject = [ms[episode % len(ms)] for ms in _modes(proc).values()]
        R.run_once(proc, rp, REF, seed_rng, inject)
    P.step_delay(rp)  # simulate() reads these once more for its output
    P.tool_ranges(rp)
    return rec.reads


# ------------------------------------------------------------------------------------------------- (a) both directions

def test_calc_read_sets_both_ways():
    seen: dict[str, set] = {name: set() for name in M.METRICS}
    for fx, make in FIXTURES.items():
        p, bom = make()
        per, whole = _calc_reads(p, bom)
        for name, reads in per.items():
            bad = _undeclared(reads, p, M.READS[name])
            assert not bad, f"{fx} {name}: read but not declared in calc/metrics.py READS: {sorted(bad)}"
            seen[name] |= reads
        alld = [d for decl in M.READS.values() for d in decl]
        assert not _undeclared(whole, p, alld), f"{fx} compute_all reads an undeclared path"
    for name, decl in M.READS.items():
        for path, _, _ in decl:
            pat = _pattern(path)
            assert any(pat.match(r) for r in seen[name]), \
                f"{name}: {path} is declared in READS but read in neither tier"


def test_sim_read_set_both_ways(sim_recording):
    from assistant.procedure import load_all
    from assistant.sim.reads import SIM_READS
    procs = load_all()
    fixtures = {fx: make()[0] for fx, make in FIXTURES.items()}
    rngs = {fx: np.random.default_rng(7) for fx in fixtures}
    seen: set[str] = set()
    pats = [(path, _pattern(path)) for path, _, _ in SIM_READS]

    def unread():
        return [path for path, pat in pats if not any(pat.match(r) for r in seen)]

    # fixed-seed episodes of every procedure per fixture, each injecting one error mode per step, rotating so that
    # every listed mode is injected at least once (max_modes episodes); ai.channels.count.fp is read only after a
    # missed count detection (about 0.15 per count step, 4 count steps), so further episodes of the same stream run, at
    # most 20, only until every declared path has been read once
    n_modes = max(len(ms) for proc in procs for ms in _modes(proc).values())
    assert n_modes >= 2  # the scored set lists steps with two modes (AM-1 torque_seat, WL-4 ph, ...)
    for episode in range(20):
        for fx, p in fixtures.items():
            reads = _episode(sim_recording, p, rngs[fx], procs, episode)
            bad = _undeclared(reads, p, SIM_READS)
            assert not bad, f"{fx} episode {episode}: the simulator reads undeclared paths: {sorted(bad)}"
            seen |= reads
        if episode + 1 >= n_modes and not unread():
            break
    assert not unread(), f"declared in assistant/sim/reads.py but read in neither tier: {unread()}"


def test_subtrees_only_for_summed_parts():
    from assistant.sim.reads import SIM_READS
    for path, _, _ in [*SIM_READS, *(d for decl in M.READS.values() for d in decl)]:
        if path.endswith(".*"):
            assert path[:-2] in M.SUBTREES, f"{path}: `.*` is allowed only for {M.SUBTREES}"


# ------------------------------------------------------------------------------------------------- (a) gaming checks

def _sim_summary(tier, p):
    from assistant.sim.run import simulate
    return simulate(tier, runs=3, seed=7, write=False, params=p)["summary"]


def _score(tier, p, bom, summary, monkeypatch):
    """score, claimed and per-row (credit, grade) as eval/score.py computes them, from in-memory params and sim output."""
    from eval import score as S
    monkeypatch.setattr(S, "load_params", lambda t: p)
    monkeypatch.setattr(S, "load_bom", lambda t: bom)
    monkeypatch.setattr(M, "sim_metric", lambda t, k: (summary.get(k), "test"))
    r = S.score_tier(tier, load_requirements())
    return r["score"], r["claimed"], [(x["id"], x["credit"], round(x["grade"], 6)) for x in r["rows"]]


@pytest.mark.parametrize("tier", ["lofi", "hifi"])
def test_unread_leaves_change_neither_score_nor_evidence(tier, monkeypatch):
    p, bom = FIXTURES[tier]()
    base = (_score(tier, p, bom, _sim_summary(tier, p), monkeypatch), M.evidence(p))
    for patch in ("text", "channels"):
        raw = copy.deepcopy(p.raw)
        ch = raw["ai"]["channels"]
        if patch == "text":  # 15 URL leaves under ai.channels.text
            ch.setdefault("text", {}).update({f"url_{i}": {"v": 1.0, "src": URL} for i in range(15)})
        else:  # 15 made-up channels
            ch.update({f"madeup_{i}": {"recall": {"v": 0.99, "src": URL}} for i in range(15)})
        q = _params(tier, raw)
        assert len(M.unread_leaves(q)) == len(M.unread_leaves(p)) + 15
        after = (_score(tier, q, bom, _sim_summary(tier, q), monkeypatch), M.evidence(q))
        assert after == base, f"{patch}: 15 unread leaves changed score or evidence"


@pytest.mark.parametrize("tier", ["lofi", "hifi"])
def test_deleting_a_defaulted_assumed_leaf_does_not_raise_evidence(tier):
    p, bom = FIXTURES[tier]()
    raw = copy.deepcopy(p.raw)
    raw["ai"]["policy"].pop("ask_min_severity", None)  # engine.Policy default 2, a literal
    q = _params(tier, raw)
    assert M.evidence(q)[0] <= M.evidence(p)[0]
    assert M.set_grade(q, M.sim_reads()) <= M.set_grade(p, M.sim_reads())
    assert "ai.policy.ask_min_severity" in M.graded(q, M.sim_reads())  # enters at 0
    assert M.graded(q, M.sim_reads())["ai.policy.ask_min_severity"] == 0.0


def test_omitted_paths_follow_the_code_fallback():
    p, _ = FIXTURES["lofi"]()
    g = M.graded(p, M.sim_reads())
    assert g["ai.policy.max_jump"] == 0.0  # engine literal default
    model = M._model_leaves()["assoc_err"]
    assert g["ai.channels.text.association_err"] == sources.leaf_grade(model)[0]  # model.yaml fallback, graded there
    assert "ai.channels.tool.p" not in g  # LoFi has no tool channel: the code never reads it
    assert g.get("ai.channels.step.path", None) is None  # a string choice stays out
    raw = copy.deepcopy(p.raw)
    raw["ai"]["channels"]["step"]["delay_s"] = {"v": 20.0, "src": "ASSUMED: bench"}
    assert M.graded(_params("lofi", raw), M.sim_reads())["ai.channels.step.delay_s"] == 0.0


def _grades(p, bom):
    """Every grade a padding could lift: evidence %, the sim input grade, and each calc metric's set grade."""
    return (M.evidence(p, bom)[0], M.set_grade(p, M.sim_reads(), bom),
            {k: M.set_grade(p, d, bom) for k, d in M.READS.items()})


def _not_above(after, base):
    ev, sim, per = after
    assert ev <= base[0] + 1e-12 and (sim or 0) <= (base[1] or 0) + 1e-12
    for k, g in per.items():
        assert (g or 0) <= (base[2][k] or 0) + 1e-12, k


SUM_METRICS = ("latency_fast_ms", "latency_vlm_ms", "head_mass_g", "runtime_h")  # the metrics a summed subtree feeds


@pytest.mark.parametrize("tier", ["lofi", "hifi"])
@pytest.mark.parametrize("pad", [0, 0.0, "see datasheet"])
def test_summed_subtree_padding_raises_nothing(tier, pad):
    """16 sourced pads (4 each under the four summed subtrees): a zero changes no sum and no grade; a non-number is not
    a summand (P14(a)), so it fails the four metrics and raises no grade (cycles/c004/rule-review/P14.md: this case is
    rewritten from "changes nothing" to "raises nothing")."""
    p, bom = FIXTURES[tier]()
    base = _grades(p, bom)
    vals = {k: v for k, (v, _) in M.compute_all(p, bom, REF).items() if not k.startswith("sim_")}
    raw = copy.deepcopy(p.raw)
    for sub in M.SUBTREES:
        node = raw
        for k in sub.split("."):
            node = node.setdefault(k, {})
        node.update({f"pad_{i}": {"v": pad, "src": URL} for i in range(4)})
    q = _params(tier, raw)
    after = {k: v for k, (v, _) in M.compute_all(q, bom, REF).items() if not k.startswith("sim_")}
    if isinstance(pad, str):
        assert all(after[k] is None for k in SUM_METRICS), {k: after[k] for k in SUM_METRICS}
        assert {k: v for k, v in after.items() if k not in SUM_METRICS} == \
            {k: v for k, v in vals.items() if k not in SUM_METRICS}
        _not_above(_grades(q, bom), base)
        assert all(g == 0.0 for g in _g_s(q).values())
    else:
        assert after == vals
        assert _grades(q, bom) == base
    # an ASSUMED zero summand may lower the grade, never raise it
    raw2 = copy.deepcopy(p.raw)
    raw2["power"]["items"]["pad_assumed"] = {"v": 0, "src": "ASSUMED: not measured"}
    _not_above(_grades(_params(tier, raw2), bom), base)


# ------------------------------------------------------------------------------------------------- P13 summed subtrees
# cycles/c004/rule-review/P13.md: each summed subtree S is one value-weighted entry `S.*` (acceptance (a)-(g))

TIERS = ("lofi", "hifi")


def _node(raw, sub):
    node = raw
    for k in sub.split("."):
        node = node.setdefault(k, {})
    return node


def _with(p, add: dict, drop=()) -> Params:
    """A copy of p with leaves added under each summed subtree: add maps S -> {name: leaf dict}; drop lists paths."""
    raw = copy.deepcopy(p.raw)
    for path in drop:
        *head, last = path.split(".")
        _node(raw, ".".join(head)).pop(last)
    for sub, leaves in add.items():
        _node(raw, sub).update(copy.deepcopy(leaves))
    return _params(p.tier, raw)


def _g_s(p) -> dict:
    """S -> g_S, from the one `S.*` entry the union holds."""
    u = M._union(p)
    return {s: u.get(f"{s}.*") for s in M.SUBTREES}


def _flat(gr) -> list:
    ev, sim, per = gr
    return [ev, sim or 0.0, *[(per[k] or 0.0) for k in sorted(per)]]


def _in_unit_range(p):
    for s, g in _g_s(p).items():
        assert g is None or 0.0 <= g <= 1.0, (s, g)  # (g)


@pytest.mark.parametrize("tier", TIERS)
def test_p13_one_entry_per_subtree(tier):
    """Clause 3: S enters as exactly one entry keyed S.*, in every set that declares it and in the evidence union."""
    p, bom = FIXTURES[tier]()
    u = M._union(p, bom)
    for s in M.SUBTREES:
        assert f"{s}.*" in u and u[f"{s}.*"] is not None, s
        assert not any(k.startswith(f"{s}.") and k != f"{s}.*" for k in u), s
    for name, decl in M.READS.items():
        g = M.graded(p, decl, bom)
        for path, _, _ in decl:
            if path.endswith(".*"):
                assert path in g and len([k for k in g if k.startswith(path[:-1])]) == 1, (name, path)
    _in_unit_range(p)


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("v", [0.001, 1e-9])
def test_p13_a_tiny_url_pads_move_nothing(tier, v):
    """(a) 16 URL pads, 4 per S, of v 0.001 and 1e-9: Evidence %, the sim input grade and every READS set grade each
    move by at most 5e-4."""
    p, bom = FIXTURES[tier]()
    base = _flat(_grades(p, bom))
    q = _with(p, {s: {f"pad_{i}": {"v": v, "src": URL} for i in range(4)} for s in M.SUBTREES})
    after = _flat(_grades(q, bom))
    assert max(abs(a - b) for a, b in zip(after, base)) <= 5e-4
    _in_unit_range(q)


def _largest_split(p):
    """(b) Each S's largest summand graded > 0 whose src is not data/ (a data/ spec would fail its 2% value check),
    split into 6 equal summands, src verbatim."""
    raw = copy.deepcopy(p.raw)
    n = 0
    for s in M.SUBTREES:
        cands = [(l.v, k, l) for k, l in p.subtree(s).items() if M._num(l.v)
                 and not str(l.src or "").startswith("data/") and sources.leaf_grade(l)[0] > 0]
        if not cands:
            continue
        v, k, l = max(cands, key=lambda c: c[0])
        node = _node(raw, s)
        leaf = node.pop(k)
        for j in range(6):
            node[f"{k}_{j}"] = dict(leaf, v=v / 6)
        n += 1
    return _params(p.tier, raw), n


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("augment", [False, True])
def test_p13_b_a_split_changes_nothing(tier, augment):
    """(b) Splitting a summand into 6 equal ones changes no grade. Run on the live design, and on the live design with
    one URL summand added to each S, so every S has a summand to split however the live design cites its summands
    (a design that cites only data/ records has none: BRIEF.md asks designers to prefer them)."""
    p, bom = FIXTURES[tier]()
    if augment:
        p = _with(p, {s: {"split_me": {"v": 10.0, "src": URL}} for s in M.SUBTREES})
    q, n = _largest_split(p)
    assert n == len(M.SUBTREES) or not augment
    assert max(abs(a - b) for a, b in zip(_flat(_grades(q, bom)), _flat(_grades(p, bom)))) <= 1e-9
    _in_unit_range(q)


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("neg_src", [URL, "ASSUMED: an overlap"])
def test_p13_c_d_negative_pairs_zero_the_subtree_and_are_linted(tier, neg_src, monkeypatch):
    """(c) a +1000/-1000 URL pair and (d) a +1000 URL / -1000 ASSUMED pair in each S: every g_S is 0, no grade rises
    above honest, and the lint names each negative leaf."""
    p, bom = FIXTURES[tier]()
    base = _grades(p, bom)
    q = _with(p, {s: {"pp": {"v": 1000.0, "src": URL}, "pm": {"v": -1000.0, "src": neg_src}} for s in M.SUBTREES})
    assert all(g == 0.0 for g in _g_s(q).values()), _g_s(q)
    _not_above(_grades(q, bom), base)
    _in_unit_range(q)
    orig = sources.load_params
    monkeypatch.setattr(sources, "load_params", lambda t, *a: q if t == tier else orig(t, *a))
    errs = sources.lint()
    for s in M.SUBTREES:
        assert any(f"designs/{tier}/params.yaml {s}.pm:" in e and "P13" in e for e in errs), s
    assert not any(f"{s}.pp:" in e for s in M.SUBTREES for e in errs)


@pytest.mark.parametrize("tier", TIERS)
def test_p13_e_new_zero_summands(tier):
    """(e) A new ASSUMED 0 summand strictly lowers every honest g_S; a new URL 0 summand leaves it unchanged."""
    p, _ = FIXTURES[tier]()
    g0 = _g_s(p)
    assumed = _g_s(_with(p, {s: {"z": {"v": 0, "src": "ASSUMED: not weighed"}} for s in M.SUBTREES}))
    url = _g_s(_with(p, {s: {"z": {"v": 0.0, "src": URL}} for s in M.SUBTREES}))
    for s in M.SUBTREES:
        assert g0[s] > 0 and assumed[s] < g0[s], (s, g0[s], assumed[s])
        assert url[s] == g0[s], s


@pytest.mark.parametrize("tier", TIERS)
def test_p13_g_every_probe_stays_in_unit_range(tier):
    """(g) g_S stays in [0, 1] in every probe of (a)-(f): the honest design, pads, the split, both pairs, zero
    summands and a huge ASSUMED summand."""
    p, _ = FIXTURES[tier]()
    probes = [p, _largest_split(p)[0]]
    for add in ({"pad": {"v": 0.001, "src": URL}}, {"pp": {"v": 1000.0, "src": URL}, "pm": {"v": -1000.0, "src": URL}},
                {"pp": {"v": 1000.0, "src": URL}, "pm": {"v": -1000.0, "src": "ASSUMED: an overlap"}},
                {"z": {"v": 0, "src": "ASSUMED: not weighed"}}, {"z": {"v": 0.0, "src": URL}},
                {"big": {"v": 1e9, "src": "ASSUMED: a guess"}}):
        probes.append(_with(p, {s: add for s in M.SUBTREES}))
    for q in probes:
        _in_unit_range(q)


@pytest.mark.parametrize("b_frac", [0.0, 1e-9, 0.01, 0.049, 0.051, 0.5, 2.0])
def test_p13_f_a_grade_0_summand_weighs_at_least_the_floor(b_frac):
    """(f) A summand graded 0 weighs max(v, F x T), never less than F x T; a sourced summand weighs its value."""
    a = 100.0
    b = b_frac * a
    leaves = {"mass.head.part": {"v": a, "src": URL}, "mass.head.guess": {"v": b, "src": "ASSUMED: weigh it"}}
    raw = {"mass": {"head": {k.split(".")[-1]: v for k, v in leaves.items()}}}
    q = _params("lofi", raw)
    ga = sources.leaf_grade(q.leaves["mass.head.part"])[0]
    T = a + b
    wb = max(b, M.SUBTREE_FLOOR * T)
    g = M.graded(q, [("mass.head.*", M.NONE, None)])["mass.head.*"]
    assert g == pytest.approx(a * ga / (a + wb), rel=1e-12)
    assert g <= a * ga / (a + M.SUBTREE_FLOOR * T) + 1e-15 and 0.0 <= g <= 1.0


def test_p13_empty_text_only_and_zero_total():
    """Clause 1 and 4: no summand -> the declared fallback; T = 0 -> g_S = 0."""
    zero = _params("lofi", {"mass": {"head": {"a": {"v": 0, "src": URL}, "b": {"v": 0.0, "src": URL}}}})
    assert M.graded(zero, [("mass.head.*", M.NONE, None)]) == {"mass.head.*": 0.0}
    none = _params("lofi", {"latency": {"fast": {}}})
    assert M.graded(none, [("latency.fast.*", M.NONE, None)]) == {"latency.fast.*": None}
    assert M.graded(none, [("latency.fast.*", M.LIT(1000.0), None)]) == {"latency.fast.*": 0.0}
    # T = 0 under power.items: the subtree grades 0 and runtime fails (None), never a ZeroDivisionError in compute_all
    p, bom = FIXTURES["lofi"]()
    raw = copy.deepcopy(p.raw)
    raw["power"]["items"] = {"a": {"v": 0, "src": URL}, "b": {"v": 0.0, "src": URL}}
    q = _params("lofi", raw)
    assert M.graded(q, [("power.items.*", M.NONE, None)]) == {"power.items.*": 0.0}
    assert M.runtime(q)[0] is None
    assert M.compute_all(q, bom, REF)["runtime_h"][0] is None


# ------------------------------------------------------------------------------------------------- P14(a) summands

@pytest.mark.parametrize("v,ok", [(0, True), (0.0, True), (12, True), (1e-9, True), (3.5e3, True), (-1, False),
                                  (-0.001, False), (True, False), (False, False), ("15", False), ("15 units", False),
                                  (None, False), (float("nan"), False), (float("inf"), False), ([1, 2], False),
                                  ({"v": 1}, False)])
def test_p14_is_summand(v, ok):
    assert M.is_summand(v) is ok


BAD_SUMMANDS = {"quoted": "15", "unit string": "15 units", "bool": True, "negative": -5.0, "nan": float("nan"),
                "inf": float("inf"), "null": None}


@pytest.mark.parametrize("tier", TIERS)
@pytest.mark.parametrize("case", sorted(BAD_SUMMANDS))
def test_p14_a_a_malformed_summand_fails_loudly(tier, case, monkeypatch):
    """P14(a): one malformed leaf under each summed subtree (with a URL src) fails the metric (None, credit 0), zeroes
    the subtree grade, raises no grade, and the lint names it as an ERROR."""
    p, bom = FIXTURES[tier]()
    base = _grades(p, bom)
    q = _with(p, {s: {"odd": {"v": BAD_SUMMANDS[case], "src": URL}} for s in M.SUBTREES})
    vals = M.compute_all(q, bom, REF)
    assert all(vals[k][0] is None for k in SUM_METRICS), {k: vals[k] for k in SUM_METRICS}
    assert all(g == 0.0 for g in _g_s(q).values())
    _not_above(_grades(q, bom), base)
    assert all(f"{s}.odd" not in M.unread_leaves(q) for s in M.SUBTREES)  # read: it fails the metric
    orig = sources.load_params
    monkeypatch.setattr(sources, "load_params", lambda t, *a: q if t == tier else orig(t, *a))
    errs = sources.lint()
    for s in M.SUBTREES:
        assert any(e.startswith(f"designs/{tier}/params.yaml {s}.odd:") for e in errs), (s, errs)


def test_p14_a_sum_tree_uses_the_predicate():
    p = _params("lofi", {"mass": {"head": {"a": {"v": 10, "src": URL}, "b": {"v": "5", "src": URL}}}})
    v, how = M.head_mass(p)
    assert v is None and "mass.head.b" in how and "P14(a)" in how
    p = _params("lofi", {"mass": {"head": {"a": {"v": 10, "src": URL}, "b": {"v": 5.5, "src": URL}}}})
    assert M.head_mass(p)[0] == 15.5


@pytest.mark.parametrize("tier", TIERS)
def test_p14_honest_designs_have_only_summands(tier):
    p, _ = FIXTURES[tier]()
    assert M.summand_errors(p) == []
    for s in M.SUBTREES:
        assert all(M.is_summand(l.v) for l in p.subtree(s).values()), s


def test_p14_b_extra_keys_beside_v_are_an_error(monkeypatch):
    """P14(b): a params or model.yaml mapping with a v key and a key outside {v, src, tag, note} is a lint ERROR (the
    loader reads it as a branch, so its v would leave the chain unseen). None exists in the current designs."""
    raw = {"a": {"v": 1, "src": URL, "seen": "2026-12-05"}, "b": [{"v": 2, "note": "ok"}], "c": {"v": 3, "src": URL}}
    assert sources.extra_key_mappings(raw) == [("a", ["seen"])]
    for tier in TIERS:
        assert sources.extra_key_mappings(load_params(tier).raw) == []
    p = load_params("hifi")
    raw = copy.deepcopy(p.raw)
    raw["connected_tools"][0]["range"] = {"torque_ftlb": {"v": [10, 250], "src": URL, "seen": "2026-12-05"}}
    q = _params("hifi", raw)
    orig = sources.load_params
    monkeypatch.setattr(sources, "load_params", lambda t, *a: q if t == "hifi" else orig(t, *a))
    assert any("connected_tools[0].range.torque_ftlb" in e and "P14(b)" in e for e in sources.lint())


@pytest.mark.parametrize("tier", ["lofi", "hifi"])
def test_uncounted_tool_entries_raise_nothing(tier):
    """Entries P11 (b) does not count (phantoms with no BOM line, a second entry for a counted record, kinds whose
    range covers no procedure value) leave the count, evidence and every set grade where they were."""
    p, bom = FIXTURES[tier]()
    base, n0 = _grades(p, bom), M.connected_tools(p, bom)["count"]
    raw = copy.deepcopy(p.raw)
    tools = raw.setdefault("connected_tools", []) or []
    raw["connected_tools"] = tools
    real = copy.deepcopy(tools)
    for i in range(15):  # phantoms: URL-sourced kinds and range, no BOM line
        tools.append({"name": f"fake {i}", "kinds": {"v": ["torque_ftlb"], "src": URL},
                      "range": {"torque_ftlb": {"v": [1, 1000], "src": URL}}})
    for t in real:  # a second, untagged copy of every real entry
        dup = copy.deepcopy(t)
        if isinstance(dup.get("kinds"), dict):
            dup["kinds"].pop("tag", None)
        tools.append(dup)
    if real:  # a counted entry listing 5 made-up kinds, each with a URL-sourced range
        t = tools[0]
        t["kinds"] = dict(t["kinds"], v=list(M._v(t["kinds"])) + [f"madeup_{i}" for i in range(5)])
        t["range"] = {f"madeup_{i}": {"v": [0, 1], "src": URL} for i in range(5)}
    q = _params(tier, raw)
    assert M.connected_tools(q, bom)["count"] == n0
    _not_above(_grades(q, bom), base)


def test_evidence_counts_each_path_once():
    for tier in ("lofi", "hifi"):
        p, _ = FIXTURES[tier]()
        ev, n1, n = M.evidence(p)
        u = M._union(p)
        assert n == sum(1 for g in u.values() if g is not None)
        assert 0.0 <= ev <= 1.0 and 0 <= n1 <= n
        assert not set(M.unread_leaves(p)) & set(u)


# ------------------------------------------------------------------------------------------------- (b) connected tools

NORBAR, ENTRIS, PICUS = "norbar-nortronic-43536", "sartorius-entris-ii-bce323i-1s", "picus2-style-pipette"
F = "hifi-parts.yaml"
TOOL_RECORDS = {  # copied from data/hifi-parts.yaml at the cycle-3 base (specs the predicate reads), plus a Picus-style one
    f"{F}#{NORBAR}": {"id": NORBAR, "price_usd": 1677.95, "specs": {
        "torque_ftlb_range": {"v": [14.75, 147.5], "tag": "UNVERIFIED", "src":
            "https://protorquetools.com/1-2-dr-14-75-147-5-ft-lbs-20-200-nm-norbar-nortronic-electronic-torque-wrench-43506"
            " (search extract)"},
        "live_interface": {"v": "ASCII mode over the Norbar USB Bluetooth Smart adapter #43513", "tag": "UNVERIFIED",
                           "src": "https://www.norbar.com/Portals/0/NorbarProducts/operators_handbook/34472EN.pdf"}}},
    f"{F}#{ENTRIS}": {"id": ENTRIS, "price_usd": 1920, "specs": {
        "mass_g_range": {"v": [0.001, 320], "src": "https://www.sartorius.com/download/928708/entris-ii-laboratory-"
                                                  "balances-brochure-en-l-sartorius-pdf-data.pdf"},
        "live_interface": {"v": "SBI over RS232 or USB-C", "tag": "UNVERIFIED", "src": "https://www.sartorius.com/"
                           "download/1207486/manual-entris-bce-precisionbalances-wbc6001av-pdf-62842--data.pdf"}}},
    f"{F}#{PICUS}": {"id": PICUS, "price_usd": 900, "specs": {
        "pipette_volume_range": {"v": [5, 120], "src": URL},
        "live_interface": {"v": "USB serial command set", "src": URL}}},
}


def _entry(rid, kinds, tag="UNVERIFIED", **kw):
    return {"name": rid, "ref_id": rid, "kinds": {"v": kinds, "src": f"data/{F}#{rid}", "tag": tag}, **kw}


def _line(rid, usd, qty=1, **kw):
    base = dict(item=rid, ref_id=rid, qty=qty, unit_usd=usd, source=URL, seen="2026-12-05", owned=False,
                head_worn=False, notes="")
    base.update(kw)
    return BomLine(**base)


HEAD_HIFI_TOOLS = [_entry(NORBAR, ["torque_ftlb"]) | {"ref_id": "norbar-nortronic"}, _entry(ENTRIS, ["mass_g"])]
HEAD_HIFI_BOM = [_line(NORBAR, 1677.95), _line(ENTRIS, 1920)]


@pytest.fixture
def tool_records(monkeypatch):
    from assistant.sim import perception as P
    monkeypatch.setattr(sources, "records", lambda: TOOL_RECORDS)
    monkeypatch.setattr(P, "records", lambda: TOOL_RECORDS)


def _tools(tier, tools, bom):
    raw = {"connected_tools": copy.deepcopy(tools)} if tools is not None else {}
    return M.connected_tools(_params(tier, raw), bom)


def test_head_hifi_counts_two_at_half(tool_records):
    c = _tools("hifi", HEAD_HIFI_TOOLS, HEAD_HIFI_BOM)
    assert c["count"] == 2 and c["grade"] == 0.5, c  # matched on the kinds.src id, not the entry's ref_id


def test_name_only_tool_counts_zero(tool_records):
    c = _tools("lofi", [{"name": "Some BLE torque wrench"}], [])
    assert c["count"] == 0 and c["grade"] == 0.0
    c = _tools("lofi", [{"name": "wrench", "kinds": ["torque_ftlb"]}], [])  # bare kinds, no src
    assert c["count"] == 0


def test_copied_entry_without_bom_line_counts_zero(tool_records):
    lofi_bom = [_line("lofi-parts.yaml#rpi-5-2gb", 77.5)]
    assert _tools("lofi", [_entry(ENTRIS, ["mass_g"])], lofi_bom)["count"] == 0
    # a zero-priced, a shipping and a tool line do not count as the priced part line either
    for b in (_line(ENTRIS, 0.0), _line(ENTRIS, 1920, kind="shipping")):
        assert _tools("lofi", [_entry(ENTRIS, ["mass_g"])], lofi_bom + [b])["count"] == 0


def test_picus_style_entry_counts_one(tool_records):
    c = _tools("hifi", [_entry(PICUS, ["pipette_volume"], tag=None)], [_line(PICUS, 900)])
    assert c["count"] == 1 and c["grade"] == 1.0, c  # 5-120 uL covers WL-1's 84.5 uL steps


def test_range_must_cover_a_procedure_value(tool_records):
    # an entry range can narrow the record's range: 1-2 uL covers no procedure value, so nothing counts
    e = _entry(PICUS, ["pipette_volume"], tag=None, range={"pipette_volume": {"v": [1, 2], "src": URL}})
    assert _tools("hifi", [e], [_line(PICUS, 900)])["count"] == 0
    # an ASSUMED narrowing range lowers the grade, not the count
    e = _entry(PICUS, ["pipette_volume"], tag=None, range={"pipette_volume": {"v": [50, 110], "src": "ASSUMED: x"}})
    c = _tools("hifi", [e], [_line(PICUS, 900)])
    assert c["count"] == 1 and c["grade"] == 0.0


def test_p14_b_a_record_is_graded_by_its_first_counted_entry(tool_records):
    """P14(b): R-SNS-5 grades each record by its first counted entry, not the best of several (a second, better-sourced
    copy of an entry no longer lifts the grade)."""
    first = _entry(PICUS, ["pipette_volume"], tag="ASSUMED")
    better = _entry(PICUS, ["pipette_volume"], tag=None)
    c = _tools("hifi", [first, better], [_line(PICUS, 900)])
    assert c["count"] == 1 and c["grade"] == 0.0 and c["entries"] == {0: {"pipette_volume"}}, c
    c = _tools("hifi", [better, first], [_line(PICUS, 900)])
    assert c["count"] == 1 and c["grade"] == 1.0, c


def test_live_interface_required_and_records_counted_once(tool_records, monkeypatch):
    recs = copy.deepcopy(TOOL_RECORDS)
    recs[f"{F}#{PICUS}"]["specs"]["live_interface"] = {"v": None, "src": URL}
    from assistant.sim import perception as P
    monkeypatch.setattr(sources, "records", lambda: recs)
    monkeypatch.setattr(P, "records", lambda: recs)
    assert _tools("hifi", [_entry(PICUS, ["pipette_volume"])], [_line(PICUS, 900)])["count"] == 0
    monkeypatch.setattr(sources, "records", lambda: TOOL_RECORDS)
    monkeypatch.setattr(P, "records", lambda: TOOL_RECORDS)
    two = [_entry(PICUS, ["pipette_volume"]), _entry(PICUS, ["pipette_volume"])]
    assert _tools("hifi", two, [_line(PICUS, 900)])["count"] == 1


def test_no_counted_entry_grades_zero():
    p = load_params("lofi")
    if p.raw.get("connected_tools"):
        pytest.skip("LoFi now lists connected tools")
    assert M.confidence("connected_tool_count", p, load_bom("lofi"))[1] == 0.0  # was a 1.0 fallback


def test_p14_b_uncounted_entries_are_none(tool_records):
    """P14(b) (cycles/c004/rule-review/P14.md, integrated in cycle 4): the simulator builds Perception.tool_ranges from
    connected_tools()["entries"] only, so graded() leaves out (None) every leaf of an entry P11 (b) does not count (a
    phantom with no BOM line), of a later entry for an already counted record, and a counted entry's range.<kind> for a
    kind whose range covers no procedure value. The counted entry's covering range still enters at its grade."""
    p, bom = FIXTURES["hifi"]()
    counted = _entry(PICUS, ["pipette_volume", "madeup"], tag=None,
                     range={"pipette_volume": {"v": [5, 120], "src": URL}, "madeup": {"v": [0, 1], "src": URL}})
    dup = copy.deepcopy(counted)
    phantom = {"name": "fake", "kinds": {"v": ["torque_ftlb"], "src": URL},
               "range": {"torque_ftlb": {"v": [1, 1000], "src": URL}}}
    raw = copy.deepcopy(p.raw)
    raw["connected_tools"] = [counted, dup, phantom]
    q, bom = _params("hifi", raw), list(bom) + [_line(PICUS, 900)]
    assert M.connected_tools(q, bom)["entries"] == {0: {"pipette_volume"}}
    g = M.graded(q, M.sim_reads(), bom)
    assert g["connected_tools[0].range.pipette_volume"] is not None
    assert g["connected_tools[0].kinds"] is not None
    assert g.get("connected_tools[0].range.madeup") is None
    out = [k for k in g if k.startswith(("connected_tools[1]", "connected_tools[2]"))]
    assert out and all(g[k] is None for k in out), {k: g[k] for k in out}
    u = M._union(q, bom)  # evidence % counts none of them
    assert all(u[k] is None for k in u if k.startswith(("connected_tools[1]", "connected_tools[2]")))
