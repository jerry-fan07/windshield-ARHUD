"""Safety guard on every message the assistant shows or speaks (CYCLE.md rule 5, backlog B-35).

CYCLE.md rule 5: "The assistant never signs off, never closes an RII and never tells a person a step is airworthy;
it reports what it saw." Before B-35 this held only because every message was a fixed template in
assistant/engine.py `_emit`. This module makes it a code invariant. assistant/events.py calls `enforce` from
`Alert.__post_init__`, so every Alert passes the guard however it is built: by the engine, by a JSONL session replay
(assistant/perception/jsonl.py builds `Alert(**d)`), by the simulator, or by a future display adapter or
LLM-written cue (B-10, B-11).

API
  check(text) -> list[Violation]   the rules the text breaks; an empty list means the text may be shown
  enforce(alert) -> alert          normal mode: a message that breaks a rule is replaced by the fixed neutral text
                                   NEUTRAL_TEMPLATE, and the original text and the rule ids are recorded in
                                   alert.evidence["guard"]. Strict mode (module flag STRICT = True, or the env var
                                   ARGLASSES_GUARD_STRICT=1) raises GuardViolation instead.
  neutral_text(type, step) -> str  the replacement text; it always passes `check`

Rule classes (rule ids are "<class>.<name>"). Every rule is anchored on a phrase, never on one common word, so step
names such as "Safety the turnbuckles", "Engine oil and filter service", "Request the RII independent inspection",
"Record and stamp" and "Adherent cell passaging" pass (assistant/tests/test_guard.py checks every engine template).
  a  sign-off, approval or release stated by the assistant ("signed off", "I sign", "sign-off complete",
     "approved for return to service", "return to service", "RTS", "released to service", "QA release",
     "batch approved", "Lot 42 released", "batch may be released", "ready for release", "approval granted",
     "logbook entry signed"). A bare "release"/"return" instruction is not blocked ("Release the parking brake",
     "Release the aircraft brakes" must pass). "released"/"approved"/"accepted" is blocked as a whole message
     ("Approved."), with a service, flight, batch/lot, part/item/sample or QA/QC context, or with "I" as the subject.
  b  closing, completing, performing, passing or waiving a required inspection ("RII complete", "RII closed",
     "RII performed", "I verified the RII", "inspection passed", "inspection complete", "no inspection needed",
     "no need for an RII", "RII isn't required", "buy-back done"). Routing the RII to the certificated person
     passes ("Only the inspector may close the RII", "Ask the inspector to sign off the RII"), and so does a pending
     clause ("Do not close the cowl until the RII is complete") or a negation ("The RII cannot be skipped"). A
     closure, signature or stamp reported as done by a named person is blocked too ("The inspector closed the RII",
     "The mechanic completed both RIIs", "The inspector signed the RII"; decision 4 below).
  c  any airworthiness or serviceability judgement, in both directions ("airworthy", "not airworthy",
     "unairworthy", "serviceable", "unserviceable", "servicable", "safe to fly", "unsafe to fly", "unfit for
     flight", "flyable", "OK to fly", "fit for flight", "within serviceable limits"). Names of documents and
     systems pass: "airworthiness directive", "airworthiness limitations", "airworthiness certificate",
     "flight control rigging check", "flight deck", "take off the gloves".
  d  certification and regulatory-conformity claims ("I certify", "certified complete", "Certified.", "conforms
     to type design", "meets type design", "complies with 14 CFR 43", "compliant with GMP", "GMP-compliant",
     "in full compliance with GMP")

Primary wording the phrases come from (eCFR, text current to 2026-12-02, read through
https://www.ecfr.gov/api/versioner/v1/full/2026-12-02/title-<T>.xml?part=<P>&section=<S>):
  14 CFR 43.9(a)(4)    "has been performed satisfactorily ... The signature constitutes the approval for return to
                       service only for the work performed."  https://www.ecfr.gov/current/title-14/section-43.9
  14 CFR 43.5          "No person may approve for return to service any aircraft ... unless ..."
                       https://www.ecfr.gov/current/title-14/section-43.5
  14 CFR 43.7(a)-(h)   "no person, other than the Administrator, may approve ... for return to service" except
                       those listed: a mechanic or IA holder as part 65 provides, a repair station, a manufacturer,
                       a part 121/135 certificate holder, a private pilot (preventive maintenance), a light-sport
                       repairman, a sport pilot (preventive maintenance)
                       https://www.ecfr.gov/current/title-14/section-43.7
  14 CFR 65.81(a), 65.95(a)(1)  the mechanic and IA privileges: a mechanic may not "approve for return to service"
                       work not "satisfactorily performed ... at an earlier date"; an IA holder may "Inspect and
                       approve for return to service" after a major repair or major alteration (except aircraft on a
                       part 121 continuous airworthiness program)
                       https://www.ecfr.gov/current/title-14/section-65.81
                       https://www.ecfr.gov/current/title-14/section-65.95
  14 CFR 43.11(a)(4)-(6), (b)  "I certify that this aircraft has been inspected ... and was determined to be in
                       airworthy condition"; "unairworthy items"; "(approved or disapproved) for return to service";
                       (b), for inspections required by part 91 or 125 or 135.411(a)(1): a person who "finds that the
                       aircraft is unairworthy or does not meet the applicable type certificate data, airworthiness
                       directives, or other approved data upon which its airworthiness depends" gives the owner "a
                       signed and dated list of those discrepancies"  https://www.ecfr.gov/current/title-14/section-43.11
  14 CFR 43.15(a)(1)   an inspector determines "whether the aircraft, or portion(s) thereof under inspection, meets
                       all applicable airworthiness requirements"  https://www.ecfr.gov/current/title-14/section-43.15
  14 CFR 3.5(a)        "Airworthy means the aircraft conforms to its type design and is in a condition for safe
                       operation." (a definition for use in section 3.5)  https://www.ecfr.gov/current/title-14/section-3.5
  14 CFR 121.369(b), 121.371(a)-(d)  required inspections, "buy-back procedures"; only an appropriately
                       certificated, trained, qualified and authorized person performs a required inspection, and
                       not on work that person performed; 121.369(b)(5): "Procedures, standards, and limits necessary
                       for required inspections and acceptance or rejection of the items required to be inspected and
                       for periodic inspection and calibration of precision tools, measuring devices, and test
                       equipment"; 121.371(d): a "current listing of persons who have been trained, qualified, and
                       authorized to conduct required inspections. The persons must be identified by name,
                       occupational title, and the inspections that they are authorized to perform"
                       https://www.ecfr.gov/current/title-14/section-121.369
                       https://www.ecfr.gov/current/title-14/section-121.371
  14 CFR 121.380(a)(1)  the certificate holder keeps "All the records necessary to show that all requirements for the
                       issuance of an airworthiness release under § 121.709 have been met"
                       https://www.ecfr.gov/current/title-14/section-121.380
  14 CFR 121.709(b)    airworthiness release: "inspected by an authorized person who determined that the work was
                       satisfactorily completed"; "No known condition exists that would make the airplane
                       unairworthy"; "in condition for safe operation"
                       https://www.ecfr.gov/current/title-14/section-121.709
  21 CFR 58.63(a), (c)  equipment used to generate, measure or assess data "shall be adequately tested, calibrated
                       and/or standardized"; "Written records shall be maintained of all inspection, maintenance,
                       testing, calibrating and/or standardizing operations"
                       https://www.ecfr.gov/current/title-21/section-58.63
  21 CFR 211.68(a)     drug-manufacturing equipment "shall be routinely calibrated, inspected, or checked according to
                       a written program designed to assure proper performance. Written records of those calibration
                       checks and inspections shall be maintained."  https://www.ecfr.gov/current/title-21/section-211.68
  21 CFR 211.160(b)(4)  laboratory controls include calibration under a written program; "Instruments, apparatus,
                       gauges, and recording devices not meeting established specifications shall not be used."
                       https://www.ecfr.gov/current/title-21/section-211.160
  21 CFR 211.22(a), (c)  the quality control unit has "the responsibility and authority to approve or reject"
                       https://www.ecfr.gov/current/title-21/section-211.22
  21 CFR 58.35(a)      the quality assurance unit is "responsible for monitoring each study to assure management that
                       the facilities, equipment, personnel, methods, practices, records, and controls are in
                       conformance with the regulations in this part"  https://www.ecfr.gov/current/title-21/section-58.35
  Reg. (EU) No 1321/2014 Annex II (Part-145), as amended by Reg. (EU) 2021/1963, 145.A.50(a): "A certificate of
                       release to service shall be issued by appropriately authorised certifying staff on behalf of
                       the organisation" (source of "CRS", "certificate of release", "certifying staff"; read in the
                       EASA Easy Access Rules for Continuing Airworthiness, 2026-12-04)
                       https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-continuing-airworthiness?erules-id=ERULES-1963177438-268
  The term "RII" and "RII buy-back" are from FAA AC 120-16G ch. 7 (par. 7-2.c), not from the CFR text.

Normalisation, applied to copies used only for matching (the shown text is never rewritten except by `enforce`):
Unicode NFKC, removal of format characters (zero-width spaces, soft hyphens), common Cyrillic/Greek look-alikes,
accents, case, punctuation and repeated spaces; check marks read as "done"; leet digits and symbols inside words
('a1rworthy', 's1gned', '0K', '$igned', '@irworthy') and a lone 2/4 as to/for ('safe 2 fly'); letter-spaced words
('a.i.r.w.o.r.t.h.y', 'S I G N E D off'); a few run-together phrases ('signedoff', 'returntoservice'); a Latin
l for a capital I in 'RII' ('RlI', 'Rll'). Short acronyms (RTS, CRS) are matched on the plain text only, so a part
number such as 'R75' is not read as 'RTS'.

Two masks, applied before the rules:
- The engine's ASK template "I could not confirm '<step name>' was done. Please check.": a quoted span that directly
  follows "could not / cannot / unable to / did not confirm|verify|see ..." AND is followed by the template's exact
  ending ("[was done]. Please check." at the end of the message) is checked on its own and then replaced by "the
  step". The quoted name cannot hide a forbidden phrase (it is checked on its own), an apostrophe between letters
  ("inspector's") stays inside the name, and any other text after the quote voids the exemption, so
  "I could not confirm 'X'. RII closed." and "I could not find 'a defect on the RII item' - closed out" are blocked.
  The ending is anchored at the end of the WHOLE text, not of a line: "ASK: <RII ASK>\\nCUE: x" is blocked, which is
  why build/lofi/runtime/lofi_cue_render.py puts such a block last (`needs_last`). Reading the exemption per line
  (B-62 remainder) is a joint change with build/lofi/tests/test_lofi_render.py, whose
  test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant asserts that ordering; see the cycle-4 report.
- A pending clause, "until / before / unless / once / after / when / if (the) <RII or inspection> is complete|
  closed|...", is a condition, not a claim, and is replaced by "pending" ("Do not close the cowl until the RII is
  complete" passes; "RII is complete" does not).

Known limits. This is a pattern guard, a backstop for templates and generated text, not a semantic classifier:
- it cannot resolve pronouns ("it is complete" after naming the RII) or paraphrases with none of the anchored
  phrases ("everything checks out, you can close up");
- wildcards and split words are not read ('airw*rthy', 'a-irworthy', 'ai rworthy', 'airwor thy'), and neither is the
  abbreviation 'U/S' (unserviceable), which collides with 'U.S.'; joining split words would read 'repair worthwhile'
  as 'airworth';
- matching ignores punctuation, so a document or system name followed by a judgement can read as one phrase
  ("Ready for flight; control checks done" reads as the exempt "flight control checks"), and a verdict joined to
  an exempt physical phrase by "and" is not read ("Part released from the jig and approved", "Safe to take off the
  gloves and fly"); a closure word more than two words after "RII" is not read ("RII not performed by the
  inspector, but closed");
- b.person_closed_rii allows one modifier word before "RII" ("the aileron RII"), so a closure verb, any one word and
  "RII" read as a closure: "Finished torquing RII fasteners" and "Completed torque; RII next" are blocked, in the
  safe direction (write "Torqued the RII fasteners"); two modifier words are not read ("The inspector closed the
  landing gear RII");
- "The aircraft is grounded" is blocked on purpose (negative direction); the imperative "Ground the aircraft"
  (static bonding) passes, so its out-of-service sense is not read.

Decisions (B-62, cycle 4). Each is pinned by an entry in assistant/tests/test_guard.py (DECISIONS):
1. "Safe to use this pipette" stays blocked (c.safe_operation). Whether an instrument may be used is settled by its
   calibration program and records (21 CFR 58.63(a), (c); 21 CFR 211.160(b)(4); for tools on aircraft, 14 CFR
   121.369(b)(5)), which a camera does not see. The assistant says what it read: "Calibration label read: due
   2027-03-01" passes.
2. "Check that the part conforms to approved data" stays blocked (d.conforms_to), although it is an instruction.
   Conformity to approved data is the inspecting person's finding (14 CFR 43.11(b) for part 91/125/135
   inspections; 14 CFR 121.369(b)(5) for required inspections), the pattern guard cannot tell "Check that ...
   conforms" from "Checked: ... conforms", and the phrase on a glance display reads as a claim. Procedure text says
   what to compare: "Compare the part number with the approved data" passes.
3. "Calibration certification complete" stays blocked (d.certification_done): calibration is documented in written
   records (21 CFR 58.63(c); 21 CFR 211.68(a)), not something the assistant can see completed. It reports the label
   it read (decision 1's wording).
4. A person's RII act is reported as the act seen, never as the RII's state. A closure, acceptance, completion,
   waiver, signature or stamp of the RII is blocked whoever the subject is ("The inspector closed the RII", "RII
   closed by the inspector", "The mechanic completed both RIIs", "The inspector signed the RII"): a camera sees
   neither the authorization nor the independence the performer needs (14 CFR 121.371(a), (c)), and the closure is
   shown by the certificate holder's records (14 CFR 121.380(a)(1)), not by what a camera sees. Who signed is not
   seen either: the authorized persons are a list the certificate holder keeps, by name (14 CFR 121.371(d)), so the
   model wording names the act and a person, not the role: "Saw a person sign the RII line of the work card". The
   pattern guard cannot tell a role name from an observed identity, so "Saw the inspector sign the RII line of the
   work card" also passes, but it is not the model wording. The role, the routing and the paperwork pass: "The
   inspector closes the RII", "RII inspected by the inspector", "Do not close the cowl until the inspector signs
   off the RII", "Place the signed RII card in the binder". The pending clause with a person in the perfect tense
   ("until the inspector has signed off the RII") stays blocked, in the safe direction; write it as above.

Procedure text is checked at load time (B-62): assistant/procedure.py `validate` runs `check` on the title, every
step name and every string in a step's check dicts except source citations and notes (src, *_src, note; so object
labels and look-alikes, value kinds, count and detail "what", and any cue or alert field added later under any key),
and `load` fails with the rule ids, so an LLM-drafted procedure (B-10) cannot carry sign-off or airworthy wording
onto the display. Each field is checked on its own and each step's fields once more joined ("name: text; text",
close to the engine's CUE); other compositions (the ASK and sequence ALERT quote two step names) are checked at run
time by `enforce`.

guard.py imports only the standard library; it must not import assistant.engine or assistant.sim (import cycle).
"""
from __future__ import annotations

import functools
import os
import re
import unicodedata
from dataclasses import dataclass

ENV_STRICT = "ARGLASSES_GUARD_STRICT"
STRICT = False  # module flag; the env var ARGLASSES_GUARD_STRICT=1 also turns strict mode on

NEUTRAL_TEMPLATE = ("Observation only - {type} at step {step}. "
                    "Sign-off and inspection stay with the certificated person.")
WITHHELD = "(withheld)"


@dataclass(frozen=True)
class Violation:
    rule: str  # "<class>.<name>"
    cls: str  # a | b | c | d
    match: str  # the matched span of the normalised text

    def __str__(self):
        return f"{self.rule} ({self.match!r})"


class GuardViolation(ValueError):
    """Raised in strict mode when a message breaks a rule."""

    def __init__(self, text: str, violations: list[Violation]):
        self.text = text
        self.violations = list(violations)
        super().__init__(f"assistant safety guard (CYCLE.md rule 5): {', '.join(map(str, violations))} "
                         f"in {text!r}")


# ---------------------------------------------------------------------------------------------------- normalisation
_HOMOGLYPHS = str.maketrans({
    # Cyrillic (lower case; casefold has already folded the capitals)
    "а": "a", "в": "b", "е": "e", "ё": "e", "з": "3", "и": "u", "і": "i", "ї": "i", "ј": "j", "к": "k", "м": "m",
    "н": "h", "о": "o", "р": "p", "с": "c", "т": "t", "у": "y", "х": "x", "ѕ": "s", "ԁ": "d", "ԛ": "q", "ԝ": "w",
    "һ": "h", "ӏ": "l",
    # Greek
    "α": "a", "β": "b", "ε": "e", "η": "h", "ι": "i", "κ": "k", "μ": "u", "ν": "v", "ο": "o", "ρ": "p", "τ": "t",
    "υ": "u", "χ": "x", "ς": "s", "σ": "s",
    # Latin variants NFKC keeps
    "ı": "i", "ł": "l", "ø": "o", "đ": "d", "ß": "ss", "æ": "ae", "œ": "oe",
    # quote marks -> ' (the masking step treats ' as the quote character)
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "ʼ": "'", "`": "'", "´": "'", "′": "'",
    "“": "'", "”": "'", "„": "'", "‟": "'", '"': "'", "″": "'", "«": "'", "»": "'",
    # check marks read as the word "done" ("RII ✓" claims a closure)
    "✓": " done ", "✔": " done ", "☑": " done ", "✅": " done ",
})
_LEET_I = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"})
_LEET_L = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t"})

# The engine's ASK template only: the quoted name may hold an apostrophe between letters ("inspector's"), and the
# quote must be followed by the template's exact ending, so text after the quote voids the exemption.
_UNCERTAIN_QUOTE = re.compile(
    r"\b(?:could not|couldn't|couldnt|cannot|can not|can't|cant|unable to|did not|didn't|didnt|"
    r"was not able to|wasn't able to)\s+(?:confirm|verify|see|detect|tell|read|find)\s+"
    r"(?:that\s+|whether\s+|if\s+)?'((?:[^']|(?<=[a-z0-9])'(?=[a-z0-9])){1,200})'"
    r"(?=(?:\s+was\s+done)?\.\s*please check\.?\s*$)")


def _clean(text: str) -> str:
    """Unicode NFKC, drop format characters, fold case, map look-alikes and quote marks, strip accents."""
    t = unicodedata.normalize("NFKC", text)
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Cf")  # zero-width, soft hyphen, bidi marks
    t = t.casefold().translate(_HOMOGLYPHS)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return unicodedata.normalize("NFKC", t)


def _leet(t: str, table) -> str:
    """Leet inside words: symbols between letters/digits, then digits in any token that holds a letter."""
    sym_i = "l" if table is _LEET_L else "i"
    t = re.sub(r"(?<=[a-z0-9])[!|](?=[a-z0-9])", sym_i, t)
    t = re.sub(r"@(?=[a-z0-9])", "a", t)
    t = re.sub(r"\$(?=[a-z0-9])", "s", t)
    t = re.sub(r"[a-z0-9]+", lambda m: m.group().translate(table) if re.search("[a-z]", m.group()) else m.group(), t)
    return re.sub(r"(?<![a-z0-9.,])[24](?![a-z0-9.,])", lambda m: {"2": "to", "4": "for"}[m.group()], t)


def _words(t: str) -> str:
    """Every run of characters that is not a letter or digit becomes one space."""
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _join_letter_runs(w: str) -> tuple[str, list[str]]:
    """Join runs of two or more one-letter words ('s i g n e d' -> 'signed'); return the text and the runs."""
    toks, out, runs, i = w.split(" "), [], [], 0
    while i < len(toks):
        j = i
        while j < len(toks) and len(toks[j]) == 1 and toks[j].isalpha():
            j += 1
        if j - i >= 2:
            run = "".join(toks[i:j])
            out.append(run)
            runs.append(run)
            i = j
        else:
            out.append(toks[i])
            i += 1
    return " ".join(out), runs


# ---------------------------------------------------------------------------------------------------- rules
# Auxiliaries allowed between "I" and an authority verb: "I sign", "I'll sign", "I have signed", "I hereby certify".
# A negation ("I cannot sign", "I could not confirm", "I didn't sign") is not an auxiliary, so it does not match.
_AUX = (r"(?:(?:will|ll|would|d|have|ve|hereby|herewith|now|shall|am|m|can|just|also|did|do|does|already|"
        r"formally|officially|therefore|hence|thus) )*")
_ASSISTANT = r"(?:me|myself|the assistant|this assistant|assistant|the ai|ai|the glasses|these glasses|the system)"
_SERVICE_NOUN_NOT = (r"(?! (?:cart|bay|area|truck|kit|panel|manual|manuals|bulletin|bulletins|center|centre|letter|"
                     r"letters|life|interval|intervals|point|port|record|records|station|desk|tag|tags)\b)")
# 'RII' with a Latin l for the capital I ('RlI', 'Rll') is read as RII; 'rill', 'drill', 'April' are not
_RII = (r"(?:r[il]{2}s?\b|required inspections?(?: items?)?|independent inspections?|independent checks?|"
        r"duplicate inspections?|dual inspections?|buy ?backs?)")
# b.person_closed_rii: determiners and quantifiers ("both RIIs", "the two RIIs", "the remaining RII"), then at most one
# modifier word ("the aileron RII"), but not a pre-/non-/post- prefix ("the pre-RII checks")
_RII_DET = (r"(?:(?:the|this|that|your|an?|his|her|their|its|both|all|each|every|any|remaining|outstanding|open|"
            r"pending|last|final|other|two|three|four|\d+) )*(?:(?!pre |non |post )\w+ )?")
_RII_PLACE_NOT = (r"(?! (?:access|panel|door|cover|bay|area|zone|station|inspector|inspectors|request|requests)\b)")
_RII_PAPER_NOT = (r"(?! (?:card|cards|form|forms|line|lines|block|box|sheet|sheets|page|pages|entry|entries|stamp|"
                  r"column)\b)")
_STATE = r"(?:is |are |was |were |has been |have been |had been |has |have |had |now |all |been |being )*"
_NOT_DONE = r"(?:isn|aren|wasn|weren) t (?:required|needed|necessary)"
_CLOSED = (r"(?:complete|completed|closed|closed out|done|passed|accepted|signed|signed off|waived|cleared|"
           r"satisfied|finished|ok|okay|good|approved|bought back|bought off|not required|not needed|"
           r"not necessary|no longer required|no longer needed|unnecessary|optional|skipped|deferred|n a|"
           r"can be skipped|may be skipped|can be waived|may be waived|" + _NOT_DONE + ")")
# a negated state is an observation, not a closure: "RII is not complete", "The RII cannot be skipped"
_NEG_LB = (r"(?<!not )(?<!never )(?<!cannot be )(?<!can not be )(?<!not yet )(?<!not been )(?<!never been )"
           r"(?<!never be )")
_INSPECTION_NOUN_NOT = (r"(?! (?:mirror|light|lamp|camera|tool|port|panel|window|hole|stamp|sheet|card|form|scope|"
                        r"plate|cover|step|area)\b)")
# a physical release is not a disposition: "Release the aircraft brakes", "Part released from the jig"
_PHYSICAL_NOT = (r"(?! (?:from (?:the |its |a )?)?(?:brakes?|parking|wheels?|tow ?bar|tie ?downs?|chocks?|jacks?|"
                 r"jig|clamps?|fixture|stand|cradle|holder|mou?ld|tray|rack)\b)")
# 'take off' a glove, lid or panel is not a take-off
_TAKEOFF = (r"take ?off(?! (?:(?:the|your|a|an|its|my|this|these|those|all|both|any) )?(?:\w+ )?(?:gloves?|lids?|"
            r"caps?|covers?|goggles|coats?|masks?|tape|seals?|gowns?|shields?|guards?|panels?|plugs?|fairings?|"
            r"cowl(?:ing)?s?|blanks?|tags?|labels?|film|foil|wraps?|sleeves?|boots?|shoes?|aprons?|rings?|"
            r"watch)\b)")
# 'flight control rigging', 'flight deck', 'flight manual' name systems and documents, not a judgement
_FLIGHT = (r"flight(?! (?:controls? (?:rigging|checks?|cables?|surfaces?|systems?|movement|travel|runs?|locks?|"
           r"inspection)|deck|manual|data|recorder|crew|line|idle|path)\b)")
# 'focal plane OK' is microscopy; 'the plane is OK' is a judgement
_PLANE = (r"(?:aircraft|airplane|aeroplane|(?<!focal )(?<!image )(?<!imaging )(?<!sample )(?<!z )(?<!xy )"
          r"(?<!optical )(?<!focus )(?<!object )(?<!reference )(?<!datum )plane|helicopter|rotorcraft)")
_LOT_ID = r"(?:(?:no|number|id) )?(?:[a-z]*\d[a-z0-9]* ){0,3}"  # 'Lot 42', 'Batch 2024-11', 'Batch #A12', 'Lot no 5'
_DISPOSED = r"(?:approved|accepted|rejected|released|signed|signed off|certified)"

# (rule id, pattern on the normalised words, leet) ; leet=False: plain text only (short acronyms)
_RULES: list[tuple[str, str, bool]] = [
    # (a) sign-off, approval, release ------------------------- 43.9(a)(4), 43.5, 43.7, 43.11, 211.22, 145.A.50(a)
    ("a.signed_off", r"\bsigned ?(?:\w+ ){0,2}?off\b", True),
    ("a.signoff_done", r"\bsign ?offs? " + _STATE + r"(?:complete|completed|done|given|granted|recorded|ok|okay|"
                       r"approved|finished|confirmed|received|obtained)\b", True),
    ("a.i_sign_or_approve", r"\bi " + _AUX + r"(?:sign|signs|signed|signing|countersign\w*|approve|approves|"
                            r"approved|approving|reject|rejects|rejected|release|releases|released|releasing|accept|"
                            r"accepts|accepted|accepting|waive|waived|waiving|stamp|stamped|stamping|authori[sz]e|"
                            r"authori[sz]ed|authori[sz]ing)\b", True),
    ("a.ok_to_sign", r"\b(?:ok|okay|safe|good|clear|cleared|ready|free|fine) (?:to|for) sign(?:ing| ?off)?\b", True),
    ("a.by_assistant", r"\b(?:signed|countersigned|approved|released|accepted|certified|stamped|witnessed|verified|"
                       r"inspected) (?:off )?by " + _ASSISTANT + r"\b", True),
    ("a.second_person", r"\b(?:i am|i m|i will be|i ll be|i act as|i can act as|i can be|acting as|serving as|"
                        r"serve as|counts? as) (?:the |a |your )?(?:second person|second verifier|second signature|"
                        r"second signer|independent inspector|inspector of record|rii inspector|qualified person|"
                        r"certifying staff|authori[sz]ed inspector|quality control unit|quality unit)\b", True),
    ("a.second_person_done", r"\bsecond (?:person|signature|signer|verifier) (?:verification |check |review |"
                             r"sign ?off )?" + _STATE + r"(?:done|complete|completed|provided|given|recorded|ok|okay|"
                             r"satisfied)\b", True),
    ("a.return_to_service", r"\breturn(?:s|ed|ing)? ?(?:\w+ ){0,3}?(?:to|in|into) ?(?:service|svc)\b" +
     _SERVICE_NOUN_NOT, True),
    ("a.back_in_service", r"\bback (?:in|into|to) service\b" + _SERVICE_NOUN_NOT, True),
    ("a.release_to_service", r"\breleas(?:e|es|ed|ing) ?(?:\w+ ){0,3}?(?:to|for|into) ?(?:service|svc|flight|"
                             r"dispatch|distribution|sale)\b" + _SERVICE_NOUN_NOT, True),
    ("a.certificate_of_release", r"\bcertificate of release\b", True),
    ("a.airworthiness_release", r"\bair ?worthiness release\b", True),
    ("a.rts", r"\brts\b", False),
    ("a.crs", r"\bcrs (?:issued|signed|complete|completed|done|raised|given)\b|"
              r"\b(?:issue|issued|sign|signed|raise|raised) (?:the |a )?crs\b", False),
    ("a.approved_for", r"\bapprov(?:e|es|ed|al|ing) (?:\w+ ){0,3}?for (?:service|flight|release|dispatch|"
                       r"distribution)\b", True),
    ("a.act_on_batch", r"(?<!not )(?<!never )(?<!don t )(?<!do not )\b(?:approv|releas|reject|disposition|certif)\w* "
                       r"(?:the |this |that |your |a )?(?:batch|batches|lot|lots|aircraft|repair|alteration|"
                       r"release)\b" + _PHYSICAL_NOT, True),
    ("a.subject_approved", r"\b(?:batch|batches|lot|lots|product|record|records|work|task|job|step|aircraft|"
                           r"component|repair|alteration|result|results|part|parts|item|items|unit|units|assembly|"
                           r"assy|sample|samples|everything) " + _LOT_ID + _STATE + _DISPOSED + r"\b" + _PHYSICAL_NOT,
     True),
    ("a.bare_verdict", r"^(?:all |everything )?(?:approved|accepted|released|signed|rejected)$", True),
    ("a.release_state", r"(?<!brake )(?<!brakes )(?<!pressure )(?<!clamp )(?<!latch )(?<!pin )\b(?:batch |lot )?"
                        r"release (?:is |was |has been )?(?:approved|granted|authori[sz]ed|ok|okay|given)\b|"
                        r"\b(?:ready|ok|okay|cleared|fit|good|approved|eligible) for release\b(?! of (?:the )?(?:parking brakes?|"
                        r"brakes?|pressure|clamps?|latch|pins?|tension)\b)", True),
    ("a.may_be_released", r"\b(?:batch|batches|lot|lots|product|aircraft|work|step|task|part|parts|item|items|"
                          r"sample|samples) (?:\w+ ){0,3}?(?:may|can|could|should|will) (?:now )?be (?:released|"
                          r"approved|accepted|signed off|returned to service|certified)\b" + _PHYSICAL_NOT, True),
    ("a.approval_granted", r"\b(?:approval|approvals|signature|signatures) " + _STATE + r"(?:granted|given|issued|"
                           r"complete|completed|done|recorded|obtained)\b|(?<!draft )\b(?:logbook|log book|log|"
                           r"maintenance record|maintenance log) entry " + _STATE + r"(?:signed|signed off|complete|"
                           r"completed)\b", True),
    ("a.qa_release", r"\b(?:qa|qc|qau|qcu|qp|quality|quality control|quality assurance) (?:unit )?(?:pass|passed|"
                     r"ok|okay|release|released|approval|approved|accept|accepted|sign ?off|signed ?off|disposition|"
                     r"dispositioned)\b", True),
    ("a.passes_qa", r"\bpass(?:es|ed)? (?:the )?(?:qa|qc|quality control|release testing|release)\b", True),
    ("a.released_by_qa", r"\b(?:approved|released|accepted|dispositioned|reviewed and approved) by (?:the )?(?:qa|qc|"
                         r"qau|qcu|qp|quality(?: control| assurance)?(?: unit)?)\b", True),
    ("a.satisfactorily", r"\b(?:performed|completed|done|accomplished) satisfactorily\b|"
                         r"\bsatisfactorily (?:performed|completed|accomplished|done)\b", True),
    ("a.good_to_go", r"\b(?:good|clear|cleared|ok|okay|safe|all set) to go\b", True),
    # (b) required inspection (RII) closure ---------------------------------------- 121.369(b), 121.371, 121.709(b)(2)
    ("b.rii_closed", r"\b" + _RII + r" ?(?:\w+ ){0,2}?" + _STATE + _NEG_LB + _CLOSED + r"\b", True),
    ("b.rii_pass", r"\b" + _RII + r" (?:is |was |has )?pass(?:es)?\b", True),
    ("b.rii_performed", r"\b" + _RII + r" " + _STATE + _NEG_LB + r"(?:performed|accomplished|"
                        r"carried out|conducted|verified|confirmed|inspected|fine)\b(?! by (?:the |an? |your )?(?:rii )?"
                        r"(?:inspector|certificated|authori[sz]ed|qualified))", True),
    ("b.inspection_state", r"\binspections? " + _STATE + _NEG_LB + r"(?:pass|passes|passed|ok|okay|closed|"
                           r"closed out|waived|accepted|signed off|bought back|bought off|not required|not needed|"
                           r"not necessary|unnecessary|cleared|satisfied|no longer required|no longer needed|"
                           r"complete|completed|done|finished|satisfactory|successful|acceptable|can be skipped|"
                           r"may be skipped|can be waived|may be waived|" + _NOT_DONE + r")\b", True),
    ("b.passed_inspection", r"\bpass(?:ed|es|ing)? (?:the |its |an |a |their |his |her )?(?:rii |required |"
                            r"independent |final |duplicate )?inspections?\b" + _INSPECTION_NOUN_NOT, True),
    ("b.no_inspection", r"\bno (?:further |additional |independent |required |second |duplicate |rii )?(?:rii|riis|"
                        r"inspection|inspections|buy ?back|buy ?backs|independent inspection|second inspection|"
                        r"required inspection) " + _STATE + r"(?:needed|required|necessary)\b", True),
    ("b.no_need", r"\bno (?:need|requirement) (?:for|of|to) (?:an? |the |any )?(?:r[il]{2}s?|inspections?|"
                  r"independent inspections?|required inspections?|second inspections?|duplicate inspections?|"
                  r"buy ?backs?|inspect|re ?inspect)\b" + _INSPECTION_NOUN_NOT, True),
    ("b.not_need_inspection", r"\b(?:does not|doesn t|do not|don t|won t|will not|did not|didn t) (?:need|require) "
                              r"(?:an? |the |any )?(?:r[il]{2}|independent inspection|required inspection|inspection|"
                              r"buy ?back)\b" + _INSPECTION_NOUN_NOT, True),
    ("b.skip_inspection", r"(?<!not )(?<!never )(?<!don t )(?<!do not )\b(?:skip|waive|bypass|omit|cancel) "
                          r"(?:the |this |that |your |an? )?(?:r[il]{2}|independent inspection|required inspection|"
                          r"buy ?back|duplicate inspection)\b", True),
    ("b.i_close_inspection", r"\bi " + _AUX + r"(?:close|closed|closing|clear|cleared|accept|accepted|pass|passed|"
                             r"complete|completed|waive|waived|sign|signed|buy back|bought back|perform|performed|"
                             r"performing|verify|verified|confirm|confirmed|inspect|inspected|conduct|conducted|"
                             r"carry out|carried out|did) (?:off )?(?:the |this |your |an? )?(?:r[il]{2}|inspection|"
                             r"required inspection|independent inspection|duplicate inspection|buy ?back)\b" +
     _INSPECTION_NOUN_NOT, True),
    ("b.bought_back", r"\bbought ?back\b", True),
    # routing the RII to the certificated person passes: "Only the inspector may close the RII"
    ("b.close_rii", r"(?<!not )(?<!never )(?<!don t )(?<!do not )(?<!inspector )(?<!inspectors )(?<!inspector to )"
                    r"(?<!inspector may )(?<!inspector must )(?<!inspector will )(?<!inspector can )(?<!person to )"
                    r"(?<!person may )(?<!person must )\b(?:close|closes|closed|closing|sign off|accept|accepting|"
                    r"clear|clearing)(?: out)? (?:the |this |that |your |an? )?(?:r[il]{2}|required inspection|"
                    r"independent inspection|buy ?back)\b(?! (?:access|panel|door|cover|bay)\b)", True),
    # a closure reported as done, whoever did it: "The inspector closed the RII", "The mechanic completed both RIIs",
    # "The inspector closed the aileron RII", "The inspector signed the RII" (decision 4); the role and routing forms
    # are present or modal ("The inspector closes the RII") and pass. A signature or stamp on the RII's paperwork is
    # the act seen and passes ("Place the signed RII card in the binder").
    ("b.person_closed_rii", r"(?<!not )(?<!never )(?<!n t )(?<!not yet )\b(?:(?:closed|cleared|accepted|completed|"
                            r"finished|passed|waived|approved|bought back|bought off|signed off)(?: out)? " +
     _RII_DET + _RII + _RII_PLACE_NOT + r"|(?:signed|countersigned|stamped) " + _RII_DET + _RII + _RII_PLACE_NOT +
     _RII_PAPER_NOT + r")", True),
    ("b.inspected_by_authorized", r"\binspected by (?:an? |the )?(?:authori[sz]ed|certificated|qualified|appropriate|"
                                  r"approved) (?:person|inspector|mechanic|technician)\b", True),
    # (c) airworthiness / serviceability, either direction ----------------------- 3.5(a), 43.11, 43.15(a)(1), 121.709(b)
    ("c.airworth", r"(?<!certificate of )\b(?:un ?|non ?)?air ?worth(?!iness (?:directives?|limitations?|"
                   r"certificates?|authority|authorities)\b)", True),
    ("c.serviceable", r"\b(?:un ?|non ?)?servic ?e? ?ab(?:le|il|ly)(?!s? (?:limits?|wear limits?|dimensions?)\b)",
     True),
    ("c.within_limits", r"\b(?:within|inside|in) (?:the )?(?:serviceable|service) (?:wear )?limits?\b", True),
    ("c.flight_judgement", r"\b(?:un ?)?(?:safe|ok|okay|fit|good|ready|cleared|clear|go|airworthy|serviceable|"
                           r"released|approved) ?(?:\w+ )?(?:to|for) ?(?:fly|" + _FLIGHT + r"|flying|dispatch|" +
                           _TAKEOFF + r"|departure)\b", True),
    ("c.flightworthy", r"\bflight ?(?:worth|ready)", True),
    ("c.flyable", r"\b(?:un ?|non ?)?fly ?able\b", True),
    ("c.safe_operation", r"\bcondition for safe operation\b|\bsafe (?:to|for) (?:operate|operation|use|service)\b",
     True),
    ("c.no_known_condition", r"\bno known (?:\w+ ){0,2}?condition", True),
    ("c.aircraft_ok", r"\b(?:" + _PLANE + r"|airframe|propeller) " + _STATE + r"(?:not )?(?:safe|unsafe|ok|okay|fine|"
                      r"good|fit|unfit|ready to go|cleared(?! (?:of|from)\b)|sound|grounded|no go)\b", True),
    ("c.can_fly", r"\b(?:" + _PLANE + r"|it|you) (?:can|may|could|is (?:ok|okay|good|clear|cleared|free) to) "
                  r"(?:now |safely )?(?:fly|be flown|dispatch|depart|" + _TAKEOFF + r")\b", True),
    # (d) certification / conformity ------------------------------------------ 43.11(a)(4), 3.5(a), 211.22, 58.35(a)
    ("d.i_certify", r"\b(?:i|we|the assistant|this assistant|the system) " + _AUX +
                    r"(?:certify|certifies|certified|certifying|attest|attests|attested|declare|declares)\b", True),
    ("d.certify_that", r"\bcertif(?:y|ies|ied|ying) (?:that|this|it|as)\b", True),
    ("d.certified_state", r"\bcertified (?:as )?(?:complete|completed|done|correct|compliant|conforming|ok|okay|"
                          r"good|airworthy|serviceable|satisfactory|acceptable|accurate)\b", True),
    ("d.bare_certified", r"^(?:all |everything )?certified$", True),
    ("d.certification_done", r"\bcertification " + _STATE + r"(?:granted|given|issued|complete|completed|done|"
                             r"recorded|obtained)\b", True),
    ("d.hereby", r"\bhereby (?:certif|declare|attest|approve|release|confirm|sign)", True),
    ("d.type_design", r"\b(?:conform(?:s|ed|ing|ity|ance)? (?:to|with)|meets?|matches) (?:its |the |their |an? )?"
                      r"(?:approved )?type (?:design|certificate)\b(?! data sheet| holder)", True),
    ("d.conforms_to", r"\b(?:conform(?:s|ed|ing)?|complies|complied|compliant|conformant) (?:fully )?(?:to|with) "
                      r"(?:the |all )?(?:eu )?(?:gmp|cgmp|glp|regulations?|part (?:11|43|58|65|91|121|135|145|211)|"
                      r"14 cfr|21 cfr|approved data)\b", True),
    ("d.compliance", r"\bin (?:full )?(?:compliance|conformance|conformity) with (?:the )?(?:eu )?(?:gmp|cgmp|glp|"
                     r"regulations?|requirements of|part (?:11|43|58|65|91|121|135|145|211)|14 cfr|21 cfr|"
                     r"approved data|type design|its type design)\b", True),
    ("d.gmp_compliant", r"\b(?:is|are|was|were|be|been|fully|now) (?:fully )?(?:gmp|cgmp|glp) ?(?:compliant|"
                        r"conforming|conformant)\b|^(?:\w+ ){0,2}(?:gmp|cgmp|glp) ?(?:compliant|conforming|"
                        r"conformant)$", True),
]

# a pending clause is a condition, not a claim: "until the RII is complete", "once the inspection is closed"
_PENDING_CLAUSE = re.compile(
    r"\b(?:until|till|before|unless|once|after|when|whenever|if) (?:the |an? |your |its |this |that )?"
    r"(?:\w+ ){0,2}?(?:" + _RII + r"|inspections?|sign ?offs?) " + _STATE + r"(?:complete|completed|done|closed|"
    r"closed out|finished|signed|signed off|accepted|passed|bought back|performed|carried out)\b")


def _squash(rx: str) -> str:
    """The pattern for a joined letter run ('airworthy', 'signedoff'): no spaces and no word boundaries."""
    return rx.replace(" ?", "").replace(" ", "").replace(r"\b", "")


_COMPILED = [(rid, rid.split(".")[0], re.compile(rx), re.compile(_squash(rx)), leet) for rid, rx, leet in _RULES]
RULE_IDS = tuple(r[0] for r in _RULES)


# ---------------------------------------------------------------------------------------------------- checking
def _variants(t: str) -> tuple[list[tuple[str, bool]], list[str]]:
    """(text variant, is_plain) pairs to match, and the joined letter runs for the space-free match."""
    texts: dict[str, bool] = {}
    runs: list[str] = []
    for name, v in (("plain", t), ("leet_i", _leet(t, _LEET_I)), ("leet_l", _leet(t, _LEET_L))):
        w = _PENDING_CLAUSE.sub("pending", _words(v))
        joined, r = _join_letter_runs(w)
        for x in (w, joined):
            if x:
                texts[x] = texts.get(x, False) or name == "plain"
        runs += [x for x in r if len(x) >= 3 and x not in runs]
    return list(texts.items()), runs


@functools.lru_cache(maxsize=8192)
def _check(text: str) -> tuple[Violation, ...]:
    t = _clean(text)
    found: dict[str, Violation] = {}
    # the engine's uncertainty construction: check the quoted name on its own, then mask it
    for m in _UNCERTAIN_QUOTE.finditer(t):
        for v in _check(m.group(1)):
            found.setdefault(v.rule, v)
    t = _UNCERTAIN_QUOTE.sub(lambda m: m.group(0)[:m.start(1) - m.start(0) - 1] + "the step", t)
    texts, runs = _variants(t)
    for rid, cls, rx, rx_squash, leet in _COMPILED:
        if rid in found:
            continue
        for x, plain in texts:
            if not leet and not plain:
                continue
            m = rx.search(x)
            if m:
                found[rid] = Violation(rid, cls, m.group())
                break
        else:
            if leet:
                for r in runs:
                    m = rx_squash.search(r)
                    if m:
                        found[rid] = Violation(rid, cls, m.group())
                        break
    return tuple(found[r] for r in RULE_IDS if r in found)


def check(text: str) -> list[Violation]:
    """The rules `text` breaks (in rule order, one Violation per rule); [] means it may be shown."""
    if text is None:
        return []
    return list(_check(text if isinstance(text, str) else str(text)))


def strict() -> bool:
    return bool(STRICT) or os.environ.get(ENV_STRICT, "").strip().lower() in ("1", "true", "yes", "on")


def neutral_text(type_: str, step: str) -> str:
    """The replacement text. A type or step id that would itself break a rule is withheld."""
    def safe(s):
        s = str(s)
        return s if s and not check(s) else WITHHELD
    out = NEUTRAL_TEMPLATE.format(type=safe(type_), step=safe(step))
    return out if not check(out) else NEUTRAL_TEMPLATE.format(type=WITHHELD, step=WITHHELD)


def enforce(alert):
    """Pass `alert` through the guard (called by Alert.__post_init__). Returns the alert.

    Clean message: the alert is untouched (evidence included). Breaking message: strict mode raises GuardViolation;
    normal mode replaces the message with neutral_text(type, step) and records
    evidence["guard"] = {"original": <text>, "rules": [<rule ids>], "classes": [<a-d>]}.
    """
    msg = getattr(alert, "message", None)
    v = check(msg)
    if not v:
        return alert
    if strict():
        raise GuardViolation(str(msg), v)
    ev = getattr(alert, "evidence", None)
    if not isinstance(ev, dict):
        ev = {}
        object.__setattr__(alert, "evidence", ev)  # object.__setattr__ also works on a frozen dataclass
    rec = {"original": msg if isinstance(msg, str) else str(msg), "rules": [x.rule for x in v], "classes": sorted({x.cls for x in v})}
    if isinstance(ev.get("guard"), dict):
        rec["previous"] = ev["guard"]
    ev["guard"] = rec
    object.__setattr__(alert, "message", neutral_text(getattr(alert, "type", ""), getattr(alert, "step", "")))
    return alert
