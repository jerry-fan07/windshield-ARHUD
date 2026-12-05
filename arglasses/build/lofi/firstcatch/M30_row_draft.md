# Draft: the M30 row for designs/lofi/design.md section 8 (for the designer)

This is a draft, written by the builder half of critique c005 #3. The builder slot may not edit `designs/`, so the
designer item that owns `designs/lofi/design.md` decides the final text.
- The row cites only build files and data records already in the repository.
- It introduces no src and changes no leaf.
- The details behind it are in `build/lofi/firstcatch/rig.md`.

## Row text (section 8 table: M | What | Method and pass criterion | Replaces)

| M | What | Method and pass criterion | Replaces |
|---|---|---|---|
| M30 | First catch on the built unit (WL-2, water only) | Run sheet `build/lofi/firstcatch/runsheet_wl2.yaml`, fixed before any run: 20 runs of the WL-2 subset `label_tubes`, `t1`, `mix1`, every liquid water. 5 runs seed `wrong_stock` (the operator picks the tube labelled `Stock 10 mg/mL`), 5 seed `vol_t1` (the pipette is set to 10 instead of 100 uL), 10 are clean. Each run has its seed, its set-up, its expected ALERT and a t1 pace that fixes when mix1 starts. Fixtures: labels printed by `build/lofi/firstcatch/labels.py` at each step's `char_mm` (2.0 mm stock labels, 3.0 mm `S1`), after both 100 mm bars read 100 +/- 0.5 mm (ASSUMED band); three 1.5 mL tubes; one 10-100 uL pipette; for stage A, the clamp arm `data/lofi-first-article-kit.yaml#kit-smallrig-4862-clamp-arm` and the phone `#kit-samsung-galaxy-a16-5g`. **Stage A (table-top, not worn):** the carrier on a stand with its lens 400 mm from the read position and the labels inside the fixed 768 px OCR window; the G2 on a stand with wear detection off; a phone behind one lens films every run. **Stage B (worn, only once the wear gate is open):** worn as section 6 step 8, with nothing on the protector; the wearer reads each ALERT aloud, and a scene camera with audio films the hands. **Pass:** in each stage, an ALERT naming the seeded error is on the lens (stage B: read aloud and found in `cues.jsonl`) before the first mix1 stroke in at least 9 of 10 seeded runs (ASSUMED: critique c005 #3; replace with R-SYS-1's target if adopted). The false ALERTs of the 10 clean runs are stated. No run is excluded or repeated. Scored by `python3 build/lofi/firstcatch/seeds.py score`, which also prints a Wilson 95 % interval (9/10: 0.60-0.98). | nothing today. Proposed R-SYS-1 (critique c005, proposed requirement 1) would read it from a non-DRYRUN `measurements/lofi/` record |

## Text changes elsewhere in design.md that M30 needs (the designer's call)

1. **Section 6 step 9** says "No bench or aircraft use until the user's wear-gate records are complete". As written,
   that bars stage A too, although nothing is worn in stage A. Proposed addition: "Exception: M30 stage A, a
   non-worn table-top rig with water only (section 8), may run before the wear gate opens; nothing in it is worn and
   nothing attaches to the protector."
2. **Section 6 step 10** says "Run M1-M29 (section 8) before any bench use". Proposed: "M1-M29, then M30 stage A;
   M30 stage B only after the wear gate opens."
3. **Section 5d (B-101, critique c005 #4).** Stage 1 of the staged G2 order can rehearse the stage A rig before the
   G2 arrives: the mock gateway stands in for the lens, the camera, OCR and engine run live, and
   `build/lofi/runtime/lofi_mock_gateway.py` records the ALERT POSTs. That rehearsal is not an M30 result: the row
   needs ALERTs on the lens.
4. **Precondition.** M30 needs the live loop (camera still, then OCR, then engine, then cue renderer, then gateway).
   The live-loop builder item (critique c005 #1, B-11) builds it; today `build/lofi/runtime/lofi_runtime.py` only
   replays.

## Why the row is shaped this way

- **The commit moment is fixed by the sheet, not by the operator.** Each run's t1 pace is drawn from WL-2 t1
  `dur_s` [15, 25] s, which is ASSUMED under CYCLE.md Rule 3(6). The operator mixes when the timer ends (in stage A
  without looking at the lens), so waiting for the display cannot turn a late ALERT into a catch.
- **An ALERT counts only if it names the seeded error.** It must show either stock label, or either volume. A
  system that ALERTs on everything does not pass, and the clean runs state its false ALERTs.
- **No exclusions.** A missing or aborted seeded run is a miss. Results bound to another run sheet (by sha256) are
  not complete.
- **Cap-height check.** `labels.py` refuses to write a sheet on which any label's cap height, measured on the 1-bit
  page, is more than 2 % off its `char_mm`, and `build/lofi/tests/test_lofi_firstcatch.py` checks the same with an
  independent font ratio. The printer's scale and toner spread show only on paper: rig.md, "Print and check the
  labels".
