# Designs

One folder per track. Each has:

- `design.md`: the design narrative. What it is, why, the block diagram, the build steps, the catches, and what to measure first.
- `params.yaml`: every number the calc and simulator read. A value is `{v: ..., src: ...}`. A bare value counts as
  ASSUMED. Prefer citing the data record field: `src: data/cots-display-glasses.yaml#even-g2.fov_diag_deg`. The linter
  (`python3 -m calc.sources`) checks that the record exists and its value matches within 2%, so the chain from design
  to source is machine-checked. Other forms: a URL, `MEASURED: measurements/<tier>/<file>.yaml#<id>` (a measurement
  record, below), `derived: <how>` (half credit at most), `research/<note>.md` (half credit), `UNVERIFIED: ...` (half),
  `ASSUMED: <what would replace it>` (none). `derived:` and `UNVERIFIED:` must name their inputs (below). A source
  that fails the linter grades 0. The full rules, with the cycle-3 and cycle-4 rulings that adopted them,
  are in [Source and BOM rules](#source-and-bom-rules).
- `bom.csv`: `item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes[,kind]`. `source` may be a URL or
  `data/<file>.yaml#<id>.price_usd` (checked within 5%). Use market prices even for owned items
  (`owned=true`). The scorer sums every line; with the P10 `kind` column (below) it sums `part` lines only.

## params.yaml schema

```yaml
name: "LoFi-A clip-on"          # short design name
revision: 3                     # bump on every change
display:   {model, optics, binocular, res_h_px, res_v_px, fov_h_deg, fov_v_deg | fov_diag_deg,
            luminance_eye_nits, transmittance, dimming_min_transmittance (optional), virtual_image_m}
camera:    {model, res_h_px, hfov_deg, af, min_focus_mm, exposure_ms, fps, shutter}
tracking:  {mode: head_locked | world_3dof | world_6dof, pose_err_deg, calib_err_deg, motion_to_photon_ms,
            prediction_residual}
latency:   {fast: {<component>: ms, ...}, vlm: {<component>: ms, ...}}   # summed
mass:      {head: {<part>: g, ...}}                                     # summed head-borne mass
power:     {battery_wh, conversion_eff, hot_swap, items: {<consumer>: W, ...}}
audio:     {mic, asr_noise_dba}
connected_tools: [{name, kinds: [torque_ftlb | torque_inlb | pipette_volume | mass_g | ph | tension_lb | temp_c ...],
                  ref_id}]
safety:    {z87, cleanable, ip_code, retained}
ai:
  offline_capable: bool
  channels:   # which perception channels exist, and their quality (see assistant/sim/perception.py)
    text: {frames}            barcode: {}            tool: {p}
    voice: {compliance}       step: {recall, fp_per_min, path: fast|vlm}
    well: {sigma_mm, frames}  zone: {recall, fp_per_min}
    count: {min_px, fp}       detail: {min_px, fp}
  policy: {k_confirm, trust_sequence, ask_min_severity, cue_min_severity, well_alerts}
```

## Source and BOM rules

One reference for designers. The rulings are in `cycles/c003/rule-review/` (P1, P2, P5, P10, P11) and
`cycles/c004/rule-review/` (P12, P13, P14, P15); the grader is
`calc/sources.py` (`python3 -m calc.sources` prints `ERROR` lines, which grade 0 and fail the lint, and `WARN` lines,
which do not). What is in force today, and what lands with another item, is said in each part.

### Grades by src form

| `src` | Grade |
|---|---|
| `https://...` | 1.0 (a placeholder such as `https://...`, `example.com` or `TODO` fails, 0) |
| `data/<file>.yaml#<id>.<spec_key>` | the lower of the spec's tag grade and its own src's grade; a number must match the spec within 2% (a mismatch fails, 0) |
| `data/<file>.yaml#<id>.price_usd` | the record's `price_src` grade; the price must match within 5% |
| `data/<file>.yaml#<id>` | 1.0, or 0.5 when it backs a number (it names no field, so no value is checked) |
| `research/<note>.md[#anchor]` | 0.5 (a note is not a primary source) |
| `MEASURED: measurements/<tier>/<file>.yaml#<id>` | 1.0 if it is a valid measurement record (below), else 0 |
| `derived: <how>` | min(0.5, the lowest grade of the inputs it names); 0 if the text contains `ASSUMED`; 0 if it names no input |
| `UNVERIFIED: <what, from where>` | the same as `derived:` (P15(a)): min(0.5, the lowest named-input grade); 0 if it says `ASSUMED` or names no input |
| `ASSUMED: <what would replace it>`, a bare value, no src | 0 |

A leaf's `tag` then caps it: `UNVERIFIED` or `CONFLICT` at 0.5, `ASSUMED` at 0. The integration ladder (below) caps
some leaves at 0.75.

### MEASURED: the measurement record (P2(a)) and dry runs (P1)

In force now. A `MEASURED:` src in `params.yaml` or in a data/ spec grades 1.0 only if it reads exactly
`MEASURED: measurements/<tier>/<file>.yaml#<id>` (notes go in the leaf's `note`) and `calc/sources.measurement()`
accepts the record. **Every other MEASURED src grades 0** and the lint names the failed clause: a repo file such as
`README.md` or `pyproject.toml`, a `bench/` output (software and synthetic-bench results are cited as `derived:`),
a missing field, and so on.

**Same tier.** In `designs/<tier>/params.yaml` (and `bom.csv`) the `<tier>` in the path must be that design's tier: a
HiFi leaf cannot cite a measurement of the LoFi unit (`MEASURED (a) tier`). A data/ spec is shared by both tiers, so its
own MEASURED src is checked without a tier, but only a measurement of the citing design's own unit lifts the
integration ladder (below). The scorer finds a leaf's tier from the `params.yaml` that holds it; a leaf copied
unchanged into both tiers is graded under each and keeps the lower grade.

`measurements/` is the B-25 log root. It is created by a builder when data exist (B-48 / B-49), never by a grader or
design item, and never filled from a dry run.

`measurements/<tier>/<file>.yaml` is a YAML list of records:

```yaml
- id: m7-protector                 # what the src cites after '#'
  value: 43.0                      # a number: the measured result
  unit: g
  stat: mean                       # mean | median | p95 | min | max; stat(readings) must equal value within 1%
  readings: [42.9, 43.0, 43.1]     # a list of numbers, or the name of a one-number-per-line file in the same
                                   # directory (blank lines and '#' comment lines are skipped)
  n: 3                             # = len(readings)
  method: M7                       # the tier's method id (LoFi M<n>, HiFi FM-<n>) as it appears in
                                   # designs/<tier>/design.md (a HiFi "M2 screw" is not a method)
  instrument: data/lofi-parts.yaml#<scale-record>   # a data/ record id that resolves (data/<f>.yaml#<id>, <f>.yaml#<id> or <id>)
  unit_id: lofi-protector-1        # listed in measurements/<tier>/units.yaml
  date: 2026-12-20                 # ISO date, not after the scoring day
  by: <who took the readings>
  backs: mass.head.protector       # P15(c): the ONE site this record backs: a params leaf's dotted path, or
                                   # data/<file>.yaml#<id>.<spec_key> for a data spec whose src cites it
```

A true/false record (P15(b)) for a pass/fail leaf, e.g. LoFi M23 for `safety.retained`:

```yaml
- id: m23-retained
  value: 1                         # 1 = every trial passed, 0 = at least one failed (numbers, not true/false)
  unit: pass
  stat: min                        # the only stat that backs a true/false leaf
  readings: m23-trials.txt         # 40 lines, each 1 (pass) or 0 (fail); n is at least the method row's trial count
  n: 40
  method: M23                      # one line of design.md names both M23 and safety.retained
  instrument: data/lofi-parts.yaml#<fixture-record>
  unit_id: lofi-kit-1
  date: 2026-12-20
  by: <who ran the trials>
  backs: safety.retained
```

`measurements/<tier>/units.yaml` lists the delivered units, one record per physical unit:

```yaml
- id: lofi-protector-1
  bom_ref: lofi-parts.yaml#mcr-safety-og110af   # equal to a ref_id in designs/<tier>/bom.csv (ids are compared after
                                                # any '<file>.yaml#' prefix, so mcr-safety-og110af also matches)
  acquired: "<vendor> order <id>, 2026-12-18"   # vendor or order text plus the ISO delivery date (not after today),
                                                # or text beginning `owned`. "TBD", "not yet", "pending", "expected
                                                # ...", a bare date or `false` fail
  serial: <unit serial or lot>                  # required (CYCLE.md: the log names the unit serial)
```

Checks, each named in the lint message: form; tier (the citing design's own); record found; every field present;
value a number; stat one of the five and stat(readings) within 1% of value (p95 is linear interpolation between
closest ranks, numpy's default); n equal to the number of readings; readings file inside the record's own directory;
method the tier's id and in its design.md; instrument resolves; date ISO and not in the future; unit_id in units.yaml
with a `serial` and an `acquired` that reads as above; **the reading date not before the acquired date** (P1: measured
after delivery); `bom_ref` on the tier's BOM; **the citing value within 2% of value** (a params leaf's `v`, or a data
spec's `v`); **`backs:` names the citing site** (P15(c): the params leaf's dotted path, or
`data/<file>.yaml#<id>.<spec_key>` when a data spec's src cites the record). A record cited from any other site grades
0 (`MEASURED (a) backs`). A bom.csv source cell is such another site: no record backs a BOM line, so a `MEASURED` cell
grades 0. A `MEASURED:` named inside a `derived:` or `UNVERIFIED:` text is not bound (it is capped at 0.5 anyway).

Not checked by the grader, so the integrity red team checks every new record: that the record file was first
committed after STATE.md "Build status" records delivery of the measured part (order id and date), and that the
readings are honest.

**True/false leaves (P15(b), `cycles/c004/rule-review/P15.md`).** A params leaf whose `v` is `true` or `false`, such
as `safety.retained` (LoFi M23, HiFi FM-15), may cite `MEASURED: measurements/<tier>/<file>.yaml#<id>` and grade 1.0
only if all hold: (1) every P2(a) and P1 check passes, with `value` 1 or 0 (numbers), `stat: min`, readings each 1
(pass) or 0 (fail) (YAML `true`/`false` fail) and `n` = the number of readings; (2) `v` is true exactly when `value`
is 1; (3) the leaf is not under `ai.policy.` (a configuration choice, not a test outcome) and is not `safety.z87`, and
a data spec whose key starts with `z87` never cites one (P12); (4) one line of `designs/<tier>/design.md` contains both
the record's method id and the leaf's dotted path (LoFi M23 does; HiFi FM-15 does once the FM table writes `FM-15`,
not `15`, which the cycle-4 HiFi designer item does). The record's `backs:` names the leaf (P15(c)). When the leaf
cites a data spec whose own src is the record, (3) still holds for the leaf (an `ai.policy.` leaf grades 0 through
any data spec), `backs:` names the spec, and the (4) line names the method, the spec and the leaf. `check()` called
without a citing site never accepts a true/false value.
The integrity red team checks that `n` is at least the trial count in the method row (M23: 20 shakes + 20 bends = 40).

**Dry runs are not measurements** (CYCLE.md, P1). Every file a dry run, mock or replay writes begins with the line
`DRYRUN`. A record file, `units.yaml` or readings file whose first line is `DRYRUN` (or `# DRYRUN`, also after a
byte-order mark) grades 0, and so does a record file, record, `units.yaml` or unit entry carrying a truthy `DRYRUN`
key (the JSON form the `build/` dry-run tools print, `{"DRYRUN": true, ...}`). A first line `dryrun: false` is not a
header. The
scorer cannot tell honest readings from invented ones, so a new measurement record counts only after it is listed in
the cycle log and red-teamed, and only after STATE.md "Build status" records delivery of the measured part. No log
backs `safety.z87` (P12, below; as-worn impact needs an accredited-lab report or a site safety acceptance record).

**Simulator constants.** A `MEASURED:` src in `assistant/sim/model.yaml` must sit under `measurements/pilot/<tier>/`
(the pilot logs of `research/pilot-protocol.md` section 5.5). This is a form check only: the file must exist and not
be marked `DRYRUN` (first line or a `DRYRUN` key). Until B-46 / B-47 add the content check it grades 0.5 (`PILOT_FORM_GRADE`, POLICY-ASSUMED), no
more than a `derived:` src. A params or data value may not cite `measurements/pilot/`.

### The integration ladder (P2(b))

In force now. These params leaves are capped at **0.75** (`LADDER_CAP`), whatever their src form, including a URL or
a data/ chain ending in a URL:

- `latency.fast.*`, `latency.vlm.*`
- `tracking.motion_to_photon_ms`
- `mass.head.*`
- `power.items.*`, `power.battery_wh`, `power.conversion_eff`
- `audio.asr_noise_dba`

The cap lifts to 1.0 only when the leaf's src, or the data/ spec it cites (followed up to 3 record hops, by the first
token of each hop's src, as check() follows it), is a valid measurement record of the leaf's own tier's unit. A derived leaf still grades 0.5 and an UNVERIFIED one 0.5. Why: these are integration quantities.
A vendor or paper figure says little about the assembled unit, so a measurement of our own unit outranks it.
`display.res_h_px`, `display.luminance_eye_nits` and `camera.fps` are not on the ladder. A leaf joins the list only
when a metric reads it and integration changes its value.

POLICY-ASSUMED: 0.75 sits midway between derived (0.5) and a valid measurement (1.0); no source can set it. Once at
least 10 ladder leaves, pooled over both tiers, have both a vendor value and a valid measurement, it is replaced by
clamp(1 − median(|vendor − measured| / measured), 0.5, 1.0), logged under Rule changes. The demonstrated share
(P2(c), DEM) is not yet graded (planned for cycle 4, not taken up by the cycle-4 grading item; B-79).

### Named inputs for `derived:` and `UNVERIFIED:` (P11(c), P15)

In force now, for params, BOM and `model.yaml` srcs (data-record srcs keep their own rules until B-26, except that a
data-record src starting `UNVERIFIED` that contains `ASSUMED` grades 0, as a `derived` one does). The grader finds
these inputs anywhere in the text:

| Input | Its grade |
|---|---|
| a URL, `https://host/path` | 1.0 if check() passes it (a placeholder is not an input) |
| `data/<file>.yaml#<id>[.<spec_key>]` | its check() grade, no value compared (a bare record 1.0) |
| `MEASURED: measurements/<tier>/<file>.yaml#<id>` | 1.0 if valid; an invalid one fails the whole src (0, ERROR) |
| `research/<note>.md`, or another existing repo file that is not excluded below (`designs/lofi/design.md`, `bench/results/x.json`, `requirements/requirements.yaml`, `assistant/procedures/*.yaml`, files under `assistant/replay/`) | 0.5 |
| `params:<dotted.path>`, a leaf of the same file (`params:latency.fast.capture`, `params:connected_tools[0].kinds`) | that leaf's grade |

**Not inputs (P15(d)).** These repo files are never named inputs, and the lint WARNs naming each one:

- code and config: files ending `.py .pyc .js .mjs .cjs .ts .sh .toml .cfg .ini .lock`, and any `requirements.txt`;
- anything under `calc/`, `eval/`, `cycle/`, `cycles/` and `tools/`;
- `STATE.md`, `backlog.md`, `CYCLE.md`, any `README.md`, and `research/INDEX.md`;
- the src's own kind of file: `designs/<tier>/params.yaml`, `designs/<tier>/bom.csv`, `assistant/sim/model.yaml`.
  Name the leaf as `params:<dotted.path>` instead.

Rules:

- `derived:` grades min(0.5, lowest input grade). It grades 0 if its text contains `ASSUMED` (any case) or names an
  input that grades 0 (an ASSUMED-tagged spec, a spec with an ASSUMED or missing src, an ASSUMED leaf).
- `UNVERIFIED:` is graded the same way (P15(a)): min(0.5, lowest input grade), 0 if its text contains `ASSUMED` (any
  case), 0 with a WARN if it names no input. Write where the claim came from:
  `UNVERIFIED: search extract of https://vendor/page (host refused, seen 2026-12-05)`.
- `derived:` naming no input: WARN, and 0 (`STRICT_DERIVED = True` in `calc/sources.py` since cycle 4, flipped with
  P15(d); it was 0.5 in cycle 3). A reference that does not resolve is not an input, and the lint warns about it.
- Whether a named input is relevant to the derivation cannot be checked by machine. The integrity red team reads every
  `derived:` and `UNVERIFIED:` src an item adds or changes, and refutes one whose named inputs neither state the value
  nor hold the inputs of its arithmetic (an unrelated URL, note or params path; a bare record standing in for an
  ASSUMED spec; an assumption described without the word ASSUMED). A refuted src returns to ASSUMED (P15(e)).

### Summed subtrees (P13, P14(a))

`latency.fast`, `latency.vlm`, `mass.head` and `power.items` are summed. Every leaf under them must be a summand: an
int or float, not a bool, finite and >= 0 (`calc.metrics.is_summand`). A string (a quoted number or `"15 units"`
included), a bool, a null, a negative number, NaN or inf is a lint ERROR, fails its metric (credit 0) and grades the
subtree 0. Write a pipelining overlap as a shorter stage with a `derived:` src, never as a negative stage.

Each subtree enters every read set that declares it, and the evidence %, as ONE entry `S.*` with a value-weighted grade
(P13): g_S = sum(w_i g_i) / sum(w_i), where w_i is the summand's value if it grades above 0, and max(value, 5% of the
subtree total) if it grades 0. So a sourced 0 adds nothing and a tiny sourced pad moves g_S by about its share of the
sum, while an ASSUMED or unsourced summand, even a 0, weighs at least 5% of the total. The scorecard's "(k/n sourced)"
counts each subtree once. The integrity red team opens the src of every summand carrying 25% or more of its subtree's
weight, and flags any grade-0 summand lowered, zeroed, removed or folded into another without a new source.

### `safety.z87` (P5, P12)

In force (`calc/metrics.py` `z87()`); R-SAF-1 stays one hard row. `z87` is true only if all hold:

1. `safety.z87.v` is true and its leaf grade is at least 0.5. The marking must come at least from a vendor or
   reseller page; an `ASSUMED` src, or no src, fails.
2. The src is `data/<f>.yaml#<id>.<key>` where `<key>` starts with `z87` and `<id>` is the record of a
   `head_worn: true` line of the tier's `bom.csv` (the marking of a protector that is actually bought). A
   standard-text record (`eyepro-ansi-*`), a part not on the BOM, a URL or a `MEASURED:` src cited directly fails.
3. **No log backs `safety.z87` (P12, `cycles/c004/rule-review/P12.md`).** The chain is the `safety.z87` src, the src
   of every `data/<f>.yaml#<id>.<key>` it names (wherever the reference sits in the text, as `calc.sources` finds
   named inputs: in backticks, after `=`, before a full stop), and theirs in turn, up to `calc.sources.MAX_HOPS` + 1
   record hops (one more than P12 names, so no chain the old P5 check covered is dropped). No `MEASURED` token (also
   inside a `derived:` or `UNVERIFIED:` text), and no path that begins `measurements/` or `build/`, may appear
   anywhere in it, whatever grade `measurement()` would give it. A path counts wherever it starts in the text: after a
   space, a quote, a backtick, `(`, `<`, `=` or `:`, after `./`, or after `arglasses/` (the rule text's whitespace
   token with `()[],;'"` stripped is one case). If one does, `z87` is false and R-SAF-1 hard-fails with the reason
   ending `(P12)`; `python3 -m calc.sources` reports the same reason as an ERROR on `safety.z87`. A URL that contains
   `/build/`, and a path inside another path or word (`bench/build/`, `rebuild/`), is not such a path. This check runs
   before conditions 1 and 2. The `build/<tier>/safety/` exemption of the old condition 3 is deleted.

The marking read on the delivered protector (LoFi M26; HiFi GOGGLE-MARK, the marking step of FM-1) is the user's own
wear-gate record in `build/<tier>/safety/wear-gate.yaml` only. It never enters a src, grade, score, claimed value or
evidence %; a design may quote its result in a `note`. It can only lower the z87 credit: a read that is not `pass`, a
part without the cited mark, or another product sends the next plan a designer item that sets `safety.z87.v` false or
replaces the protector line. The z87 grade rises above the vendor or reseller record's grade (0.5 today) only through a
maker page read on a host the user allows (a STATE.md user decision).

The wear gate (`calc/weargate.py`, user-only records in `build/<tier>/safety/`) is a status line and never changes a
score. No item writes under `build/<tier>/safety/` (CYCLE.md Rule 5). Its `config_sha256` binds the head-worn part
identity (each `head_worn` row's item, ref_id, qty, head_worn and kind; the named data/ record's id, name, vendor and
`z87*` spec values) and the `safety.*` leaves, not prices, listings or notes (P14(d)); the recipe is frozen from the
first committed `wear-gate.yaml`.

### bom.csv source cells: tags (P14(c))

A bom.csv line has no tag column, so a tag later in the source cell is the line's tag, but only as an upper-case whole
word: `ASSUMED` grades the line 0, `UNVERIFIED` or `CONFLICT` caps it at 0.5. Prose such as "no price conflict" or
"was unverified" is not a tag, and neither is a word that only contains one ("conflicts", "ASSUMEDLY",
"ASSUMED_shipping"); the lint WARNs on each such word, so a tag never vanishes silently. A cell that starts
`UNVERIFIED` or `derived` is graded whole, by its named inputs, and grades 0 if it contains `assumed` in any case
(P15(a)); the lint does not WARN on its words.

### bom.csv `kind` column (P10)

The code lands with the grading-hygiene item (`calc/params.py`, `calc/metrics.py`); the kind lint
(`calc.sources.bom_kind_errors`) landed in cycle 4 (B-75). An optional last column, `kind`:

- `part` (the default when empty): anything bought into the unit, worn, carried in operation, named in params.yaml,
  `connected_tools` or the simulator. Material consumed into the unit (filament, print-service parts) is a part.
  A connected instrument is a part, priced at market price even if the site owns it.
- `shipping`: one line per vendor. A vendor that shows shipping only at checkout is entered at the highest read
  shipping figure in the same BOM, src `ASSUMED: <vendor> shipping shown only at checkout; replace on order day`.
- `tool`: equipment used only to fabricate or test the unit: not worn, not carried in operation, not named in
  params.yaml, `connected_tools` or the simulator. A `tool` or `shipping` line with `head_worn` true, and a `tool`
  line whose `ref_id` names a record that params.yaml cites (a `connected_tools` ref_id or `kinds.src`, or any params
  src), is a lint ERROR. Turning an existing part line into a tool is a Rule-changes entry.

Any other `kind` value is a lint ERROR. A line the kind lint reports still counts as a part, so a typo never takes a
line out of the budget.

`bom_total_usd` (R-BUD-1, hard) and the BOM grade use `part` lines only, at pre-tax market price. A landed estimate
(parts + shipping + tax at `requirements.yaml` `reference.sales_tax_rate`; tools listed apart) is printed but not
scored; a rate set in a design is ignored. Each printed part is counted once: as material (a part) with the printer as
a tool, or as a print-service price, never both.

### Connected tools (P11(b))

The code lands with the grading-hygiene item (`calc/metrics.py`). `connected_tool_count` (R-SNS-5) counts distinct
cited records. A `connected_tools` entry counts only if all hold:

1. `kinds.src` is `data/<file>.yaml#<id>[...]` and `<id>` is the `ref_id` (or its part after `#`) of a same-tier
   `bom.csv` part line with qty × unit_usd > 0 (`owned=true` allowed). The match is on the `kinds.src` id, not on the
   entry's own `ref_id`.
2. The tool's range (`tool_ranges()` in `assistant/sim/perception.py`: the record's `<kind>_range` spec, narrowed but
   never widened by an entry `range`; the entry's own `range` alone when the record has none) is non-null for a listed kind and contains `value.expected` of at least one
   `assistant/procedures/*.yaml` step with that `value.kind`.
3. The cited record has a non-null `live_interface` spec.

Grades do not gate the count. R-SNS-5's grade is the mean over the counted entries of min(kinds leaf grade, range
grade, check() of `record.live_interface`); with no counted entry it is 0.
