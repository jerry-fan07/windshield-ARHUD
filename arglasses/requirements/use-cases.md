# Use cases

Eight scenarios define the work. For each one this file gives the setting, the errors worth catching, the evidence the
glasses can sense for each error, and the **commit point**: the action after which the error can no longer be undone
cheaply. An alert that arrives after the commit point is a record, not a catch. The simulator encodes these scenarios
(`assistant/procedures/*.yaml`), and the requirements in `requirements.yaml` are written against them.

Settings at a glance (values are ASSUMED until the domain research notes replace them):

| Setting | Illuminance | Background luminance behind the overlay | Noise | Working distance | PPE |
|---|---|---|---|---|---|
| Wet lab bench | 500–1,000 lx | white bench/paper 150–300 cd/m² | 50–65 dBA (hoods, BSC fan) | 30–50 cm | Z87.1 glasses, nitrile gloves, coat |
| Biosafety cabinet | 800–1,200 lx inside | stainless/white 200–350 cd/m², viewed through the sash glass | 60–67 dBA | 30–45 cm, through sash | as above, sometimes goggles |
| Hangar | 300–1,000 lx, task lights | painted skin, 50–300 cd/m²; task light glare spots | 75–95 dBA (GPU, rivet guns) | 30–80 cm, overhead and in wells | Z87.1, hearing protection, bump cap |
| Outdoor ramp, day | up to 100,000 lx | sunlit concrete 5,000–10,000 cd/m²; sky 5,000–10,000 cd/m² | 85–110 dBA near running APU/engines | 30–100 cm | Z87.1 (tinted allowed), hearing protection |

## Wet lab

### WL-1 qPCR plate setup (master mix and a 96-well plate)

Steps: thaw and vortex reagents → build the master mix (water, buffer/mix, primers F and R, probe) for N+10% reactions →
dispense the mix to the wells per the plate map → add template per sample, no-template controls (NTC) get water → seal →
spin → load the instrument.

| Error | Evidence the glasses can sense | Commit point | Catch by |
|---|---|---|---|
| Wrong primer/probe tube picked | tube label OCR or 2D barcode at 30–40 cm; lid colour | aspirate from the tube | before the dispense into the mix |
| Component omitted from the master mix | step tracker: no "aspirate from X" event before "mix" | the mix is split into wells | before the first well dispense |
| Pipette volume set wrong (e.g. 20 µL vs 2.0 µL) | OCR of the pipette volume window (digits ≈ 3–4 mm high at 30 cm), or a connected pipette | aspirate | at aspirate, from the volume window |
| Wrong well, skipped well or double-loaded well | plate pose + tip position over the plate (≈ 9 mm well pitch); or a light-guide/plate-map tick-off by voice | the next well, then the seal | before the seal |
| Template added to an NTC well | plate pose + tip over well + current sample identity | the seal | before the seal |
| Tip not changed between samples | tip-eject event missing between two sample aspirates (sound or hand pose) | next aspirate | before the next aspirate |
| Lot numbers not recorded | label OCR of reagent lot fields | end of run | at the end, as a record gap |

### WL-2 Serial dilution for a standard curve

A 1:10 series over 6 tubes, with mixing by pipetting up and down 10 times at each step.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Mixing skipped or short | hand/pipette plunger oscillation count | the transfer to the next tube | before the transfer |
| Tip reused across the series | tip-eject event missing | next aspirate | before it |
| Wrong transfer volume | pipette window OCR | aspirate | at aspirate |
| Tubes out of order | tube labels/positions in the rack | transfer | before transfer |
| Calculation error in the plan | arithmetic check of the dilution plan against the protocol | plan accepted | before the first step |

### WL-3 Cell passaging in a biosafety cabinet

Aspirate the medium → wash with PBS → trypsin 3–5 min at 37 °C → neutralise → count → seed new flasks → label.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Wrong medium or reagent bottle | bottle label OCR through the sash | add to the flask | before the add |
| Trypsin over-time | timer started on the trypsin step | 5 min elapsed | at 4 min, as a warning |
| Aseptic break (open vessel outside the cabinet, hand leaves and re-enters without a spray) | hand and vessel positions relative to the sash plane | — (immediate) | immediately |
| Cell-count arithmetic error | spoken counts → recomputed seeding volume | seeding | before seeding |
| Flask unlabelled or mislabelled | label OCR at the end of the step | leaving the cabinet | before leaving |

### WL-4 Buffer preparation

Weigh solids → dissolve → adjust pH → bring to volume → filter → label.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Wrong chemical (look-alike names, e.g. sodium phosphate mono- vs dibasic) | bottle label OCR | the solid goes into the vessel | before it |
| Wrong mass | balance display OCR, or the balance's serial/USB output | the solid goes into the vessel | before it |
| Unit or concentration error in the calculation | recompute from the recipe | weighing | before weighing |
| pH not checked after adjustment | pH meter reading not observed | bring to volume | before it |

## Aircraft maintenance

### AM-1 Main wheel and brake assembly change (regional or GA aircraft)

Jack → remove the wheel → inspect the brake → install the wheel → torque the axle nut per the AMM (seat torque, back off,
final torque) → install the locking bolt or cotter pin → stow the tools → lower → inspect.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Axle nut torque wrong or the sequence skipped | Bluetooth torque wrench reading; or wrench dial OCR; plus the step order | the lock is installed | before the lock |
| Cotter pin or locking device omitted | object detection of the pin at the nut; step tracker | the aircraft is lowered | before it is lowered |
| Tool left in the wheel well | tool count in versus out (tool-control tags, or a camera sweep of the tray) | the aircraft is released | before release |
| Wrong part (brake assembly P/N) | part placard OCR / data plate | installation | before installation |

### AM-2 Access panel close-up

Count the fasteners → check the fastener type and length → FOD check → close → torque → stamp.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Wrong-length or wrong-diameter fasteners (the BA5390 pattern) | fastener head marking/size vs the illustrated parts catalogue; length gauge prompt | the fastener is installed | before install |
| Missing fasteners | count of installed versus holes | the panel is signed off | before sign-off |
| FOD/tool inside the bay | camera sweep of the open bay plus the tool count | the panel is closed | before close |

### AM-3 Engine oil and filter service

Drain → replace the filter (remove the old gasket) → refill with the specified oil type and quantity → install the cap →
safety wire → leak check run.

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Old filter gasket left on (double gasket) | camera view of the filter mount before the new filter goes on | the new filter is installed | before install |
| Wrong oil type | can label OCR | pouring | before pouring |
| Oil cap not installed or not locked | cap state at the end of the step; step tracker | cowl closed | before cowl close |
| Safety wire missing or wrong direction | close-up of the wire (hard: fine detail) | cowl closed | before cowl close |

### AM-4 Flight-control cable tension and rigging

Set the controls to neutral → measure the tension with a tensiometer at the reference temperature → adjust the turnbuckles →
check the travel → safety the turnbuckles → independent inspection (RII).

| Error | Evidence | Commit point | Catch by |
|---|---|---|---|
| Tension out of the table range for the measured temperature | tensiometer reading (voice or OCR) + thermometer → table lookup | safety wiring | before safetying |
| A turnbuckle not safetied | count of the safetied turnbuckles | the RII is requested | before the request |
| Steps skipped without authorization (Air Midwest 5481 pattern: the mechanic skipped nine applicable rigging steps, several with the quality assurance inspector's concurrence, though neither was authorized to skip a step of the maintenance manual; NTSB AAR-04/01 pp. 22-23 and p. 100, https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf#page=34 and #page=112; `data/requirement-sources.yaml#reqsrc-ntsb-aar-04-01-skipped-steps`) | step tracker: every manual step seen done, or marked skipped against a recorded deviation approval | the RII and return to service | before the RII request, so the skip list reaches the inspector |
| Travel not checked | step tracker | the RII is requested | before the request |

A skip with no recorded approval is reported with its evidence; the assistant never approves a deviation (NTSB p. 100:
deviations are decided by managers and engineers under the carrier's maintenance manual). Task state lost at a shift
handover is a separate pattern (Continental Express 2574, `research/aviation-mx-domain.md` F3); the step tracker
persists across sessions for it.

What the assistant never does: sign off, close an RII, or tell a person a step is airworthy. It reports what it saw and
what it did not see, with evidence frames, and it leaves the decision to the certificated person.

## What "proactive" means here

1. **Pre-cue before risky steps.** Before a step with a known error mode (pick a tube, set a volume, install a
   lock), the glasses show the expected item or value without being asked.
2. **Check at the commit point.** Before the irreversible action, the evidence must agree with the procedure. If it does
   not, the alert escalates from a glanceable icon to a tone to a spoken message.
3. **Silence is the default.** An alert costs attention. The policy trades recall against false alarms per hour, and
   the scorecard tracks both.
4. **Every alert has evidence.** The frame, the reading and the expected value are saved, so the person can dismiss a
   false alarm in one word and the record stays honest.
