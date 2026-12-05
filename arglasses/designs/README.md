# Designs

One folder per track. Each has:

- `design.md`: the design narrative. What it is, why, the block diagram, the build steps, the catches, and what to measure first.
- `params.yaml`: every number the calc and simulator read. A value is `{v: ..., src: ...}`. A bare value counts as
  ASSUMED. Prefer citing the data record field: `src: data/cots-display-glasses.yaml#even-g2.fov_diag_deg`. The linter
  (`python3 -m calc.sources`) checks that the record exists and its value matches within 2%, so the chain from design
  to source is machine-checked. Other forms: a URL, `MEASURED: measurements/<tier>/<file>.yaml#<id>` (a measurement
  record, below), `derived: <how>` (half credit at most), `research/<note>.md` (half credit), `UNVERIFIED: ...` (half),
  `ASSUMED: <what would replace it>` (none). `derived:` and `UNVERIFIED:` must name their inputs (below). A source
  that fails the linter grades 0. The full rules, with the cycle-3 rulings that adopted them, are in
  [Source and BOM rules](#source-and-bom-rules).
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

One reference for designers. The rulings are in `cycles/c003/rule-review/` (P1, P2, P5, P10, P11); the grader is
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
| `derived: <how>` | min(0.5, the lowest grade of the inputs it names); 0 if the text contains `ASSUMED` |
| `UNVERIFIED: <what, from where>` | 0.5 if it names an input, else 0 |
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
spec's `v`).

Not checked by the grader, so the integrity red team checks every new record: that the record file was first
committed after STATE.md "Build status" records delivery of the measured part (order id and date), and that the
readings are honest.

**True/false leaves.** P2(a) needs a numeric value, so a pass/fail leaf such as `safety.retained` (LoFi M23, HiFi
FM-15) cannot be cited as `MEASURED:`: the citing value `true` fails the 2% check and grades 0. Until a ruling, log
the trials as readings of 1 (pass) and 0 (fail) with `stat: min`, and cite the leaf as
`derived: M23 passed, MEASURED: measurements/<tier>/<file>.yaml#<id>` (0.5). `safety.z87` is never backed by a log
(P1). Whether a 0/1 record may back a true/false leaf at 1.0 is a cycle-4 rule question.

**Dry runs are not measurements** (CYCLE.md, P1). Every file a dry run, mock or replay writes begins with the line
`DRYRUN`. A record file, `units.yaml` or readings file whose first line is `DRYRUN` (or `# DRYRUN`, also after a
byte-order mark) grades 0, and so does a record file, record, `units.yaml` or unit entry carrying a truthy `DRYRUN`
key (the JSON form the `build/` dry-run tools print, `{"DRYRUN": true, ...}`). A first line `dryrun: false` is not a
header. The
scorer cannot tell honest readings from invented ones, so a new measurement record counts only after it is listed in
the cycle log and red-teamed, and only after STATE.md "Build status" records delivery of the measured part. No log
backs `safety.z87` (as-worn impact needs an accredited-lab report or a site safety acceptance record).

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
(P2(c), DEM) is cycle 4.

### Named inputs for `derived:` and `UNVERIFIED:` (P11(c))

In force now, for params, BOM and `model.yaml` srcs (data-record srcs keep their own rules until B-26). The grader
finds these inputs anywhere in the text:

| Input | Its grade |
|---|---|
| a URL, `https://host/path` | 1.0 if check() passes it (a placeholder is not an input) |
| `data/<file>.yaml#<id>[.<spec_key>]` | its check() grade, no value compared (a bare record 1.0) |
| `MEASURED: measurements/<tier>/<file>.yaml#<id>` | 1.0 if valid; an invalid one fails the whole src (0, ERROR) |
| `research/<note>.md`, or any existing repo file (`designs/lofi/design.md`, `bench/results/x.json`, `calc/metrics.py`) | 0.5 |
| `params:<dotted.path>`, a leaf of the same file (`params:latency.fast.capture`, `params:connected_tools[0].kinds`) | that leaf's grade |

- `derived:` grades min(0.5, lowest input grade). It grades 0 if its text contains `ASSUMED` (any case) or names an
  input that grades 0 (an ASSUMED-tagged spec, a spec with an ASSUMED or missing src, an ASSUMED leaf).
- `UNVERIFIED:` grades 0.5 if it names at least one input, else 0 (WARN). Write where the claim came from:
  `UNVERIFIED: search extract of https://vendor/page (host refused, seen 2026-12-05)`. The adopted text zeroes
  `ASSUMED` text and ASSUMED inputs for `derived:` only, so an `UNVERIFIED:` src whose text contains `ASSUMED`, or
  whose only inputs grade 0, still grades 0.5. Do not write one: the red team treats it as ASSUMED (a refuted claim,
  Rule 3), and closing the gap is a cycle-4 P11 question.
- `derived:` naming no input: WARN, and 0.5 while `STRICT_DERIVED = False` in `calc/sources.py`, 0 once it is
  flipped. The flip is pre-approved for a later cycle, after B-44 (HiFi) and B-57 (LoFi) re-cite; it needs only a
  Rule-changes line. A reference that does not resolve is not an input, and the lint warns about it.
- Whether a named input is relevant to the derivation cannot be checked by machine; the red team checks it. Any
  existing repo file counts as an input today, including code and config (`calc/metrics.py`, `pyproject.toml`), which
  says nothing about a value. Name the leaves (`params:display.fov_h_deg`) or the record the derivation uses instead;
  whether code and config files stop counting before the `STRICT_DERIVED` flip is a cycle-4 P11 question.

### `safety.z87` (P5)

The code lands with the grading-hygiene item (`calc/metrics.py`); R-SAF-1 stays one hard row. `z87` is true only if
all hold:

1. `safety.z87.v` is true and its leaf grade is at least 0.5. The marking must come at least from a vendor or
   reseller page; an `ASSUMED` src, or no src, fails.
2. The src is `data/<f>.yaml#<id>.<key>` where `<key>` starts with `z87` and `<id>` is the record of a
   `head_worn: true` line of the tier's `bom.csv` (the marking of a protector that is actually bought). A
   standard-text record (`eyepro-ansi-*`), a part not on the BOM, a URL or a `MEASURED:` src cited directly fails.
3. If the cited spec's own src is `MEASURED:`, its path lies under `build/<tier>/safety/`. (A MEASURED src outside
   `measurements/<tier>/` already grades 0 under P2(a), so in practice the marking is cited from a vendor or reseller
   page.)

The wear gate (`calc/weargate.py`, user-only records in `build/<tier>/safety/`) is a status line and never changes a
score. No item writes under `build/<tier>/safety/` (CYCLE.md Rule 5).

### bom.csv `kind` column (P10)

The code lands with the grading-hygiene item (`calc/params.py`, `calc/metrics.py`); the kind lint in
`calc/sources.py` is cycle 4. An optional last column, `kind`:

- `part` (the default when empty): anything bought into the unit, worn, carried in operation, named in params.yaml,
  `connected_tools` or the simulator. Material consumed into the unit (filament, print-service parts) is a part.
  A connected instrument is a part, priced at market price even if the site owns it.
- `shipping`: one line per vendor. A vendor that shows shipping only at checkout is entered at the highest read
  shipping figure in the same BOM, src `ASSUMED: <vendor> shipping shown only at checkout; replace on order day`.
- `tool`: equipment used only to fabricate or test the unit: not worn, not carried in operation, not named in
  params.yaml, `connected_tools` or the simulator. A `tool` line with `head_worn` true, or with a `ref_id` equal to a
  `connected_tools` ref_id, is a lint error (cycle 4). Turning an existing part line into a tool is a Rule-changes
  entry.

Any other `kind` value is a lint error (cycle 4, `calc/sources.py`).

`bom_total_usd` (R-BUD-1, hard) and the BOM grade use `part` lines only, at pre-tax market price. A landed estimate
(parts + shipping + tax at `requirements.yaml` `reference.sales_tax_rate`; tools listed apart) is printed but not
scored; a rate set in a design is ignored. Each printed part is counted once: as material (a part) with the printer as
a tool, or as a print-service price, never both. Do not add shipping or tool rows before the `kind` code lands: until
then every row counts as a part.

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
