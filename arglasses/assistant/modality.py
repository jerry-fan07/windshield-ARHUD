"""How an alert reaches the wearer: spoken, a short tone, or a silent glance cue on the display (backlog B-17).

    modality(alert, severity, speak_min_severity=3) -> "speech" | "tone" | "glance"

`severity` is the worst failure-mode severity of the step the alert is about (Procedure.max_severity(alert.step)).
The channel is read from alert.evidence["channel"]; assistant/sim/run.py run_once sets it to the channel of the
observation that produced the alert, "timer" for alerts from Engine.tick, and "gate" for verify-gate ASKs.

Tiers
  ALERT from a DETERMINISTIC channel on a step with severity >= speak_min_severity  -> "speech" (+ the display text)
  any other ALERT (a probabilistic channel, or a lower-severity step)                -> "glance"
  ASK ("I could not confirm X, please check")                                       -> "glance"
  timing CUE (time left on a timed step)                                            -> "tone", played once
  other CUEs (pre-cue: the expected item or value before the step)                  -> "glance"
A channel that is missing or not listed below counts as probabilistic, so it can never be spoken.

Channels
  deterministic  tool (connected instrument value), barcode (2D code decode), text (a label string or a display value
                 compared against the expected one after k-of-n frame confirmation), timer (the engine's own clock)
  probabilistic  step, step-fp (step recogniser), well (tip-over-well localisation), zone (aseptic-zone detector),
                 count, detail (VLM / detector checks), voice (speech recognition)

Basis. FAA AC 25.1322-1, Flightcrew Alerting, 12/13/2010, status Active
(https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25.1322-1.pdf, read 2026-12-04; page = PDF page).
The AC is written for transport-category flight decks and is "not, in itself, mandatory" (para 2c); using it for
head-worn glasses is an analogy.
  - Para 6 (p. 7): warning and caution elements "must provide timely attention-getting cues ... through at least two
    different senses (§ 25.1322(c)(2))"; advisory elements "are normally provided through a single sense".
    Para 6a(2) (p. 7): "Master visual alert, visual-alert information, and voice-alert information or unique alert
    tone" is a typical two-sense combination; para 6c (p. 8) allows "unique visual alert information presented in
    each pilot's primary field of view" in place of a master visual alert, and a see-through display is in the
    wearer's primary field of view. So 'speech' = voice + the display text = a warning/caution presentation.
  - Para 6e(1)-(2) (p. 8): advisories "should include visual information" placed "where the flightcrew is expected to
    periodically scan", need no two-sense alerting, and "a master visual or master aural alert is not typically
    used". So 'glance' = an advisory presentation on the display.
  - App. 2 para 2.c(3) (p. 26): "We do not recommend a master aural alert for advisories". Para 2.d(9) (p. 27): tones
    not tied to a warning or caution (the altitude alert is the AC's example) "should be limited in duration";
    para 2.e(2) (p. 27): an advisory tone "should be presented once and then be automatically cancelled". So 'tone'
    = the timer warning: short, once, then cancelled.
  - App. 2 para 3 (pp. 27-28): voice is used for time-critical warnings, with "a second attention-getting sensory
    cue, such as a visual cue" still required; its reasons include "Transferring workload from the visual to the
    auditory channel" (3b) and "Assuring awareness of an alert no matter where the pilot's eyes are pointed" (3e).
  - Para 5a (p. 5): "Conditions that do not require flightcrew awareness should not generate an alert." Para 7e
    (p. 9): frequent false or nuisance alerts raise workload and cut confidence: "the flightcrew may ignore a real
    alert when it is presented". Para 12a (p. 14): the system must "Prevent the presentation of an alert that is
    inappropriate or unnecessary." Para 5c(10) (p. 6): the applicant establishes how each condition's urgency level
    is classified; speak_min_severity is that classification step here.
  - Para 15 (pp. 17-18), alerts on head-up displays, the closest analogue to see-through glasses: alerts "should not
    adversely affect the flightcrew's use of the HUD by obstructing the flightcrew's outside view" (15b, p. 18), and a
    monochrome HUD must tell warning, caution and advisory apart by "shape, location, texture" and attention-getting
    properties "such as flashing, outline boxes, brightness, and size", not colour (15e, p. 18). A glance cue on a
    monochrome waveguide needs the same coding, outside the wearer's line of sight to the work.
  - research/procedural-error-detection-ai.md F6: with per-step error priors of 1-5 %, a vision check of
    specificity 0.95 has a precision (PPV) of only 0.14-0.46 (the F6 false-alarm table; derived from ASSUMED priors
    and an ASSUMED sensitivity of 0.8: data/procedural-error-detection-ai.yaml#stat-ppv-low-base-rate-alerts, tag
    ASSUMED), so "spoken interrupts need per-step specificity of about 99.5%. Vision-only checks ... cannot reach
    that. Use them for silent, glanceable cues" (that target rests on the 0.70 reliability crossover,
    #stat-wickens-dixon-reliability-crossover, tag UNVERIFIED, which may be overall percent correct rather than
    precision); and timing policy item 3: "Mid-step speech only for severity >= threshold and a deterministic
    channel". The tiering here rests on the AC paragraphs above, not on the 99.5% figure.

Divergence from the AC (recorded as its para 13b, p. 14, asks: "document any divergence from this AC, and provide
the rationale"). The AC sets the presentation from the urgency of the condition, not from how reliable the detector
is. Here a severity-3 condition seen only by a probabilistic vision channel is shown as a glance cue, not spoken.
Rationale: para 7e and para 12a plus the F6 base-rate arithmetic. A spoken alert that is wrong most of the time
trains the wearer to ignore the spoken ones that are right.

Known gap: the deterministic channels do not yet earn the speech tier in the simulator. At the procedures' (ASSUMED)
error base rates, sim_<tier>.json per_channel precision_at_base_rates (300 runs, seed 7, committed designs, cycle 1)
is text 0.446 / 0.338 and barcode 0.197 / 0.210 (LoFi / HiFi): wrong more often than right, against the 3-in-4 bar
that F6 uses. Every one of their false alarms is a NEIGHBOUR ITEM read from model.yaml assoc_err (0.03 per confirmed
read, ASSUMED); misreads contribute none. "Deterministic" here describes how a string or value is compared, not how
often it is attributed to the right item. The channel sets follow the B-17 spec; the speech tier for text and barcode
must be revisited when a measured association-error rate exists (the speech tier is justified only if it is about
an order of magnitude lower) or once a gate on channel precision is added (followups).

Aseptic-zone breach (decided explicitly). The zone detector is vision-only, so a breach ALERT is a glance cue even
though both WL-3 breach modes are severity 3 and commit at the end of their own step
(assistant/procedures/wl3_passage.yaml). No source was found that supports an exception: the AC's urgency logic
would call a severity-3 breach caution-like and want two senses (para 6, 6d(1) p. 8), so the glance tier is the
divergence above, not an exception the AC grants. Cost: the catch now depends on the wearer looking at the display
inside the cabinet. The headline simulator still assumes every ALERT is heeded. The `sensitivity` block of
sim_<tier>.json gives recall and before-commit with glance ALERTs heeded only as often as an ASK; its by_type.aseptic
row illustrates the cost under an ASSUMED glance heed rate equal to p_notice (model.yaml: "chance the person finds the
problem when asked to check", not a noticing rate for a head-locked glance cue; a sourced rate would replace it).
Speaking it instead would make every zone false trigger a spoken false alarm (per_channel.zone.fa_per_hour_clean_steps).
The AC-conformant middle option, not adopted this cycle, is a unique tone plus the visual cue (para 6a(2) p. 7; caution
elements as for warnings, para 6d(1) p. 8): two senses without speech, at the price of every zone false trigger becoming
a false tone (about 0.08/h LoFi and 0.01/h HiFi at cycle-1 rates, per_channel.zone.fa_per_hour_clean_steps).
"""
from __future__ import annotations

DETERMINISTIC = frozenset({"tool", "barcode", "text", "timer"})
PROBABILISTIC = frozenset({"step", "step-fp", "well", "zone", "count", "detail", "voice"})
TIERS = ("speech", "tone", "glance")
# Policy knob (AC 25.1322-1 para 5c(10): the applicant classifies urgency), not a physical constant. The simulator uses
# this one value for every design: a design-owned threshold could zero its own spoken false alarms by speaking nothing.
SPEAK_MIN_SEVERITY = 3


def channel_of(alert) -> str:
    return str((getattr(alert, "evidence", None) or {}).get("channel", ""))


def is_deterministic(channel: str) -> bool:
    return channel in DETERMINISTIC


def modality(alert, severity: int, speak_min_severity: int = SPEAK_MIN_SEVERITY) -> str:
    """'speech', 'tone' or 'glance' for one engine Alert (see the module docstring for the rules and sources)."""
    if alert.level == "ALERT":
        if is_deterministic(channel_of(alert)) and severity >= speak_min_severity:
            return "speech"
        return "glance"
    if alert.level == "CUE" and alert.type == "timing":
        return "tone"
    return "glance"  # ASK prompts and pre-cues
