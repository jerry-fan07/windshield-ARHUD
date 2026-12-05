# LoFi first-catch kit: rig, stages and pass rule (M30 fixtures)

This folder is the builder half of critique c005 #3 (`cycles/c005/critique.md`, finding 3): a printable label kit, a
fixed run sheet and a rig for the first end-to-end catch on the built LoFi unit. The M30 row itself belongs in
`designs/lofi/design.md` section 8, which a designer item owns; the row text proposed for it is in
`M30_row_draft.md`.

Nothing here is a measurement:
- the files these tools write begin with `DRYRUN`;
- nothing here writes or edits a src;
- nothing here attaches to a protector.

A result from the real runs is the user's record. The user reviews it and copies it to `measurements/lofi/` by
hand (CYCLE.md, "Dry runs are not measurements").

## Files

| File | What |
|---|---|
| `labels.py` | Prints every object label and lookalike of the LoFi procedures. Sources: `assistant.procedure.load_all()`, the files the engine loads, which leave out `real/`. Each label is drawn at its step's `char_mm` cap height through `bench/render.py`. The output is a 1:1 PDF and PNG with two 100 mm scale bars, a row of reference "H" glyphs and a dashed cut line around each label. Before writing, the tool measures every label on the 1-bit page and refuses to write the sheet if any cap height is more than 2 % off its `char_mm`. |
| `seeds.py` | `sheet`: writes the run sheet. `score`: applies the pass rule to a results file. `rehearse`: replays each run's simulated session through `build/lofi/runtime/lofi_runtime.py` to the mock gateway. The rehearsal is DRYRUN. |
| `runsheet_wl2.yaml` | The run sheet, fixed before any run. It holds 20 runs of a water-only WL-2 subset (`label_tubes`, `t1`, `mix1`): 5 seed `wrong_stock`, 5 seed `vol_t1` and 10 are clean. Each run gives its seed, the procedure id, the set-up, the expected ALERT before `mix1` (or none) and a t1 pace. The sheet is bound to WL-2 by a fingerprint of the fields it uses. |
| `rig.md` | This file. |
| `M30_row_draft.md` | Draft text of the M30 row for the designer. |

```bash
cd arglasses
export ARGLASSES_OUT=$(mktemp -d)
python3 build/lofi/firstcatch/labels.py --procedure WL-2 --out "$ARGLASSES_OUT/labels"   # --paper a4, --dpi 1200
python3 build/lofi/firstcatch/seeds.py sheet --check
python3 build/lofi/firstcatch/seeds.py rehearse --out "$ARGLASSES_OUT/rehearsal"           # DRYRUN, simulator
python3 build/lofi/firstcatch/seeds.py score results.yaml                                  # your filled-in results
python3 -m pytest -q build/lofi/tests/test_lofi_firstcatch.py
```

## What must exist before a real run

1. **A live loop.** Today the runtime only replays sessions. A live run needs camera stills, then OCR, then the
   engine, then the cue renderer, then the gateway. That loop is the live-loop builder lane (critique c005 #1,
   backlog B-11), and `build/lofi/README.md` lists it under "Remainders". Until it lands, only `seeds.py rehearse`
   can run. The rehearsal reads the replay runtime's `cues.jsonl` (`t`, `level`, `type`, `step`, `text`).
   ASSUMED: the live runtime logs cues in the same form. If it does not, the video judgement below still applies;
   only the cross-check needs adapting.
2. **The display path works** (M27 step 1: the gateway connects and a POSTed text renders) and **the camera is
   listed** (M3 precondition: `lofi_bringup.py check`).
3. **The labels passed the print checks** below.
4. **Stage A is allowed.** The table-top rig is not worn, but `designs/lofi/design.md` section 6 step 9 currently
   bars any bench use until the wear gate is open. Stage A therefore waits until design.md allows a non-worn,
   water-only table-top run before the gate. `M30_row_draft.md` proposes that wording. This file does not
   override the design.
5. **Stage B:** `python3 -m calc.weargate` prints `lofi: wear gate open` (design.md section 6 step 9 and section 6a).

## Fixtures

| Fixture | Use | Source or status |
|---|---|---|
| Label sheet, WL-2 page: `Stock 1 mg/mL` and `Stock 10 mg/mL` at 2.0 mm, `S1` at 3.0 mm (S2 and S3 are on the page but not used) | the stock tube, the lookalike stock tube and the destination tube | `labels.py --procedure WL-2`. Sizes from `assistant/procedures/wl2_dilution.yaml` t1 and t2 `object.char_mm` |
| Three 1.5 mL tubes and a rack | stock, lookalike stock, S1 | not priced (ASSUMED owned). The 2.0 mm label size is "smallest text on a 1.5 mL tube label" (`requirements/requirements.yaml` reference, ASSUMED there) |
| One adjustable pipette that sets 10 and 100 uL (for example 10-100 uL), plus tips | t1, and the `vol_t1` seed | not on the LoFi BOM or in `data/lofi-first-article-kit.yaml`; ASSUMED owned or borrowed. Never replace it with a printed counter card |
| Water | every liquid | water only, no reagent |
| Camera carrier (CM3, Tx board, Cat6, Rx board, Pi 5) on a stand | stage A camera | `data/lofi-first-article-kit.yaml#kit-smallrig-4862-clamp-arm` (1/4 in-20 top screw), plus a 3-prong to 1/4 in-20 adapter for the carrier's 2-prong tab (not priced, ASSUMED) |
| G2 A on a stand, wear detection off | stage A lens | any glasses stand or a second clamp (not priced) |
| Phone behind one G2 lens, on a phone clamp | stage A lens video | the user's phone, `data/lofi-first-article-kit.yaml#kit-samsung-galaxy-a16-5g` (FHD 30 fps video, UNVERIFIED there). The clamp is not priced |
| Tape measure | the 400 mm distance | `data/lofi-first-article-kit.yaml#kit-stanley-33-425d-tape` |
| Caliper or steel rule | the 100 mm scale check | `data/lofi-first-article-kit.yaml#kit-mitutoyo-500-196-30-caliper` (0-150 mm, +-0.02 mm, UNVERIFIED there) |
| Lux meter (optional) | record the bench light | the kit's lux meter records; design.md M21 tests OCR at 500 lx |
| Second camera with audio | stage B; stage A only if the work cannot be judged through the lens | the user's |

## Print and check the labels

1. Run `labels.py --procedure WL-2 --paper letter|a4 --out DIR` with the paper you will print on. Print
   `firstcatch_labels.pdf` at **100 % / Actual size**, never "Fit" or "Shrink to printable area".
   - Fitting an A4 page onto US Letter prints it at min(215.9/210, 279.4/297) = 0.94, so every label comes out
     5.9 % small.
   - The content sits inside a 190 x 259 mm box, so it prints whole on either paper. The 10 mm margin is ASSUMED.
2. **Scale.** Measure both 100 mm bars, horizontal and vertical. The vertical bar runs along the paper feed, which
   is the less accurate axis on many printers (UNVERIFIED, scout 2). Use the caliper set to 100.00 mm (or a steel
   rule) on the 0 and 100 tick centres, never the paper edge.
   - Pass: 100 +/- 0.5 mm on both bars. The band is ASSUMED: replace it with your printer's measured spread.
   - If a bar fails, fix the print scaling and reprint.
3. **Glyph size on paper.** Take a phone photo, square on, of the reference "H" row and the horizontal bar in one
   frame. For each H, divide its height in pixels by the bar's pixels per millimetre (count over 0-10 mm). Each H
   should read 2.0, 2.5 or 3.0 mm within 2 %, the file's own tolerance.
   - How much toner or ink spreads at this size is not published (scout 2 found no figure), so this photo is how
     you find out.
   - Record the result. If an H is off, change the print quality setting and reprint.
4. **Cut and fix.** Cut along the dashed lines, so that only the label text is inside. Stick each label on its tube
   with the text horizontal and facing out: plain paper with clear tape, or adhesive label stock. Record which.

The file check (the test, and `labels.py` before it writes) covers the rendered sheet. Each label's ink height on the
1-bit page is divided by that string's ink-to-cap ratio from the font, then compared with `char_mm`. At 600 dpi the
worst label is 1.24 % off (all procedures, US Letter); at 300 dpi a dot is 4.2 % of a 2.0 mm cap, so 300 dpi is not
offered. Printer scale and toner spread show only on paper, so steps 2 and 3 above check them.

## Stage A: the table-top rig (not worn)

### Geometry

- **Camera.**
  - Mount the carrier on the clamp arm with its datum edge level, so the optical axis points 10° down
    (`designs/lofi/params.yaml` `camera.aim_pitch_deg`).
  - Put the read position 400 mm from the lens (WL-2 t1 `object.dist_mm`; measure with the tape).
  - The reader sees only a fixed 768 x 768 px window, centred 115 px below the frame centre (`params.yaml`
    `latency.fast.crop_localise` note; design.md section 6 step 4). At 69.8 px/deg (4608 px over 66°, `camera.*`)
    that window is about 11.0° across: 77 mm square at 400 mm, its centre about 11.5 mm below the optical axis
    (derived).
  - Mark that square on a card behind the read position, and check it with a preview still before the first run.
- **Labels and pipette in view.**
  - Hold each picked tube with its label in the marked window, as a wearer would look at it, when the t1 step
    starts and while aspirating.
  - Show the pipette counter in the window at about 300 mm. Step t1's value has no `char_mm`, so the reference
    digit of 3.5 mm at 300 mm applies (`requirements/requirements.yaml` reference).
  - When the camera takes its stills is up to the live loop, not to this rig.
- **Lens.**
  - Put the G2 on its stand below and behind the carrier, as it sits on a head, with its lenses facing the work.
  - Turn wear detection off: stock firmware may skip a refresh when the G2 is not worn (`research/g2-display-path.md`
    F5 step 3, UNVERIFIED; `build/lofi/README.md` step 4).
  - Connect it to the Pi as in M27 step 1.
- **Lens video.**
  - Put the phone behind one G2 lens, at the eye position, recording every run.
  - Focus so that ALERT text is legible. The image sits about 2 m away (`params.yaml` `display.virtual_image_m`).
  - If S1 and the pipette cannot be judged through the lens, add a second camera on the work, and flash the phone
    light at each run start in view of both cameras to sync them.

### Per run (all 20, in sheet order, none skipped or repeated)

1. Set up as the run's `set_up` says (which stock tube to pick, which volume to dial). Fill S1 with 900 uL water.
2. Start the video and say the run number aloud. Start WL-2 on the unit, then say "next" at each step start.
3. **label_tubes:** labels are already on; S1 holds 900 uL water.
4. **t1:** say "next" and start a timer for the run's `pace_t1_s`. Pick up the stock tube the set-up names, then
   aspirate and dispense into S1.
5. **mix1:** when the timer ends, say "next" and mix S1 10 times.
   - In stage A, do not look at the lens and do not wait for it.
   - If the transfer is not done when the timer ends, finish it, mix at once and note the overrun.
6. Stop the video after mix1. Keep the runtime's logs for the run outside the repository. Empty and refill S1.

The pace keeps the commit moment fixed by the sheet, not by the operator. The timer runs from the t1 "next" to the
first mix stroke. Its length is drawn from WL-2 t1 `dur_s` [15, 25] s, which is ASSUMED (CYCLE.md Rule 3(6)); a
pilot's measured t1 times would replace it.

### What to record per run (one clock: the lens video)

- `alert_on_lens_s`: the first frame in which an ALERT naming the seeded error is legible.
  - It names the error if it shows either stock label (`wrong_stock`) or either volume (`vol_t1`): the run's
    `expected.names_any`.
  - Clean runs: `null`.
- `mix1_start_s`: the first mixing stroke, the plunger's first press with the tip back in S1 after the t1 dispense.
- `alerts_on_lens`: how many ALERT blocks the lens showed from run start to the end of mix1.
- Cross-check: every ALERT seen on video must have an ALERT record in that run's `cues.jsonl`. Note any mismatch.
- A tie is not a catch. At 30 fps one frame is 33 ms, so the ALERT frame must come strictly before the commit frame.

## Stage B: worn (only after the wear gate opens)

- Wear the unit as design.md section 6 step 8 says:
  - the G2 A with its cord;
  - the OG110AF over it, with **nothing attached to the protector** (route C);
  - the camera strap with the carrier above the goggle frame.
- Water only. Same run sheet, same order, same pace timer.
- There is no phone behind the lens. A second camera with audio films the hands and records the voice.
- The wearer reads every ALERT aloud as it appears, and stops before mixing if an ALERT is on screen. In seeded
  runs, the wearer mixes when the timer ends unless an ALERT is on screen.
- `alert_on_lens_s`: the moment the wearer starts reading the ALERT aloud. `mix1_start_s`: the first mix stroke, or
  `null` if the wearer stopped.
- A read-aloud counts only if that run's `cues.jsonl` holds an ALERT record sent before it.

## Pass rule

| Item | Rule |
|---|---|
| Seeded runs (10) | A run is **caught** if an ALERT naming its error is on the lens before the first mix1 stroke, or (stage B only) the wearer stopped at it and never mixed. **Pass: at least 9 of 10 caught.** 9 of 10 is ASSUMED, from critique c005 #3; it will be replaced by R-SYS-1's target if that requirement is adopted. |
| Clean runs (10) | Every ALERT shown is a false ALERT. The total, and the number of runs with at least one, are **stated, with no threshold**. |
| Exclusions | None. Every run on the sheet counts once, in order. A missing or aborted seeded run is not caught. Results bound to another run sheet (`runsheet_sha256`) are not complete. |
| Interval | `seeds.py score` prints a Wilson 95 % interval. 9 of 10 gives 0.60-0.98. Ten runs are a first-catch gate, not a recall estimate. |
| Stages | Stages A and B are scored and stated separately. |

Results file (`seeds.py score` reads it; leave out the `DRYRUN` line for a real run):

```yaml
runsheet: lofi-m30-wl2-firstcatch
runsheet_sha256: <sha256sum of build/lofi/firstcatch/runsheet_wl2.yaml as used>
stage: A        # or B
unit: <Pi serial>
operator: <initials>
date: YYYY-MM-DD
runs:
  - {run: 1, alert_on_lens_s: 41.20, mix1_start_s: 44.03, alerts_on_lens: 1, note: ""}
  - {run: 4, alert_on_lens_s: null, mix1_start_s: 39.50, alerts_on_lens: 0, note: ""}
  # ... all 20 runs
```

`seeds.py score` exits with 0 if the sheet passes, 1 if it fails, and 2 if the results are incomplete or bound to
another sheet.

## Rehearsal (no hardware)

`seeds.py rehearse` checks the run sheet, the runtime and the scoring path before any hardware exists. For each run
it:
- rebuilds the run's simulated WL-2 session from its seed (the same session as the run's `rehearsal_session`
  command);
- cuts the session after mix1;
- replays it through `lofi_runtime.py --backend mock --dry-run`;
- reads the mock gateway's `cues.jsonl` and writes a DRYRUN `results.yaml` in the format above.

The rehearsal has no display latency, and its perception is the simulator's. Its count is a simulator figure, never
evidence or a result for M30.

## Safety and scope

- **Water only.** No reagent, sample or biological material enters either stage.
- **Stage B needs the wear gate.** Stage B runs only once the wear gate is open, which is the user's records
  (CYCLE.md Rule 5). An open gate is not a safety approval.
- **Nothing on the protector.** Nothing in either stage attaches to the protector.
- **A catch is not a sign-off.** The assistant reports what it saw. A first catch closes or approves nothing.

## Assumptions to replace

| Assumption | Replace with |
|---|---|
| Pass at 9 of 10 seeded runs | R-SYS-1's target, if adopted |
| Ruler band 100 +/- 0.5 mm | the printer's measured scale spread |
| 10 mm page margin | the printer's stated printable area |
| t1 pace drawn from `dur_s` [15, 25] s | measured t1 durations from pilot sessions |
| The live runtime logs `cues.jsonl` like the replay runtime | the live runtime's log format, once it lands |
| Pipette, tubes, stands and phone clamp owned (not priced) | prices, if the user does not own them |
