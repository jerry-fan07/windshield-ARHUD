# ASSUMED simulator constants, cycle 4: sourced derivations and a model.yaml patch for cycle 5

- **Topic:** the ASSUMED constants of `assistant/sim/model.yaml` named by the item: `f_still`, `cue_lead_frac`,
  `in_view_display`, `assoc_err`, the P4b `bg_read_per_min`, and a replacement specification for `defocus_px_factor`
- **Date researched:** 2026-12-05
- **Role:** researcher, cycle 4, side item `sim-model-constants-c4` (backlog B-28, B-31, B-50)
- **Files:** this note and `data/sim-model-constants-c4.yaml` (7 records). `assistant/sim/model.yaml` belongs to the
  cycle-4 simulator item (`sim-p4b-switch-c4`), so every change here is a proposed patch for the cycle-5 model.yaml
  owner. Nothing under `assistant/` was edited.
- **Method:** four scouts searched; this worker re-read every number used below on its primary page on 2026-12-05
  (curl and pdftotext on arxiv.org; the PMC OAI API for PMC articles; the GitHub copy of Land et al. 1999). Numbers
  that only a scout read are marked "(scout)". No web search was used by this worker (0 of 15).
- **Fixer pass (2026-12-05):** three red-team lenses reviewed the first draft. The fixer re-read the Wrench paper, the
  HOI-DETR paper, Chan 2024 and BioVL-QR on their primary pages and applied the fixes it confirmed. The main change:
  the `f_still` hunk now carries ASSUMED by default, because the direction of the read-vs-task difference is not
  established. Other changes: the Wrench hours, a per-event engineer specification, the metric labels in Finding 4 and
  the BioVL-QR wording. HEAD moved to 65b92c3 during the cycle (the P4b switch, live step tagging and the P14
  tool-counting rule landed), so the private runs were repeated there (Finding 0). No web search was used (0 of 4).
  The full list is in `cycles/c004/sim-model-constants-c4.md`.

## Summary

**No target reaches a graded ready hunk by default. `f_still` has a value-ready hunk, 0.5 -> 0.84, which keeps
ASSUMED (grade 0).**
- **What 0.84 is.** The share of head-speed samples below each read's critical speed (0.38 x character angle / 4 ms
  exposure, 27.2-96.8 deg/s). The speeds come from the log-normal head-speed fit of a VR car-maintenance training
  task (arXiv 2407.02636v2, Table III). The share is averaged over the 36 camera reads of the scored procedures.
- **Why it stays ASSUMED.** 0.84 is a whole-task head-rotation share, and it is not known whether frames during a
  label read are stiller or faster than the whole task. Reading stabilises the head, which would make reads stiller.
  Three things work the other way: head translation, the hand-held item, and reads that fire while the item is being
  handled. After the red-team review the hunk's src therefore carries ASSUMED (CYCLE.md P15).
- **Derived alternative.** A derived version (grade 0.5) is given for the integrator to adopt only if it rules the
  mapping derived (open question 1).
- **Inert in both tiers.** Simulator output is byte-identical at every value, re-checked at HEAD 65b92c3, so neither
  version changes a simulated number. The default changes no score. The derived alternative would add evidence only:
  sim_model_grade 0.281 -> 0.313, with the score changes in "Rules-changes draft".
- **What would make it live.** One still/moving draw per read event in `perception.py` (engineer follow-up; private
  preview in Finding 1). The current per-frame form saturates the k-of-n vote.

`cue_lead_frac`, `in_view_display`, `assoc_err` and `bg_read_per_min` stay ASSUMED. Each has its new sources and the
measurement that replaces it. For `defocus_px_factor` this note restates the thin-lens relation already in model.yaml
and adds the HiFi lens-data gap. **Fewer than two constants reach a ready hunk, so the item is cut down under Rule 7**
(see "Rule 7 cut-down").

## Findings

### 0. Base and method of the private runs

- Worker base: `git archive` of HEAD 1eccb8a (model.yaml sha256 9c4daa02, perception.py 3adf5c95, run.py a1a94369;
  LoFi rev 1.2, HiFi rev 2). This item's data file is overlaid in every copy. The hunk is applied in a copy only, by a
  script that replaces the one block and asserts that the key list and order are unchanged.
- Fixer base: `git archive` of HEAD 65b92c3 (model.yaml d3048bc1, perception.py ae585062, run.py d311d4f3; LoFi
  rev 1.3, HiFi rev 2.1). It has 16 graded model constants (the P4b `bg_read_per_min` added, `asr_ok_over_spec`
  derived), live step tagging and the P14(b) tool-counting rule. The fixed data file is overlaid for the hunk runs.
- Each run: `ARGLASSES_OUT=$(mktemp -d) python3 -m assistant.sim.run --runs 100 --seed 7 && python3 -m eval.score
  --quiet`. "Byte-identical" means `cmp` of `sim_<tier>.json` reports no difference.
- Grades: the worker checked the first-draft derived src with HEAD 1eccb8a's `calc/sources.py` (STRICT_DERIVED False)
  and the cycle-4 grading item's (STRICT_DERIVED True). Both gave 0.5. The fixer checked both versions at 65b92c3
  with `calc.sources.check(src, v, scope='model')`: the default ASSUMED src grades 0 and the derived alternative 0.5,
  each with no warning.

| seed 7, 100 runs | LoFi | HiFi |
|---|---|---|
| HEAD 1eccb8a: score / claimed | 62.6 / 88.9 | 60.8 / 91.6 |
| HEAD 1eccb8a: R-AI-4 / 5 / 6 / 7 / 8 | 0.813 / 0.707 / 0.97 / 3.5 / 0.729 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 |
| HEAD 1eccb8a: sim_model_grade | 0.267 (4.0 / 15) | same |
| HEAD 65b92c3: score / claimed | 62.2 / 86.1 | 59.6 / 89.0 |
| HEAD 65b92c3: R-AI-4 / 5 / 6 / 7 / 8 | 0.721 / 0.588 / 1.25 / 3.73 / 0.609 | 0.785 / 0.724 / 0.98 / 4.42 / 0.737 |
| HEAD 65b92c3: R-AI evidence (confidence) | 0.37 | 0.38 |
| HEAD 65b92c3: sim_model_grade | 0.281 (4.5 / 16) | same |
| HEAD 65b92c3, seed 8: R-AI-4 / 5 / 6 / 7 / 8 | 0.715 / 0.565 / 1.31 / 3.73 / 0.585 | 0.79 / 0.731 / 0.93 / 4.39 / 0.745 |

The seed-7 to seed-8 change at the same HEAD (LoFi R-AI-5 0.588 -> 0.565, R-AI-8 0.609 -> 0.585) is the seed noise
against which any preview below must be read. A last re-check at HEAD 8803d49 (engine.py and LoFi params changed;
perception.py and model.yaml unchanged) gave LoFi 61.2 / 85.9 and HiFi 59.6 / 89.0 with the same R-AI-4..8. Sims were
byte-identical at f_still 1.0 and under the derived alternative, which scored LoFi 61.5 and HiFi 59.9.

### 1. f_still: 0.5 -> 0.84, kept ASSUMED (value-ready hunk; derived only on an integrator ruling; inert in both tiers)

**Code path.** `perception.p_text_frame` computes `p = F_STILL x q + (1 - F_STILL) x q x moving_ok`, with
`moving_ok = 1` if `blur < BLUR_FRAC_MAX x px` and 0.2 otherwise, and `blur = read_head_rate_dps x exposure x
px/deg`. The moving share is evaluated at `reference.read_head_rate_dps` = 10 deg/s (requirements.yaml, ASSUMED
there). At 4 ms that blur is 10 x 0.004 / 0.2865 = 0.14 of the smallest character, below 0.38. So `moving_ok` = 1 for
every read and the constant cannot act.

**The simulator's quantity.** model.yaml defines it as "the share of frames during a label read with head rotation
low enough to leave no OCR-relevant blur". The simulator's own blur step puts "low enough" at
`w_crit = blur_frac_max x character angle / exposure`; pixels per degree cancel, so the split is the same in both
tiers. With 0.38 and 4 ms (both designs' `camera.exposure_ms`):

| Reads (procedure step) | Character / distance | Angle (deg) | w_crit (deg/s) | Wrench F(w_crit) |
|---|---|---|---|---|
| WL-1 mm_primer_f, mm_primer_r, mm_probe; WL-2 t1; AM-1 install | 2.0 mm / 400 mm; 3.0 / 600 | 0.2865 | 27.2 | 0.761 |
| WL-3 wash, trypsin, neutralise | 2.5 / 450 | 0.318 | 30.2 | 0.785 |
| AM-1 torque x2, AM-2 torque, AM-3 refill | 3.0 / 500 | 0.344 | 32.7 | 0.800 |
| WL-1 mm_water, mm_mix labels; AM-2 fastener_pick | 2.5 / 400 | 0.358 | 34.0 | 0.809 |
| AM-3 install_filter (label, torque); AM-4 tension x2, travel; WL-4 weigh1, weigh2 labels | 3.0 / 450; 4 / 600 | 0.382 | 36.3 | 0.821 |
| WL-2 t2, t3 (S1, S2) | 3.0 / 400 | 0.430 | 40.8 | 0.843 |
| AM-4 temp | 5 / 500 | 0.573 | 54.4 | 0.888 |
| WL-3 count | 4 / 350 | 0.655 | 62.2 | 0.905 |
| WL-1 and WL-2 pipette volumes (7) | 3.5 / 300 (reference) | 0.668 | 63.5 | 0.907 |
| WL-4 ph | 6 / 450 | 0.764 | 72.6 | 0.923 |
| WL-4 balance mass x2 | 8 / 450 | 1.019 | 96.8 | 0.948 |

Mean over the 36 reads, each once: **0.838**. Over the 29 reads HiFi takes by camera: 0.829. HiFi's counted
connected tools cover 7 value reads at HEAD 1eccb8a, and the fixer re-checked this at 65b92c3 under the P14(b)
counting rule: AM-1 torque_final, AM-3 install_filter, WL-1 mm_primer_f and mm_primer_r, WL-2 t1-t3. Record:
`data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4`.

**Source** (`#stat-head-angular-velocity-xr-mobility-2024`; https://arxiv.org/pdf/2407.02636v2, read 2026-12-05).

| Quantity | Wrench (car-maintenance training) | Half-Life: Alyx | Pistol Whip | Where |
|---|---|---|---|---|
| Head angular velocity, pitch and yaw combined, P50 / P98 / P99 / P100 (deg/s) | 10 / 158 / 197 / 550 | 15 / 180 / 224 / 646 | 21 / 166 / 208 / 549 | Table III, ID E |
| Log-normal fit: shape, loc, scale (deg/s); KS | 1.38, 0, 10.20; 0.01 | 1.27, 0, 15.84; 0.01 | 1.04, 0, 20.91; 0.01 | Table III, ID E |
| Share below 27.2 deg/s (derived) | 0.761 | 0.665 | 0.600 | scipy lognorm.cdf |
| Mean share over the 36 reads (derived) | **0.838** | 0.768 | 0.734 | this note |
| Head 3-D (lateral) velocity P50 / P98 / P99 / P100 (m/s); Weibull shape, loc, scale; KS | 0.1 / 0.7 / 0.9 / 2.4; 0.80, 0, 0.12; 0.03 | 0.1 / 0.6 / 0.8 / 3.2; 0.93, 0, 0.13 | 0.2 / 1.4 / 1.6 / 3.2; 0.85, 0, 0.29 | Table III, ID D |

- Setup: HTC Vive Pro 2 headset sampled at 500 Hz (published at 250 Hz). 33 volunteers (11 female, 22 male). The 45 h
  covers the three applications together; each volunteer spent 3 x 10 min in Wrench (Fig. 3; "approximately 20-30
  min" per application, Sec. II-B3). The Wrench row therefore rests on about 16.5 h.
- The campaign targeted "XR use cases featuring a high degree of user mobility" (abstract). It aimed "to capture
  mobility profiles that are possibly adverse for wireless mmWave links", including "rapid head rotation" (Sec.
  II-B3). Wrench was picked for "ample movement".
- Table II describes Wrench as "An immersive car mechanic training application. The user is tasked with conducting
  three different maintenance operations on a car in a mechanic's workshop", with "Ample movement along the playspace
  and ample head rotation when working on a vehicle".
- The tabled velocity is the 4 ms-window velocity: Fig. 9 normalises "relative to the velocity for a 4 ms window".
  That is the same interval as the designs' 4 ms exposure.
- "Wrench features the lowest head angular velocity of the three applications" (Sec. III-E).
- Head speed is correlated over a k-of-n vote: "the running average of the head's angular velocity during a 0.1 s
  observation window retains 90 % of its short-term value" (Sec. III-E, Fig. 9), and over a 1 s window "the running
  average of the median velocity reduces to 60-80 % of its short-term value". LoFi's vote spans 5 frames (about
  0.35 s) and HiFi's 6 frames (about 0.40 s).
- The raw data are on zenodo (records/10836884), which this sandbox cannot reach. With them, the empirical share
  could replace the fit (open question 2).

**Why this distribution.** It is the only printed head angular-speed distribution of a manual maintenance task that
the scouts and this worker found. The other candidates do not give the quantity:
- The Aria Pilot Dataset gives everyday egocentric activity. Its CDF is only a figure; a scout digitised 0.73 at
  27.2 deg/s and a median of 12.8 deg/s (UNVERIFIED figure read). Its one printed bound, fewer than 35 % below
  6.67 deg/s (`data/requirement-sources.yaml#reqsrc-aria-egocentric-rotation-speed.rotation_speed_p35_dps_min`), is
  close to the Wrench fit's 0.379 there.
- Gaze-in-the-Wild shows head speed by gaze event only as plots (scout, PMC7018838).
- Workplace inclinometry (Balogh et al. 2019, PMC6444852, scout) measures inclination velocity with accelerometers,
  which cannot see yaw.
- Hansson et al. 2006 (assembly, P10/P50/P90) is on hosts this sandbox cannot reach (scout).

**Mapping.** v = mean over reads of F(w_crit,read).
- **Aggregate.** With one still/moving draw per read event (the engineer specification below), read success is linear
  in each read's still share. The read mean, weighted by how often each read occurs, is then the right aggregate.
  Under the current per-frame vote it is not, because k-of-n is non-linear in the per-frame share.
- **Whole task, not reads.** The Wrench samples cover the whole task, including walking round the car and turning to
  tools, not only label reads. The direction of the difference between frames during a read and the whole task is
  **not established**.
- **For stiller reads:**
  - Aria names reading among head-stabilised activities (https://arxiv.org/pdf/2504.13060 Sec. 4.2.2;
    `data/requirement-sources.yaml#reqsrc-aria-egocentric-rotation-speed.head_still_threshold_dps`). Its head-still
    data come from wearers "consciously keeping the head as still as possible".
  - Seated monitor reading gives a mean signed one-axis yaw velocity of -1.6 +- 3.6 deg/s
    (`data/requirement-sources.yaml#reqsrc-poudel-2023-reading-head-velocity`). The paper does not say whether the
    +- is the spread of samples or across subjects, and the record says so.
  - Steady fixation gives 0.68-0.82 deg/s (`#reqsrc-poletti-2015-fixation-head-speed`).
- **For faster reads:**
  - The simulator's object and value reads fire at 0.2-0.7 of a step while the item is being handled
    (`perception._t_in`), not during a pause to read.
  - Table III ID E is rotation only. Head translation also moves a near label across a head-fixed camera's image.
    Wrench's 3-D head velocity has a Weibull median of 0.076 m/s (ID D: shape 0.80, scale 0.12 m/s). If its direction
    is isotropic (ASSUMED), the median transverse image rate is 5.3 deg/s at 600 mm and 10.7 deg/s at 300 mm, the
    same size as the 10 deg/s rotation median.
  - The hand-held item moves too.
  - Illustration (ASSUMED: rotation and translation independent, translation direction isotropic; fixer Monte Carlo,
    400,000 samples): the read mean falls from 0.84 to 0.75. A head that counter-rotates to keep the label centred
    would cancel part of the translation and work the other way.
- **The VR bias has no known sign.** A headset heavier than glasses damps head motion; its narrower field may need
  more head turning.

So 0.84 is the whole-task rotation share, not a bound on the share during reads. Using it as the value is an
assumption, so the default hunk carries ASSUMED (CYCLE.md P15: a derived src "that describes an assumption without
the word ASSUMED" is refuted). The cycle-1 precedent `cue_prevention` does not transfer. Its value sits below the
95 % confidence bound of a measured cue effect (Lange 2023, error reduction 0.81, CI 0.34-0.97), and its src argues
why the simulator's effect should be smaller. Here the quantity differs (whole task vs reads), so do the setting and
the motion components, and the sign of the difference is not established. Open question 1 asks the integrator
whether to adopt the derived alternative.

**Caveats.**
- VR is not a bench or a hangar. The headset is heavier than glasses (its mass is not given in the paper), which
  damps head motion, while its narrower field may need more head turning. Neither effect is measured, so the net
  direction of the bias is unknown.
- The log-normal over-predicts the tail (fit P98 174 and P99 253 deg/s against the printed 158 and 197). KS 0.01
  bounds its error in the 27-97 deg/s range used.
- Two-axis speed is the right one for image smear at the frame centre; roll is ignored.
- The critical speeds scale as 4 ms / exposure, so recompute them if a design changes `camera.exposure_ms` or a
  procedure changes a label.

**Variants:**
- 0.761 for the smallest-character reads alone;
- 0.817 if the 13 lower-case object labels are held to the x-height half point (0.29 of the cap height,
  `blur_frac_max` class caveat), minimum 0.697;
- 0.768 (Half-Life: Alyx) and 0.734 (Pistol Whip), both games, context only;
- 0.75 with the ASSUMED head-translation term above.

**Sensitivity (inert).** On the HEAD 1eccb8a copy the simulator output is byte-identical at f_still 0, 0.42, 0.5,
0.84 and 1.0 in both tiers. On HEAD 65b92c3 (fixer) it is byte-identical at 0, 0.5, 0.84 and 1.0 in both tiers. Under
B-46's per-tier, sensitivity-weighted model grade this constant would earn neither tier anything. Before B-46, any
grade gain (only under the derived alternative) is evidence-only non-progress in both tiers.

**Engineer specification that makes it live.** Draw still or moving once per read event, as coverage is already
drawn once per event (perception.py module docstring). Still has probability `f_still`, or F(0.38 x character angle /
exposure) from the Wrench log-normal in a per-read form. Then put q (still) or 0.2 q (moving) through k-of-n. The
current per-frame form treats the 5 or 6 frames of a vote as independent, which saturates the vote: at 0.84 and
q = 1, read success is 0.9988 for 2 of 5 and 0.99982 for 2 of 6. Head speed is correlated over the 0.35-0.40 s vote
(Fig. 9), so this understates motion-blur failures about a hundredfold. With one draw per event, read success at 0.84
is 0.84 + 0.16 x P(2 of 5 | 0.2) = 0.882 (LoFi) and 0.895 (2 of 6, HiFi). At 0.5 it is 0.631 and 0.672 (arithmetic,
q = 1).

**Per-frame preview (worker, HEAD 1eccb8a, seed 7; superseded).** `moving_ok` = 0.2 applied per frame to the
1 - f_still share. At f_still 0.5 it gave LoFi R-AI-4 / 5 / 8 0.790 / 0.667 / 0.690 and HiFi 0.861 / 0.817 / 0.841.
At 0.84 it gave LoFi 0.811 / 0.711 / 0.733, and HiFi was byte-identical to HEAD. The per-read form gave LoFi
0.813 / 0.695 / 0.717 and HiFi 0.862 / 0.826 / 0.848. The first draft read the LoFi R-AI-5 gap at 0.84 (0.711 mean
form against 0.695 per read) as "the per-read form is the better model". That inference is withdrawn. Under the
per-frame vote, read success differs by 0.1 % between the two forms (0.9988 against 0.9979), so a 0.016 gap at one
seed is a shift in the common random-number stream, not a model effect. A reviewer's seed-8 rerun gave the same
R-AI-5, 0.689, for HEAD, the mean form and the per-read form.

**Per-event preview (fixer, HEAD 65b92c3).** These runs patch `perception.py` in private scratch copies only; they
are not part of the hunk. The still/moving draw uses its own generator, seeded from the main stream's state without
consuming it, so f_still = 1 reproduces HEAD exactly (checked: sim_lofi.json and sim_hifi.json byte-identical to
HEAD at seed 7). 100 runs.

| Variant (seed) | LoFi R-AI-4 / 5 / 6 / 7 / 8 | LoFi score / claimed | HiFi R-AI-4 / 5 / 6 / 7 / 8 | HiFi score / claimed |
|---|---|---|---|---|
| HEAD = per-event at f_still 1 (7) | 0.721 / 0.588 / 1.25 / 3.73 / 0.609 | 62.2 / 86.1 | 0.785 / 0.724 / 0.98 / 4.42 / 0.737 | 59.6 / 89.0 |
| per-event, f_still 0.84 (7) | 0.697 / 0.557 / 1.19 / 4.19 / 0.576 | 61.4 / 84.6 | 0.797 / 0.723 / 0.83 / 4.76 / 0.737 | 59.7 / 89.2 |
| per-event, f_still 0.5 (7) | 0.665 / 0.481 / 1.33 / 5.21 / 0.507 | 59.9 / 81.6 | 0.774 / 0.686 / 0.96 / 5.58 / 0.708 | 59.1 / 88.0 |
| per-event, per-read F(w_crit) (7) | 0.691 / 0.532 / 1.37 / 4.34 / 0.556 | 61.0 / 83.7 | 0.775 / 0.704 / 0.87 / 4.91 / 0.724 | 59.3 / 88.5 |
| HEAD (8) | 0.715 / 0.565 / 1.31 / 3.73 / 0.585 | 61.8 / 85.2 | 0.79 / 0.731 / 0.93 / 4.39 / 0.745 | 59.8 / 89.3 |
| per-event, f_still 0.84 (8) | 0.694 / 0.537 / 1.31 / 4.21 / 0.559 | 61.1 / 83.9 | 0.796 / 0.73 / 0.87 / 4.77 / 0.747 | 59.8 / 89.4 |
| per-event, f_still 0.5 (8) | 0.652 / 0.482 / 1.25 / 5.06 / 0.511 | 59.8 / 81.4 | 0.769 / 0.687 / 0.91 / 5.63 / 0.706 | 59.0 / 87.9 |
| per-event, per-read F(w_crit) (8) | 0.698 / 0.537 / 1.26 / 4.24 / 0.561 | 61.1 / 84.0 | 0.786 / 0.714 / 0.88 / 4.75 / 0.73 | 59.5 / 88.8 |

What the preview shows:
- **The value then matters in LoFi.** At 0.84, LoFi R-AI-5 falls by about 0.03 and R-AI-8 by 0.026-0.033 at both
  seeds, and confirmation prompts (R-AI-7) rise from 3.73 to about 4.2 per hour. At 0.5 the falls are about 0.08-0.11
  (R-AI-5) and 0.07-0.10 (R-AI-8). These exceed the seed-to-seed spread at HEAD (0.023-0.024).
- **HiFi is barely affected at 0.84.** R-AI-4, -5 and -8 stay within seed noise. R-AI-7 rises by 0.34-0.38 per
  hour, and R-AI-6 falls by 0.06-0.15, probably because fewer reads complete. At 0.5, R-AI-5 falls by about 0.04.
  HiFi's 2-of-6 vote and its connected tools cushion it.
- **Mean or per-read form: not resolved.** LoFi R-AI-5 is 0.557 / 0.532 (mean / per read) at seed 7 and 0.537 / 0.537
  at seed 8, so LoFi shows no consistent gap. HiFi R-AI-5 is lower per read at both seeds, 0.723 / 0.704 and
  0.73 / 0.714, a gap of 0.016-0.019. That fits HiFi's lower camera-read mean (0.829 against 0.84) and errors sitting
  on the 2 mm labels. Two seeds do not settle it.
  The per-read form would replace `f_still` and `read_head_rate_dps` with the two URL-sourced fit parameters (shape
  1.38, scale 10.20). The whole-task-vs-read caveat above applies to it unchanged.
- **Score direction.** Making the constant live lowers LoFi's score at 0.84 (62.2 -> 61.4 at seed 7, 61.8 -> 61.1 at
  seed 8) and leaves HiFi's within noise (59.6 -> 59.7, 59.8 -> 59.8). The engineer change is a fidelity change, not a
  score gain.

### 2. cue_lead_frac: null result (stays ASSUMED); replaced by the pilot measurement and the B-31 redesign

**Code path.** `run.score_run` (run.py line 163 at HEAD 1eccb8a, line 199 at 65b92c3) counts a step as cued if an
info CUE fires by `s.start + cue_lead_frac x max(dur, 0.5)`. The cycle-4 simulator item's lower bound `s.start <= a.t`
has since landed (HEAD d810b6b). The cycle-3 note gives the cue timings: voice at s.start + 0.8 s; check reads at
0.2-0.7 of the step; an injected omission's trace step lasts 0.5 s.

**New sources read this cycle:**

| Source | Finding | Record |
|---|---|---|
| Loft, Smith and Remington 2013, Table 1 (PMC4428576, OAI, re-read) | Aids "appeared and flashed when target aircraft needed acceptance" (lead about 0). PM error, no aid / non-adjacent / adjacent: Exp 1 0.12 / 0.02 / 0.01; Exp 2 0.38 / 0.04 / 0.04. Time to act after the cue: Exp 1 3.09 / 2.67 / 2.40 s; Exp 2 3.16 / 4.56 / 3.61 s. 20 s response window | `#stat-pm-aid-timing-loft-2013` |
| Keshava et al. 2024 (on file) | First target fixation at 0.42 x 2.10 = 0.88 s (EASY) and 0.46 x 4.05 = 1.86 s (HARD) after a pick-and-place unit starts | `data/sim-live-constants.yaml#stat-eye-hand-timing-keshava-2024` |
| Land et al. 1999 (on file; p.1315 re-read) | First object fixation 0.56 s before manipulation; acts of 3.3 s | `data/sim-live-constants.yaml#stat-eye-hand-timing-land-1999` |
| Sullivan et al. 2021 (PMC7961111, scout) | Look-ahead fixations in tent assembly: median 6.5 s before use (mean 37.6 s). Planning glances, not the selection | not recorded |

**Why null.**
- A cue at the due moment works (Loft 2011, 2013).
- Selection happens about 0.9-1.9 s into a unit (Keshava).
- No source gives the share of a 10-600 s multi-action step by which a cue must come. As a fraction of the
  simulator's steps, the 0.88-1.86 s selection is 0.0015-0.19.
- Any single fraction, and any single absolute value chosen between 0.88 and 1.86 s, is a pick inside a bracket.

**B-31 preview: an absolute window.** run.py patched in private copies of HEAD 1eccb8a only, `lead = s.start + L`;
seed 7, 100 runs. These are the worker's runs, made before the cue window's lower bound and live step tagging landed.
The fixer did not rerun them at 65b92c3, so read them as the mechanism, not as current numbers.

| Window | LoFi R-AI-8 | LoFi prevented: omission / wrong_object / wrong_value | HiFi R-AI-8 | HiFi prevented: omission / wrong_object | Score LoFi / HiFi |
|---|---|---|---|---|---|
| cue_lead_frac 0.25 (HEAD) | 0.729 | 0 / 0.173 / 0.174 | 0.851 | 0 / 0.287 | 62.6 / 60.8 |
| L = 0.88 s (Keshava EASY) | 0.737 | 0.114 / 0.162 / 0.162 | 0.863 | 0.251 / 0.283 | 63.0 / 61.2 (claimed HiFi 91.7) |
| L = 1.86 s (Keshava HARD) | 0.743 | 0.189 / 0.162 / 0.162 | 0.864 | 0.267 / 0.283 | 63.0 / 61.2 (claimed HiFi 91.7) |

The scores here include the first-draft derived f_still hunk's evidence gain; compare R-AI-8. R-AI-4 to R-AI-7 are
unchanged.
- **All of the rise comes from omission cues.** Whether they should count rests on the unsourced 0.5 s omission
  duration (trace.py lines 64-66), not on evidence. With any window of 0.8 s or more, the voice step_start cue at
  s.start + 0.8 s counts as timely for an injected omission, whose trace step lasts only 0.5 s. run.py lists
  'omission' in PREVENTABLE, so the simulator intends a timely cue to be able to prevent one. Loft 2013
  (`#stat-pm-aid-timing-loft-2013`) shows a cue at the due moment preventing prospective-memory omissions when acted
  on 2.4-4.6 s later, so a 0.8 s voice cue may be timely in reality. Whether it is depends on when the person would
  otherwise have moved on, and no source here gives that.
- Check-read cues of wrong_object and wrong_value become late, so their prevention falls (LoFi 0.173 -> 0.162).
- So B-31 must decide the omission rule (and source the omitted step's duration) before it adopts any absolute
  window. Otherwise R-AI-8 rises on an unsourced trace constant, not on evidence.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `cue_lead_frac`: the 10th percentile of (first
irreversible action - step start) / step duration, and the commit-action delay, every step, arms A and B (B-50). After
B-31, the same annotation gives the absolute window directly: the 10th percentile of first irreversible action - step
start, in seconds.

### 3. in_view_display: null result (stays ASSUMED); one new bracket

**New source: Chan et al. 2024** (`#stat-label-visibility-headcam-chan-2024`; npj Digit Med 7:287, read via PMC OAI
11496812). A GoPro HERO8 at the forehead, tilted downward, 4K at 60 fps, during anaesthesia drug draw-up. A senior
reviewer marked whether the label "was oriented towards the camera and could be read by eye".

| Condition | Syringe | Vial | Pooled (derived) |
|---|---|---|---|
| UWMC, no instructions | 231/265 = 0.872 [0.826, 0.907] | 143/265 = 0.540 [0.479, 0.599] | 374/530 = 0.706 [0.665, 0.743] |
| Harborview, 2 min instruction not to cover labels | 72/72 = 1.000 [0.949, 1] | 32/37 = 0.865 [0.720, 0.941] | 104/109 = 0.954 [0.897, 0.980] |

Wilson 95 % intervals are this worker's.

**Why it does not map.** model.yaml asks for (a) display inside the field and (b) display facing within +/-45 deg,
in at least k_confirm of n read frames, for pipette windows, torque-wrench and tension readouts, a balance, a pH meter
and a thermometer. Chan's rate differs in four ways:
1. **Item class.** It is for wrap-around labels on a syringe barrel or an inverted vial. Choosing syringe, vial or
   pooled for a flat instrument window is a pick inside 0.54-0.87.
2. **Frames.** The reviewer marked a label readable anywhere in the event. That is an upper bound on "in at least k of
   n read frames".
3. **Field.** The GoPro's lens mode and field are not stated (Supplementary Fig. 2, on a host this sandbox cannot
   reach). If its field was much wider than LoFi's 66 x 41 deg, its rate is mostly part (b).
4. **Instruction.** It moves the rate by +0.13 (syringe) to +0.33 (vial). It is a design or procedure variable, so the
   constant should be per tier and per instruction condition.

Part (a) from Zheng 2025 (cycle 3: 0.922 LoFi, 0.949 HiFi rev 2) times Chan's rate gives the products below. They
are valid only if Chan's rate is the facing part (b) alone, i.e. Chan's field covers the design's. Chan's annotator
judged the label readable in the camera's view, so otherwise the product counts the in-field part twice, and the
bracket is Chan's own 0.54-0.87.
- uninstructed: 0.50-0.80 (LoFi) and 0.51-0.83 (HiFi rev 2);
- pooled: 0.65 / 0.67;
- instructed pooled: 0.88 / 0.91.

The current 0.6 lies inside the uninstructed bracket either way.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `in_view_display` (B-50): label the set and read
frames and the plunger press for in-field, facing and occlusion, plus the share of steps the wearer looks at the
display. Count over k_confirm of n frames, per tier, and also log whether the wearer was told to present the display.

### 4. assoc_err: null result (stays ASSUMED); one new bracket

**New sources.**

| Source | Number | Why it does not map |
|---|---|---|
| Chan 2024, per-event wrong drug label (`#stat-label-visibility-headcam-chan-2024`) | With image augmentation and a background image class (changed together; the class alone is not isolated): syringe 3/230 = 0.013, vial 1/123 = 0.008, pooled 4/353 = 0.011 [0.004, 0.029]. Without these additions: vial 21/143 = 0.147, pooled 24/374 = 0.064 [0.043, 0.094]. Background syringes or vials cut accuracy to 98.2-99.2 %; "spurious frames of background syringes and vials may occasionally be mistaken as being in the provider's hand" | 6 of 7 syringe errors went to a same-colour label, so these are look-alike errors as well as neighbour errors. The setting is an operating-room cart, not a tube rack at 9-13 mm pitch. The rate depends on the classifier's augmentation and background image class, which neither design declares. The vial denominator falls from 143 to 123 with the same 122 correct. The paper does not say why; the likely reading is that about 20 vial events (14 %) got no label, so the additions trade wrong labels for unread events rather than turning them into correct reads |
| HOI-DETR (`#stat-hand-object-interaction-hoidetr-2026`; arXiv 2606.17384v1 Tables 2 and 8) | 1 - F1inter (Table 2): 0.093 (Hands23 detector), 0.045 (HOI-DETR). 1 - F1 h->1st (Table 8, a per-relation metric): 0.139 (nearest-box rule), 0.070 (IoU rule), 0.044 (joint training) | Computed over Hungarian-matched detections on Hands23 images, not conditional on a confirmed label read. The two metrics differ, so the range 0.044-0.139 spans both |

The bracket is 0.011-0.147: Chan's per-event wrong-label rates, with the hand-object interaction errors of
0.044-0.139 inside them. The current 0.03 also lies inside it. Neither design's `ai.channels.text` declares an
association method (background class, hand-object association or nearest box), so no rule selects a row.

**Replacement measurement.** `research/pilot-protocol.md` 7.3, row `assoc_err` (B-50, the tube-rack protocol, at
least 200 picks per tier).

### 5. bg_read_per_min: null result (stays ASSUMED)

**The simulator's unit** (`assistant/sim/untagged.py` docstring; model.yaml block, at HEAD since d810b6b): one read is
k_confirm agreeing frame reads on channel 'text' of the expected label of another step of the same procedure, uniform
over the run, at one rate per setting for both tiers.

**Sources read:**
- **EgoTextVQA** (`#stat-egocentric-scene-text-share-egotextvqa`). Of 5,063 three-minute Ego4D clips, 1,800 (0.356)
  had scene text in more than 5 % of frames, and 933 were kept. Most indoor videos have fewer than 200 OCR tokens.
- **BioVL-QR** (`#stat-wetlab-coded-objects-biovl-qr`). Real wet-lab protocols handle 0.85-2.93 objects per minute
  (Table 2 '#objects'). Codes went on "as many objects ... as possible", so not necessarily on all of them. Micro QR
  recall is 60.9 %. Codes are read only inside hand-contact boxes, so the paper publishes no background count.
- **Land et al. 1999** (p.1315): "fewer than 5% of fixations were to 'irrelevant' parts of the visual field".

**Why null.** None of these counts reads that pass a vote and match another step's label. The real rate depends on
three things the designs have not declared: the crop or region rule (B-57(5), B-76(3)), the confidence gate and the
de-duplication rule. The simulator's procedures carry 0.10-0.71 labelled steps per minute (wet lab) and 0-0.10
(hangar). At 0.5 per minute, AM-1's single label gets 13-27 background reads per run. Scout 4 (cycle 4) and the
cycle-3 scout found no per-minute rate either.

**Replacement measurement** (B-50; a new row for pilot-protocol 7.3, for its owner):

| Constant | Now | Pilot measurement | Arm | Planned n | Cross-reference |
|---|---|---|---|---|---|
| `bg_read_per_min` (per setting) | 0.5, ASSUMED | From the engine's observation log (B-11 jsonl) against the annotated step timeline (5.3): confirmed label reads, after the design's k-of-n vote, whose string is the expected label of a step other than the one under way, per minute of procedure time, per setting. A repeat of the same string counts once until it has been absent for at least N s (N fixed in the preregistration). Also log reads per labelled item in view, so the model can become per item. Camera- and pipeline-dependent, so LoFi only. The 1 fps head-frame log (1152 x 648) is too coarse to re-read 2 mm labels (about 5 px), so the count must come from the engine's own reads | A and B | all sessions; about 720 wet-bench minutes (48 x about 15 min). If all 720 minutes were one setting and reads were Poisson, that would give about +/-0.05 per min at 0.5 per min (derived). The constant is per setting (wl3 is bsc, not lab_bench), and reads cluster by operator and session, so the interval is wider: preregister a negative-binomial or session-bootstrap CI | B-50 |

An offline proxy before the pilot: re-read BioVL-QR's videos (linked from the project page
https://nishi10mo.github.io/BioVL-QR/, the paper's only link; the cycle-4 sources reviewer could not reach it) with the design's reader, counting
confirmed reads of objects not in hand contact per minute. It would map to lab_bench only.

### 6. defocus_px_factor: replacement specification (stays ASSUMED; inert)

This restates the thin-lens relation already in `assistant/sim/model.yaml` `defocus_px_factor` (src and note at HEAD
1eccb8a and 65b92c3). The new content is only the engineer's code change in `perception._px` and the HiFi lens-data
gap.

No procedure read is closer than 300 mm, against `camera.min_focus_mm` 100 in both designs, so the constant cannot act.
Engineer specification for when a read falls inside the closest focus:
- Replace `px *= DEFOCUS_PX_FACTOR` in `perception._px` with the thin-lens blur circle at the closest focus d_f:
  `c = (f^2 / N) (d_f - d) / (d (d_f - f))`.
- Take `sigma_px = c / pixel / 4`, the second moment of a uniform disk.
- Then `px_eff = px / sqrt(1 + (sigma_px / 0.713)^2)`, the B-14 equivalent-size relation (s0 0.713 px,
  bench/results/ocr_degrade.json, already in the model.yaml note).

LoFi inputs: `data/sensing-compute-power.yaml#rpi-camera-module-3` focal_length_mm 4.74, f_number 1.8, pixel_um 1.4.
That gives c = 10.4 px and a factor of 0.26 at 90 mm, as the note states. HiFi: a focal length of about 4.57 mm is
derivable from `data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af.camera_hfov_deg` 69, `.pixel_um` 1.55 and `.res_h_px`
4056 (6.287 mm / 2 / tan 34.5 deg). That assumes the 69 deg HFOV spans the full 4056-px width of a rectilinear lens,
which the vendor does not state. Its f-number is not published (the docs.luxonis.com product page lists the field of
view only), so the designer follow-up is the f-number. Replacement measurement: the printed-chart bench at 50-90 mm in
the model.yaml src (B-52).

## Proposed model.yaml hunk (apply in cycle 5)

Replace the `f_still` block of `assistant/sim/model.yaml` with the block below. The cycle-4 simulator item did not
touch `f_still` (at HEAD 65b92c3 the block is unchanged since 1eccb8a), so the block should apply unchanged at
cycle-5 HEAD. **The default block keeps ASSUMED and grades 0** (Finding 1, Mapping). It replaces the judgement 0.5 with
the sourced whole-task share and records the inputs and the replacing measurement.

**Preconditions for the cycle-5 owner:**
1. **Inert.** The default block changes no simulated number and no score (sims byte-identical, sim_model_grade
   unchanged at 65b92c3). Under the derived alternative, log the grade gain as evidence-only non-progress in both
   tiers unless B-46 lands first or the engineer change in Finding 1 lands with it. Under B-46 it earns nothing
   until then.
2. **Fresh run.** Re-run at cycle-5 HEAD: 100 runs, seed 7, both tiers, at 0.5 / 0.84 / 1.0. Confirm the sims are
   still byte-identical. If they are not, the engineer change has landed; report R-AI-4..8 instead.
3. **Inputs.** Recompute the read mean if a design changes `camera.exposure_ms` (the critical speeds scale as
   4 ms / exposure) or the procedure set changes a label's size or distance.
4. **Derived alternative, only on an integrator ruling (open question 1).** In the block's src, replace the opening
   "ASSUMED: 0.84 is the whole-task head-rotation share of a VR car-maintenance task, used for the share of frames
   during a camera label read; the direction of the difference between the two is not established (see Why
   ASSUMED). Inputs: " with "derived: ", and replace "Why ASSUMED: reading is head-stabilised" with "Mapping
   (integrator ruling, cycle 5): the whole-task rotation share is used for the share of frames during a camera label
   read, and the direction of the difference is not established: reading is head-stabilised". The fixer checked that
   this version grades 0.5 at 65b92c3, with no warning.

```yaml
f_still:
  v: 0.84
  src: "ASSUMED: 0.84 is the whole-task head-rotation share of a VR car-maintenance task, used for the share of frames during a camera label read; the direction of the difference between the two is not established (see Why ASSUMED). Inputs: the share of head angular-velocity samples below each camera text read's critical speed, from the only printed head-speed distribution of a manual maintenance task found: Wrench (VR car-mechanic training, three maintenance operations on a car; HTC Vive Pro 2 headset, 33 volunteers, 3 x 10 min each in Wrench, 45 h over the whole three-application dataset), combined pitch and yaw angular velocity at a 4 ms window, P50 10 deg/s, log-normal shape 1.38, loc 0, scale 10.20 deg/s, KS 0.01 (https://arxiv.org/pdf/2407.02636v2 Table III row E and Fig. 3; data/sim-model-constants-c4.yaml#stat-head-angular-velocity-xr-mobility-2024.wrench_lognorm_shape, data/sim-model-constants-c4.yaml#stat-head-angular-velocity-xr-mobility-2024.wrench_lognorm_scale_dps). Critical speed: this simulator's blur step (a moving frame keeps its read rate while blur < blur_frac_max x character height, blur = head rate x exposure x px/deg) holds below 0.38 x character angle / exposure, independent of pixels per degree; at the 4 ms exposure of both designs that is 27.2 deg/s for 2.0 mm at 400 mm (assistant/procedures/wl1_qpcr.yaml) and 3.0 mm at 600 mm, up to 96.8 deg/s for 8 mm balance digits at 450 mm (data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wcrit_dps_smallest_label, data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wcrit_dps_largest_read). Value: the mean of the log-normal CDF at each read's critical speed over the 36 object labels and value displays of the scored procedures, each once, 0.838 (per read 0.761 to 0.948; 0.829 over the 29 reads HiFi takes by camera) (data/sim-model-constants-c4.yaml#stat-fstill-read-critical-speed-c4.wrench_share_below_wcrit_read_mean). Why ASSUMED: reading is head-stabilised (https://arxiv.org/pdf/2504.13060 Sec. 4.2.2) and seated monitor reading gives a mean signed one-axis yaw velocity of -1.6 +- 3.6 deg/s (data/requirement-sources.yaml#reqsrc-poudel-2023-reading-head-velocity.head_yaw_spread_dps; whether the +- is sample spread or across subjects is not stated), which would raise the share during reads; but the simulator's reads fire at 0.2-0.7 of a step while the item is handled, head translation, outside this rotation-only quantity, moves a label at 300-600 mm across a head-fixed camera's image (Wrench 3-D head velocity Weibull shape 0.80, scale 0.12 m/s, https://arxiv.org/pdf/2407.02636v2 Table III row D; data/sim-model-constants-c4.yaml#stat-head-angular-velocity-xr-mobility-2024.wrench_lateral_weibull_scale_mps), and the hand-held item moves too, which would lower it; a VR headset and a virtual garage are not a bench or hangar. Replace with: the B-50 IMU bench (research/pilot-protocol.md 7.3: the LoFi pilot kit has no head IMU): 200 Hz gyro on the glasses frame and the design's head camera, n >= 10 operators x 2 procedures (wl1, am2); mark each label-read event on the video; f_still = share of gyro samples below that read's critical speed (0.38 x character angle / exposure; 27.2 deg/s for a 2 mm character at 400 mm and 4 ms) within the read's frames, averaged over reads, bootstrap 95% CI over operators"
  note: "Was 0.5 (ASSUMED: no source; the earlier src's 5 deg/s Aria split is not the simulator's quantity). Cycle 4 (side item sim-model-constants-c4, research/sim-model-constants-c4.md Finding 1) replaced the judgement by the Wrench whole-task rotation share and kept it ASSUMED after the red-team review (the read-vs-task direction is not established; CYCLE.md P15). If the integrator rules the mapping derived (that note, open question 1), the alternative src in that note grades 0.5. Inert in current runs at any value: perception.p_text_frame evaluates the moving share at reference.read_head_rate_dps (10 deg/s), where blur is 10 x 0.004 / 0.2865 = 0.14 of the smallest character, below blur_frac_max 0.38, so moving_ok = 1 and the per-frame success is q whatever f_still is (sim outputs byte-identical at 0, 0.42, 0.5, 0.84 and 1.0 at HEAD 1eccb8a and at 0, 0.5, 0.84 and 1.0 at HEAD 65b92c3, both tiers, seed 7, 100 runs). Under a per-tier, sensitivity-weighted model grade (B-46) it earns neither tier anything until the engineer change below lands. Engineer followup (makes it live): draw still/moving once per read event, as coverage is drawn once per event (perception.py module docstring), still with probability f_still, or F(0.38 x character angle / exposure) from this log-normal, then put q (still) or 0.2 q (moving) through k-of-n. Per-frame independent draws saturate the vote (read success 0.9988 for 2 of 5 and 0.99982 for 2 of 6 at 0.84, q = 1), although head speed is correlated over the 0.35-0.40 s vote (https://arxiv.org/pdf/2407.02636v2 Fig. 9: a 0.1 s running average keeps 90 % of the 4 ms value); with one draw per event, read success at 0.84 is 0.882 (2 of 5) and 0.895 (2 of 6). Preview of that change (private scratch copies of HEAD 65b92c3, not part of this block; 100 runs, seeds 7 / 8): at f_still 0.84 LoFi R-AI-5 0.588 / 0.565 -> 0.557 / 0.537 and R-AI-8 0.609 / 0.585 -> 0.576 / 0.559, HiFi R-AI-4, -5 and -8 within seed noise; at 0.5 LoFi R-AI-5 0.481 / 0.482 and R-AI-8 0.507 / 0.511, HiFi R-AI-5 0.686 / 0.687 (research/sim-model-constants-c4.md Finding 1), so once the code reads it the value matters in LoFi. Variants: 0.76 at the smallest-character reads alone; 0.82 if the 13 object labels with lower-case words are held to the x-height half point (0.29 of the cap height, blur_frac_max class caveat); the two game applications in the same table give 0.77 (Half-Life: Alyx) and 0.73 (Pistol Whip); an ASSUMED isotropic, independent head-translation term (Table III row D) lowers 0.84 to 0.75. The log-normal fit over-predicts the tail (fit P98 174 and P99 253 against the printed 158 and 197 deg/s); KS 0.01 bounds its error in the 27-97 deg/s range used. The critical speeds scale as 4 ms / exposure: recompute if a design changes camera.exposure_ms or a procedure changes a label size or distance."
```

**Text-only additions for the four null results** (append to the note of the block at cycle-5 HEAD; no value or src
change, so no run is needed):
- `in_view_display` note, append: "Cycle 4 (side item sim-model-constants-c4): Chan et al. 2024
  (data/sim-model-constants-c4.yaml#stat-label-visibility-headcam-chan-2024; forehead GoPro tilted down, drug
  draw-up) found the label oriented to the camera and readable in 0.872 of syringe and 0.540 of vial events without
  instructions, and 1.00 and 0.865 after a 2 min instruction not to cover labels. Treated as part (b) alone (the
  GoPro field is not stated, Supplementary Fig. 2 unread) and multiplied by part (a), this gives 0.50-0.83
  uninstructed; if Chan's field matched the design's, the product counts the in-field part twice and the bracket is
  0.54-0.87. Item class, any-frame judgement and an unstated field keep it from mapping; instruction is a design
  variable (research/sim-model-constants-c4.md Finding 3)."
- `assoc_err` note, append: "Cycle 4: per-event wrong-label rate from a head camera 0.011 with image augmentation
  and a background image class and 0.064 (pooled) or 0.147 (vials) without these additions; the additions also
  dropped about 20 of 143 vial events from the labelled set
  (data/sim-model-constants-c4.yaml#stat-label-visibility-headcam-chan-2024); hand-object interaction error
  0.044-0.139 over matched detections (1 - F1inter and 1 - F1 h->1st, Tables 2 and 8,
  data/sim-model-constants-c4.yaml#stat-hand-object-interaction-hoidetr-2026). Bracket 0.011-0.147; no design
  declares an association method, so no row applies (research/sim-model-constants-c4.md Finding 4)."
- `cue_lead_frac` note, append: "Cycle 4: Loft et al. 2013 Table 1
  (data/sim-model-constants-c4.yaml#stat-pm-aid-timing-loft-2013): a cue at the due moment cut PM error 0.12 -> 0.01
  and 0.38 -> 0.04, acted on in 2.4-4.6 s. A private B-31 preview at HEAD 1eccb8a with lead = s.start + 0.88 /
  1.86 s raised R-AI-8 (LoFi 0.729 -> 0.737 / 0.743, HiFi 0.851 -> 0.863 / 0.864) only through omission cues, whose
  timeliness rests on the unsourced 0.5 s omission trace step (research/sim-model-constants-c4.md Finding 2): decide
  the omission rule, and source the omitted step's duration, first."
- `bg_read_per_min`: replace the src text after "ASSUMED:" with "no published rate of another step's label read by a
  head camera per minute of bench or hangar work (sources checked in cycles 3 and 4:
  research/sim-model-constants-c4.md Finding 5). Replace with: from the B-50 pilot's engine observation log against
  the annotated step timeline, confirmed label reads (after k-of-n) whose string is the expected label of a step other
  than the one under way, per minute of procedure time, per setting, a repeat of the same string counted once until
  absent for N s (preregistered), negative-binomial or session-bootstrap 95% CI (reads cluster by operator and
  session); LoFi only". The src keeps the word ASSUMED and grades 0.

## Rules-changes draft (for the cycle-5 log, Rule 3)

**Changed constant: `f_still`.**

| | v | src | Grade |
|---|---|---|---|
| Old | 0.5 | "ASSUMED: no source gives the share of frames during a label read ..." | 0 |
| New (default) | 0.84 | "ASSUMED: 0.84 is the whole-task head-rotation share of a VR car-maintenance task ... Inputs: ... (https://arxiv.org/pdf/2407.02636v2 Table III rows D and E; data/sim-model-constants-c4.yaml#...) ... Replace with: the B-50 IMU bench ..." | 0 |
| New (alternative, only on an integrator ruling) | 0.84 | "derived: the share of head angular-velocity samples below each camera text read's critical speed ... Mapping (integrator ruling, cycle 5): ..." | 0.5 |

**Private before/after at HEAD 65b92c3** (fixer; fixed data file overlaid, 100 runs, seed 7):

| | Before (HEAD) | Default block (ASSUMED) | Derived alternative |
|---|---|---|---|
| sim_model_grade | 0.281 (4.5 / 16) | 0.281 (unchanged) | 0.3125 (5.0 / 16) |
| LoFi score / claimed | 62.2 / 86.1 | 62.2 / 86.1 | 62.6 / 86.1 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.721 / 0.588 / 1.25 / 3.73 / 0.609 | identical (sim_lofi.json byte-identical) | identical (byte-identical); R-AI evidence 0.37 -> 0.38 |
| HiFi score / claimed | 59.6 / 89.0 | 59.6 / 89.0 | 59.9 / 89.0 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8 | 0.785 / 0.724 / 0.98 / 4.42 / 0.737 | identical (sim_hifi.json byte-identical) | identical (byte-identical); R-AI evidence 0.38 -> 0.39 |

**Worker's first-draft before/after** (HEAD 1eccb8a copy, derived src, 100 runs, seed 7; superseded):

| | Before (HEAD) | After (f_still hunk) |
|---|---|---|
| sim_model_grade | 0.267 (4.0 / 15) | 0.300 (4.5 / 15) |
| LoFi score / claimed | 62.6 / 88.9 | 63.0 / 88.9 |
| LoFi R-AI-4 / 5 / 6 / 7 / 8 | 0.813 / 0.707 / 0.97 / 3.5 / 0.729 | identical (sim_lofi.json byte-identical) |
| LoFi ask_probability_matching recall | 0.604 | 0.604 |
| HiFi score / claimed | 60.8 / 91.6 | 61.1 / 91.6 |
| HiFi R-AI-4 / 5 / 6 / 7 / 8 | 0.868 / 0.831 / 0.63 / 3.67 / 0.851 | identical (sim_hifi.json byte-identical) |
| HiFi ask_probability_matching recall | 0.626 | 0.626 |

- **Live?** No, in neither tier: the output is byte-identical at 0, 0.42, 0.5, 0.84 and 1.0 (1eccb8a) and at 0, 0.5,
  0.84 and 1.0 (65b92c3).
- **Where a gain would come from.** Only the derived alternative gains anything, and all of it is evidence credit:
  +0.031 sim_model_grade at 65b92c3 (+0.033 at 1eccb8a), half of R-AI-4..8's confidence. The default block gains
  nothing.

## Rule 7 cut-down

The item asked for at least two constants at the ready-hunk stage. None reached a graded ready hunk by default.
`f_still` has a value-ready hunk (0.84), but it keeps ASSUMED unless the integrator rules the mapping derived (open
question 1), and it is inert either way. The other four are documented null results:
- **cue_lead_frac** needs the B-31 redesign and the pilot annotation.
- **in_view_display** and **assoc_err** need a stated item class or association method from the designs, or the B-50
  measurements.
- **bg_read_per_min** needs the B-50 engine-log count.

The remainder goes to the backlog as the follow-ups listed in the item report
(`cycles/c004/sim-model-constants-c4.md`). The expected effect "+0.3 LoFi / +0.2 HiFi per constant applied" is not
reached by default. Under the derived alternative it would be reached once, as evidence credit on an inert constant.

## Implications

- **LoFi.** No simulated change from the hunk. Once motion blur is drawn per read event, the 2 mm labels at 400 mm
  become the binding reads: about 24 % of the Wrench head-rotation samples are above their 27.2 deg/s critical speed
  at 4 ms. With a per-event still/moving draw, 2 mm-label read success would rise from 0.82 to 0.92 going from 4 ms to
  2 ms (F 0.761 -> 0.888; 2 of 5, q = 1, arithmetic). In the current per-frame model the change is under 0.6 %. The
  pilot kit has no head IMU, so f_still is not retired by the pilot.
- **HiFi.** Same simulated status. Its connected tools take 7 value reads off the camera, so its camera-read mean is
  0.83. The cheapest levers on the two live camera constants (`in_view_display`, `assoc_err`) are design
  declarations: whether the design instructs the wearer to present displays, and whether its label classifier has
  image augmentation and a background image class. Chan 2024 moves visibility by +0.13 to +0.33 with a 2 min
  instruction. Its augmentation and background class move the wrong-label rate from 0.064 to 0.011, but they do it
  partly by dropping events from the read set (vials: 20 of 143, 14 %). That trades `assoc_err` for coverage.

## Open questions

1. **Whole-task share as the value (integrator).** f_still's 0.84 is a whole-task head-rotation share. The
   direction of its difference from frames during a read is not established (Finding 1, Mapping), so the default
   hunk keeps ASSUMED. Should the derived alternative be adopted instead? The fixer's view is no. P15 refutes a
   derived src that describes an assumption without the word ASSUMED. The cue_prevention precedent set its value
   below the confidence bound of a measured cue effect and argued the direction; here the direction is open.
2. **Empirical Wrench share.** The raw dataset (zenodo records/10836884) would give the empirical share below each
   critical speed, and possibly the share during the maintenance operations alone. This needs zenodo.org allowed.
3. **Head speed during label reads at work.** No source measures it. The B-50 IMU bench (200 Hz gyro plus the head
   camera, marked read events) is the only route found. Hansson et al. 2006 (assembly, head-velocity percentiles)
   needs core.ac.uk or lup.lub.lu.se. Gaze-in-the-Wild per-task head speeds need www.cis.rit.edu.
4. **B-31 omission rule (engineer).** Can an omitted step emit a timely step_start cue? Its trace step is 0.5 s and
   the voice cue arrives at 0.8 s. Any absolute window of 0.8 s or more credits omission prevention otherwise.
5. **Chan 2024 field of view.** The lens mode and tilt are in Supplementary Fig. 2 on static-content.springer.com, not
   an allowed host. They would split Chan's rate into parts (a) and (b).
6. **Design declarations.** Neither design declares a text-channel association method or a "present the display"
   instruction. Each would let assoc_err or in_view_display map to a stated Chan row (designers).
7. **BioVL-QR videos** (linked from https://nishi10mo.github.io/BioVL-QR/, the paper's only link; a zenodo DOI in
   the first draft is UNVERIFIED and withdrawn) would allow an offline count of not-in-hand reads per minute at a
   real bench. This needs nishi10mo.github.io and whichever host holds the videos.
8. **HiFi lens data.** The IMX378 module's f-number for the thin-lens defocus specification is not published or
   recorded. The focal length, about 4.57 mm, is derivable from existing records if the 69 deg HFOV spans the full
   sensor width (Finding 6). Designer, `data/hifi-parts.yaml`.
9. **Head-translation share during reads.** Wrench's Table III row D gives 3-D head velocity, but not its direction
   relative to the line of sight, nor whether the head counter-rotates to keep a target centred. The raw zenodo data
   (open question 2) would give the image-plane rate at a fixed point ahead of the head, which is the quantity the
   blur step needs.

## Sources

1. Marinšek, De Kunst, Callebaut, De Strycker, Van der Perre, MmWave for Extended Reality: Open User Mobility Dataset, Characterisation, and Impact on Link Quality, https://arxiv.org/pdf/2407.02636v2 (Tables II-III incl. rows D and E, Sec. II-III, Figs. 3 and 9). Seen 2026-12-05 (re-read by the fixer).
2. Aria Pilot Dataset / Imaging for All-Day Wearable Smart Glasses, https://arxiv.org/pdf/2504.13060 (Sec. 4.2.1-4.2.2; via data/requirement-sources.yaml). Seen 2026-12-05 (record).
3. Poudel et al. 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC10080958/ (via data/requirement-sources.yaml). Seen 2026-12-05 (record).
4. Poletti, Aytekin, Rucci 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4733666/ (via data/requirement-sources.yaml). Seen 2026-12-05 (record).
5. Chan, Nsumba et al. 2024, npj Digit Med 7:287, https://www.nature.com/articles/s41746-024-01295-2, full text via https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:11496812&metadataPrefix=pmc. Seen 2026-12-05 (re-read by the fixer).
6. Darkhalil, Damen and Fouhey 2026, Improving and Evaluating Hand-Object Interaction Detection, https://arxiv.org/pdf/2606.17384v1 (Tables 2 and 8). Seen 2026-12-05 (re-read by the fixer).
7. Loft, Smith, Remington 2013, https://pmc.ncbi.nlm.nih.gov/articles/PMC4428576/ (Table 1, Method; PMC OAI). Seen 2026-12-05.
8. Keshava et al. 2024, https://pmc.ncbi.nlm.nih.gov/articles/PMC11537419/ (via data/sim-live-constants.yaml). Seen 2026-12-05 (record).
9. Land, Mennie, Rusted 1999, copy at https://raw.githubusercontent.com/robots-that-learn/robots-that-learn.github.io/main/resources/teamaking-land-mennie-rusted-1999.pdf (p.1315). Seen 2026-12-05.
10. EgoTextVQA, https://arxiv.org/pdf/2502.07411v2 (Sec. 3.1, p.4). Seen 2026-12-05.
11. BioVL-QR, https://arxiv.org/pdf/2404.03161v3 (Sec. 3.1, Tables 2-3; project page https://nishi10mo.github.io/BioVL-QR/, which the cycle-4 sources reviewer could not reach). Seen 2026-12-05 (re-read by the fixer).
12. Zheng et al. 2025 eye-in-orbit statistics (via data/sim-live-constants.yaml#stat-eye-in-orbit-daily-zheng-2025 and research/sim-live-constants.md Finding 2). Seen 2026-12-05 (record).
13. Scout-only context, not re-read by this worker: Sullivan et al. 2021 (https://pmc.ncbi.nlm.nih.gov/articles/PMC7961111/), Kothari et al. 2020 Gaze-in-the-Wild (https://pmc.ncbi.nlm.nih.gov/articles/PMC7018838/), Balogh et al. 2019 (https://pmc.ncbi.nlm.nih.gov/articles/PMC6444852/), Aria Fig. 23 digitisation (UNVERIFIED).
