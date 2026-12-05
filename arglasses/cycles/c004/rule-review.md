# Cycle 4 rule review: index and schedule

Date 2026-12-05. Source: the five proposals (P12-P16) in `cycles/c004/proposals.md`, drawn from the cycle-3 item
reports. Each went through `cycle/rulereview.workflow.js`: two read-only red-team lenses, then a judge who re-ran every
blocker and major in a private `ARGLASSES_OUT` and wrote `rule-review/<id>.md`. Machine-readable verdicts:
`rule-review/verdicts_P12_P13.json`, `verdicts_P14_P15.json`, `verdicts_P16.json`. **All five were adopted as
modified.** Read the verdict file before you plan an item from it: the owner item, files, tests and before/after
numbers there are the acceptance.

## Verdicts

| Id | Decision | Adopted rule, in one line | Who implements it | Score effect (judge's private run) |
|---|---|---|---|---|
| P12 | adopt-modified | No `MEASURED` token and no `measurements/` or `build/` path token anywhere in the safety.z87 src chain (R-SAF-1 hard fail, reason "(P12)"). The marking read (LoFi M26, HiFi GOGGLE-MARK) is a user wear-gate record only and can only lower z87. The `build/<tier>/safety/` exemption in P5 condition 3 is deleted. | **CYCLE.md applied.** Grading analyst item (below): `calc/metrics.py` z87 chain check, `calc/sources.py` lint, `calc/test_weargate.py`, `designs/README.md` z87 item 3. Text follow-ons: designer-lofi (`design.md:816`, `:854`, `:937`), designer-hifi (define GOGGLE-MARK as FM-1's marking step), integrator (B-48 drops M26). | Honest unchanged (LoFi 62.6, HiFi 61.0). Option (b) would have paid +2.0 / +1.6 for an agent-writable file. |
| P13 | adopt-modified | Each summed subtree (latency.fast, latency.vlm, mass.head, power.items) is one value-weighted entry: g_S = sum(w_i g_i) / sum(w_i), w_i = v_i, or max(v_i, 0.05 T) when g_i = 0; any negative summand zeroes g_S. Review duty on summands carrying >= 25% of the weight. | **CYCLE.md applied** (review duty). Grading analyst item: `calc/metrics.py`, `calc/test_read_sets.py`, the negatives lint in `calc/sources.py`. Integrator: `eval/score.py` docstring and a "P13 series break" history note. | Evidence-series break, not progress: LoFi 62.6 / 48.5% -> 63.0 / 52.1%, HiFi 60.8 / 47.4% -> 60.7 / 49.2%. The 16-pad lever closes. |
| P14 | adopt-modified | (a) One summand predicate (finite number >= 0, not bool); a malformed summand fails its metric loudly. (b) The simulator's tool ranges come only from counted connected-tool entries. (c) BOM tags are upper-case whole words. (d) The wear-gate hash binds part identity (item, ref_id, qty, record name and vendor, z87 specs), not price text; frozen from the first wear-gate.yaml. (e) No site_acceptance document field. | Grading analyst item: `calc/metrics.py`, `calc/weargate.py`, `calc/test_read_sets.py`, `calc/test_weargate.py`, `calc/test_budget.py`, and the two ERRORs and the WARN in `calc/sources.py`. **Engineer**: `assistant/sim/perception.py`, `assistant/tests/test_sim_honesty.py` (Rule 3(4) entry: honest sims byte-identical). | Honest byte-identical. Closes quoted-number (+0.4 / +0.3), unit-string (+1.2 / +1.6), bool (+1.3 / +1.7), +/- pair and phantom-tool levers. |
| P15 | adopt-modified | (a) UNVERIFIED grades min(0.5, lowest named input), 0 if it says ASSUMED. (b) A true/false leaf may cite a 0/1 `min` record (not `ai.policy.*`, not `safety.z87`). (c) Every measurement record names the one site it backs (`backs:`). (d) Code, config, `calc/`, `eval/`, `cycle/`, `cycles/`, `tools/`, STATE/backlog/CYCLE, README files, `research/INDEX.md` and the src's own file kind are not named inputs; lands with the `STRICT_DERIVED = True` flip. (e) Integrity-lens duty on every derived:/UNVERIFIED: src added or changed. | **CYCLE.md applied** ((c), (e)). Grading analyst item: `calc/sources.py`, `calc/test_grading.py`, `designs/README.md` (:127-131, :169-195, `backs:` example). Integrator: `eval/score.py` docstring :13-16. | Honest unchanged with the flip (one leaf, model `inject_p`, 0.5 -> 0, outside sim_model_grade). |
| P16 | adopt-modified | R-AI-7 gains a real-timeline term: replay_asks_per_hour = max over f in {design, 0} of (A_f / S) x R (CaptainCook4D normal recordings, variant D, seed 7, pinned commit, sha256 manifest, fails closed). Unscored until the switch one cycle after the replay item lands, never later than the cycle-6 integration. | **Orchestrator applied** (Rule 3(4) paths `assistant/replay/` and `assistant/engine.py`; integrate audit paths and replay step; BRIEF command and no-tuning note). P16-1 engineer `replay-r-ai-7`: `assistant/replay/captaincook.py`, `README.md`, new `corpus_manifest.json`, `assistant/tests/test_replay_captaincook.py`. P16-2 (cycle 5): analyst switch item. | Cycle 4: none. At the switch (designs unchanged): LoFi 62.6 -> 62.3 (13.89/h), HiFi 60.8 -> 60.3 (11.50/h). Honest regression, one series break. |

## Applied by the orchestrator before cycle 4 planning

- `CYCLE.md` Rule 3(4): the audit path list adds `assistant/replay/` and `assistant/engine.py` (P16).
- `CYCLE.md` "Dry runs are not measurements": `backs:` binding and the P15(b) true/false form; "No log backs
  `safety.z87` (P12)" rewritten as the chain bar, the user-only marking read, downward-only, and no host retries.
  New bullets: "Derived and UNVERIFIED srcs (P11(c), P15)" with the integrity-lens duty (P15(e)), and "Summed subtrees
  (P13)" with the review duty (P13 clause 6).
- `cycle/integrate.workflow.js`: the audit diff adds `assistant/replay/ assistant/engine.py`; step 2 runs the replay
  report after the simulator and logs it next to R-AI-7 (P16).
- `cycle/BRIEF.md` "Commands": the replay command, `--fetch` once on a fresh machine, and "never tune to the 384
  recordings".

The cycle-4 integrator logs all of this under "Rule changes" (no score effect from the text itself).

## Schedule (Rule 1: one owner per file per cycle)

P12, P13, P14 (analyst half) and P15 all write `calc/metrics.py`, `calc/sources.py` and the calc tests, so they are
**one item**. The planner should not give any other item a `calc/` file this cycle.

**Cycle 4**
1. **Grading analyst `grading-rules-c4`** (P12, P13, P14 a-e analyst half, P15 a-d plus the `STRICT_DERIVED` flip):
   `calc/metrics.py`, `calc/sources.py`, `calc/weargate.py`, `calc/test_grading.py`, `calc/test_read_sets.py`,
   `calc/test_weargate.py`, `calc/test_budget.py`, `designs/README.md`. Acceptance: the union of the four verdict
   files' acceptance lists; a private before/after with each rule's contribution reported separately (P13 is a
   series break). Leftover carry-ins only if they touch these files and fit: P10's tool lint in `sources.py`, B-75,
   B-79, B-46. P4a's one-line metrics change and P7, P8 and P2(c) wait for cycle 5 (they need the same files).
2. **Engineer, simulator** (P14(b) engineer half, plus B-74's P4b live-attribution switch from
   `cycles/c003/patches/p4b-live-switch.patch` with its pre-cue lower bound and per-design hold, if the planner
   ranks it): `assistant/sim/perception.py`, `assistant/sim/run.py`, `assistant/sim/model.yaml`,
   `assistant/tests/test_sim_honesty.py`, `assistant/tests/test_live_attribution.py`. Every change is a Rule 3
   entry with the private before/after (P4b costs about -2.6 / -2.8).
3. **Engineer `replay-r-ai-7`** (P16-1): the files above. No score change.
4. **Builder slot, LoFi** (P1; `build_tracks: ["lofi"]`): B-8 route-C carrier, strap mount and clip CAD with
   dimension tests under `build/lofi/` (never `build/lofi/safety/`).
5. **Designers** as the planner ranks them: designer-lofi (B-76 rev 1.3 lighter carrier, P8 confirm switch, P12
   text follow-ons), designer-hifi (GOGGLE-MARK as FM-1's marking step; driver-board quote path), and the engine
   items B-80 (DAG-aware gate, `assistant/engine.py`, now a Rule 3(4) path) and B-82 (wrong-well fill channel). An
   engine item must not share `assistant/sim/` files with item 2.

**Cycle 5**: P16-2 switch (analyst, `calc/metrics.py`, `requirements/requirements.yaml`, new
`calc/test_replay_metric.py`); P4a; P7 and P8; P2(c) DEM; the cycle-5 rule questions below.

**`eval/` edits** (P13 docstring and series-break note, P15 docstring :13-16, P16 item-3 line): `eval/` is reserved for
the integrator, so items give the exact patch in their report (under `cycles/c004/patches/`) and the integrator
applies it with the Rule-changes entry.

## Residuals for cycle-5 rule questions

- P12: a z87 data-spec src rewritten to lead with an unread URL, tags dropped, grades 1.0 (`sources._form_grade`;
  B-26); `units.yaml` `acquired: owned` is not cross-checked against bom.csv `owned`.
- P13: deleting or understating ASSUMED summands still pays +1.1 / +1.5 (review duty only); a BOM completeness anchor
  for mass.head.
- P14: misfiled BOM `kind` values wait for the kind lint (grading-hygiene issue 4; R2's printer probe, LoFi 26.5, is
  its acceptance case).

## For the user (through B-53 and STATE.md)

- **P12:** the z87 grade can rise above 0.5 only through a maker or vendor page read on a host you allow. The z87
  sources name hosts this environment refuses; allowing one is your decision. Your own marking read on the delivered
  protector (wear gate) can only lower the grade, never raise it.
- Carried from cycle 3: P10 budget scope (shipping, tax, site-owned instruments), P6 cloud egress at LoFi sites, the
  wear-gate records (marking read, fit checks, site acceptance).
