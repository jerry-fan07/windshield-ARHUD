# Cycle 4 orchestrator notes (for the integrator and the audit)

1. **Rule changes applied before planning.** See `cycles/c004/rule-review.md`, "Applied by the orchestrator". Log
   each under "Rule changes" in `cycles/cycle-004.md` with its verdict file (P12, P13 clause 6, P15(c) and (e), P16
   text; no score effect from the text itself). The base commit for the cycle-4 audit diff is `base_ref` in
   `cycles/c004/runs.json`.
2. **Series breaks.** P13 (value-weighted summed subtrees) moves Evidence % by itself (judge: LoFi 48.5 -> 52.1%,
   HiFi 47.4 -> 49.2%). Mark the cycle-4 history row "P13 series break" and report the rule's own effect apart from
   item progress (P13 clause 7). If the P15 `STRICT_DERIVED` flip lands, report its effect too (judge: honest
   unchanged except model `inject_p` 0.5 -> 0, outside sim_model_grade).
3. **P4b live switch** (pre-approved in cycle 3; `cycles/c003/patches/p4b-live-switch.patch`): if the simulator
   engineer item applies it, it is a Rule 3 entry with the private before/after (cycle-3 estimate LoFi 63.0 -> 60.4,
   HiFi 61.0 -> 58.2). It is an honest regression (Rule 4), not item failure. If no item applies it, record why and
   carry it to cycle 5 (it may not slip indefinitely: the P4 verdict switches it "one cycle after it lands").
4. **P16 replay report.** After the simulator, run the replay for both tiers (step 2 of your instructions) and put
   replay_asks_per_hour with its interval next to R-AI-7 in the cycle log. Unscored this cycle. If replay-r-ai-7
   lands, the switch item (P16-2) is due in cycle 5; record that in the backlog with the judge's expected numbers
   (LoFi 62.6 -> 62.3, HiFi 60.8 -> 60.3 at designs unchanged).
5. **eval/ patches.** Items hand you exact patches under `cycles/c004/patches/` (P13 docstring line, P15 docstring
   :13-16, P16 item-3 line, any test_sources/test_score updates the grading rules force). Apply each with its
   Rule-changes entry and rerun the scorer. Never weaken a grader to pass an old test: update the test to the adopted
   grade and say so.
6. **P12 follow-ons.** B-48 drops M26 from "MEASURED logs replace". Text follow-ons in `designs/lofi/design.md` and
   `designs/hifi/design.md` go to whichever designer item owns them this cycle; if none does, put them in the backlog.
7. **User decisions for STATE.md / B-53** (add the P12 one): the z87 grade rises above 0.5 only through a maker page
   read on a host the user allows; planners schedule no retries of the refused hosts. Carried: P10 budget scope, P6
   cloud egress at LoFi sites, wear-gate records, the earlier B-53 decisions (order the LoFi kit or rent; HiFi
   driver-board quote; the Magic Leap 2 deadline 2026-12-31).
8. **The ppocr side lane** (`ppocr-procedure-strings-bench`, B-64/B-29) may still be running at this integration. Its
   files are reserved; do not edit them. If it has landed, fold it in as its own side-lane entry.
9. **Residuals for cycle-5 rule questions** are listed in `cycles/c004/rule-review.md`; copy them to the backlog as
   rule-question entries.
10. **Refused hosts (added during cycle 4).** The orchestrator probed every B-53 host on 2026-12-05 and wrote
    `cycle/refused_hosts.txt` (87 refused; six answer 403 from the site; five that B-53 lists are reachable:
    www.arducam.com, drs.faa.gov, safetyequipment.org, eur-lex.europa.eu, link.springer.com). `cycle/BRIEF.md` and the
    scout prompt in `cycle/item.workflow.js` now forbid fetching a listed host (lofi-order-killfacts issue 8; it
    applies to workflows launched after this note). In B-53, replace the inline host list with a pointer to that file
    and drop the five reachable hosts. Rule on lofi-order-killfacts acceptance (4): the scout retries happened before
    the list existed, so they are a process gap, closed by this change, not an item failure.
11. **LoFi budget risk (lofi-order-killfacts).** A fitted USB BLE dongle (the M1 shared-radio cut) puts the 5b worst
    case at $1,006.49-1,015.26, and the up-to-10 m Arducam kit (if U6248 is not the CM3 kit) at $1,014.52. Neither is
    in the order today, so the score does not move, but the next LoFi designer item must name a cut that keeps either
    case <= $1,000. Put it in the backlog as a designer-lofi entry with that acceptance.
12. **Cross-item test conflicts to check at integration.** (a) pilot-session-scorer reports
    `build/lofi/tests/test_lofi_bringup.py::test_no_measured_src_in_this_items_files` failing on the `MEASURED:`
    literal in `build/lofi/tests/test_lofi_measure.py` (lofi-m1-m3-harness lane); if that lane has not fixed it, scope
    the bring-up test to its own item's files, not the whole directory, and say so. (b) egooops-lab-replay needs
    replay-r-ai-7's hashlib allowance (both landed). Acceptance: `python3 -m pytest -q` 0 failed on the integrated tree.
13. **Known optimistic scored leaf (lofi-route-c-cad).** `designs/lofi/params.yaml` `mass.head.carrier` is ASSUMED 8 g,
    but the drawn route-C carrier, lid and two strap clips estimate 25.97 g (DRYRUN, `build/lofi/cad/` manifest). The
    leaf may not cite `build/` (P1), so the drawing cannot change the grade, but CYCLE.md Rule 4 forbids keeping a
    value the program knows is optimistic. If lofi-rev1-3 did not already raise it or land a lighter carrier, record
    it in the cycle log's open issues and as a B-76(1) acceptance for the cycle-5 LoFi designer: raise the ASSUMED leaf
    to at least the drawn estimate (an honest R-WER-1 regression, reported with its before/after) or land a carrier
    whose drawn estimate is at most the leaf. Do not change the leaf yourself (designs/ belongs to the designer).
14. **Planner decisions from live-attribution-ii** (record in the backlog for the cycle-5 planner, not decided here):
    keep or restrict rule (b), the display-history time-gap inference (its stale-display false-alarm cost is not
    modelled; the private sensitivity is +0.10 / +0.15 FA/h), and keep the deferred `late` resync default or switch to
    the literal `next` (HiFi background-0 R-AI-4 0.862 at seed 7).
15. **Concurrent work during this integration.** The cycle-5 rule review (P17-P24, `cycles/c005/rule-review/`, on a
    frozen copy of 810be0e) and the program critique (`cycles/c005/critique.md`) are running. Do not edit anything
    under `cycles/c005/`. Commit only the files you change (`git add` named paths), never `git add -A`, so their
    files are not swept into your commit half-written.
16. **Item commits.** The orchestrator snapshotted lane work as WIP commits while items ran, so one item's files may
    sit in another lane's commit. Diff each item by its owned files against base_ref 804270f, not by commit.
