# Site procedures and labels

A site (a lab, a hangar) keeps its own procedures and label lists here, one directory per site:

```
sites/<site>/
  sop/*.txt              the SOP text the drafts were made from (transcribed or exported; header lines below)
  labels.csv             the site's label list as edited by people (text, lookalikes, char_mm, char_mm_src, src)
  labels.yaml            the same list written by `enroll-labels` (exact texts, look-alikes, sizes with sources)
  procedures/*.yaml      procedure files in the assistant/procedure.py format, plus a source block on every value
```

**Nothing here is scored.** The scored procedure set is `assistant.procedure.load_all()`, a non-recursive glob of
`assistant/procedures/*.yaml` (`assistant/procedure.py` `load_all`; CYCLE.md Rule 3, "Procedures are rule inputs"),
and no simulator block, scorer or calc module reads `sites/` (on 2026-12-05 no `.py`, `.js` or `.sh` file outside
`assistant/authoring/` and its test names `sites/`). `assistant/tests/test_authoring.py` checks that `load_all()` still
returns the eight ids AM-1..AM-4 and WL-1..WL-4, and that no `.py` file under `assistant/`, `calc/` or `eval/` other
than the authoring package and its test names `sites/`. So a site file changes no score and needs no Rule 3 run; it is loaded only by name, with
`assistant.procedure.load(path)` or the commands below.

`example/` is one worked site: an excerpt of a real public SOP (CDC-006-00019 Revision 08, the CDC rRT-PCR panel
instructions for use, read from https://www.fda.gov/media/134922/download on 2026-12-05) transcribed word for word,
its four reagent labels, and the draft the rule-based drafter makes from them. It is an example of the format, not a
method in use at any site.

## Commands

Run from `arglasses/`.

```
python3 -m assistant.authoring enroll-labels sites/example/labels.csv --auto-lookalikes --site example -o sites/example/labels.yaml
python3 -m assistant.authoring draft sites/example/sop/cdc-006-00019_rev08_excerpt.txt --labels sites/example/labels.yaml -o sites/example/procedures/ex_cdc_setup.yaml
python3 -m assistant.authoring validate sites/example/procedures/ex_cdc_setup.yaml          # 0 errors, 6 'needs review' warnings
python3 -m assistant.authoring validate --strict sites/example/procedures/ex_cdc_setup.yaml # fails until reviewed
```

- **validate** reports every problem `procedure.load` would raise (it stops at the first) plus the ones it lets
  through, each with its file line: YAML syntax, unknown step or error keys, the `procedure.validate` rules (re-stated
  so they also hold under `python -O`), the safety guard on every display text (CYCLE.md Rule 5), values the engine
  cannot format, steps that will never be pre-cued, and the site rules below. Exit 1 on any error.
- **enroll-labels** reads a CSV, a `labels.yaml`, or a directory of photographed labels already OCR'd to text (one
  `<name>.txt` per label; the first line is the label, later lines are kept as `ocr_extra`). It fills a missing
  `char_mm_src` with an ASSUMED text, merges look-alikes found within the list (`--auto-lookalikes`; always on for a
  directory), and reports labels the exact matcher cannot tell apart (exit 1). Live matching is `exact` by default
  (`assistant/live/match.py`): the text must be the label as printed, character for character.
- **draft** turns SOP text into a draft procedure. Rule-based by default; with `--llm --config <file>` it asks Claude
  to segment the steps (below). A step that names an enrolled label gets an `object` check with its look-alike.

## SOP text format (for draft)

```
Title: <title>                 header lines before the first step (also: Id, Setting)
Document: <document number>    e.g. CDC-006-00019, Beech 1900D AMM 27-30-02, QC-017
Revision: <revision as printed> e.g. 08, 45, TR 27-7
Effective: <date>              revision or effective date, ISO form preferred
## <heading>                   optional section heading
10) [p.18] <step text>         a numbered or lettered step; the optional [reference] is the printed location
    <continuation lines>       joined to the step; text from "NOTE" on is kept as a note and never read for values
```

A step's `section` is `"<reference> step <n>"` (else `"<heading> step <n>"`, else `"step <n>"`). Make the reference
specific enough that the step number is unique under it: numbering often restarts under each heading, and the same
limit sat at AMM step q in one revision and step o in the next (NTSB AAR-04/01 appendices C and D).

Values are read from the step text only: a number with a unit, with a tolerance ("66 ± 8.0 lbs") or a range
("12-15 in-lb" = 13.5 +/- 1.5). Skipped and listed in `draft.notes`: container sizes ("1.5 mL microcentrifuge tube"),
computed quantities ("N x 8.5 µL"), and every value after the first in a step (a step holds one value check).
Units map to kinds as in `assistant/authoring/sop.py` UNITS; the kind is a reading of the unit and needs review.

## The source block on a value

Every drafted value carries, inside `value:`,

```yaml
value:
  kind: pipette_volume
  expected: 15
  tol: 0
  unit: uL
  source: {doc: CDC-006-00019, revision: '08', date: '2023-03-07', section: p.18 step 10}
  review: needs review
  src: "CDC-006-00019 rev 08 p.18 step 10: '15 µL' (SOP text, drafted by assistant.authoring rule-based)"
```

- `source` is display text: `procedure.validate` runs the safety guard on its strings, because the cue shows them.
  A document title the guard blocks (for example "Instructions for Continued Airworthiness", rule c.airworth) fails
  the file; cite the document number instead ("ICA 32-40-00", "AMM 27-30-02").
- Call it the source or the maintenance data, not "approved data": in FAA usage approved data is narrower than the
  acceptable data most AMM content is (FAA Order 8300.16A ch. 4 para 2c-2d; AC 120-77B paras 9.3, 9.9, 9.13).
- It must sit inside `value:`. A step-level `source:` key makes `procedure.load` raise TypeError (procedure.Step has
  no such field); `validate` says so with the line.
- Cue text from it (`assistant/authoring/cue.py`): `set volume 15 uL per CDC-006-00019 rev 08 (2023-03-07) p.18 step 10`,
  in place of the engine's `set pipette_volume 15`. A value without a source block is cued with
  "(no document cited)". The date is shown because a manual's revision is identified by its date
  (14 CFR 121.135(a): the date of last revision must be immediately ascertainable).

## Review before use

A draft is not a procedure a wearer may use. Every drafted value and object carries `review: needs review`, the file
has `draft: {status: needs review, approved_by: null}`, and its cues start with `DRAFT:`. `validate --strict` fails
until a named reviewer has checked each step against the cited document revision, removed every `needs review`, set
`tol` from the SOP (the drafter writes 0 with an ASSUMED tol_src when the SOP gives none) and filled `approved_by` and
`approved_on`. Procedures are approved, signed and dated before use (42 CFR 493.1251(d)); documents are approved
before issue and carry their revision status (ISO/IEC 17025:2017 8.3.2(a), (c)). The assistant never approves
anything (CYCLE.md Rule 5): approval is the site's act, recorded here by a person.

`dur_s`, `severity`, `rate`, commit points and value kinds in a draft are ASSUMED placeholders of the tool, not SOP
text. Each value and object step gets an error mode of severity 2 so that the engine pre-cues it (the engine cues
only steps with a failure mode of severity >= 2, `assistant/engine.py` Policy.cue_min_severity).

## The optional Claude call

`draft --llm --config <file>` sends the SOP text to the Claude API only if the config allows it
(`assistant/authoring/config.example.yaml`; copy it outside the repository):

- `egress_enabled: true` (default false), the API host on `allowed_hosts` (default empty), and a `model` id. No model
  id is kept in this repository; tests use `test-model` with a fake client and open no socket.
- The model only segments: steps, names, sections, value quotes, label texts. Every number is parsed from the quoted
  SOP text; a value quote, step text or label not found verbatim in the SOP is dropped and listed in `draft.notes`;
  names and sections pass the safety guard or are replaced (research/aviation-mx-domain.md F10 rule 4: no generated
  values).
- Each request appends a line (time, host, bytes, payload kind, channel) to `<output>.llm.jsonl`, the request-log
  form of CYCLE.md P34(a)(2). If egress is off or the call fails, the rule-based drafter runs and the draft says why.

## Proposed follow-up (not done here: it changes rule inputs)

This lane does not edit `assistant/procedure.py`, `assistant/procedures/` or `assistant/engine.py`. The schema change
it proposes, for one later engineer item:

1. **A source block on value steps of the scored set**: `value.source: {doc, revision, date, section}` and
   `value.unit` in `assistant/procedures/*.yaml`, `example: true` on the illustrative files. A new key of a step's
   check dict is a Rule 3(1) change: it needs the private before/after (100 runs, seed 7, both tiers: score, claimed,
   R-AI-4..8, `sensitivity.ask_probability_matching.recall`, asks/h of each procedure touched), unless the rule review
   rules a display-only key "text only". `source` and `unit` are not keys of `assistant/sim/model.yaml`, so
   procedure.validate's Rule 3(3) check passes them.
2. **Cue text from it in the engine**: `Engine._cue`, the wrong_value ALERT and the value ASK (`_what`) print units and
   "per <doc> rev <revision> <section>" in place of the kind, as `assistant/authoring/cue.py` does. `assistant/engine.py`
   is on the Rule 3(4) audit path list; acceptance: `sim_*.json` byte-identical (the simulator scores alert levels and
   times, not message text), every engine template passes `assistant/tests/test_guard.py`, and the LoFi render test
   shows the tag within the `MIN_CUE_LINES` a held ALERT leaves.
3. **Live refusal**: the live runtime refuses a procedure whose values lack a source block or still need review
   (`validate --strict` as the gate), and a hangar procedure without one.
