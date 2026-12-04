# Cycle 1 item evidence-grade-integrity: Close the evidence-grading loophole: a cited record spec or price grades no higher than the record's own source

## Summary

`calc/sources.py check()` used to grade a cited `data/<file>.yaml#<id>.<spec_key>` by the spec's tag alone. It also
graded a matching `.price_usd` 1.0, whatever the record's own `src` / `price_src` said. A design param citing a
"derived", recalled or "not published" spec therefore earned full evidence. So did a BOM line citing an
"UNVERIFIED: recall of list price" record.

The worker added `src_form_grade()` and capped both kinds of citation by the record's own source form. A null-valued
cited spec is now an error. The worker also added 14 tests and put `calc` in the pytest testpaths.

The three red-team lenses confirmed all the worker's numbers. They found one real gap: a citation that drops the field
(`data/<file>.yaml#<id>`) still earned 1.0 with no value check, so after the cap it beat a precise citation. They also
found several smaller holes. The fixer closed the gap and the holes in the item's own files:

- A bare record reference that backs a number now grades 0.5.
- A number citing a text spec grades at most 0.5. A number citing a list spec is checked against the list.
- `MEASURED:` must name a log file inside the repo.
- A derived source with an ASSUMED input grades 0.
- "recall" is read only after the URL or reference token.
- The placeholder regex no longer rejects x.com or mastodon links.
- A broken record chain is now reported as an error instead of a silent 0.

Effect today: 0. Neither design, its BOM or `model.yaml` cites `data/`, and back-to-back private scorecards with the
HEAD and the final `sources.py` are identical. LoFi stays at 24.1 and HiFi at 24.8, both with 0.0% evidence. The
caps matter once the rewritten designs cite records:

- 125 of 1,640 data specs grade below their tag grade when cited.
- 23 of 177 priced records grade below 1.0 (20 at 0.5, 3 at 0).
- All 177 priced records grade 0.5 when cited bare.

## Files

- `calc/sources.py`: grading rules, module docstring, `src_form_grade()`, `_form_grade()`, `_value_check()`,
  `_measured()`. Public signatures `check(src, value=None)`, `leaf_grade(l)`, `lint()`, `lint_data()` and `records()`
  are unchanged.
- `calc/test_grading.py` (new): 21 tests on synthetic records swapped in for `calc.sources.records`.
- `pyproject.toml`: `testpaths = ["assistant/tests", "eval", "calc"]`.
- `cycles/c001/evidence-grade-integrity.md`: this report.

## Claims

Lens verdicts are listed as sources / engineering / integrity. C = confirmed, R = refuted.

| # | Claim | Source | Verdict | Fix |
|---|---|---|---|---|
| 1 | Before this item, `check()` returned `TAG_GRADE[tag]` for a cited record spec whatever its `src` said, and 1.0 for any matching `.price_usd` whatever `price_src` said. | `git show HEAD:arglasses/calc/sources.py`: the spec branch ends `return TAG_GRADE.get(tag, 0.5), None`, the price branch `return 1.0, None` | C / C / C | none |
| 2 | `data/*.yaml` holds 1,640 specs in 399 records. Src forms: 1,271 URL, 176 derived, 117 UNVERIFIED, 45 ASSUMED, 23 "not ...", 8 `data/`, 0 other. Tags: None 1,016, UNVERIFIED 415, ASSUMED 160, CONFLICT 49. | scan of `calc.sources.records()`; reproduced by all three lenses | C / C / C | none |
| 3 | 105 untagged specs have a non-URL src: display-human-factors 56, sensing-compute-power 35, wetlab-domain 13, aviation-mx-domain 1. The worker said the plan's 100 was lower because "the data files changed after planning". | fixer's scan (`fx/scan1.py`) on a snapshot at 2026-12-04T10:25Z: 105 untagged non-URL, and 100 (54/33/12/1) untagged that are neither URL nor `data/` | R / C (count only) / R | The count stands; the explanation was wrong. The plan's 100 (54/33/12/1) leaves out the 5 untagged record-to-record `data/` srcs (display-human-factors 2, sensing-compute-power 2, wetlab-domain 1). Adding them gives 105. The three data files did not change between 01e3f7c and 31e1c0a (integrity lens: last changes b32fb7d, c590c39, 944748b all precede the plan commit). |
| 4 | 125 data specs now grade below their tag grade when cited at their own value. 76 untagged `derived:` specs drop 1.0 → 0.5 (display-human-factors 54, wetlab-domain 12, sensing-compute-power 9, aviation-mx-domain 1). 49 null-valued untagged specs that graded 1.0 now error (sensing-compute-power 24, software-platforms 10, cots-display-glasses 8, enterprise-ar-headsets 4, procedural-error-detection-ai 3). No spec grade rises. | old vs final `check()` over every spec (`fx/effect.py`, live snapshot 10:29:47Z); per file: aviation 1, cots 8, dhf 54, enterprise 4, pedai 3, scp 33, software 10, wetlab 12 | C / C / C | Rechecked after the fixes: the spec grades are identical to the worker's version for all 1,640 specs. |
| 5 | 23 of 33 priced records in sensing-compute-power.yaml grade below 1.0 when cited: 19 UNVERIFIED, 3 derived, 1 CONFLICT (recall). Examples: rpi-5-8gb $95, rpi-ai-hat-plus-26 $110, nvidia-jetson-orin-nano-super-devkit $249. The other 154 priced records (URL price_src) stay at 1.0. | old vs final `check('data/<file>#<id>.price_usd', price)` over all 177 priced records | C / C / C | Updated by fix F5: 20 prices now grade 0.5 and 3 grade 0, because their derived price_src names ASSUMED inputs: stack-scp-lofi-pi5-belt $355, stack-scp-lofi-thin-node $145, stack-scp-hifi-orin-belt $3,428. Still 23 lowered, none raised. |
| 6 | Designs when checked: lofi rev 0 (65 leaves, 9 BOM lines), hifi rev 0 (76 leaves, 13 BOM lines), `model.yaml` 16 keys (15 graded leaves). None cite `data/`, so the old-vs-new grade diff is empty. | `fx/effect.py` on the live snapshot at 10:29:47Z; combined sha1 of `designs/*/params.yaml`, `designs/*/bom.csv` and `assistant/sim/model.yaml` = 34b44dab…, unchanged at 10:30:49Z after install | C / C / C | Rechecked with the final code: 0 changed leaves, 0 changed BOM lines, 0 changed model.yaml leaves. |
| 7 | Back-to-back private runs gave identical scorecards with the old and new `sources.py`: lofi 24.1 / claimed 96.3 / evidence 0.0% (0/57), BOM $939; hifi 24.8 / claimed 99.3 / 0.0% (0/65), BOM $9,560. | worker's runs at 10:06Z | C / C (reran new only) / C | The fixer reran old (HEAD) and final back to back: the scorecards are identical, with HiFi claimed now 99.2. The scratch copy includes another item's uncommitted edits to `assistant/sim/perception.py` and `run.py` (mtime 10:21–10:22, after the worker's snapshot), and both runs use them. Every other number is unchanged. |
| 8 | All 8 record-to-record `data/` srcs resolve with matching values: 5 to URL specs (1.0), 2 to UNVERIFIED specs (0.5), and 1 is tagged ASSUMED (0). | `check()` on the 8 srcs; `fx/scan1.py` lists them | C / C / C | none (none raise an error under the final code) |
| 9 | Only one URL-form record src mentions "recall": icnirp-2013 `e_ir_cornea_long_exposure_w_m2` ("value recalled"), already tagged UNVERIFIED. No record src is a malformed or placeholder URL. | scan of every spec src and price_src | C / C / C | none |
| 10 | The signatures of `check`, `leaf_grade`, `lint`, `lint_data` and `records` are unchanged. `eval/test_sources.py` is unmodified and passes. | `git diff`, `git status` | C / C / C | The full suite now gives 50 passed (it includes other items' new tests). |
| 11 | The old docstring said a bare `data/<slug>.yaml#<id>` grades "1.0, or the record's own tag", but the code always returned 1.0. | HEAD docstring line 7 vs the `return 1.0, None` branch | C / C / C | The docstring now describes the new bare rule (fix F1). |
| 12 | (rule_changes) "Before this change … a BOM line citing an 'UNVERIFIED: recall of list price' record [earned 1.0]", implying the BOM loophole is closed. | worker report | – / R / (raised as problem) | It was closed only for the keyed `.price_usd` form. `check('data/sensing-compute-power.yaml#rpi-5-8gb', 5)` returned (1.0, None). Fixed by F1: a bare record citation backing a number now grades 0.5. The rule_changes entry below says so. |
| 13 | (open question) Chain errors raise no lint error "because lint_data's behaviour had to stay unchanged". | worker report | – / R / – | Correct refutation: `lint_data()` never calls `check()`. Fixed by F7: chain errors are now returned as errors on the citation and so appear in `lint()` for design params, BOM lines and model.yaml. `lint_data()` is unchanged. |

## Rule changes

1. **Evidence grade of cited record specs and prices is now capped by the record's own source form.**
   - A cited spec grades `min(tag grade, src_form_grade(spec src))`.
   - A cited `.price_usd` grades `src_form_grade(price_src)`, and a missing `price_src` gives 0.
   - `src_form_grade` gives:
     - URL: 1.0, or 0.5 if the text after the URL mentions "recall".
     - `derived` / `UNVERIFIED` / recall / other form: 0.5.
     - `derived` that names an ASSUMED input: 0.
     - `ASSUMED`, `not ...`, empty, or a bare-value spec with no src: 0.
     - `MEASURED: <log file in repo>`: 1.0.
     - `data/` reference: the grade of `check()` on it, followed for at most 3 hops.

   Rationale: CYCLE.md rules 2–3. Without the cap, a citation of a derived, recalled or unverified record value earns
   full evidence just as both designs start citing records. The 0 for derived-from-ASSUMED follows the data files' own
   convention: all 11 derived specs that name an ASSUMED input are tagged ASSUMED. Prices have no tag, so the rule
   reads the text.

   Measured effect when cited: 76 derived specs 1.0 → 0.5, 20 prices 1.0 → 0.5, 3 stack prices 1.0 → 0. Today 0,
   because no design cites `data/`. Source: plan.json item evidence-grade-integrity; `fx/effect.py`.
2. **A cited record spec whose `v` is null is a lint error** ("record spec has no value", grade 0). It used to grade
   by its tag: 1.0 for the 49 such specs, all untagged. Rationale: a citation of a missing value supports nothing.
3. **A bare `data/<file>.yaml#<id>` reference that backs a number now grades 0.5 (was 1.0).** This covers a numeric
   param, a BOM price, a `model.yaml` value, or a record src that cites a bare record. A bare reference with text or no
   value keeps 1.0. Rationale: a bare reference names no field, so the linter checks no value. A BOM line priced at
   $5 against a $95 record graded 1.0. After rule 1, dropping `.price_usd` would have scored better than citing it.
   This deviates from plan step 4 ("leave bare references as they are"); all three lenses flagged the bypass as major.
   Effect today 0: no design, BOM line, `model.yaml` leaf or record src cites a bare record for a number. All 177
   priced records grade 0.5 when cited bare.
4. **A numeric value citing a non-numeric record spec grades at most 0.5. A numeric value citing a list of numbers is
   checked.** It must match an element within 2%, or lie within a two-number list read as a range; otherwise it is
   an error. Before, both earned the full tag grade with no check. The data holds 161 text specs and 26 numeric-list
   specs.
5. **`MEASURED: <path>` now needs a file inside the repo.** A directory, a missing file or a path outside `arglasses/`
   fails (0, error). Before, `MEASURED: .` and `MEASURED: /etc/hostname` graded 1.0. No src in the designs,
   `model.yaml` or `data/` uses MEASURED today.
6. **Errors inside a record's own source are reported on the citation instead of a silent 0.** These cover a value
   mismatch, a missing record, a cycle, a chain deeper than 3 hops, a malformed or placeholder URL, and a missing
   MEASURED log. They appear in `lint()` for design params, BOM lines and model.yaml. `lint_data()` is unchanged.
7. **The placeholder regex is narrowed.** It is now
   `example\.(com|org)|https?://\.\.\.|https?://x+(?![\w.-])|<url>|\bTODO\b` (case-insensitive). Real
   `https://x.com/...` and `https://mastodon.social/...` links are no longer rejected. `https://...`, `https://xxx`,
   `https://xx/` and any whole-word "todo" still are. This can raise a grade from 0 to 1.0 for such a URL. Across
   5,212 strings in data/, designs and model.yaml there are 0 placeholder hits under both the old and the new regex,
   so the effect today is 0.
8. Spec tags are upper-cased before the `TAG_GRADE` lookup (worker). This can only lower grades, and every current
   tag is already uppercase.

## Fixes made

- **F1 (bare-record bypass; engineering P1/P2, integrity P1, sources P1).** `_check`'s bare branch now returns
  `(0.5, None)` when the value is a number (not a bool), and `(1.0, None)` otherwise. `_form_grade` inherits this, so
  a record `price_src` or spec src that cites a bare record grades 0.5. Tests: `test_bare_record_backing_a_number_half`
  and `test_unchanged_forms` (bare with no value or text: 1.0).
- **F2 ("recall" read in the URL or key; sources P2).** `_form_grade` looks for "recall" only in the text after the
  first token when that token is a URL or `data/` reference. Tests: a `chan.recall` key cited through a record grades
  1.0, and `https://www.nhtsa.gov/recalls` grades 1.0. `url_recalled_spec` still grades 0.5.
- **F3 (placeholder false positives; sources P4, engineering P5).** Implemented as rule change 7. Test:
  `test_placeholders`.
- **F4 (MEASURED accepts any path; integrity P2).** `_measured()` resolves the path and requires a file inside
  `ROOT`. Test: `test_measured_needs_a_log_file_in_the_repo`.
- **F5 (derived price built on ASSUMED inputs; engineering P3, integrity P4).** `_form_grade` returns 0 for a
  `derived...` src that mentions "assumed". Test: `test_derived_from_assumed_zero` (spec and price).
- **F6 (numeric param citing text or list spec; integrity P3).** A new `_value_check()` covers it. It is applied as a
  0.5 cap for text, not the lens's error. Test: `test_numeric_param_against_text_or_list_spec`.
- **F7 (silent zero on broken chains; engineering P4).** `_form_grade` returns `(grade, error)` and `src_form_grade`
  returns its grade. `_check` wraps the inner error ("…: the record's own src fails: …"). The tests for the cycle, the
  4-hop chain and the mismatch now assert grade 0 and a specific error. `test_broken_record_source_is_reported` covers
  a placeholder URL in a record.
- **F8 (the depth-2 test could not fail; engineering P6).** `c.z` is now an untagged URL spec, so the depth-2 chain
  expects 1.0. A broken implementation that treated `data/` as "other" (0.5) now fails. Added chains ending in an
  UNVERIFIED spec (0.5) and an ASSUMED spec (0).
- **F9 (docstring; engineering P7).** The table is rewritten: the URL rule reads "first token a URL; no placeholder
  anywhere", and the table covers the bare-reference rule, the value-check rules, the MEASURED rule, the bare-value
  spec ("empty or missing"), the chain errors and the lowest-rule-wins order.
- **F10 (claim 3 explanation; sources and integrity lenses).** Corrected in the Claims table above.
- **F11 (rule_changes text; engineering).** Rewritten above. The bypass is now closed, and rule 3 says so.

## Rejected review points

- **Integrity P1, the hard-error variant** (a bare reference with a number is a lint error, "a number must cite a
  field"). Partly rejected. I applied a 0.5 grade with no error, as in the engineering lens's preferred fix. `lint()`
  exits 1 on any error, and both design items are rewriting their params and BOMs concurrently. A hard error would
  fail their lint at integration for a citation that is imprecise but not wrong. 0.5 already removes the incentive.
  Whether to escalate it to an error is listed under open questions.
- **Engineering P1, the "always 0.5" variant** (every bare reference grades 0.5). Narrowed to bare references that
  back a number. A bare citation of the record for a model name or other text is exactly what the record supports, so
  it keeps 1.0, as the integrity lens proposed.
- **Integrity P3, the error variant** (a number citing a text spec is an error). Rejected for text, applied for lists.
  A number taken from a text spec such as "1920x1080 OLED" can be legitimate, but the linter cannot check it, so it
  gets half credit rather than failing. A number that matches no element of a numeric list is a real mismatch, so it
  stays an error, like the existing 2% rule.
- **Sources P1, the part in `calc/metrics.py`** (rewrite bare BOM sources to `.price_usd` in `bom_grade`). Not
  applied: `calc/metrics.py` is not owned by this item. F1 closes the BOM bypass inside `calc/sources.py`, because
  `bom_grade` calls `check()`.
- **Sources P3** (stale rpi-5-8gb and rpi-ai-hat-plus-2 prices). Not rejected, but it cannot be fixed here: the data
  files are researcher-owned. It moves to the follow-ups. The fixer spent no searches on it, so the reviewer's
  figures (from search extracts; www.raspberrypi.com is not fetchable from the sandbox) remain UNVERIFIED.
- **Engineering verdict on claim 7, "I did not rerun the old module".** Not a defect. The fixer reran both
  back to back (Checks).

## Checks

The analysis scripts are kept in scratch, not in the repo. `fx/scan1.py`, `fx/effect.py` and `fx/extra.py` stand for
/tmp/claude-0/s/889169790501/scratchpad/fx/scan1.py, /tmp/claude-0/s/889169790501/scratchpad/fx/effect.py and
/tmp/claude-0/s/889169790501/scratchpad/fx/extra.py. They import the HEAD module as `calc.sources_old` and the
worker's version as `calc.sources_worker`.

- `cd arglasses && python3 -m calc.sources` (repo, after the final install at 2026-12-04T10:30:49Z): `0 source
  errors; 399 data records`, exit 0.
- `python3 -m pytest -q -p no:cacheprovider` (repo, after install): **50 passed**. This includes the 21 tests in
  `calc/test_grading.py`, the unchanged `eval/test_sources.py`, and other items' tests.
- `python3 -m pytest -q calc/test_grading.py eval/test_sources.py`: 24 passed.
- `tomllib.load(pyproject.toml)`: `testpaths = ['assistant/tests', 'eval', 'calc']`.
- The same suite and linter on a fresh snapshot of the live repo (10:29:47Z) with the final files gave 50 passed and
  0 source errors.
- Old (HEAD) vs worker vs final `check()` (`fx/effect.py`, live snapshot):
  - Specs: 125 lower than HEAD, 0 rises, 0 different from the worker's version. The only new errors are the 49
    "record spec has no value".
  - Prices: 23 lower than HEAD, 0 rises. 3 differ from the worker's version (0.5 → 0, the derived-from-ASSUMED stack
    prices). No price errors.
  - Designs: lofi rev 0 has 0/65 leaves and 0/9 BOM lines changed. hifi rev 0 has 0/76 and 0/13. `model.yaml` has
    0/16 changed.
- `fx/extra.py`:
  - Bare citations of the 177 priced records at their own price: HEAD {1.0: 177}, final {0.5: 177}.
  - Spec value kinds: 1,338 numeric, 161 text, 66 bool, 49 null, 26 numeric lists.
  - Placeholder hits over 5,212 strings: 0 with the old regex and 0 with the new one.
  - No src starts with MEASURED.
- **Private score check, run back to back in the scratch copy** (`ARGLASSES_OUT=$(mktemp -d) python3 -m
  assistant.sim.run --runs 100 && python3 -m eval.score --quiet`), first with the HEAD `sources.py`, then with the
  final one. `diff` of the two `scorecard.md` files is empty, and no "Source errors" section appears.

  | Tier | Score | Claimed | Evidence | BOM |
  |---|---|---|---|---|
  | lofi | 24.1 | 96.3 | 0.0% (0/57 sourced) | $939 |
  | hifi | 24.8 | 99.2 | 0.0% (0/65 sourced) | $9,560 |

  HiFi claimed is 99.2 here and 99.3 in the worker's run. The difference comes from another item's working-tree
  edits to `assistant/sim/perception.py` and `run.py` (10:21–10:22). Both of these runs include them.
- No YAML was written by this item.
- A final recheck at 10:33:22Z gave `0 source errors; 421 data records` and 50 passed. A concurrent item had added a
  10th data file in the meantime. The effect counts above come from the 399-record snapshot.

## Issues left

1. **Report bare numeric citations in the linter.** F1 grades a bare `data/…#<id>` that backs a number 0.5, but
   `lint()` says nothing, so a designer sees only the lower grade. In an item that may change `lint()`, add a
   non-fatal notice or an error for design params, BOM lines and `model.yaml` values that cite a bare record for a
   number: "cite .<spec_key> or .price_usd". Acceptance: a synthetic BOM line with source `data/<f>#<id>` produces a
   lint message naming `.price_usd`, and current designs lint clean.
2. **Re-check the prices the LoFi BOM is about to cite** (data/sensing-compute-power.yaml, researcher-owned).
   - rpi-5-8gb: price_usd 95, CONFLICT. The sources lens reports $125 after the February 2026 rise and $175 after
     2026-04-01 (Raspberry Pi news; gigazine; Tom's Hardware lists $130). These come from search extracts and are
     UNVERIFIED.
   - rpi-ai-hat-plus-2: price_usd 130, with a URL price_src (a launch news article), so it grades 1.0. The lens
     reports that the April 2026 announcement adds $50 and that the product page reads "Available now for $200".
     UNVERIFIED.

   Acceptance: each value is re-read from a current vendor or distributor page (with a seen date) and tagged
   CONFLICT until then. Verifying needs www.raspberrypi.com or a US distributor host.
3. **Re-source the 20 remaining non-URL price_src fields in data/sensing-compute-power.yaml** (Raspberry Pi cameras,
   boards and AI HATs, Jetson dev kits, OAK-D, BNO085, phones, Shokz). Re-check each value as well as its source. Also
   itemise the 3 derived stack prices, which now grade 0 because they name ASSUMED inputs. Acceptance: the count of
   records in that file whose `check('data/sensing-compute-power.yaml#<id>.price_usd', price)` < 1.0 falls from 23,
   and each new price_src is a fetchable URL with a seen date.
4. **Fill or remove the 49 null-valued specs** (sensing-compute-power 24, software-platforms 10, cots-display-glasses
   8, enterprise-ar-headsets 4, procedural-error-detection-ai 3). Acceptance: no spec in `data/*.yaml` has `v: null`,
   or each remaining one is explained in `notes`.
5. **Make derived record values traceable.** When a `derived:` src names `data/<file>.yaml#<id>.<key>` inputs, grade
   it as the minimum of those inputs' grades instead of a flat 0.5. This affects 76 untagged derived specs, mostly
   display-human-factors design targets. Acceptance: a test where a derived spec citing two URL-sourced specs grades
   1.0 and one citing an UNVERIFIED spec grades 0.5; the full suite stays green.
6. **Lint record-to-record chains in `lint_data()`.** Report `data/` srcs inside records that cycle, run deeper than
   3 hops or mismatch in value. Today these surface only when a design cites the record. Acceptance: `lint_data()`
   returns an error for a synthetic cycle, and current `data/` lints clean (all 8 chains resolve).

## Follow-ups

- **designs/README.md (designer-owned).** Replace the sentence after the data-record example with:

  > The linter (`python3 -m calc.sources`) checks that the record exists, that the spec has a non-null value, and
  > that a number matches it within 2% (a list of numbers must contain it, or a two-number list must bracket it). A
  > cited record field grades no higher than the record's own source: the lower of the spec's tag grade and the form
  > of the spec's own src (URL 1.0, or 0.5 if it says recall; derived/UNVERIFIED 0.5; derived from an ASSUMED input,
  > ASSUMED, not ..., or empty 0; a data/ reference is followed up to 3 hops). A number citing a text spec is not
  > checked and grades at most 0.5. Always cite the field: a bare `data/<file>.yaml#<id>` that backs a number or a
  > BOM price grades 0.5. A BOM `data/<file>.yaml#<id>.price_usd` line is checked within 5% and graded by the
  > record's price_src the same way (no price_src: 0). `MEASURED:` must name a log file inside the repo.

  Acceptance: the README text matches the `calc/sources.py` docstring table.
- **data/README.md (researcher-owned).** After the specs example, add:

  > A design that cites a spec or price earns no more than its src supports: URL 1.0 (0.5 if the src says recall),
  > derived/UNVERIFIED 0.5, ASSUMED / not ... / empty / derived from an ASSUMED input 0. Give a URL wherever one
  > exists. Do not record a spec with `v: null`: leave it out and say why in notes, because citing a null spec is a
  > lint error. A `data/` src inside a record must cite a field (`#<id>.<key>`), not a bare record.

  Acceptance: the README states the cap, the null-value rule and the field rule.
- **Red team for lofi-design-rev1 and hifi-design-rev1.** Grep their `bom.csv` and `params.yaml` for bare
  `data/…#<id>` sources and for numbers citing text specs. Both now grade 0.5, which is correct, but the designer
  should cite the field.
- **Measurement-log location.** Define where measurement logs live (for example `bench/results/` or `measurements/`)
  and require `MEASURED:` paths to be inside it. README.md:61 says "the log is linked". Today
  `MEASURED: README.md` would still pass. Acceptance: `check('MEASURED: README.md')` grades 0 and a log under the
  chosen directory grades 1.0.

## Open questions

- **"recall" as a metric.** Any record src whose text after the URL mentions "recall" is capped at 0.5. A src that
  quotes a detection-recall figure ("Table 2, recall 0.81") would be capped wrongly. No record does this today: the
  one URL src with "recall" means "value recalled". Should the rule match only "recall of", "recalled" and "(recall"?
- **Bare numeric citations: 0.5 or an error?** F1 chose 0.5 so as not to break the concurrent design rewrites. Once
  they land, should `lint()` make it an error (issue 1)?
- **Age of the price source.** A launch-news URL as price_src earns 1.0 even when the price has since risen
  (rpi-ai-hat-plus-2). Should price grading consider the type or age of the page (a current listing vs a news article)
  or the `seen` date?
