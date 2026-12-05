# Measuring the HiFi goggle's inner envelope (before FM-1)

This procedure replaces the ASSUMED values in `goggle_envelope.yaml` with calliper readings taken on the delivered
goggle: the Uvex Stealth OTG S3970HS, or the S3970HSF if that is the one bought (`designs/hifi/design.md` section 7
row f1, section 8). No maker or reseller page gives an inside dimension
(`data/eye-protection-integration.yaml#eyepro-uvex-stealth-otg-s3970hs`: `inner_width_hinge_mm`,
`inner_lens_height_mm` and `inner_depth_mm` are null, "measure FM-1"). The readings feed the fit check in
`hifi_frame.py`, which says per axis how much room the head unit has and flags interference.

Allow about 30 minutes. G1 and G8 need a helper.

This is a pre-fit screen and not FM-1. FM-1 (design.md section 8) fits the printed head unit inside the goggle, checks
the seal and runs the impact series with the head unit installed. GOGGLE-MARK, the reading of the Z87+ mark on the
goggle, is a separate step: it is recorded only in the user's `build/hifi/safety/wear-gate.yaml`, and nothing here
writes to that file.

## Safety first

- **Never point a probe, calliper, rule or pen toward a wearer's eye** (research/eye-protection-integration.md:
  "Never direct a probe toward a wearer's eye").
- Take G2 to G7 with the goggle **off the face**, on the bench.
- Only G1 is taken with the goggle on the face. In G1 the pen touches only the **outside** of the lens, and nothing
  goes inside the goggle while it is worn.
- G8 is a photograph. The skin dots for G8 go on the brow and the cheekbone, never on an eyelid, and the wearer keeps
  their eyes closed while they are drawn.
- Do not drill, glue, clamp, tape inside or otherwise modify the goggle (CYCLE.md builder slot rule 3: nothing
  attaches to a rated protector). Washable marks on the outer lens surface are the only marks. Clean them off with
  water and a soft cloth.
- Measuring does not clear the goggle for wear with the head unit. Only FM-1 and the user's wear gate do that.

## Instruments

| Instrument | Used for | Note |
|---|---|---|
| Calliper with inside jaws and a depth rod | G1, G2, G5 to G7, H | A 0-150 mm calliper (for example the LoFi kit's Mitutoyo 500-196-30, `data/lofi-first-article-kit.yaml#kit-mitutoyo-500-196-30-caliper`) may be too short for G2. If it is, use a 200 mm calliper, or the steel rule with tol 1.0. |
| Steel rule, 300 mm | Straightedge for G5 to G7; G3, G4 | Must be straight; check it against a flat table. |
| Steel rule, 150 mm | Scale in the G8 photo | |
| Washable fine-tip marker, or 3 mm masking-tape dots | G1 pupil marks, G6 and G7 stations | On the outer lens surface only. |
| Washable cosmetic pencil | G8 skin dots | |
| Phone camera | G8 | Use the zoom, not a close-up. |
| A fixation target at least 5 m away | G1, G8 | Any small mark across the room. |

Record the instrument make, model and serial in the sheet's `instruments` field.

## Coordinates

The head frame is the one used by `hifi_cad_params.py` and `goggle_envelope.yaml`:

- The origin is midway between the two corneal apices, with the eyes looking at a distant target.
- X points to the wearer's right, Y forward (toward the goggle lens) and Z up.
- The pupil line (Z = 0) is the height of the pupil marks from G1.
- The **seal line** is a straightedge laid across the face opening of the goggle, touching the face-contact surface of
  the top (brow) seal and the bottom (cheek) seal, without pressing the foam.
- **Lens depth** is measured along Y, from the seal line to the inner surface of the lens.

## Before you start

1. Copy `goggle_readings_template.yaml` **outside the repository**, for example to a private notes folder. Never copy
   it under `build/` or `measurements/`.
2. Fill in `goggle_model` (S3970HS or S3970HSF, as printed on the box or moulded on the frame), the lot or serial,
   the date, the operator, the helper and the instruments.
3. Adjust the head band as it will be worn for work, and leave it at that setting for every step.

## The readings

Every value is in mm. The tol in the sheet is the half-range you trust. The template holds the tolerance expected
for each method. Enter a larger one if your readings spread more.

### G1: pupil-mark separation (worn; helper)

1. The wearer puts the goggle on, without the head unit, and looks straight ahead at the far target.
2. The helper stands in front, with their eye at the wearer's eye height. They close one eye and sight the
   wearer's right pupil through the lens.
3. The helper puts a small dot on the **outside** of the lens over the centre of that pupil. Repeat for the left
   pupil.
4. The wearer looks at the target again. Check that each dot still covers its pupil, and re-mark if it does not.
5. Take the goggle off. Measure the centre-to-centre distance between the two dots with the calliper's outside jaw
   tips.
6. Record the result as `G1_pupil_mark_separation`, tol 1.0 (sighting parallax).

The dots define the pupil line (Z = 0) and the pupil stations (X = ±G1/2). Leave them on until G7 is done.

### G2: inner width at the pupil line (bench)

Measure the inside width of the goggle body between the inner faces of the two side walls. The temple arms pass
here. Measure at the pupil-line height and just in front of the face seal.

1. Use the inside jaws.
2. Take three readings, moving a few millimetres along Y between them.
3. Record the **smallest** as `G2_inner_width_hinge`: tol 0.5 with a calliper, 1.0 with a rule.

If a vent baffle, strap clip or rib narrows the inside anywhere between the lens and the seal, measure across it.

### G3 and G4: pupil line to the inner roof and floor (bench)

Lay the goggle on its side on the bench, lens facing you. Do the following at the right pupil station:

1. Stand the 300 mm rule upright inside the goggle, against the inner face of the lens. Its zero end rests on the
   inner floor (the inside of the bottom wall or the cheek seal, whichever is higher there).
2. Read the height of the pupil dot through the lens, looking square on. This is `G4_pupil_mark_to_inner_bottom`.
3. Read the height of the inner roof (the inside of the top wall or the brow seal, whichever is lower) where the rule
   meets it.
4. Record roof height minus dot height as `G3_pupil_mark_to_inner_top`.
5. Repeat at the seal end of the roof and floor (just inside the face opening), and keep the smaller G3 and the
   smaller G4.

Use tol 1.0 for each.

**Cross-check H (optional, recommended).** With the inside jaws, measure the inner height top to bottom at the right
pupil station and record it as `H_inner_height_at_pupil`. The fit check refuses the sheet if H and G3 + G4 differ by
more than 2 mm.

### G5, G6, G7: seal line to the lens (bench)

1. Lay the goggle lens-down on a soft cloth, face opening up.
2. Lay the 300 mm rule on edge across the opening, from the top seal to the bottom seal, directly over the station
   being measured. It must touch both seals without pressing them in. This is the seal line.
3. Hold the calliper's end against the rule's edge and run the depth rod down along Y until it **lightly** touches
   the inner surface of the lens. Touch each station once only: the inner surface carries the anti-fog coating.

The three stations:

| Reading | Station | Tol |
|---|---|---|
| `G5_seal_line_to_lens_at_pupil` | The right pupil dot | 0.5 |
| `G6_seal_line_to_lens_temporal` | 60 mm out from the centre line, at the pupil-line height. The centre line is midway between the dots. Mark the station on the outside of the lens first. Measure both sides and record the smaller. | 0.5 |
| `G7_seal_line_to_lens_top` | 25 mm above the right pupil dot, or 5 mm below the inner roof if that is lower. Record the station's height above the dot as `G7_station_above_pupil_mark`. | 0.5 |

Station positions use the `goggle_envelope.yaml` stations. The 60 mm temporal station lies just outside the widest
engine sled.

### G8: cornea behind the seal line (photo; helper)

This reading converts the bench depths into distances from the eye.

1. The wearer puts the goggle on. The helper notes where the top seal touches the brow and where the bottom seal
   touches the cheekbone, directly above and below the right pupil.
2. The goggle comes off. With the wearer's **eyes closed**, the helper puts a small cosmetic-pencil dot at each of the
   two contact points.
3. The wearer stands side-on to the camera, looking at the far target. They hold the 150 mm rule upright against the
   side of the face in front of the ear, well away from the eye.
4. Take the photo with the camera at eye height, about 2 m away and square to the profile, using the zoom.
5. On the photo, draw the line through the two dots. Measure along the line of sight from that line to the corneal
   apex, the frontmost point of the cornea in profile. Scale the measurement by the rule.
6. The reading is positive if the cornea lies behind the line (toward the back of the head). Take three photos and
   record the mean as `G8_cornea_behind_seal_line`, tol 2.0.

The rule stands about 5 cm to the side of the eye's profile plane. At 2 m that is about a 2.5% scale error (derived:
50 / 2000), well inside the tolerance.

### Seal compression (not a reading)

Worn foam compresses, which brings the lens closer to the eye than the off-face readings say. The sheet carries
`seal_compression` as ASSUMED 2.0 ± 2.0 mm, and the FM-1 fit of the printed head unit replaces it. If you have a better
figure, edit it and say how you got it in its `note`.

## From the readings to the envelope

`hifi_frame.py --readings` applies this table. The tolerances add as a root sum of squares.

| Envelope value | From | Tol |
|---|---|---|
| `stations.pupil_half_separation` | G1 / 2 | tol(G1) / 2 |
| `stations.top_station_z` | G7 station | — |
| `params.inner_width_hinge` | G2 | tol(G2) |
| `params.inner_top_z` | G3 | tol(G3) |
| `params.inner_bottom_z` | −G4 | tol(G4) |
| `params.lens_to_eye_pupil` | G5 + G8 − seal compression | √(tol(G5)² + tol(G8)² + tol(c)²) |
| `params.lens_to_eye_temporal` | G6 + G8 − seal compression | the same with G6 |
| `params.lens_to_eye_top` | G7 + G8 − seal compression | the same with G7 |

With the template tolerances, a depth's tol is √(0.5² + 2.0² + 2.0²) = 2.87 mm. That is why the ASSUMED depths in
`goggle_envelope.yaml` carry 2.9. The fit check uses the unfavourable end of every tolerance.

Run, from `arglasses/`:

```
python3 build/hifi/cad/hifi_frame.py --readings <your filled copy> --fit-only --out <private dir>
```

It writes `goggle_envelope_from_readings.json` and `fit_report.json` into the private folder. Both begin with DRYRUN.
It prints, for each axis (X side walls, Z+ roof, Z− floor, Y lens):

- the clearance;
- the part that binds;
- a verdict: INTERFERENCE (below 0), TIGHT (below the ASSUMED margin: 1.0 mm on the walls, 3.0 mm to the lens) or OK.

It also prints the internal part-against-part checks and GO or NO-GO. The exit status is 0 for GO, 1 for NO-GO and 2
for a refused input. To rerun later against the converted envelope, pass
`--envelope <private dir>/goggle_envelope_from_readings.json`.

`fit_report.json` also gives the minimum interior each sub-assembly needs: display only, display + driver board, and
all of design.md build step 2. Compare these with your readings to see which parts can stay inside the goggle.

## Where the results go

1. **The filled sheet stays outside the repository.** It is a raw reading sheet, not a reviewed record. Keep it with
   the photos.
2. **The fit report goes to the designer.** Report the verdict and the binding parts in the next cycle (STATE.md user
   decisions, B-53). A NO-GO is a design question. Never fix it by modifying the goggle.
3. **Measurement records come later, from a builder item.** STATE.md "Build status" must first record the goggle's
   delivery (order id and date). After that, a builder item may write records under `measurements/hifi/`, following
   the record form in `designs/README.md`: method FM-1, an instrument data record, `unit_id` from
   `measurements/hifi/units.yaml`, and one `backs:` site each:

   | Record | Backs |
   |---|---|
   | G2 | `data/eye-protection-integration.yaml#eyepro-uvex-stealth-otg-s3970hs.inner_width_hinge_mm` |
   | H, the direct calliper height | `.inner_lens_height_mm` |
   | G5 | `.inner_depth_mm` |

   Use the `#eyepro-uvex-stealth-otg-s3970hsf` record instead for that goggle. This procedure writes no record, and
   nothing under `build/` is ever a src.
4. **`goggle_envelope.yaml` changes only through a later builder item.** That item sets its status to `readings`
   after the records exist.
