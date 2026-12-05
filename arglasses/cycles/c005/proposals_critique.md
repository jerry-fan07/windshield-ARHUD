# Cycle 5 rule questions from the program critique (orchestrator, 2026-12-05)

Source: `cycles/c005/critique.md` (four critics, verified by a synthesizer). Its ranked table and evidence are the
finding each proposal comes from: read the critique's "Ranked findings" row named in each proposal (the `#n` in its
title). Proposal 13 (process: every critique finding gets a backlog id or a written rejection) is applied by the
orchestrator to the integrator's instructions and is not reviewed here.

**Baseline.** Judges and reviewers run privately on a frozen copy of commit `810be0e`: `d=$(mktemp -d) && git -C
/home/user/windshield-ARHUD archive 810be0e arglasses | tar -x -C $d`, then work in `$d/arglasses` with
`export ARGLASSES_OUT=$(mktemp -d)`. Never run on the shared working tree: the cycle-4 integrator is writing there.
Report both tiers' score / claimed / evidence before and after. Honest at 810be0e (100 runs, seed 7; P18 and P19
judges): LoFi 61.1 / 85.8 / 52.5%, HiFi 58.2 / 89.1 / 47.2%.

Other cycle-5 rule questions (P17-P24, `cycles/c005/proposals.md`) are under review at the same time; where a
proposal here overlaps one of them (P29 with P20 and P21, P32 with P17), say how they compose.

## Ranked findings

See `cycles/c005/critique.md`, "Ranked findings" (21 rows) and "Dropped or changed on verification".

## Proposed new requirements or rule changes

Each one needs a red-team review before adoption (CYCLE.md Rule 3), with before/after for both tiers.

- **P25. R-SYS-1: integrated catch on the built unit** (#3).
   - The value is the share of seeded errors in a pre-committed M30 script that the built unit cues or alerts before
     the commit point.
   - It is read only from a non-DRYRUN `measurements/<tier>/` record that passes `measurement()`, and is None (0 credit)
     until then.
   - Its weight is taken from the sim rows, with the amount justified.
   - Extend the ladder to as-worn display and tracking leaves.
   - Test: a DRYRUN record earns 0.

- **P26. R-SAF-5: lost assistance is shown** (#2).
   - Any loss of a sensing or decision channel (camera frames older than 2 s, the OCR process, the VLM link, a G2
     temple) is on the display within 3 s (ASSUMED until a source replaces it) and stays until it is restored.
   - During an outage the engine emits no step-complete.
   - It is scored first from the runtime test, later from an M-row.

- **P27. R-AI-9: ALERT precision at sourced base rates, spoken and glance reported separately, plus B-28's heed rule** (#5).
   - Precision comes from `per_channel.precision_at_base_rates` under the B-60 sourced rates.
   - The headline heed becomes a function of precision (a Rule-3 change to `model.yaml`); the 1.0 / 0.8 rule becomes the
     reported upper bound.

- **P28. Recall weighted by the real error mix for R-AI-4/5/8** (#14).
   - Per domain, sum class share x the recall of the modes mapped to that class; unmapped classes count 0.
   - Today's value stays as an unscored `recall_enumerated`.
   - A monotonicity test checks that covering a new class never lowers the score.
   - Run it unscored for one cycle first.

- **P29. New simulator constants** (#13):
   - `alert_response_s` per modality (ASSUMED until the B-50 Wizard-of-Oz block measures it);
   - LoFi `latency.fast.vote`, derived from `k_confirm`;
   - `path: vlm` with poll-period sampling for the zone, count and detail channels.

- **P30. Procedure provenance as a rule input** (#6).
   - A hangar procedure carries doc, revision and effective date plus a per-value `ref`, or `example: true`.
   - The guard blocks value cues without doc/rev in live mode.
   - The scored sims stay byte-identical.

- **P31. R-PRC-1: procedure authoring** (#7).
   - The value is the step-level F1 of an authored graph against the `assistant/procedures/real/` gold, plus reviewer
     minutes per step.
   - It is None until `assistant/authoring/` exists.

- **P32. R-WER-2 = the minimum over every declared battery** (#11).
   - The G2's 0.744 Wh (UNVERIFIED) with an ASSUMED draw until M16.
   - If the head battery is declared without a draw, the row is None, not full credit.

- **P33. R-WER-6: usable at 45 cm by a wearer with -6..+4 D and a +2.50 add** (#10). It is judged from a design statement,
   then from a fit record.

- **P34. R-DAT-1, only on P6's condition** (#12). It is proposed only after B-11's default-deny egress test exists. The
    records log is an engineer item, not a scored declaration.

- **P35. R-ENV-1, R-SAF-6 and an extended R-SAF-2** (#17).
    - R-ENV-1: the operating-temperature span is covered by every powered worn part's rated range, taken from data
      records.
    - R-SAF-6: the design declares its HAZLOC scope (the NEC 513 zones excluded, with a source).
    - R-SAF-2 for AM tiers adds phosphate-ester fluid.

- **P36. Minor rule changes** (#19-21):
    - R-DSP-7 gets a fixed SBS-plate region and one percentile, with the pose term computed in calc;
    - every requirement gets a `weight_src`;
    - confidence is 0 when the leaf that decides a row is an ASSUMED boolean;
    - R-WER-7: comfortable wear time and forward moment, scored only from measurements.
