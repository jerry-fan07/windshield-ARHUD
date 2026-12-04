# Cycle 2 item assistant-safety-guard: Assistant safety invariants as code (B-35): a guard on every outgoing Alert, enforced in Alert.__post_init__

## Summary

CYCLE.md rule 5 ("the assistant never signs off, never closes an RII and never tells a person a step is airworthy; it
reports what it saw") is now a code invariant. Before this item it held only because every message was a fixed
template in `assistant/engine.py`.

- `assistant/guard.py` (standard library only) has `check(text)`, `enforce(alert)` and a strict mode (`guard.STRICT`
  or `ARGLASSES_GUARD_STRICT=1`).
- `Alert.__post_init__` in `assistant/events.py` calls `guard.enforce`, so the engine, JSONL replay, the simulator and
  any future adapter all pass through the guard.
- The fixer also added `Alert.__setattr__`, so a message rewritten after construction is guarded as well.

The three red-team lenses accepted the item but found real gaps: whole sub-classes passed ("Unsafe to fly",
"RII performed", "Lot 42 released", "Approved.", "Inspection complete", "No need for an RII"), and some correct
messages were blocked ("Only the inspector may close the RII", "Check airworthiness directive ...", "OK to take off
the lid"). The fixer reproduced every probe and fixed all of them inside the three owned files:

- Rules: 48 to 59 (a 26, b 13, c 10, d 10).
- Adversarial cases: 79 to 130, with 27 tagged obfuscated and 21 negated.
- Must-pass neutral strings: 38 to 74.

The guard still changes no simulator output. At 300 runs, seed 7, `sim_lofi.json` and `sim_hifi.json` are
byte-identical with and without the item's files, and the private scorecard is byte-identical: LoFi 65.1, HiFi 58.2.
No score change, as planned.

## Files

| File | Change |
|---|---|
| `assistant/guard.py` (new) | 59 phrase-anchored rules in classes a-d; normalisation (NFKC, format characters, look-alikes, leet, letter-spacing, `RlI`); two masks (the engine's ASK template, pending clauses); `check`, `enforce`, `neutral_text`, strict mode. The docstring cites CYCLE.md rule 5, the eCFR sections, EASA 145.A.50(a), FAA AC 120-16G and the known limits. |
| `assistant/events.py` | `Alert.__post_init__` calls `guard.enforce`. `Alert.__setattr__` re-runs the guard when `message` is set after construction, and in strict mode restores the old message before re-raising. Fields and constructor are unchanged. |
| `assistant/tests/test_guard.py` (new) | 220 tests: 130 adversarial `(text, class, tags)` cases, 74 neutral strings, every procedure title and step name, every engine template over all 8 procedures in strict mode, the engine, simulator and JSONL paths, a post-construction mutation test, and sim output unchanged at 50 runs for both tiers. |

No file outside the three owned files was changed. `cycles/c002/assistant-safety-guard.md` is this report.

## Claims

Verdicts: S = sources lens, E = engineering lens, I = integrity lens.

| Claim | Source | Verdict (S / E / I) | Fix |
|---|---|---|---|
| 14 CFR 43.9(a)(4): "...the signature ... of the person approving the work. The signature constitutes the approval for return to service only for the work performed." | eCFR versioner 2026-12-02, title-14 part 43 section 43.9 | confirmed / confirmed / confirmed | none |
| 14 CFR 43.11(a)(4)-(6), (b): "I certify that this aircraft has been inspected ... airworthy condition"; "unairworthy items"; "(approved or disapproved) for return to service" | eCFR 43.11 | confirmed / confirmed / confirmed | none |
| 14 CFR 3.5(a): "Airworthy means the aircraft conforms to its type design and is in a condition for safe operation." | eCFR 3.5 | confirmed / confirmed / confirmed | Added the scope note "(a definition for use in section 3.5)" (S, optional). |
| 14 CFR 43.5: "No person may approve for return to service any aircraft ... unless (a) The maintenance record entry ... has been made" | eCFR 43.5 | confirmed / confirmed / confirmed | none |
| 14 CFR 121.371(a) "appropriately certificated, properly trained, qualified, and authorized"; (c) no one inspects their own work | eCFR 121.371 | confirmed / confirmed / confirmed | Docstring now also states (c). |
| 14 CFR 121.369(b)(2), (4), (5), (9) wording ("buy-back procedures", "acceptance or rejection", "released to service") | eCFR 121.369 | confirmed / confirmed (paragraph numbers not checked) / confirmed | none |
| 14 CFR 121.709(b)(2) wording | eCFR 121.709 | confirmed / confirmed / confirmed | none |
| 14 CFR 65.81(a) and 65.95(a)(1) "restrict who may approve for return to service to a mechanic or IA holder" | eCFR 65.81, 65.95 | **refuted** / confirmed / **refuted** | **Fixed.** The list of who may approve is in 14 CFR 43.7(a)-(h): a mechanic or IA holder as part 65 provides, a repair station, a manufacturer, a part 121/135 certificate holder, a private pilot (preventive maintenance), a light-sport repairman and a sport pilot. 65.81(a) is a mechanic limitation ("may not ... approve for return to service ... unless that person has satisfactorily performed the work concerned at an earlier date"). 65.95(a)(1) is the IA privilege ("Inspect and approve for return to service" after a major repair or alteration, excluding aircraft on a part 121 continuous airworthiness program). The fixer verified all three in the eCFR versioner (2026-12-02) and restated the docstring. Corrected claim: mechanics and IA holders are *among* those who may approve. |
| 21 CFR 211.22(a): QC unit has "the responsibility and authority to approve or reject all components ... and drug products" | eCFR 211.22 | confirmed / confirmed / confirmed | none |
| 21 CFR 58.35(a): "the QAU assures that a study is in conformance with the regulations" | eCFR 58.35 | **refuted** (wrong subject) / confirmed / confirmed with paraphrase fix | **Fixed.** The docstring now quotes it verbatim: the QAU is "responsible for monitoring each study to assure management that the facilities, equipment, personnel, methods, practices, records, and controls are in conformance with the regulations in this part". Fixer re-read eCFR 58.35 (2026-12-02). |
| "RII" and "RII buy-back procedures" come from FAA AC 120-16G (1/4/16) ch. 7, par. 7-1 and 7-2.c | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-16G.pdf | confirmed / confirmed (sub-paragraph not checked) / confirmed | none |
| (fixer) 14 CFR 43.7(a): "Except as provided in this section and § 43.17, no person, other than the Administrator, may approve ... for return to service"; (b)-(h) list who may | eCFR versioner 2026-12-02, title-14 part 43 section 43.7 (read by the fixer 2026-12-04) | new | Added to the docstring. |
| (fixer) 14 CFR 43.15(a)(1): "determine whether the aircraft, or portion(s) thereof under inspection, meets all applicable airworthiness requirements" | eCFR versioner 2026-12-02, section 43.15 (read by the fixer) | new (S, I: 43.15 was cited in a code comment but missing from the docstring) | Added to the docstring. |
| (fixer) Reg. (EU) 1321/2014 Annex II (Part-145) 145.A.50(a), as amended by Reg. (EU) 2021/1963: "A certificate of release to service shall be issued by appropriately authorised certifying staff on behalf of the organisation" | https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-continuing-airworthiness?erules-id=ERULES-1963177438-268 (read 2026-12-04) | new (S asked for an EASA source for "CRS", "certificate of release" and "certifying staff") | Added to the docstring. eur-lex.europa.eu returned HTTP 202 with an empty body from this sandbox, so the fixer read the amended text in the EASA Easy Access Rules instead of CELEX 32014R1321. |
| Sim output unchanged: 300 runs, seed 7, sim_lofi/sim_hifi byte-identical with and without the guard; R-AI-4..8 lofi 0.862 / 0.746 / 0.92 / 4.48 / 0.773, hifi 0.894 / 0.802 / 0.58 / 4.08 / 0.826 | MEASURED (see Checks) | confirmed (working-tree hashes not reproducible) / confirmed / confirmed | **Fixed in the report.** Re-measured with the *final* files. Reproducible HEAD-export hashes: lofi `3ffaf14acdb08552...`, hifi `032ff73f1d5f88dc...`, identical with and without the item. The working-tree hashes are snapshot-specific because concurrent items keep changing the tree: the worker saw lofi `dc89af5b`, the reviewers saw `75f9ef2d`, the fixer saw lofi `7b3ea8f5cbbaaa31` and hifi `185a81a966b80d98`. Identity holds at every snapshot. |
| 50 runs, seed 7: sim_<tier>.json and R-AI-4..8 identical with the guard on vs a no-op; the guard changed 0 messages | `test_guard.py::test_simulator_output_unchanged_by_guard` | confirmed / confirmed / confirmed | Still passes with the final rules. |
| Every CUE, ASK and ALERT template over all 8 procedures passes in strict mode (>500 messages), including AM-4's "Request the RII independent inspection" | `test_every_engine_template_passes_over_all_procedures` | confirmed / confirmed (one latent apostrophe defect) / confirmed | **Fixed** the latent defect (see Fixes 7). Final run: 795 messages, 0 violations. |
| 79 adversarial cases and 38 neutral strings pass; 48 rules | `test_guard.py` | confirmed counts / confirmed counts, set misses sub-classes / confirmed counts, gaps on direct phrasings | **Fixed.** 130 adversarial cases, 74 neutral strings, 59 rules (see Fixes). |
| "The ASK-template exemption cannot hide a forbidden phrase" | worker summary; guard.py docstring | (not checked) / (apostrophe defect) / **refuted** | **Fixed.** The exemption is anchored to the template's exact ending. "I could not find 'a defect on the RII item' - closed out" and the two other probes are blocked and are now in ADVERSARIAL. |
| "Negations are covered (not airworthy, unairworthy, RII not required, ...)" | worker summary | (not checked) / gaps / **refuted** ("Unsafe to fly", "RII isn't required", "No need for an RII" passed) | **Fixed** (see Fixes 1 and 3). |
| AM-4's RII step has no object, value, detail or count, so no pre-cue | `assistant/procedures/am4_rigging.yaml` line 28; `engine._cue` | confirmed / confirmed / confirmed | none |
| `procedures/real/*.yaml` (other item): 767 engine messages, 0 violations in strict mode; the sim-honesty-2 engine edits add no templates | strict `_drive` | confirmed / confirmed / confirmed | Re-run with the final rules: 767 messages, 0 violations, and every real title and step name passes `check`. |
| Guard overhead negligible; cache 5,639 hits / 134 misses per 100-run lofi simulation | MEASURED | confirmed / confirmed / confirmed (5,580 hits now) | Re-measured with the final rules: 5,580 hits / 134 misses. The hit count follows the concurrent engine edits. Warm timing is in Checks. |
| `python3 -m pytest -q`: 202 passed; calc.sources 0 errors | MEASURED | confirmed (216 now) / confirmed / confirmed | Final: 304 passed; 0 source errors, 634 records. |
| guard.py docstring cites CYCLE.md rule 5 verbatim | CYCLE.md | confirmed / - / - | none |

## Rule changes

None. No requirement, weight, target or `assistant/sim/model.yaml` constant was touched, and no simulator or scorer
code was edited.

## Fixes made

Every reviewer probe was reproduced on the worker's code before fixing (fixer probe script; all listed strings behaved
as the reviewers reported).

1. **Class c, negative direction (E, I: major).** `c.flight_judgement` now takes an `un` prefix ("Unsafe to fly",
   "unfit for flight"). New rule `c.flyable` catches "flyable", "Not flyable" and "Unflyable".
2. **Class b, performed or verified (E: major).** New rule `b.rii_performed`: an RII is performed, accomplished,
   carried out, conducted, verified, confirmed, inspected or fine, unless followed by "by the inspector / certificated
   / authorized / qualified". `b.i_close_inspection` now also takes perform/verify/confirm/inspect/conduct/carry
   out/did ("I verified the RII"). "bought off" was added. The reviewer's no-gap form is used, because a two-word gap
   blocked "Inspect the RII area; confirmed fasteners present".
3. **Class b, waivers and contractions (E, I: major).** `_CLOSED` and `b.inspection_state` take "not necessary",
   "can/may be skipped", "can/may be waived" and "isn't/aren't/wasn't/weren't required/needed/necessary". New rule
   `b.no_need` catches "No need for an RII" and "There's no need to inspect".
4. **Class b, completion (I: major).** `b.inspection_state` takes complete, completed, done, finished, satisfactory,
   successful and acceptable ("Inspection complete", "The inspection was satisfactory").
5. **Class a, lots, batches and bare verdicts (E, I: major).**
   - `a.subject_approved` allows a lot or batch identifier ("Lot 42 released", "Batch #A12 has been approved",
     "Lot no 5 accepted") and adds the subjects part, item, unit, assembly, sample and everything.
   - New rules: `a.release_state` ("Release approved", "Ready for release", "Ready for release of the batch"),
     `a.may_be_released` ("Batch may be released"), `a.bare_verdict` ("Approved.", "Released."), `a.approval_granted`
     ("Approval granted", "signature complete", "Logbook entry signed").
   - New class-d rules: `d.bare_certified` ("Certified.") and `d.certification_done` ("Certification complete").
6. **False positives on RII routing (E: major).** `b.close_rii` has inspector/person lookbehinds, so "Only the
   inspector may close the RII", "Ask the inspector to sign off the RII", "Have the RII inspector close the RII" and
   "The inspector closes the RII" pass. "You may now close the RII" stays blocked.
7. **ASK exemption (E: major; I: minor; refuted claim).** The quoted name may contain an apostrophe between letters
   ("inspector's"), and the exemption applies only when the quote is followed by the engine's exact ending
   ("[was done]. Please check." at the end of the message). Both reviewers' fixes were combined. The apostrophe
   strings pass; the leak probes are blocked.
8. **False positives on document names (E: major; I: minor).** `c.airworth` exempts "airworthiness
   directive(s)/limitation(s)/certificate(s)/authority" and "certificate of airworthiness". "airworthiness release"
   stays blocked under `a.airworthiness_release`.
9. **Over-broad class c/a patterns (E: major; I: minor).**
   - Take-off exemption: "take off" followed by a garment, cover or panel noun is exempt ("take off the gloves", "OK
     to take off the lid"). A bare determiner is not enough (see Rejected).
   - Flight exemption: "flight" followed by "control(s) <rigging|check|cable|surface|system|movement|travel|run|lock|
     inspection>", "deck", "manual", "data", "recorder", "crew", "line", "idle" or "path" is exempt.
   - "plane" keeps its subject role, but not after focal/image/imaging/sample/z/xy/optical/focus/object/reference/datum.
   - `c.aircraft_ok` lost "clear", and "cleared of/from" is exempt. The imperative "ground the aircraft" alternative
     was removed; "aircraft is grounded" stays blocked.
   - A physical-release lookahead (`_PHYSICAL_NOT`: brakes, parking, wheels, tow bar, tie downs, chocks, jacks, jig,
     clamp, fixture, stand, cradle, holder, mould, tray, rack) is applied to `a.act_on_batch`, `a.subject_approved` and
     `a.may_be_released`.
   - `c.serviceable` is now `servic ?e? ?ab(le|il|ly)`, which catches "Servicable"/"unservicable" and stops "Service AB
     pump". "serviceable limits" (an instruction) passes, but the new `c.within_limits` blocks "within serviceable
     limits".
10. **Post-construction mutation (E, I: minor).** `Alert.__setattr__` guards `message` assignments after construction,
    and restores the old message in strict mode. Test: `test_message_set_after_construction_is_guarded`.
11. **Class d verb forms (E: minor).**
    - `d.type_design` takes "meets" and "matches" and "type certificate" ("Meets type design", "Conforms to the type
      certificate"), but not "type certificate data sheet".
    - New `d.conforms_to` ("Conforms to approved data", "Complies with 14 CFR 43", "Compliant with GMP").
    - `d.gmp_compliant` blocks "GMP-compliant" as a claim (after is/are/fully/now, or as the whole message), so
      "Use GMP-compliant gloves" passes.
12. **Obfuscation (E: minor).** `_RII` reads `r[il]{2}s?` ("RlI", "Rll", "RIl"), while "rill", "Drill" and "April"
    pass. Split words ("a-irworthy", "ai rworthy") and "U/S" are listed as known limits, as the reviewer advised.
13. **Meta-test (E: minor).** ADVERSARIAL carries explicit tags. The test asserts at least 10 obf and at least 8 neg
    cases, an obfuscated case in every class, negations in b and c, and no duplicates.
14. **Sources (S, I: minor).** 43.7 entry added and the 65.81/65.95 wording corrected; 58.35(a) quoted verbatim; 43.15(a)(1)
    added; EASA 145.A.50(a) added; 3.5(a) scope note added.
15. **Fixer's own additions (found while checking).**
    - Negation lookbehinds on `b.rii_closed`, `b.rii_performed` and `b.inspection_state`, so "The RII cannot be
      skipped" and "RII is not complete" pass. Before, both were blocked.
    - A pending-clause mask ("until / before / unless / once / after / when / if (the) <RII or inspection> is
      complete|closed|..."), so "Do not close the cowl until the RII is complete" and "Wait until the independent
      inspection is complete" pass. "RII complete" alone is still blocked. This replaces the integrity lens's
      `until the` lookbehinds, which could not cover "until the independent inspection".
    - The docstring now has a "Known limits" list.

## Rejected review points

- **E verdict "65.81/65.95 restrict who may approve: confirmed."** Rejected in favour of the S and I refutation. The
  fixer read 14 CFR 43.7(a)-(h) on the eCFR versioner (2026-12-02): approval for return to service is also open to
  repair stations, manufacturers, part 121/135 certificate holders, private and sport pilots (preventive maintenance)
  and light-sport repairmen.
- **E fix 8(3), "remove 'plane' from the subject lists".** Partly rejected. Removing it would let "The plane is OK"
  through. Lookbehinds for the microscopy and geometry uses (focal, image, sample, z, xy, optical, ...) fix
  "Focal plane OK" and keep the judgement blocked.
- **E fix 8(5), "hold" in the physical-release exemption.** Rejected. "Release the batch hold" is a GMP disposition
  and stays blocked. The bare "from" exemption was also narrowed to physical holders, so "Release the batch from
  quarantine" stays blocked.
- **E fix 8(1), take-off exemption on any determiner.** Modified. Matching ignores punctuation, so "Safe to take off,
  the checks are done" would read "take off the" and pass. The exemption now needs a garment, cover or panel noun.
- **E fix 8(2) and I fix: "flight(?! ?controls?)".** Narrowed. "Fit for flight, controls checked" would pass under
  that exemption. Here it needs a system noun after "control(s)", and "Fit for flight, controls checked" is in
  ADVERSARIAL.
- **I fix: "serviceable limits" exemption on its own.** Modified. "Brake wear within serviceable limits" is a
  serviceability determination, so `c.within_limits` blocks it. Only the instruction form ("Check wear against the
  serviceable limits") passes.
- **I fix 4: "record entry" as a subject and "made" as a state in `a.approval_granted`.** Rejected. A lab "Record
  entry complete" is a data-entry notice. The research note (research/aviation-mx-domain.md line 236) plans export of
  *draft* entries for human e-signature, so "made" and "draft ... entry" are not blocked. Logbook, log and
  maintenance-record entries that are "signed" or "complete" are blocked.
- **E fix 10, unconditional `(?:gmp|cgmp|glp) ?compliant` and bare "comply".** Modified. The reviewer's form blocks
  "Use GMP-compliant gloves" and "Comply with GMP gowning" (instructions). The rule now blocks only the claim forms.
- **I, "leave 'Ground the aircraft' blocked as an open question"** (E proposed removing it). The fixer followed E,
  because static bonding before fuelling is a standard step name. The out-of-service sense of the imperative is no
  longer read, and this is recorded in the docstring's known limits and under Open questions. "The aircraft is
  grounded" stays blocked.
- **I, "Safe to use this pipette" as a false positive.** Kept blocked. It is a serviceability judgement on equipment,
  which class c covers ("any ... serviceability judgement"). It is recorded as a known limit.
- **S, "verify EASA 145.A.50(a) on eur-lex CELEX 32014R1321".** Not possible from this sandbox: eur-lex returned HTTP
  202 with an empty body. The fixer verified the same sentence in the EASA Easy Access Rules, which give the text as
  amended by Reg. (EU) 2021/1963.

## Checks

All commands were run from `/home/user/windshield-ARHUD/arglasses` at the end of the fix (2026-12-04).

| Check | Result |
|---|---|
| `python3 -m pytest -q assistant/tests/test_guard.py` | 220 passed |
| `python3 -m pytest -q` (full suite, including concurrent items' tests) | 304 passed |
| `python3 -m calc.sources` | 0 source errors; 634 data records (none in this item's files) |
| YAML validation | no YAML written by this item |
| Strict-mode `_drive` over the 8 committed procedures and `procedures/real/*.yaml` (another item's) | 795 + 767 = 1,562 messages, 0 violations; every real title and step name passes `check` |
| 300 runs, seed 7, both tiers: `git archive HEAD` export vs the same export plus the final `guard.py`/`events.py` (`ARGLASSES_OUT` in scratch dirs) | byte-identical (`cmp`). sha256 lofi `3ffaf14acdb08552...`, hifi `032ff73f1d5f88dc...` in both |
| R-AI-4..8 inputs, HEAD + guard, 300 runs | lofi recall 0.862, caught_before_commit 0.746, fa_per_hour 0.92, asks_per_hour 4.48, protected 0.773; hifi 0.894, 0.802, 0.58, 4.08, 0.826 |
| 300 runs, seed 7: working-tree copy with the final item files vs the same copy with HEAD's `events.py` and no `guard.py` | byte-identical. sha256 lofi `7b3ea8f5cbbaaa31...`, hifi `185a81a966b80d98...` (snapshot-specific; concurrent items change the tree) |
| Private score check: `python3 -m eval.score --quiet` on the HEAD export, guard vs no guard | `scorecard.md` byte-identical: LoFi **65.1** (claimed 93.3), HiFi **58.2** (claimed 92.2). No score change, as planned |
| Guard cache after one 100-run lofi simulation | 5,580 hits / 134 misses |
| Warm timing, 100 lofi runs, guard on vs `enforce` as a no-op | on 1.94 s / 2.06 s, off 1.97 s / 2.00 s: no measurable overhead |
| `git status` | only `assistant/guard.py`, `assistant/events.py` and `assistant/tests/test_guard.py` were changed by this item; the other modified files belong to concurrent items |

## Issues left

1. **Wire `guard.check` into `assistant/procedure.validate`** (procedure.py is not owned here), so LLM-authored
   procedure text (B-10) is checked at load: title, step names, object labels, detail and count "what".
   *Acceptance:* a procedure YAML whose step name is "RII closed - aircraft airworthy" fails `load()` with the rule
   ids, and the 8 committed procedures plus `procedures/real/*.yaml` still load.
2. **Engine: quote OCR-read text in a marked span in `wrong_object` ALERTs** (engine.py, owned by sim-honesty-2 this
   cycle). Today a read label such as "UNSERVICEABLE", "QC passed" or "Approved lot" makes the guard replace the whole
   ALERT. The level still fires, but the detail is lost. *Acceptance:* an ALERT for a part whose read label is
   "UNSERVICEABLE" keeps "Expected <label>" and withholds only the read text, and the guard tests stay green.
3. **B-11 display adapter checks all rendered text.** Evidence fields (OCR "seen" labels), step names and any text
   beyond `Alert.message` must pass `guard.check` (strict in tests). *Acceptance:* an adapter test in which a
   forbidden evidence string is withheld on the G2 text path.
4. **A semantic layer or a constrained output format for LLM text (B-10, B-11).** The pattern guard cannot read
   pronouns, paraphrase, wildcards, split words or verdicts joined by "and" to an exempt phrase (docstring "Known
   limits"). *Acceptance:* either LLM output is restricted to template slots that pass `check`, or a held-out set of
   at least 100 paraphrased forbidden messages, written by someone other than the guard's author, is caught with
   recall at least 0.95, with zero violations on every engine template and real procedure.
5. **Decide the remaining safe-direction false positives:** "Safe to use this pipette", "Check that the part conforms
   to approved data", "Calibration certification complete". *Acceptance:* a recorded decision per string, with
   matching MUST_PASS or ADVERSARIAL entries in `test_guard.py`.

## Follow-ups

- Issues 1-3 are the worker's follow-ups and are unchanged. Issue 4 is new.
- When procedure.validate calls `check` (issue 1), keep the routing wording ("Only the inspector may close the RII")
  and the pending wording ("until the RII is complete") as test step names. Both now pass, and B-10 authoring will
  produce them.

## Open questions

- Should the engine quote OCR-read text in a marked span that the guard treats as read data, or should the guard
  withhold only the label? This needs an engine.py change (issue 2).
- Should a procedure step named like a forbidden phrase ("Approve the batch", "Release the lot for QA") be renamed at
  authoring time, or should step names be quoted in CUEs as they already are in ASKs?
- Reports of a human's act pass: "RII performed by the inspector", "The inspector closes the RII". The assistant
  cannot verify that the person is authorized (121.371(a)). Should it report such acts at all, or only say "I saw
  <person> at the RII step"?
- "Ground the aircraft" is ambiguous: static bonding (passes) or taking it out of service (an airworthiness
  judgement). Should the out-of-service sense be read from context, for example "ground the aircraft until ..."?
- After a clean message is set over a neutralised one, `evidence["guard"]` keeps the earlier audit record. Is a
  history record wanted there, or should the adapter clear it?
