# Aircraft maintenance domain: errors worth catching, rules on records and roles, and physical constraints for an AR error-catching assistant

- **Topic:** aircraft maintenance (MRO, line and base) as a use domain: error statistics and taxonomies, landmark maintenance accidents and what glasses could have caught, task types, regulations on roles, records and AI/AR, export control of maintenance imagery, AR and connected-tool programs with measured results, physical and PPE constraints, a ranked list of errors to catch, and what the assistant must never do.
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note (read first):** this note was written **without web access**. The shared WebSearch budget (200 calls per turn, all agents) was already used up before this agent's first query. The session network (package registries only) refused direct fetches of ecfr.gov and ntsb.gov. Values therefore come from two places:
  - **V** = verified online on 2026-12-04 by another cycle-0 note in this repo. These come with that note's URL and record id.
  - **R** = recalled from the cited primary document (report, regulation, standard, book). These were **not** re-read on 2026-12-04 and are all tagged `UNVERIFIED`.

  Where a deep link could not be confirmed, the source is the publisher's index page plus the document number. No product, price or URL was invented. The first job of cycle 1 is to verify the R rows (open question 1). `derived` = arithmetic done in this note. `ASSUMED` = a design input, not a sourced fact. Records: `data/aviation-mx-domain.yaml`.

## Summary

Omissions dominate maintenance error: 56% of 122 Boeing-studied errors (Graeber & Marx), against 30% incorrect installation and 8% wrong parts. Incomplete installation caused 33% of 120 engine shutdowns (Pratt & Whitney; still `UNVERIFIED`). The landmark accidents follow the same pattern, and most were visible at 30–80 cm before close-up: 47 screws not refitted (Continental Express 2574), 84 of 90 bolts undersize (BA5390), O-rings missing on all three engines (Eastern 855), a switch left in MAN (Helios 522), door-plug bolts not reinstalled (Alaska 1282). The core of the assistant is therefore a persistent step, part and fastener ledger with close-range checks at the commit point, not world-locked graphics. 14 CFR 43.9 and 121.371 and EASA 145.A.48 make it an aid only: it never signs or acts as the required inspector. Export control and OEM data licences favour on-prem AI. Fuel-tank entry is out of scope. All values are `UNVERIFIED` unless marked V.

## Findings

`[n]` = numbered source below. Seen: V = verified online 2026-12-04 (another repo note, or the 2026-12-04 verification pass, which read the cited page itself), R = recalled, not fetched (`UNVERIFIED`).

### F1. Error statistics and taxonomies

| Statistic | Value | Unit | Seen | Src |
|---|---|---|---|---|
| Graeber & Marx (Boeing, 1993): maintenance errors analysed, one airline, 1989–1991 | 122 | errors | V (CAP 718 ch. 2 para 1.6, PDF p. 17; CAP 715 ch. 8 para 2.7.1) | [8][75] |
| … omissions | 56 | % | V | [8][75] |
| … incorrect installation | 30 | % | V | [8][75] |
| … wrong parts | 8 | % | V | [8][75] |
| … other | 6 | % | V (CAP 718 prints 06; CAP 716 App. D prints "8%", a misprint since the four then sum to 102) | [8][6] |
| Omission sub-types (Reason 1997, as reproduced in CAP 716 App. D p. 6): fastenings undone or incomplete 22%; items left locked or pins not removed 13%; caps loose or missing 11%; items left loose or disconnected 10%; items missing 10%; tools or spare fastenings not removed 10%; lack of lubrication 7%; panels left off 3% | 8 sub-types | % | V, corrected (was "spacers or washers missing", recalled, and no shares) | [6] |
| Pratt & Whitney (1992): in-flight engine shutdowns (B747, 1991) analysed. Whole P&W block still `UNVERIFIED`: ICAO Doc 9824 not readable (www.icao.int returns Cloudflare 403 to curl); the table is not in CAP 715, 716 or 718 | 120 | events | R | [2][5] |
| … incomplete installation | 33 | % | R | [2][5] |
| … damaged on installation | 14.5 | % | R | [2][5] |
| … improper installation | 11 | % | R | [2][5] |
| … equipment not installed or missing | 11 | % | R | [2][5] |
| … foreign object damage | 6.5 | % | R | [2][5] |
| … improper fault isolation, inspection or test | 6 | % | R | [2][5] |
| … equipment not activated or deactivated | 4 | % | R | [2][5] |
| Boeing (1995, Graeber & Marx): commercial aviation accidents 1982–1991 with maintenance as a contributing factor: 39 of 264 | 15 | % | V (CAP 716 App. D p. 6, PDF p. 154) | [6] |
| Boeing / Rankin: engine in-flight shutdowns caused by maintenance error | 20–30 | % | R (Boeing Aero host refused) | [3][4] |
| Boeing / Rankin: engine-related flight delays and cancellations caused by maintenance error | about 50 | % | R (Boeing Aero host refused) | [3][4] |
| UK CAA (1992) top maintenance problems, in rank order: (1) incorrect installation of components; (2) fitting of wrong parts; (3) electrical wiring discrepancies, incl. cross-connections; (4) loose objects (tools etc.) left in the aircraft; (5) inadequate lubrication; (6) cowlings, access panels and fairings not secured; (7) landing gear ground lock pins not removed before departure | 7 | ranked items | V (CAP 718 ch. 2 para 1.5, PDF p. 16; CAP 716 App. D Table 2; source UK CAA, "Maintenance Error", Asia Pacific Air Safety, Sept 1992) | [6][8] |
| Reason: a bolt carrying 8 marked nuts (A–H) has 1 disassembly order and "about 40,000" reassembly orders (8! = 40,320) | 40,320 | orders | V (CAP 715 ch. 8 Fig. 26, PDF p. 114–115; arithmetic exact) | [75] |
| Boeing MEDA error types: installation; servicing; repair; fault isolation, test or inspection; foreign object damage; airplane or equipment damage; personal injury; other | 8 | categories | V (MEDA form rev g, CAP 716 App. K, PDF p. 183) | [6] |
| MEDA contributing-factor groups: information; equipment, tools and safety equipment; aircraft design, configuration and parts; job or task; technical knowledge and skills; individual factors; environment and facilities; organizational factors; leadership and supervision; communication; other | 11 | groups | V (A–K, CAP 716 App. K, PDF p. 184–185) | [6] |
| "Dirty Dozen" (Transport Canada, late 1980s / early 1990s; the Dupont 1993 attribution is not in the FAA text): lack of communication, complacency, lack of knowledge, distraction, lack of teamwork, fatigue, lack of resources, pressure, lack of assertiveness, stress, lack of awareness, norms | 12 | items | V (FAA-H-8083-30B ch. 14, PDF p. 625 and 636) | [9] |
| UK CAA CAP 1367 (January 2016), *Aircraft Maintenance Incident Analysis*: shares by event type | not retrieved | % | — (PDF reachable, shares not extracted) | [7] |
| CAP 716 (HF guidance for Part-145 organisations); FAA AC 120-72A *Maintenance Human Factors Training* (4/11/17), which cancelled AC 120-72 *MRM Training* (9/28/00). Corrected: was "120-72A not verified" | guidance | n/a | R (CAP 716) / V (AC 120-72A, faa.gov PDF) | [6][10] |

### F2. Omission-prone task features (Reason & Hobbs) and the design rule each implies

| Feature that makes a step easy to omit [1][2][11] (R) | Example | Assistant rule |
|---|---|---|
| The step comes after the main goal is reached | Refit caps or covers and remove tools after the "real" job | Treat the close-out steps as the commit point. Pre-cue them every time |
| The item is small, or invisible once assembly is complete | O-ring, washer, cotter pin, safety wire, chip-detector seal | Ask for a "show me" close-up before the part disappears (Eastern 855) |
| The step is not cued by the previous step | Re-engage a mode or switch that was set for the maintenance | Ledger of temporary changes; each one creates a restore item (Helios 522) |
| Repetitive, countable steps | 47 screws, 90 bolts | Count holes against fasteners. Persist the count per panel |
| Interruption or shift change mid-task | Continental Express 2574, Air Midwest 5481 | Persistent task state, with a handover summary of open items and evidence frames |
| Removal (one way) is easier than reinstallation (40,320 ways for 8 nuts) | Reassembly order and orientation | Check order and orientation at reassembly, not at removal |

### F3. Landmark accidents with maintenance causes, and what glasses could have caught

| Event (date) | Aircraft | Fatal. | Maintenance failure | Error type | Evidence glasses could use; commit point | Seen | Src |
|---|---|---|---|---|---|---|---|
| Continental Express 2574 (1991-09-11) | EMB-120RT N33701 | 14 | 47 screws removed from the upper left horizontal-stabiliser leading edge on one shift; not refitted after a poor shift turnover; leading edge separated in flight | Omission across a handover | Per-panel fastener count persisted across shifts; screw-head presence at close-up; handover list. Commit: return to service | V (NTSB: 14 fatal; none of the 47 upper-surface screws found, PDF p. 18) | [12] |
| BA5390 (1990-06-10) | BAC One-Eleven G-BJRT | 0 (R) | Windscreen fitted with bolts "84 of which, out of a total of 90, were smaller than the specified diameter" (CAP 715). The engineer matched bolts "by sight and touch" and "selected 8Cs instead [of 8Ds], which were longer but thinner"; no pressure check or duplicate inspection was required. Corrected: was "A211-7D instead of A211-8D ... 6 bolts too short (A211-8C)" (P/Ns reversed, recalled). The 0.026 in and 0.1 in figures and the 6 short bolts remain R | Wrong part | P/N of the bin or bag vs the IPC at the pick; prompt for a gauge or bolt sample. 0.026 in = 0.66 mm (derived), too small to judge by eye at 50 cm. Commit: installation | R | [13][14] |
| Air Midwest 5481 (2003-01-08) | Beech 1900D N233YV | 21 | Elevator control system incorrectly rigged during the detail six check 2 days earlier. Nose-down elevator travel limited to about 7°, about half the specified travel; steps of the rigging procedure skipped; the inspector did not catch it. Overweight and aft-CG load also contributed | Rigging; skipped steps | Step tracker (travel check not done); measured travel and tension compared with the AMM table. Commit: RII and return to service | V (NTSB: 21 killed; 7° AND, about one-half of specified travel; D6 check 2003-01-06; skipped rigging steps, section 1.6.3.2) | [15] |
| Alaska 261 (2000-01-31) | MD-83 N963AS | 88 | Acme nut threads on the stabiliser jackscrew worn away through insufficient lubrication. The lubrication interval had been extended in steps (NTSB 1.6.3.2.1.2: 500 FH in 1987, then 1,000, 1,200 and 1,600 FH, then from 1996 8 months, "about 2,550 flight hours"), as had the end-play check interval | Servicing; inadequate lubrication | Grease coverage view of the screw; grease-type label OCR; end-play value logged against its limit and trend. Commit: close-up of the access | V (88 killed; interval history) | [16] |
| Emery 17 (2000-02-16) | DC-8-71F N8079U | 3 | Hardware attaching the right elevator control tab pushrod (bolt, nut, washer, cotter pin) improperly secured; tab disconnected | Incomplete installation | Nut and cotter pin present at a flight-control joint; photo evidence for the dual inspection. Commit: RII | V (NTSB AAR-03/02: 3 crew killed; "failure to properly secure and inspect the attachment bolt"); hardware list R | [17] |
| Eastern 855 (1983-05-05) | L-1011 N334EA | 0 | Master chip detectors fitted without O-rings on all 3 engines; oil lost on all 3; one engine restarted | Omission (small part) | "Show me the O-ring" before install. Same-task-on-all-engines warning. Commit: installation | V (NTSB AAR-84/04: no injuries; "omission of all the O-ring seals" on the chip detectors; three engines damaged) | [18] |
| British Midland G-OBMM (1995-02-23) | B737-400 | 0 | After overnight borescope inspections on both engines, the HP rotor drive covers were not refitted; oil lost on both engines; diverted to Luton | Omission at close-out | Borescope close-out checklist: cover refitted, leak check done. Commit: cowl close | V via CAP 715 summary of AAIB 3/96 (both engines; covers not refitted; landed safely at Luton) | [13][75] |
| Helios 522 (2005-08-14) | B737-300 5B-DBY | 121 | Pressurisation mode selector left in MAN after a cabin pressure leak check; missed by the crew | System not restored | Ledger of temporary changes; camera read of the selector at the end of the task. Commit: release | V (FAA Lessons Learned: 115 passengers + 6 crew; selector left in MAN after the leak check) | [19] |
| Excalibur Airways G-KMAM (1993-08-26) | A320 | 0 | Spoilers left in maintenance mode after a flap change; uncommanded roll after take-off | System not restored; functional check not done | Restore ledger; functional-check step tracker. Commit: release | V via CAP 715 summary of AAIB 2/95 (date, spoilers in maintenance mode, landed safely); operator name R | [13][75] |
| Aeroperú 603 (1996-10-02) | B757-200 | 70 | Masking tape left over the static ports after cleaning | Item left in place | Count temporary items in and out (tape, covers, plugs); camera sweep at close-out. Commit: release | R (no allowed-host source) | [20] |
| Air Astana 1388 (2018-11-11) | Embraer ERJ-190 | 0 | Aileron cables connected in reverse during heavy maintenance; near loss of control | Cross-connection | Direction of surface movement vs control input, seen by the camera in the ops check. Commit: release | R (no allowed-host source) | [21] |
| Air Transat 236 (2001-08-24) | A330 C-GITS | 0 | The loaned replacement engine was pre-modification (pre-SB RB.211-29-C625); the removed engine and its hydraulic pump were post-modification. The resulting mix put a post-mod fuel tube next to a pre-mod hydraulic tube; they chafed, then a fuel leak and a dual flameout. Corrected: was "pump from a pre-modification engine fitted to a post-modification engine" (reversed, recalled) | Wrong part / configuration | P/N and mod status vs IPC effectivity; clearance check prompt. Commit: installation | V (GPIAA report: 0 fatal, 2 serious) | [22] |
| Japan Air Lines 123 (1985-08-12) | B747SR JA8119 | 520 | Aft pressure bulkhead repair (1978) used a splice plate cut in two, so one row of rivets carried the load instead of two | Repair not to the drawing | Conformity of the repair to the drawing before it is closed. Commit: closing the structure | V (FAA Lessons Learned: 505 passengers + 15 crew; single row of rivets instead of the two in the repair drawing; 1978 tail-strike repair with the plate divided "in two pieces", same page, audit 2026-12-04) | [23] |
| American 191 (1979-05-25) | DC-10 N110AA | 273 | Engine and pylon removed as one unit with a forklift (not the manufacturer's method); flange cracked; pylon separated | Unapproved procedure | Flag a deviation from the loaded procedure. The assistant cannot judge whether a method is acceptable. Commit: start of the task | V (NTSB: 271 aboard + 2 on the ground; "damage by improper maintenance procedures"); forklift detail R | [24] |
| Aloha 243 (1988-04-28) | B737-200 N73711 | 1 | Lap-joint disbond and multiple-site fatigue cracks missed in inspections | Inspection miss | Inspection coverage (gaze/time on each zone), not crack detection | V (NTSB: one flight attendant presumed fatally injured; maintenance program failed to detect disbonding and fatigue damage) | [25] |
| United 232 (1989-07-19) | DC-10 N1819U | 111 (NTSB; a 112th passenger died 31 days later and is classed "serious" under 49 CFR 830.2, so both counts are right; CONFLICT resolved) | Fan disk crack (hard-alpha inclusion) missed at a fluorescent penetrant inspection | Inspection miss | Process timing (dwell) and coverage only | V (fatalities) / R (inspection detail) | [26] |
| Chalk's 101 (2005-12-19) | G-73T N2969 | 20 | Wing spar fatigue cracks, with ineffective repairs, not detected | Inspection miss | Little: hidden structure | V (NTSB AAR-07/04: all 20 aboard killed; maintenance program failed to find and repair wing fatigue cracks) | [27] |
| Lion Air 610 (2018-10-29) | B737 MAX 8 PK-LQP | 189 | Replacement AOA sensor (repaired off-site) carried a 21° bias (`UNVERIFIED`: KNKT report not reachable). The post-installation test did not reveal it. NTSB ASR-19-01 p.2: the DFDR showed the left AOA "about 20° higher than the right" for the whole flight | Wrong or defective part; test | Logged test values compared with the other side. Commit: release | V (fatalities, 20° split) / R (21° bias, repair, test) | [28][73] |
| Alaska 1282 (2024-01-05) | B737-9 N704AL | 0 (1 FA + 7 passengers minor injuries) | Mid-exit door plug departed. The 4 bolts that stop it moving upward were missing before delivery: Boeing staff opened the plug for rivet rework, no removal record was generated, and it was closed without its bolts and with no QA inspection (NTSB AIR-25-04, pp. x–xi) | Omission; undocumented removal | "Opened → must close" ledger; bolt and cotter pin count; auto-drafted removal record. Commit: close-up | V | [29] |
| UPS 2976 (2025-11-04) | MD-11F N259UP | 14 (3 crew, 11 on the ground) | Left engine and pylon separated on take-off. NTSB preliminary report: fatigue cracks plus overstress in the left pylon aft mount lugs; the aft mount's GVI and detailed visual inspection (72-month interval) were last done 2021-10-28; the January 2026 update adds fatigue of the aft-mount spherical bearing race. Investigation open | Inspection (open) | Unknown until the final report | V | [30] |

Pattern (derived from the table): 9 of the 20 events are omission, incomplete-installation, restore or leftover-item errors that a camera at 30–80 cm could see before the commit point: 2574, Alaska 261, Emery 17, Eastern 855, G-OBMM, Helios 522, G-KMAM, Aeroperú 603, Alaska 1282. Air Midwest 5481 makes 10 if its skipped travel check counts as an omission. Another 5 are numeric or configuration errors that instruments and part-number checks can catch: BA5390, Air Astana 1388, Air Transat 236, Lion Air 610, JAL 123. The 4 inspection misses (Aloha, United 232, Chalk's, possibly UPS 2976) are not detectable by glasses. The glasses can only track inspection coverage.

### F4. Task types: what is done, how it fails, what the glasses can sense

| Task | Typical failure (F1 types) | Sensing / evidence | Commit point | Difficulty for glasses |
|---|---|---|---|---|
| Task card / AMM step following | Step skipped; wrong revision; interruption | Step tracker; doc ID and revision shown; voice "done" | Sign-off of each step | Low (native to the assistant) |
| Torque (wrench) | Wrong value, wrong units (in-lb vs ft-lb is a factor of 12, derived), wrong sequence, fastener missed | Connected wrench value (best); dial or display OCR; torque-stripe (torque seal) colour | Safetying or close-up | Low with a connected wrench, medium with OCR. Wrench tolerance is typically ±4% (±6% at ≤ 10 N·m) under ISO 6789-1 [68] R (`UNVERIFIED`: iso.org and norbar.com not readable) |
| Safety wire / cotter pins | Missing; wrong direction (wire must pull the fastener tight); cotter legs not spread | Close-up image at 20–40 cm; ask for a still frame | Cowl or panel close | High: 0.5–1 mm wire, needs ≥ 12 px across a twist (R-SNS-1 logic). Practice per AC 43.13-1B ch. 7 [38] V |
| Turnbuckle / cable rigging | Tension out of the temperature chart; travel not checked; not safetied; thread engagement (AC 43.13-1B para 7-166, p. 7-41: not more than 3 threads exposed, and not more than 4 threads inside the barrel at initial installation; para 7-181b, p. 7-44: no more than 3 threads exposed after safetying [38] V) | Tensiometer value (voice or OCR) plus thermometer, then table lookup; inclinometer value; clip or wire presence | RII | Medium (values come from instruments, not vision) |
| Borescope inspection | Probe-port plugs or drive covers not refitted (G-OBMM); a finding missed | Close-out checklist; borescope video belongs to the borescope, not the glasses | Cowl close | Low for close-out, out of scope for the finding |
| Panel / access close-up | Fasteners missing or wrong length; FOD inside; panel not secured (CAA #6) | Hole vs fastener count; sweep of the bay; P/N on the fastener bag | Panel closed | Medium (counting at 50–80 cm) |
| Servicing (oil, hydraulic, grease) | Wrong fluid or grease type; quantity; cap not refitted | Container label OCR before pouring; cap-state view | Pouring; cowl close | Low–medium |
| RII / independent inspection | Same person inspects own work; inspector misses it | Evidence frames and logged values handed to the inspector | RII stamp (human) | Not a sensing task: the assistant supplies evidence only |
| Tool control / FOD | Tool or rag left in a wheel well or nacelle (CAA #4) | Count against a shadow board or tags; camera sweep | Release; engine run | Medium |
| Restore after maintenance | Pins, locks, CBs, switches, modes (CAA #7, Helios, G-KMAM) | Ledger of temporary changes; final camera read | Release | Low–medium |
| Ops / functional check | Direction reversed (Air Astana 1388); check skipped | Surface motion vs input on video; step tracker | Release | Medium |

### F5. Regulations and guidance on roles, records and AI/AR aids

| Rule | What it requires (R unless noted) | Consequence for the assistant | Src |
|---|---|---|---|
| 14 CFR 43.3 / 43.7 | V: who may perform maintenance / who may approve return to service: certificated persons and organisations only (43.3(b), 43.7(b) point to Part 65) | The assistant is never the performer of record or the approver | [31] |
| 14 CFR 43.9(a) | V: record content: (1) description of the work or reference to data acceptable to the Administrator, (2) completion date, (3) name of the person who did the work if not the approver in (4), (4) if satisfactory: signature, certificate number and kind of certificate of the approver (the signature is the return to service for that work) | The assistant can pre-fill (1)–(3) from observed events. (4) is human only | [31] |
| 14 CFR 43.11 | V: inspection record content; the person approving or disapproving signs | Same | [31] |
| 14 CFR 3.403 (was 43.12) | V, corrected: 43.12 is [Reserved] since 2025-11-03 (145.12 too). 3.403 now prohibits fraudulent or intentionally false statements, fraudulent reproduction or alteration, and knowingly omitting a material fact, in any document "in any format" kept to show compliance | Auto-drafted entries must be reviewed and signed by a human. Keep an unalterable audit trail. A removal the assistant saw must not be dropped from a draft record | [31][74] |
| 14 CFR 43.13(a) | V: use the methods in the current manufacturer's maintenance manual or ICA (or other methods acceptable to the Administrator), plus the tools needed | Every value the assistant shows must come from the current approved data, with doc and revision ID. No LLM-generated values | [31] |
| 14 CFR 65.81 | V: (b) a mechanic may not exercise privileges unless they understand the current manufacturer instructions and maintenance manuals for the specific operation; (a) prior-experience and supervision rules (amended 2025-07-24) | Reinforces the human's responsibility; the assistant is a reference and a checker | [32] |
| 14 CFR 65.85 / 65.87 / 65.95 | V: airframe, powerplant and inspection authorization (IA) privileges | Sign-off roles are fixed in rule | [32] |
| 14 CFR 91.417 | V: Part 91 records; 91.417(b)(1) retention until the work is repeated or superseded, or 1 year | Evidence log retention ≥ 1 year | [33] |
| 14 CFR 121.369(b) | V: (b)(2) manual designates required inspection items, at least those that could cause a failure, malfunction or defect endangering safe operation if not performed properly or if improper parts or materials are used | RII steps are a natural trigger for "evidence package" mode | [34] |
| 14 CFR 121.371(c) | V: no person may perform a required inspection if he performed the item of work required to be inspected | The assistant cannot be the second person, and does not count as one | [34] |
| 14 CFR 121.373 (CASS); 121.380 | V: 121.373(a) continuing analysis and surveillance of the inspection and maintenance programs; 121.380(c)(1) records retained until work repeated or superseded, or 1 year | Error and near-miss logs can feed CASS (just-culture data) | [34][39] |
| 14 CFR 135.427 / 135.429 / 135.439 | V: Part 135 equivalents (manual, required inspection personnel, recording); 135.429(c) same wording as 121.371(c) | Same as Part 121 | [35] |
| 14 CFR 145.109 | V, corrected: 145.109(b) test and inspection equipment and tools used for airworthiness determinations must be "calibrated to a standard acceptable to the FAA" (no NIST wording; was "traceable to NIST", recalled) | A connected wrench must carry calibration status; the assistant should check the cal-due date | [36] |
| 14 CFR 145.157 / 145.213 | V: persons authorised to approve return to service (Part 65 mechanic or repairman, US stations); inspection of maintenance | Human only | [36] |
| 14 CFR 145.219 | V: 145.219(a),(c) repair-station records, in English, kept ≥ 2 years from return to service | Evidence-log retention ≥ 2 years for a Part 145 customer | [36] |
| FAA AC 120-78A (6/22/16) | V: electronic signatures, recordkeeping and manuals. Para 2-2: a signature must be unique to the signatory and under their sole control; notification; intent to sign; deliberate act; permanently linked to the record; retrievable, traceable, undeniable; secure against unauthorized access and modification; auditing process, backup and retention | If the assistant's log becomes part of the record system, it needs signer authentication, intent capture, tamper evidence and backup. Otherwise keep it as supporting evidence | [37] |
| FAA AC 43.13-1B (9/8/98, chg 1) | V: acceptable methods for inspection and repair, incl. safetying, cotter pins, turnbuckles (ch. 7) | Source of generic hardware rules where the AMM is silent | [38] |
| FAA AC 120-16G / 120-79A | V: Air Carrier Maintenance Programs (1/4/16) / Developing and Implementing a CASS (09/07/10, chg 1 05/17/13) | Context | [39] |
| FAA Roadmap for AI Safety Assurance, Version I (2024-07-23) | V: agency approach to assuring AI in aviation. Its only maintenance content is a digital-twin / predictive-maintenance use case; no mention of augmented reality or smart glasses | No FAA rule found that approves or prohibits an AR/AI aid used under a certificated person's control (drs.faa.gov not reachable). Open question 4 | [40] |
| EASA Part-145 145.A.45 / 145.A.48 / 145.A.55 | V: 145.A.45(e) transcribe current maintenance data accurately onto work cards or reference the task precisely; e-cards protected against alteration, backup within 24 h. 145.A.48(c)(1) after maintenance, verify no tools, equipment or extraneous parts are left and all removed panels are refitted; (c)(2) an error-capturing method after any critical maintenance task. Corrected: independent inspection is "one possible" method (AMC4 145.A.48(c)(2)), not required by the rule. 145.A.55(a)(3) records kept 3 years | Same "aid not inspector" stance; ≥ 3-year retention in EASA. 145.A.48(c)(1) is exactly the tools-and-panels close-out check the assistant supports | [41] |
| EASA AI Roadmap 2.0 (May 2023); AI Concept Paper Issue 02 (Mar 2024) | V: AI levels: 1A human augmentation, 1B human cognitive assistance in decision and action selection, 2A/2B human–AI cooperation/collaboration, 3A safeguarded / 3B non-supervised advanced automation. Part-AI planned under RMT.0742 | Design the assistant to stay Level 1B (it advises; the human decides) | [42] |
| EU AI Act, Reg (EU) 2024/1689, Art. 5(1)(f) | R (eur-lex.europa.eu not reachable): prohibits inferring emotions of people in the workplace, except for medical or safety reasons (applies from 2025-02-02) | Fatigue or stress inference from eye tracking needs legal review in the EU. Aviation safety components are in Annex I Section B | [43] |
| UK CAA CAP 716; ICAO Doc 9824 | HF programmes, MEDA-style investigation, just culture | Logs must be non-punitive to be used | [5][6] |

### F6. Export control and data handling for maintenance imagery sent to a cloud AI

| Item | Rule (R) | Implication | Src |
|---|---|---|---|
| Civil aircraft maintenance data | V: "use" (772.1) = operation, installation (incl. on-site), maintenance (checking), repair, overhaul and refurbishing; 9E991 = technology for the development, production or use of 9A991 or 9B991 equipment, reason for control AT only (AT column 1). R: that most such data is 9E991 or EAR99, and that engine hot-section repair data can fall in higher-controlled 9E0xx entries | Cloud use is legal for most destinations but needs per-item classification. Embargoed destinations and end users are prohibited | [44][45][46] |
| EAR 734.18(a)(5) | V, corrected: sending, taking or storing unclassified technology or software is not an export if it is end-to-end encrypted (no third party holds the means of decryption), secured with FIPS 140-2 (or successor) modules or equally effective means, and not intentionally stored in a Country Group D:5 country. The "or in the Russian Federation" clause was removed by 89 FR 40371 (published 2024-05-10; gone from the eCFR text from 2024-05-30); was "D:5 country or Russia" (recalled) | A cloud AI must decrypt frames to process them, so this carve-out covers storage and transit, not processing (derived from the end-to-end definition in 734.18(b)). Processor location and staff nationality then matter | [44] |
| ITAR 22 CFR 120.54(a)(5) | V: similar end-to-end encryption carve-out for ITAR technical data, in force since 2020-03-25 (84 FR 70892); adds AES-128-comparable strength, no sending to or storage in 126.1 countries, and the recipient must be the originator, a US person in the US or otherwise authorized | Military aircraft (USML Cat. VIII aircraft, XIX gas turbine engines): plaintext processing by foreign persons is an export (derived). Use on-prem or a US-person-only environment | [47] |
| DFARS 252.204-7012 | V (read in eCFR, 48 CFR; clause MAY 2024): (b)(2)(ii)(D) an external cloud provider that stores, processes or transmits covered defense information must meet security equivalent to the FedRAMP Moderate baseline; cyber incidents reported within 72 hours | Defence MRO customers rule out consumer cloud AI | [48] |
| OEM data licences (AMM, IPC) | Proprietary; licence terms for ingestion into third-party AI not retrieved | Open question 10. Plan on-prem retrieval-augmented generation (RAG) over licensed data | — |

### F7. AR and connected-tool programs in MRO and aerospace with measured results

| Program | Device / tool | Measured result | Evidence quality | Seen | Src |
|---|---|---|---|---|---|
| GE Aviation engine assembly, torque steps | Glass EE + Upskill Skylight + Atlas Copco Saltus MWR-85TA Wi-Fi wrench | Efficiency `CONFLICT` +8–12% vs +8–11%. Torque value checked in real time before the step closes. 85% of mechanics agreed it "will reduce errors". No measured error rate | Vendor pilot | V | [49][50][51]; record `ge-aviation-skylight-torque-pilot` |
| MRO Holdings inspections | Vuzix M400 + Telepresenz | Inspection turnaround −90%; 100% digital audit trail | Vendor case study `UNVERIFIED` | V | [52] |
| HAECO remote collaboration | Smart glasses + Telepresenz | Expert response time −80%; redundant inspections and revisits −70% | Vendor case study | V | [53] |
| IIUM students, AR vs paper manual | not named | Time −54% to −71% across 3 tasks; AR group made 1 error in total | Small pilot | V | [54] |
| Part 121 operator + manufacturer (HCII 2022) | HoloLens | "Preliminary" utility only; no effect sizes | Preliminary | V | [55] |
| FAA OAM report on head-worn displays | n/a | Exists (title per URL). Content not re-read here | Report | V (URL) | [56] |
| Review of aviation-maintenance AR/VR (2025) | various | Time −30% to −40%; errors −20% to −25% (pooled) | Secondary `UNVERIFIED` | V | [57] |
| Boeing (HBR 2017): AR-guided wing-section assembly for trainees; wire harness with smart glasses | tablet AR; Glass + Skylight | Recalled: trainees `CONFLICT` 30% vs 35% faster, about 90% better first-time quality; wire harness −25% time, errors "effectively zero" | Press / vendor | R (`UNVERIFIED`: hbr.org not reachable 2026-12-04) | [58] |
| Lufthansa Technik, KLM E&M, Air France Industries, Delta TechOps, Collins | various | No measured result located (offline cycle) | — | — | open question 15 |
| Microsoft Dynamics 365 Guides (used in many HoloLens MRO pilots) | HoloLens 2 | App stops on 2026-12-31 | Vendor notice | V | record `microsoft-dynamics-365-guides` |
| Connected torque wrenches (Bluetooth/Wi-Fi) | Atlas Copco Saltus MWR-TA (Wi-Fi, used by GE). Snap-on, Norbar, Stahlwille, CDI and Tohnichi make electronic wrenches; Bluetooth models, prices and open APIs not retrieved | Not published here; HiFi BOM carries $600 `ASSUMED` | — | — | open question 7 |

Reading: no MRO program reports a measured reduction in maintenance error rate from AR. The published gains are time and audit-trail gains, plus one real-time torque check.

### F8. Physical and safety constraints

| Constraint | Value | Unit | Seen | Src | Design consequence |
|---|---|---|---|---|---|
| OSHA noise PEL (8-h TWA, 5 dB exchange) | 90 | dBA | V (eCFR Table G-16) | [59] | Hearing protection is common in hangars and universal on the ramp |
| OSHA action level (hearing conservation programme) | 85 | dBA | V (eCFR 1910.95(c)(2)) | [59] | |
| NIOSH REL (8-h TWA, 3 dB exchange) | 85 | dBA | V (criteria doc summary) | [60] | |
| Hearing-protector NRR derating for dBA use (OSHA App. B) | NRR − 7 | dB | V (eCFR 1910.95 App. B; 40 CFR 211 subpart B covers HPD labels) | [59][69] | Audio cues must be heard through plugs or muffs: use in-ear comms or bone conduction under muffs. Temple arms can break a muff seal (size of loss not retrieved) |
| Hangar noise (repo design input) | 75–95 | dBA | `ASSUMED` | [71] | R-SNS-4 targets 75 (LoFi) / 90 (HiFi) dBA for ASR. Measured hangar data not retrieved (open question 5) |
| Ramp noise near running APU or engines (repo input) | 85–110 | dBA | `ASSUMED` | [71] | Voice input on the ramp needs a close-talk or bone-conduction microphone. Prefer tap or gaze confirms |
| Hangar illuminance (repo input) | 300–1,000 | lx | `ASSUMED` | [71] | Wheel wells and nacelles are darker. Plan an illuminator or use the worker's flashlight for the camera |
| Sunlit ramp illuminance / concrete luminance | about 100,000 / 8,000 | lx / cd/m² | `ASSUMED` (repo: 100 klx × 0.25 / π) | [71] | Ramp is HiFi only. Needs dimming or ≥ 5,000-nit engines (see `research/optics-components-diy.md`) |
| ANSI/ISEA Z87.1-2020 basic impact | 25.4 mm steel ball dropped 127 cm | — | R (safetyequipment.org not reachable) | [62] | Z87 (basic) / Z87+ (high impact) marking. Display must be rated, or worn under rated protection without gaps (R-SAF-1) |
| Z87.1 high-velocity impact (spectacles / goggles / faceshields) | 45.7 / 76.2 / 91.4 (6.35 mm ball); goggles corrected from 68.6 (recalled) | m/s | `UNVERIFIED`: search extracts of two US patents quoting Z87.1 (150 / 250 / 300 ft/s); standard text not read. Now agrees with `wetlab-domain.yaml#ansi-isea-z87-1-2020-lab-splash` | [62] | Safety-wire clippings and rivet debris are real projectiles in MRO |
| Z87.1 high-mass impact | 500 g pointed projectile dropped 127 cm | — | R | [62] | |
| OSHA 1910.133 | Eye or face protection required against flying particles, molten metal, liquid chemicals, acids or caustic liquids, gases or vapors, or injurious light; side protection where objects fly. (b)(1) Z87.1-2010 / 2003 / 1989 (R-1998); (b)(2) devices shown to be at least as effective also comply (corrected from "later editions are accepted as equivalent") | — | V (eCFR; osha.gov refuses curl) | [61] | |
| Bump cap | EN 812 (protects against bumps, not falling objects) | — | R (cencenelec.eu not reachable) | [72] | Overhead work in wheel wells and under wings: head-top hardware must clear the cap. Mass on the brim |
| Confined spaces | Fuel tanks are permit-required confined spaces (OSHA 1910.146) | — | V for the definitions (eCFR 1910.146(b): confined space incl. tanks; permit space = hazardous atmosphere among others); the rule does not name fuel tanks, so the fit is derived | [63] | Exclude fuel-tank entry from scope (LoFi and HiFi) |
| Hangar electrical classification (NEC Art. 513) | Class I Div 2 within 1.5 m horizontally of engines or fuel tanks, from the floor up to 1.5 m above wings; floor to 0.45 m across the hangar; pits Div 1 | m | R (`UNVERIFIED`: nfpa.org not reachable and no allowed-host copy found; eCFR 29 CFR 1910.307(a)(1) confirms only that hangars may contain classified locations) | [64] | Unrated electronics at the engine or tank zone are a policy question for the MRO (open question 9). Only RealWear Navigator Z1 (ATEX Zone 1) and HoloLens 2 Industrial (C1D2, end of life) are rated (repo records) |
| NFPA 409 (hangars), NFPA 410 (aircraft maintenance, incl. fuel-system work) | standards | — | R | [64] | Fire-safety rules for battery charging in hangars |
| FOD programme standards | SAE AS9146; AIA NAS 412; FAA AC 150/5210-24 (airport FOD, 9/30/2010) | — | R for AS9146 / NAS 412 (sae.org, aia-aerospace.org not reachable); V for the AC title and date | [65][66] | Personal items must be controlled in FOD-critical areas. Glasses must be tethered, have captive parts and be counted as a tool (R-SAF-4) |
| FOD cost to the aerospace industry (Boeing, 1998) | about 4 | billion USD/yr | R (`UNVERIFIED`: boeing.com not reachable; AC 150/5210-24 gives no figure) | [67] | Justifies tool-count and leftover-item checks economically |
| Fluids on skin and equipment | Phosphate-ester hydraulic fluid (Skydrol-type), jet fuel, turbine oil, de-icing glycol | — | `ASSUMED` (materials compatibility not retrieved) | — | Housing, pads and lenses must resist these. Phosphate esters attack some plastics; open question 8 |
| Gloves | Nitrile (fluids) or cut-resistant gloves are routine | — | `ASSUMED` | — | No touch-only UI. Confirm by voice, head gesture or gaze, with a large physical button as fallback |
| Operating temperature of rated devices (bounds) | RealWear Navigator Z1 −20 to +55 °C; Magic Leap 2 `CONFLICT` 10–30 °C | °C | V | [70] records `realwear-navigator-z1`, `magicleap-ml2` | Ramp needs about −20 to +45 °C (`ASSUMED`). Consumer glasses rarely state below 0 °C |
| Postures | Wheel wells, nacelles, under-wing and overhead work at 20–80 cm; head pitched up 30–90° | — | `ASSUMED` | — | Camera must see the hands with the head pitched up. Nothing may protrude above the brow line to snag |

### F9. Ranked errors worth catching (frequency × consequence × detectability)

Scores 1–5 each, product shown (derived). F and C rest on F1 and F3. D is an engineering judgement of what glasses plus connected tools can see before the commit point (`ASSUMED`).

| Rank | Error | F | C | D | Score | Sensing needed | Best detection approach |
|---|---|---|---|---|---|---|---|
| 1 | Omitted part, fastener or locking device at reassembly or close-up (2574, Eastern 855, Emery 17, G-OBMM, Alaska 1282) | 5 | 5 | 4 | 100 | Close-range camera (≥ 12 px across a cotter pin or O-ring); step tracker; per-panel state | Expected-item list per closure from the AMM/IPC. "Show me" frame before the part is hidden. Hole-vs-fastener count. Block "next step" until confirmed |
| 2 | Item left behind or temporary item not removed: tools, rags, tape, covers, pins, plugs (Aeroperú 603; CAA #4, #7) | 4 | 5 | 4 | 80 | Tool count (shadow board or tags); camera sweep of the bay; ledger of temporary items | Every temporary item created during the task must be checked out before close-up or release |
| 3 | Incomplete installation: in place but not torqued, safetied, locked or connected (P&W 33%) | 5 | 5 | 3 | 75 | Connected torque wrench; torque-stripe colour; close-up of safety wire | Tie every fastener group to a torque event. Ask for a still of the safetying before close |
| 4 | Task state lost at a shift handover or interruption (2574, 5481) | 3 | 5 | 5 | 75 | Persistent task state on a server, not the glasses | Handover summary listing open items with frames; the next shift must acknowledge |
| 5 | Record error: entry missing or wrong; removal not recorded (Alaska 1282) | 4 | 4 | 4 | 64 | Event log of everything opened, removed or replaced | Auto-draft 43.9-style entries for human review and signature. "Opened → must close" ledger |
| 6 | System not restored: switch, CB, mode, gear pin, control lock (Helios 522, G-KMAM; P&W 4%) | 3 | 5 | 4 | 60 | Camera read of selectors and CBs; ledger of temporary changes | Each "set for maintenance" action creates a restore item; read it back at close |
| 7 | Torque wrong: value, units, sequence or a missed fastener | 3 | 4 | 5 | 60 | Connected wrench (D drops to 3 with dial OCR) | Value and unit check against the AMM (factor 12 for in-lb vs ft-lb); sequence pattern; calibration due date |
| 8 | Wrong part, fastener or fluid: P/N, dash number, mod status, oil or grease type (BA5390, Air Transat 236, Lion Air 610) | 3 | 5 | 3 | 45 | Label, bag, bin and data-plate OCR (2 mm characters at 40 cm); IPC effectivity | Scan at the pick and before installation. A 0.66 mm diameter difference cannot be seen: require a gauge or P/N scan |
| 9 | Lubrication or servicing omitted or wrong (Alaska 261; CAA #5) | 3 | 5 | 3 | 45 | Container OCR; coverage frame; quantity from a metered gun if connected | Pre-cue the grease spec; ask for a coverage frame of each fitting |
| 10 | Rigging error: tension, travel, cross-connection (5481, Air Astana 1388) | 2 | 5 | 3 | 30 | Tensiometer and inclinometer values (voice or OCR); temperature; video of surface motion | Table lookup with temperature; direction check during the ops test |
| 11 | Wiring discrepancy or connector not mated (CAA #3) | 3 | 4 | 2 | 24 | Connector-lock indicator; label OCR | Prompt for a frame of each connector-lock indicator |
| 12 | Unapproved method or procedure deviation (American 191) | 2 | 5 | 2 | 20 | Step tracker vs the loaded procedure | Flag deviations and require an engineering disposition. Never judge them acceptable |
| 13 | Inspection miss: cracks or corrosion (Aloha 243, UA232, Chalk's 101) | 3 | 5 | 1–2 | 15–30 | Eye tracking (HiFi) for coverage; time on each zone | Coverage map and prompts for unviewed zones. Never state "no defects" |

### F10. What the assistant must never do

1. Sign, stamp or approve return to service. Close an RII or count as the independent or second inspector (14 CFR 43.7, 43.9, 121.371(c), 145.157; EASA 145.A.48).
2. State that anything is airworthy, serviceable or "no defects found". It reports what it saw and did not see, with frames and values.
3. Write or alter an official record without a human review and an AC 120-78A-grade signature. Edit evidence after the fact, or leave a seen removal out of a draft record (14 CFR 3.403, which replaced 43.12 on 2025-11-03).
4. Show a value or step that is not from the current approved data with its doc and revision ID (43.13(a), 145.A.45). No generated torque values, no "typical" values.
5. Suggest an alternative method, part substitution or deferral. Those are engineering or inspector decisions.
6. Distract during hazardous moments: engine runs, taxi, rotating parts, work at height, jacking. Silence is the default there.
7. Send imagery or AMM content to a cloud service without export classification, customer approval and OEM-licence clearance.
8. Be used inside fuel tanks or classified zones unless rated. Replace or compromise Z87.1 protection or hearing protection. Be worn untethered.
9. Be used for individual discipline or (EU) emotion inference. MEDA and just-culture data only.

## Implications

### LoFi (<= $1,000)
- The top 7 errors (F9) need a step tracker, close-range stills and a connected or OCR'd torque reading. None of them needs world-locked overlays. A head-locked glance display plus audio is enough, as the GE pilot showed with a head-locked display and a Wi-Fi wrench.
- Camera: must resolve a cotter pin, an O-ring edge and 2 mm part-number characters at 30–50 cm. Prefer still-frame capture on request over continuous video. Add a small illuminator for wheel wells.
- Run the checker on the owned Jetson Orin NX 16 GB in the hangar. This avoids EAR/ITAR and licence questions. Cloud AI only for civil, classified-as-9E991/EAR99, customer-approved data.
- Scope LoFi to the hangar: no ramp daylight, no fuel tanks, no engine runs.
- Confirmations by voice or head gesture (gloves). ASR target 75 dBA. Most hangar workers will wear earplugs, so tones and spoken prompts must reach the ear through or under them.
- The device must be tethered, have no loose small parts, and carry a serial number so it can be counted like a tool. It sits under or over Z87.1 eyewear (R-SAF-1/4).
- Records: keep an evidence log (frames, values, timestamps, user ID) that supports the paper or electronic task card. It is not the record itself, so AC 120-78A obligations stay with the customer's system.
- A connected torque wrench is the single most valuable add-on (ranks 3 and 7). Its price and API are not yet sourced (open question 7). The fallback is dial or display OCR.

### HiFi (<= $10,000)
- Keep all safety-relevant AI on-prem (R-AI-3 = true). Plaintext processing of ITAR or defence-customer imagery cannot use the EAR/ITAR encryption carve-outs (F6).
- Eye tracking earns its place through inspection coverage (rank 13) and "did they look at the pin" evidence (ranks 1 and 3). In the EU, check AI Act Art. 5(1)(f) before inferring fatigue.
- Integrate at least 2 connected tools: a torque wrench, plus a tensiometer or inclinometer (rigging). Add tool-control tags or shadow-board vision for leftover-item checks.
- Ramp use needs: daylight contrast (dimming or ≥ 5,000-nit engine), IP54 or better, about −20 to +45 °C (`ASSUMED`), resistance to phosphate-ester fluid and fuel, a close-talk or bone-conduction mic for 90+ dBA, Z87.1 impact, and tethering.
- Record integration: export draft entries to the customer's AC 120-78A-accepted system for human e-signature. Retention ≥ 2 years (Part 145) or 3 years (EASA).
- Declare a non-HAZLOC scope. Whether a C1D2 rating is needed near engines and tanks in hangars (NEC 513) is an MRO policy question to settle before field trials.
- World-locked overlays help mainly with finding the next fastener and counting it in large panels. They are a convenience, not the primary catch mechanism.

## Open questions

1. Verify every R row: read NTSB AAR-92/04, 02/01, 04/01, 79-17, 89/03, 90/06, the Emery 17 AAR (03/01 or 03/02?), AAIB 1/92, 2/95 and 3/96, the Alaska 1282 final report, and the UPS 2976 preliminary (these two read 2026-12-04: AIR-25-04 and the DCA26MA024 preliminary report and update). Check fatalities, part numbers, the 7° travel figure and the lubrication intervals. Status 2026-12-04: all the NTSB reports listed (Emery 17 is AAR-03/02; UA232 read from the FAA-hosted copy) were read and their F3 rows are V; the AAIB reports 1/92, 2/95 and 3/96 (www.gov.uk refused) were checked only through the CAA CAP 715/716 summaries, so the BA5390 0.026 in / 0.1 in figures and the 6 short bolts are still R. Aeroperú 603 and Air Astana 1388 still need an allowed-host source.
2. Verify the Graeber & Marx 56/30/8/6 split, its omission sub-type percentages, and the P&W 1992 IFSD shares in Reason (1997) and ICAO Doc 9824. Confirm Rankin's 15% / 20–30% / 50% in Boeing Aero Q2 2007. Status 2026-12-04: the split, the sub-type shares and the 15% (Boeing 1995, 39 of 264 accidents) are V via CAA CAP 716/718; the P&W table and the 20–30% / 50% shares remain R because www.icao.int (Cloudflare 403) and boeing.com (proxy) could not be read.
3. Retrieve CAP 1367's event-type shares, and any newer CAA or EASA maintenance-occurrence analysis (2018–2026) with percentages.
4. Search FAA DRS and the EASA library for guidance that names augmented reality, smart glasses or AI in maintenance. Include any EASA NPA on AI trustworthiness and the FAA AI roadmap's current version. Does AC 120-72A exist, and with what date? (Partly answered 2026-12-04: AC 120-72A exists, dated 4/11/17; the FAA roadmap read is Version I of 2024-07-23 and has no AR content; EASA plans Part-AI under RMT.0742, NPA status not checked; drs.faa.gov is not reachable from this sandbox.)
5. Measure (or find NIOSH HHE data on) A-weighted noise at the mechanic's position in a hangar (GPU, rivet gun, drill) and on the ramp (APU running, engine idle at 15 m).
6. Find the hangar illuminance recommendation (EN 12464-1 aircraft-hangar rows; FAA HF Guide) and measure lux in a wheel well and a nacelle.
7. List Bluetooth/Wi-Fi torque wrenches with an open data interface (BLE GATT, SDK or serial) and a price below $500: Snap-on, Norbar, Stahlwille, CDI, Tohnichi (CEM-BTD), Atlas Copco Saltus MWR-TA. Check whether each has calibration certificates traceable per 145.109.
8. Is polycarbonate, nylon or TPU in eyewear compatible with Skydrol LD-4/5, Jet A, MIL-PRF-23699 oil and de-icing glycol? Check resin makers' chemical-resistance charts.
9. Under NEC 513 or local codes, do MROs allow unrated wearables within 1.5 m of engines and fuel tanks? Ask 2–3 MRO safety managers.
10. Do Boeing, Airbus, Embraer and ATR data licences (MyBoeingFleet, AirN@v/Skywise) allow loading AMM/IPC content into an on-prem AI index? Do they allow a cloud one?
11. How would BIS classify typical civil maintenance video (9E991 vs EAR99)? Is there published BIS guidance on cloud AI processing of controlled technology?
12. Measure the smallest feature the candidate cameras resolve at 30–80 cm and 10°/s head motion: cotter-pin legs, safety-wire twists, O-ring edge.
13. Are there per-opportunity error rates (errors per 1,000 fasteners or torque events) in MEDA data, NASA ASRS or the HFACS-ME literature, to replace the `ASSUMED` rates in `assistant/procedures/am*.yaml`?
14. Is the AIA NAS 412 or AS9146 rule for personal items in FOD-critical areas met by a lanyard-tethered head-worn device? What do MROs require?
15. Did Lufthansa Technik, KLM E&M, AFI, Delta TechOps or Collins publish measured time or error results for AR or connected tools (2018–2026)?

## Sources

1. Reason, J. & Hobbs, A. (2003). *Managing Maintenance Error: A Practical Guide*. Ashgate, now Routledge. https://www.routledge.com (title search). R
2. Reason, J. (1997). *Managing the Risks of Organizational Accidents* (tables of Graeber & Marx and P&W 1992). Ashgate / Routledge. https://www.routledge.com. R
3. Rankin, W., Hibit, R., Allen, J., Sargent, R. (2000). Development and evaluation of the Maintenance Error Decision Aid (MEDA) process. *Int. J. Industrial Ergonomics* 26(2):261–276. https://doi.org/10.1016/S0169-8141(99)00070-0. Citation (title, authors, volume, pages, Aug 2000) V 2026-12-04 via https://api.crossref.org/works/10.1016/S0169-8141(99)00070-0; content not read (sciencedirect.com not an allowed host)
4. Rankin, W. (2007). MEDA Investigation Process. *Boeing Aero* Q2 2007. https://www.boeing.com/commercial/aeromagazine. R (host refused by the session proxy)
5. ICAO Doc 9824-AN/450, *Human Factors Guidelines for Aircraft Maintenance Manual* (2003). https://www.icao.int. R (not read: www.icao.int returns a Cloudflare 403 to curl; number, title and year confirmed in CAP 716 [6], PDF p. 72)
6. UK CAA CAP 716, *Aviation Maintenance Human Factors (EASA / JAR145 Approved Organisations)* (18 December 2003). https://www.caa.co.uk/publication/download/12242 (App. D PDF p. 153–154: maintenance-error statistics; App. K PDF p. 183–185: MEDA form rev g); landing page https://www.caa.co.uk/our-work/publications/documents/content/cap-716/. V 2026-12-04
7. UK CAA CAP 1367, *Aircraft Maintenance Incident Analysis* (January 2016). https://www.caa.co.uk/publication/download/15541 ; landing page https://www.caa.co.uk/our-work/publications/documents/content/cap1367/. V 2026-12-04 (free PDF; event-type shares not extracted)
8. UK CAA CAP 718, *Human Factors in Aircraft Maintenance and Inspection* (previously ICAO Digest No. 12) (24 January 2002). https://www.caa.co.uk/publication/download/12248 (ch. 2 PDF p. 16–17). V 2026-12-04
9. FAA-H-8083-30B, *Aviation Maintenance Technician Handbook – General*, ch. 14 Human Factors (Dirty Dozen PDF p. 625 and 636; PEAR p. 632). https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amtg_handbook.pdf. V 2026-12-04
10. FAA AC 120-72A, *Maintenance Human Factors Training* (4/11/17), https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-72A.pdf ; it cancels AC 120-72, *Maintenance Resource Management Training* (9/28/00), https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-72.pdf. V 2026-12-04
11. ATSB AR-2008-055, *An overview of human factors in aviation maintenance* (Hobbs). https://www.atsb.gov.au. R
12. NTSB AAR-92/04, Continental Express 2574 (scanned; read by OCR). https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR9204.pdf (exec. summary PDF p. 4; injuries table p. 10; 47 screws p. 18). V 2026-12-04
13. AAIB reports 1/92 (G-BJRT, BA5390), 2/95 (G-KMAM), 3/96 (G-OBMM). https://www.gov.uk/aaib-reports. R (not read: www.gov.uk and assets.publishing.service.gov.uk refused by the session proxy; summaries read in CAP 715 [75] and CAP 716 [6])
14. https://en.wikipedia.org/wiki/British_Airways_Flight_5390. R (en.wikipedia.org refused by the session proxy)
15. NTSB AAR-04/01, Air Midwest 5481. https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0401.pdf (exec. summary PDF p. 12; D6 date p. 32; finding 5 p. 140). V 2026-12-04
16. NTSB AAR-02/01, Alaska Airlines 261. https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0201.pdf (exec. summary PDF p. 14; lubrication-interval history 1.6.3.2.1.2, p. 46–47). V 2026-12-04
17. NTSB AAR-03/02, Emery Worldwide 17. https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0302.pdf (exec. summary PDF p. 10). V 2026-12-04
18. NTSB AAR-84/04, Eastern Air Lines 855 (scanned; read by OCR). https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR8404.pdf (abstract PDF p. 2; synopsis p. 6). V 2026-12-04
19. FAA Lessons Learned, Helios Airways 522 (5B-DBY). https://www.faa.gov/lessons_learned/transport_airplane/accidents/HCY522. V 2026-12-04 (AAIASB report not read)
20. https://en.wikipedia.org/wiki/Aeroper%C3%BA_Flight_603. R (en.wikipedia.org refused by the session proxy; no FAA Lessons Learned entry)
21. https://en.wikipedia.org/wiki/Air_Astana_Flight_1388. R (en.wikipedia.org refused by the session proxy; GPIAAF report not on an allowed host)
22. GPIAA final report, Air Transat 236, A330-243 C-GITS (copy on the FAA Lessons Learned site). https://www.faa.gov/sites/faa.gov/files/2022-11/AirTransat236_AccidentReport.pdf (injuries PDF p. 11; engine change p. 10, 16–17). V 2026-12-04
23. FAA Lessons Learned, Japan Air Lines 123 (JA8119). https://www.faa.gov/lessons_learned/transport_airplane/accidents/JA8119. V 2026-12-04 (Japan AAIC report not read)
24. NTSB AAR-79-17, American Airlines 191 (scanned; read by OCR). https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR7917.pdf (synopsis PDF p. 5). V 2026-12-04
25. NTSB AAR-89/03, Aloha Airlines 243 (scanned; read by OCR). https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR8903.pdf (exec. summary PDF p. 6). V 2026-12-04
26. NTSB AAR-90/06, United Airlines 232 (copy on the FAA Lessons Learned site; the ntsb.gov path AAR9006.pdf returns an HTML page). https://www.faa.gov/sites/faa.gov/files/2022-11/AccidentReportUAL232.pdf (exec. summary PDF p. 6; injuries table and 49 CFR 830.2 footnote p. 11). V 2026-12-04
27. NTSB AAR-07/04, Chalk's Ocean Airways 101. https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR0704.pdf (exec. summary PDF p. 9). V 2026-12-04
28. https://en.wikipedia.org/wiki/Lion_Air_Flight_610. R (not reachable from this sandbox; see [73] for the verified facts)
29. NTSB AIR-25-04 (adopted 2025-06-24), Alaska Airlines 1282, DCA24MA063. https://www.ntsb.gov/investigations/AccidentReports/Reports/AIR2504.pdf (executive summary, pp. x–xi / PDF pp. 10–11); https://www.ntsb.gov/investigations/Pages/DCA24MA063.aspx. V 2026-12-04
30. NTSB DCA26MA024, UPS 2976. https://www.ntsb.gov/investigations/Pages/DCA26MA024.aspx ; preliminary report https://www.ntsb.gov/investigations/Documents/Preliminary%20Report%20DCA26MA024.pdf (PDF pp. 9–10); investigative update https://www.ntsb.gov/investigations/Documents/DCA26MA024%20Investigative%20Update.pdf. V 2026-12-04
31. 14 CFR Part 43 (eCFR, current to 2026-12-02). https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-43 ; 43.9: https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-43/section-43.9#p-43.9(a). V 2026-12-04
32. 14 CFR Part 65. https://www.ecfr.gov/current/title-14/chapter-I/subchapter-D/part-65/subpart-D/section-65.81. V 2026-12-04
33. 14 CFR Part 91 (91.417). https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-91/subpart-E/section-91.417. V 2026-12-04
34. 14 CFR Part 121 subpart L (121.361–121.380). https://www.ecfr.gov/current/title-14/chapter-I/subchapter-G/part-121/subpart-L/section-121.371 ; 121.380: https://www.ecfr.gov/current/title-14/chapter-I/subchapter-G/part-121/subpart-L/section-121.380#p-121.380(c)(1). V 2026-12-04
35. 14 CFR Part 135 subpart J. https://www.ecfr.gov/current/title-14/chapter-I/subchapter-G/part-135. V 2026-12-04 (135.427, 135.429(c), 135.439 headings and text)
36. 14 CFR Part 145. https://www.ecfr.gov/current/title-14/chapter-I/subchapter-H/part-145 ; 145.219: https://www.ecfr.gov/current/title-14/chapter-I/subchapter-H/part-145/subpart-E/section-145.219#p-145.219(c). V 2026-12-04
37. FAA AC 120-78A, electronic signatures, recordkeeping and manuals (6/22/16). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-78A.pdf (para 2-2, pp. 8–9). V 2026-12-04
38. FAA AC 43.13-1B with change 1, *Acceptable Methods, Techniques and Practices – Aircraft Inspection and Repair* (9/8/98). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_43.13-1B_w-chg1.pdf (paras 7-166, p. 7-41, and 7-181, p. 7-44). V 2026-12-04
39. FAA AC 120-16G, *Air Carrier Maintenance Programs* (1/4/16), https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-16G.pdf ; AC 120-79A (CASS, 09/07/10, change 1 05/17/13), https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-79A_CHG_1.pdf. V 2026-12-04
40. FAA, *Roadmap for Artificial Intelligence Safety Assurance, Version I* (2024-07-23). https://www.faa.gov/aircraft/air_cert/step/roadmap_for_AI_safety_assurance (serves the PDF). V 2026-12-04
41. EASA Easy Access Rules for Continuing Airworthiness, Sep 2025 (Part-145: 145.A.45 p.394, 145.A.48 p.400, AMC4 145.A.48(c)(2) p.402, 145.A.55 p.413). https://www.easa.europa.eu/en/downloads/95788/en ; index https://www.easa.europa.eu/en/document-library/easy-access-rules/easy-access-rules-continuing-airworthiness. V 2026-12-04
42. EASA AI Roadmap 2.0 (May 2023), https://www.easa.europa.eu/en/downloads/137919/en ; EASA AI Concept Paper Issue 02 (March 2024), https://www.easa.europa.eu/en/downloads/139504/en (levels figure, PDF p.13). V 2026-12-04
43. Regulation (EU) 2024/1689 (AI Act). https://eur-lex.europa.eu/eli/reg/2024/1689/oj. R (eur-lex.europa.eu not reachable from this sandbox)
44. 15 CFR 734.18 (EAR, activities that are not exports). https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-734/section-734.18. V 2026-12-04
45. 15 CFR 772.1 (EAR definitions: "use"). https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-772/section-772.1. V 2026-12-04
46. 15 CFR 774 Supp. 1 (CCL Category 9: 9A991, 9E991). https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-774. V 2026-12-04 (9E991 entry)
47. 22 CFR 120.54 (ITAR, activities that are not exports); USML 22 CFR 121.1. https://www.ecfr.gov/current/title-22/chapter-I/subchapter-M/part-120/section-120.54. V 2026-12-04
48. DFARS 252.204-7012 (48 CFR). https://www.ecfr.gov/current/title-48/chapter-2/subchapter-H/part-252/subpart-252.2/section-252.204-7012. V 2026-12-04 (www.acquisition.gov not reachable)
49. https://www.ge.com/news/reports/smart-specs-ok-glass-fix-jet-engine. V
50. https://aviationweek.com/upskill-unveils-ge-aviation-smart-glasses-pilot. V
51. https://artillry.co/wp-content/uploads/2020/08/Upskill-GE-Aviation-Case-Study.pdf. V
52. https://telepresenz.com/wp-content/uploads/tp-legacy/casestudies/casestudies-aviation-tp-aviation-1.pdf. V
53. https://telepresenz.com/case-studies/haeco-aviation-mro-remote-collaboration/. V
54. https://irep.iium.edu.my/130940/. V
55. https://api.crossref.org/works/10.1007%2F978-3-031-06015-1_16. V
56. https://www.faa.gov/dataresearch/research/medhumanfacs/oamtechreports/operational-human-factors-considerations-head. V
57. https://www.researchgate.net/publication/394402997_A_Review_and_Innovation_Proposal_on_VRAR_Technologies_for_Aircraft_Maintenance_Training_and_Operations. V
58. Porter, M. & Heppelmann, J. (2017). A Manager's Guide to Augmented Reality. *Harvard Business Review*. https://hbr.org/2017/11/a-managers-guide-to-augmented-reality. R
59. 29 CFR 1910.95 (OSHA occupational noise, incl. Appendix B). https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.95 (refuses curl); read in eCFR: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-G/section-1910.95. V 2026-12-04
60. NIOSH 98-126, *Criteria for a Recommended Standard: Occupational Noise Exposure*. https://www.cdc.gov/niosh/docs/98-126/pdfs/CriteriaDoc_98-126.pdf (summary). V 2026-12-04
61. 29 CFR 1910.133 (OSHA eye and face protection). https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.133 (refuses curl); read in eCFR: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-I/section-1910.133. V 2026-12-04
62. ANSI/ISEA Z87.1-2020, *Occupational and Educational Personal Eye and Face Protection Devices*. https://safetyequipment.org. R (not reachable; high-velocity speeds cross-checked only against search extracts of US patents 7967435 and 8342679, image-ppubs.uspto.gov not reachable)
63. 29 CFR 1910.146 (permit-required confined spaces). https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.146 (refuses curl); read in eCFR: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-J/section-1910.146. V 2026-12-04 (definitions)
64. NFPA 70 (NEC) Article 513 (aircraft hangars); NFPA 409 (aircraft hangars); NFPA 410 (aircraft maintenance). https://www.nfpa.org. R (not reachable). Related, V 2026-12-04: 29 CFR 1910.307(a)(1) lists aircraft hangars among hazardous (classified) locations, https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-S/subject-group-ECFR63ab49e215d9639/section-1910.307
65. SAE AS9146 (FOD prevention programme requirements); AIA NAS 412 (FOD prevention). https://www.sae.org ; https://www.aia-aerospace.org. R (neither host reachable)
66. FAA AC 150/5210-24, *Airport Foreign Object Debris (FOD) Management* (9/30/2010). https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_150_5210-24.pdf. V 2026-12-04 (title, date)
67. Boeing *Aero* 01 (1998), "Foreign Object Debris and Damage Prevention". https://www.boeing.com/commercial/aeromagazine. R (not reachable)
68. ISO 6789-1:2017, hand torque tools: requirements and conformance. https://www.iso.org/standard/62549.html. R (iso.org and norbar.com serve a Cloudflare challenge to curl)
69. 40 CFR 211 subpart B (hearing-protector NRR labelling). https://www.ecfr.gov/current/title-40/chapter-I/subchapter-G/part-211. V 2026-12-04 (subpart B = Hearing Protective Devices)
70. Repo records, verified 2026-12-04: `data/enterprise-ar-headsets.yaml` (`realwear-navigator-z1`, `microsoft-hololens-2-industrial`, `magicleap-ml2`, `microsoft-dynamics-365-guides`, `ge-aviation-skylight-torque-pilot`). V
71. Repo design inputs: `requirements/use-cases.md` and `requirements/requirements.yaml` (setting values, all `ASSUMED`).
72. EN 812:2012, industrial bump caps (CEN). https://www.cencenelec.eu. R (not reachable)
73. NTSB Safety Recommendation Report ASR-19-01 (2019), *Assumptions Used in the Safety Assessment Process and the Effects of Multiple Alerts and Indications on Pilot Performance* (Lion Air 610 facts on p.2). https://www.ntsb.gov/investigations/AccidentReports/Reports/ASR1901.pdf. V 2026-12-04
74. 14 CFR 3.403, falsification, reproduction, alteration, or omission (replaced 43.12 and 145.12 on 2025-11-03). https://www.ecfr.gov/current/title-14/chapter-I/subchapter-A/part-3/subpart-D/section-3.403. V 2026-12-04
75. UK CAA CAP 715, *An Introduction to Aircraft Maintenance Engineering Human Factors for JAR 66* (22 January 2002). https://www.caa.co.uk/publication/download/12244 (ch. 1 PDF p. 18–19: BA5390, G-KMAM, G-OBMM, Aloha; ch. 8 PDF p. 114–115: Reason's 122-incident split and bolt-and-nuts example). V 2026-12-04

## Verification log (2026-12-04)

Two verifiers checked the recalled (`UNVERIFIED`) values of this note and `data/aviation-mx-domain.yaml` against primary sources on allowed hosts. An auditor then re-opened a sample of their edits.

**Verifier outcomes.** 77 checks reported: **46 confirmed, 13 corrected, 18 unreachable, 0 not found**. The second verifier re-reported 6 items that the first had already edited (Alaska 1282, 43.9 / 121.371, EAR 734.18, 9E991 / ITAR 120.54, the Z87.1 goggle speed, NEC 513), so the counts include those twice. The 13 corrections were:
- the omission sub-types (shares added; "items missing" replaces "spacers or washers missing");
- the BA5390 part numbers (the thin bolts were the 8Cs);
- the Emery 17 report number (AAR-03/02);
- the Air Transat 236 modification status (pre-mod replacement engine, post-mod pump and fuel tube);
- EAR 734.18(a)(5): the Russia clause is gone (reported twice);
- the UPS 2976 fatalities (14, new spec);
- 43.12, which is now 14 CFR 3.403;
- 145.109(b): "a standard acceptable to the FAA", not NIST;
- AC 120-72A (4/11/17), which cancels AC 120-72;
- EASA 145.A.48: independent inspection is one AMC option, not a rule requirement;
- the Z87.1 goggle speed: 68.6 became 76.2 m/s, still `UNVERIFIED`;
- 1910.133(b)(2): a later edition qualifies only through "at least as effective".

**Sample audited: 34 confirmed or corrected checks.** Selection started with what other files cite:
- R-AI-3, which `requirements/requirements.yaml` bases on this note's export-control rows (EAR 734.18, 772.1 / 9E991, ITAR 120.54, DFARS 7012);
- the NRR derating that `research/sensing-compute-power.md` reuses;
- the Graeber & Marx mix named in backlog B-18;
- the role and record rules behind the safety invariants.

No design `params.yaml` and no constant in `assistant/sim/model.yaml` cites a record of this note. R-SAF-4 cites the note for FOD, but AS9146 stayed unreachable, so nothing there could be audited. Every source below was re-opened with curl on an allowed host: www.caa.co.uk, www.ntsb.gov, www.faa.gov, www.easa.europa.eu, and www.ecfr.gov through its versioner API.

| # | Check (outcome) | Source re-opened | Audit result |
|---|---|---|---|
| 1 | Graeber & Marx 122 / 56 / 30 / 8 / 6 (confirmed) | CAP 718 PDF p. 16–17; CAP 715 p. 114; CAP 716 p. 153 ("other (8%)") | Upheld |
| 2 | Omission sub-types 22/13/11/10/10/10/7/3 % (corrected) | CAP 716 App. D p. 6, PDF p. 154 | Upheld |
| 3 | Boeing 1995: 15 % (39 of 264), 1982–1991 (confirmed) | CAP 716 PDF p. 154 | Upheld |
| 4 | MEDA: 8 error types, 11 factor groups A–K (confirmed) | CAP 716 App. K, PDF p. 183–185 | Upheld |
| 5 | UK CAA 1992 top 7, rank order (confirmed) | CAP 718 PDF p. 16; CAP 716 Table 2, PDF p. 153 | Upheld |
| 6 | Reason: 8 nuts A–H, 1 way out, "about 40,000" ways back (confirmed) | CAP 715 PDF p. 114–115 | Upheld |
| 7 | CAP 1367: free PDF dated January 2016, colophon 2015, 60 pp. (confirmed) | CAA landing page → /publication/download/15541 | Upheld |
| 8 | BA5390: 84 of 90 undersize; 7D removed, 8D required, 8Cs "longer but thinner" (confirmed + corrected) | CAP 715 PDF p. 19 | Upheld |
| 9 | G-OBMM: both engines, landed safely, 23 Feb (footnote says 25 Feb) (confirmed) | CAP 715 PDF p. 18–19 and p. 114 footnote | Upheld |
| 10 | G-KMAM: 26 Aug 1993, landed safely (confirmed) | CAP 715 PDF p. 18–19 | Upheld |
| 11 | Continental Express 2574: 14 fatal, 47 screws (confirmed) | NTSB AAR-92/04, scanned, own OCR of PDF p. 10 (Fatal: 2 + 1 + 11 = 14) and p. 18 ("none of the 47 screws") | Upheld |
| 12 | Air Midwest 5481: 21 killed; 7° nose-down, about one-half; D6 check 2003-01-06 (confirmed) | AAR-04/01 PDF p. 12, 32, 140 | Upheld |
| 13 | Alaska 261: 88 killed; 500 FH (1987) to about 2,550 FH (8 months, 1996), with the stepwise history (confirmed) | AAR-02/01 PDF p. 14, 46–47 | Upheld. The NTSB analysis (report p. 147, PDF p. 161) itself compares 2,550 FH with the 1987 interval of 500 FH ("more than 400 percent greater"). So `lube_interval_before_fh` = 500 is the NTSB's baseline, not the 1,600 FH in force just before 1996, and the record notes say so |
| 14 | Emery 17: 3 killed, report AAR-03/02 (corrected) | AAR-03/02 PDF p. 1, 10 | Upheld |
| 15 | United 232: 111, with the 49 CFR 830.2 footnote (confirmed) | FAA-hosted AAR-90/06 PDF p. 6, 11 | Upheld |
| 16 | Air Transat 236: 0 fatal, 2 serious; pre-SB loaned engine, post-mod pump P/N 974976 on the carry-forward list, FK30383 / LJ51006 chafe (confirmed + corrected) | GPIAA report PDF p. 10, 11, 16–17 | Upheld |
| 17 | JAL 123: 520 (confirmed) | FAA Lessons Learned JA8119 | Upheld. **Upgraded**: the same page gives the 1978-06-02 tail strike and the plate "divided … in two pieces", so the F3 row and the record no longer mark these R |
| 18 | Helios 522: 121; selector left in MAN (confirmed) | FAA Lessons Learned HCY522 | Upheld |
| 19 | Lion Air 610: 189; DFDR left AOA about 20° higher (confirmed) | NTSB ASR-19-01 p. 2 | Upheld |
| 20 | Alaska 1282: 0 fatal (1 FA + 7 minor); 4 bolts missing; no removal record; no QA (confirmed) | NTSB AIR-25-04 PDF p. 10–11 | Values upheld. **Fixed citation**: the removal-record and QA facts are on p. xi, not p. x (record notes, F3 row, source [29]) |
| 21 | UPS 2976: 14 (3 crew + 11 on the ground), 23 injured on the ground, ongoing (corrected) | NTSB DCA26MA024 page (updated 1/14/2026) | Upheld |
| 22 | 43.9(a): 4 elements, (3) only if not the approver (confirmed) | eCFR title 14, 2026-12-02 | Upheld |
| 23 | 43.12 [Reserved] from 2025-11-03; 3.403(a)–(c) (corrected) | eCFR text and versions API | Upheld |
| 24 | 145.109(b) wording (corrected); 145.219(c) 2 years (confirmed) | eCFR; versions API shows the 2026-11-10 version | Upheld |
| 25 | 121.371(c); 121.380(c)(1) and 91.417(b)(1) 1 year (confirmed) | eCFR | Upheld |
| 26 | EAR 734.18(a)(5): D:5 only (corrected) | eCFR full text on 2024-05-09, 2024-05-10, 2024-05-30 and current | Value upheld. **Fixed date**: 89 FR 40371 was published 2024-05-10, but the eCFR text keeps the Russia clause on 2024-05-10 and drops it from 2024-05-30. Record and F6 row reworded |
| 27 | 772.1 "use"; 9E991 AT only, AT column 1, TSR N/A (confirmed) | eCFR title 15 | Upheld |
| 28 | ITAR 120.54(a)(5)(i)–(v), (b)(2); first in force 2020-03-25 (84 FR 70892) (confirmed) | eCFR title 22 and versions API | Upheld |
| 29 | DFARS 252.204-7012 (MAY 2024): (b)(2)(ii)(D) FedRAMP Moderate equivalent; 72 h (confirmed) | eCFR title 48 | Upheld |
| 30 | 1910.95 App. B: subtract 7 dB from the NRR (confirmed) | eCFR title 29 | Upheld |
| 31 | 1910.133(b)(1) Z87.1-2010 / 2003 / 1989 (R-1998); (b)(2) (corrected) | eCFR title 29 | Upheld |
| 32 | EASA 145.A.48(c)(1)–(2); AMC4 "one possible error-capturing method"; AMC3 list; 145.A.55(a)(3) 3 years (corrected + confirmed) | EASA EAR Continuing Airworthiness (Sep 2025) PDF p. 400–402, 413 | Upheld |
| 33 | AC 120-72A, 4/11/17, cancels AC 120-72 of 28 Sep 2000 (corrected) | faa.gov PDF p. 1 | Upheld |
| 34 | AC 43.13-1B para 7-166 (≤ 3 threads exposed, ≤ 4 inside at initial installation), 7-181b (≤ 3 after safetying) (confirmed) | faa.gov PDF p. 349, 351 | Upheld |

**Result: 34 sampled; 32 upheld as edited, 2 fixed (wording or citation only, value kept: the EAR date and the Alaska 1282 page), 0 reverted.** One recalled detail was upgraded to V (JAL 123). Not in the sample: the ICAO Doc 9824 number was also seen second-hand in CAP 716 PDF p. 72 ("9824-AN/450"), as the verifier said. One audit web search (allowed hosts only) found no copy of the Z87.1 high-velocity table. A CDC search extract quotes only the 1968 drop-ball test (1 in ball, 50 in), so the Z87.1 values stay `UNVERIFIED`.

**Hosts the verifiers wanted:**
- www.icao.int is on the allowed list, but Cloudflare returns 403 to curl. ICAO Doc 9824 would check the Pratt & Whitney 1992 IFSD table (120 events; 33 / 14.5 / 11 / 11 / 6.5 / 6 / 4 %).
- assets.publishing.service.gov.uk and www.gov.uk: AAIB reports 1/92, 2/95 and 3/96.
  - 1/92 (BA5390): the 0.026 in diameter and 0.1 in length shortfalls, the 6 short bolts, the A211 part numbers and the injuries.
  - 2/95: the G-KMAM operator.
  - 3/96: the G-OBMM date (23 vs 25 Feb).
- www.boeing.com:
  - Boeing Aero Q2 2007 (Rankin) would check the 20–30 % IFSD and 50 % delay/cancellation maintenance shares.
  - Boeing Aero 01 (1998) would check the FOD cost of about $4B/yr.
- en.wikipedia.org, or the Peru CIAA / Portugal GPIAAF sites: Aeroperú 603 (70 fatalities, tape on the static ports) and Air Astana 1388 (0 fatalities, reversed aileron cables).
- safetyequipment.org or webstore.ansi.org (ANSI/ISEA Z87.1-2020 text): the impact test values, which would fully settle the goggle high-velocity speed (76.2 vs 68.6 m/s CONFLICT).
- image-ppubs.uspto.gov: the patents whose search extracts quote the Z87.1 high-velocity speeds.
- www.nfpa.org: the NEC Art. 513 hangar Class I Div 2 distances (1.5 m / 1.5 m / 0.45 m).
- knkt.go.id: the Lion Air 610 final report (21° AOA bias, off-site repair, post-installation test).
- eur-lex.europa.eu: the AI Act Art. 5(1)(f) wording and the 2025-02-02 application date.
- www.iso.org and www.norbar.com (Cloudflare challenge): the ISO 6789-1:2017 permissible deviation table (4 % / 6 %).
- www.sae.org and www.aia-aerospace.org: the AS9146 / NAS 412 personal-item rules for FOD-critical areas.
- drs.faa.gov: a search for FAA guidance on AR, smart glasses or AI in maintenance.
- www.cencenelec.eu: the EN 812 scope.
- hbr.org: the Porter & Heppelmann 2017 Boeing AR figures.
- www.osha.gov is on the allowed list, but its CloudFront refuses curl (403). The eCFR copies were used instead.

**Still `UNVERIFIED` (34 spec values in 10 records):**
- `pw-1992-ifsd-maintenance-causes`: all 8 values;
- `boeing-meda-maintenance-error-share`: 20 / 30 / 50 %;
- `accident-ba5390`: fatalities 0, 6 short bolts, 0.026 in (and the derived 0.66 mm), 0.1 in;
- `accident-aeroperu-603`: 70;
- `accident-air-astana-1388`: 0;
- `accident-lion-air-610`: 21° bias;
- `eu-ai-act-2024-1689`: 2025-02-02;
- `ansi-isea-z87-1-2020-impact-tests`: all 8 values;
- `nfpa-70-art-513-aircraft-hangars`: 1.5 / 1.5 / 0.45 m;
- `boeing-fod-industry-cost`: $4B;
- `iso-6789-1-2017-torque-tools`: 4 / 6 %.

Notes-only items without spec values also remain recalled: AS9146 / NAS 412 content, EN 812 scope, the HBR 2017 Boeing figures, the CAP 1367 event-type shares (not extracted), the Emery 17 hardware list, the American 191 forklift detail and the Excalibur operator name.

**Checks run after the audit:**
- the YAML parses;
- `python3 -m calc.sources`: 0 source errors (399 data records);
- `python3 -m pytest -q eval`: 6 passed.
