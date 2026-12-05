# Human-subjects approval path and people budget for the program's pilots

- **Topic:** whether the seeded-error pilot (`research/pilot-protocol.md`) needs IRB review, the cheapest compliant
  path, the consent and retention terms, a people budget that replaces the ASSUMED ~$22k, and the decisions only the
  user can make. Critique c005 findings #9 (no human-subjects path or people budget) and #12 (no data-handling sheet).
- **Date researched:** 2026-12-05
- **Role:** researcher (cycle 5 side lane `human-subjects-data-sheet`)
- **Cycle:** 5
- **Structured records:** `data/human-subjects.yaml` (31 records). The `hs-*` records hold the review rules, fees,
  wages and the people budget; the `dh-*` records hold the cloud and site facts used by the companion sheet
  `designs/data-handling.md`.
- **Method.** Marks used below:
  - **R**: read by this worker today from the primary page. The eCFR was read through the versioner API (current to
    2026-12-03), the FDA expedited-review page and the Anthropic pages with curl, and the Ego4D PDF from arxiv.org.
  - **S**: read today by a scout from the primary page, not re-read here.
  - **E**: search-engine extract only, so UNVERIFIED. The fee, wage and turnaround hosts did not answer from this
    sandbox (www.bls.gov and www.onetonline.org were tried here; research.rutgers.edu, www.bumc.bu.edu,
    www.wcgclinical.com and www.hhs.gov by scout 1).
  - **C**: computed here (the arithmetic is in the src of `hs-people-budget-lofi-pilot`).
  - `ASSUMED`: a planning value no source gives, with what replaces it.
  - Web searches used by this worker: 4.

## Summary

The pilot is human-subjects research (45 CFR 46.102(l)). The Common Rule binds it only if a federal agency funds or
regulates it (46.101(a)), and FDA's IRB rule does not reach it (21 CFR 56.101(a)). Gate 0 still requires review, so
the cheapest compliant path is a voluntary IRB of record. The pilot can be exempt under 46.104(d)(3)(i)(C), with
limited IRB review of privacy, but only if the IRB finds the worn kit "benign". Otherwise it goes to expedited
categories 6 and 7. Both routes need the same protections: no supervisor sees identifiable video, and no data is used
for discipline. Sourced IRB fees run $1,000-6,099 (extracts). The top of that range is above the protocol's ASSUMED
$0-2,000. The people budget rises from about $22.2k to $28.4k-36.1k (wages only; section 6), mostly because
experimenter time was never costed. Seven decisions belong to the user.

## 1. What review must cover

| What the pilot does | Detail | Source |
|---|---|---|
| Records participants | Two capture nodes, each recording 1080p30 video with audio | `research/pilot-protocol.md` 5.1 |
| Logs head-camera frames | A downscaled JPEG (1152 x 648, ASSUMED) at every observation and 1 per second otherwise, to an encrypted SD card | `research/pilot-protocol.md` 5.1 |
| Incomplete disclosure | Embedded seeds the wearer is not told about; debrief after the last session, with an offer to withdraw the data | `research/pilot-protocol.md` 2.4 |
| Sends images to a cloud API (LoFi) | One image per call every 5 s, 720 calls per hour, to Claude Haiku 5.5 | `designs/lofi/design.md` sections 1 and 11; Gate 0 item 1 |
| Shares a head-worn device | Own protector per participant; G2 frame cleaned between participants | Gate 0 item 1 |
| People | 24 wet-lab and 22 aircraft participants, 2 sessions each | `data/pilot-protocol.yaml#pilot-plan-lofi`; protocol 2.1 |

The user's own M30 bench test is not human-subjects research; Gate 0 gates only the pilot (cycles/c005/critique.md,
"Dropped or changed").

## 2. Decision tree

| # | Question | Answer for this pilot | Source |
|---|---|---|---|
| 1 | Is it research? | **Yes.** It is a systematic investigation designed to contribute to generalizable knowledge: preregistered hypotheses, a frozen analysis commit, and seeded errors with known denominators. The participants are living people studied through intervention and interaction. A quality-improvement label does not remove it: QI that also has a research purpose is covered. | 46.102(l), 46.102(e)(1) (R); protocol 7.4-7.5; OHRP QI FAQ (E) |
| 2 | Does the Common Rule bind it by law? | **Only if federal money or regulation is involved:** a grant, a contract, a federal lab, or a university sub-award. A privately funded study at a private host is outside it. Since 2018 an institution can no longer extend its FWA to unfunded research. State law still applies. | 46.101(a), 46.101(f) (R); 2018-rule overview (E) |
| 3 | Does FDA's IRB rule apply? | **No.** The pilot supports no FDA application, and the glasses claim no medical use. | 21 CFR 56.101(a) (R) |
| 4 | Is review needed anyway? | **Yes.** Gate 0 requires IRB or ethics approval before the first participant. Host institutions and journals expect it too (ASSUMED: no policy was read). Investigators should not grant themselves an exemption. | protocol section 3 (Gate 0); OHRP exempt FAQ (E) |
| 5 | Which level? | **(a) Exempt 46.104(d)(3)(i)(C) with limited IRB review**, if all of these hold: the subjects are adults; they agree to the recording in advance; they authorize the deception in advance (the protocol's "you will not be told which" line does this); and the IRB finds the intervention "brief ..., harmless, painless, not physically invasive". Criteria (A) and (B) are unsafe: identifiable video of errors could damage "employability ... or reputation". (d)(2) does not fit, because it covers only tests, surveys, interviews and observation. **(b) Otherwise, expedited review** under category 6 (video and audio recordings for research) and category 7 (human factors evaluation). Paragraph (C) allows that only if protections keep the privacy risk no greater than minimal. **(c) Full board** only if the IRB finds more than minimal risk (ASSUMED unlikely for water-and-dye benches and non-airworthy trainers). | 46.104(d)(2), (d)(3)(i)-(iii) (R); 46.111(a)(7) (R); FDA expedited categories page (R); 46.102(j) (R) |
| 6 | Continuing review? | **None by default** on either route, unless the IRB decides otherwise. | 46.109(f)(1)(i)-(ii) (R) |
| 7 | Is "benign" likely? | **Uncertain (ASSUMED).** A wet-lab arm-A session is 55.4 minutes (`data/pilot-protocol.yaml#pilot-plan-lofi.seeds_per_session_h_wet`), with a head-worn display, a camera on a strap and an OTG protector. Meyer 2022 found no serious adverse events in 36 wearable-camera studies, which supports minimal risk but not "brief". | `hs-wearable-camera-ethics-literature` (R abstract) |

## 3. Cheapest compliant path

| Route | Fee | Turnaround (vendor claims) | Fit |
|---|---|---|---|
| A. The host university's IRB, with a faculty co-investigator | $0 to its own investigators (ASSUMED: no fee page read) | exempt 10-14 business days at one university (E) | Needs a local investigator. A Part 147 school may have no IRB of its own. |
| B. A university IRB reviewing external studies | exempt $1,000, expedited $1,750 (WVU, effective 2026-02-16; E). Georgetown and Pitt charge $1,000 for exempt (E). | as A | Usually only with a local investigator (ASSUMED) |
| C. A commercial IRB, one protocol covering both sites | Exempt determination: $1,345 at Advarra (2025) or $1,315 at BRANY (2025). WCG charges one fee at every level: $1,994 on a 2026 BU copy, $6,099 on UIC's (CONFLICT). Advarra adds $3,000 per main consent form (all E). | 1-2 business days at Advarra, 1-3 at WCG for exempt (E) | Any sponsor. One protocol for both sites. |

**Recommendation.**
- Submit one protocol to a commercial IRB, or to the host university's IRB if a faculty co-investigator joins.
- Ask for an exempt (d)(3)(i)(C) determination with limited review. The same submission names expedited categories 6
  and 7 as the fallback.
- Attach `designs/data-handling.md` as the privacy and confidentiality plan for 46.111(a)(7).
- Get two dated written quotes.
- Budget **$1,000-6,099** (`hs-people-budget-lofi-pilot.irb_fee_usd`, extracts) in place of the protocol's ASSUMED
  $0-2,000.
- A second site may add a relying-site fee: Iowa charges $1,500 per relying site (E). The commercial IRBs' per-site
  fees are not in the extracts.

## 4. Consent, deception and debrief terms (draft elements for the IRB)

| Element | Text for this pilot | Required by |
|---|---|---|
| Written, signed consent | An IRB-approved form, which may be signed electronically | 46.117(a) (R) |
| Recording agreed in advance | Two fixed cameras with microphones. The head camera logs frames. The LoFi sends images to a cloud model. | 46.104(d)(3)(i) (R) |
| Authorized deception | "Materials or equipment may also be prepared in ways that test the assistant; you will not be told which." This is the protocol's wording, which is the prospective agreement (iii) asks for. | 46.104(d)(3)(iii) (R); protocol 2.4 |
| Confidentiality | Who sees identifiable video: the study team and annotators only, never supervisors or employers. The cloud provider is named (Anthropic). Its retention is stated: 30 days by default, read conservatively because Anthropic's documentation conflicts (CONFLICT); up to 2 years if flagged; Anthropic staff may review flagged content. | 46.116(b)(5) (R); `dh-anthropic-api-retention` (R) |
| Voluntary | Participants may stop at any time, without penalty and without effect on employment, grades or certification. | 46.116(b)(8) (R) |
| Non-punitive use | No data is used for discipline, performance review or certification. | expedited paragraph (C) (R); `research/aviation-mx-domain.md` F10 rule 9 |
| Future use | De-identified JSONL goes into the repository and may be reused. Video is never put there. | 46.116(b)(9) (R); protocol 7.5 item 10 |
| Debrief and withdrawal | Every seed is disclosed after the last session. A participant who withdraws is removed whole, as a preregistered exclusion. | 46.116(f)(3)(v) (R); protocol 2.4 |
| Compensation | The rate the IRB approves (section 6). | protocol item 34 |
| Bystanders | Coworkers who are not enrolled: a notice at the station, and an exclusion zone in front of the cameras. Where a state requires all-party consent (9-12 states, E), unenrolled people stay out of microphone range. | `hs-recording-consent-states` (E) |

**Employees as participants** (E, university guidance). Someone with no supervisory role recruits and consents them.
Supervisors do not learn who takes part. Participation is never a condition of employment.

## 5. Retention terms (proposal; the user and the IRB decide)

| Data | Where | Proposed retention | Basis |
|---|---|---|---|
| IRB file (protocol, consent forms, approvals) | investigator | at least 3 years after completion | 46.115(b) (R) |
| Identifiable video, audio and the head-frame log | encrypted storage, never in the repo | Delete when the B-47 scorer output is frozen and the report is out. The alternative is to keep it 3 years with the IRB file for audit. (ASSUMED policy) | No federal rule sets it (46.115(b) covers IRB records only); protocol 5.1 and 7.5 |
| De-identified JSONL and sidecars | `measurements/pilot/` | Indefinite, under the 46.116(b)(9) statement | protocol 7.5 item 10 |
| Cloud copies of LoFi images | Anthropic | 30 days by default (CONFLICT); up to 2 years if flagged, under every arrangement. ZDR, if granted, removes the default copy only. | `dh-anthropic-api-retention` (R) |
| Withdrawn participant | all of the above except the IRB file | Deleted on request until the analysis freeze (ASSUMED policy) | protocol 2.4 |

Meyer 2022 reports that 44% of wearable-camera studies let participants delete images before staff saw them (S). In
a scored pilot, deleting single runs would bias the seed sample, so this note proposes withdrawal of the whole
participant instead.

## 6. People budget (LoFi pilot)

| Line | Protocol (section 8) | This note | Source |
|---|---|---|---|
| Participant hours | 150.5 h (104.5 h of work + 0.5 h per session over 92 sessions, ASSUMED) | Wet 76.3 h + aircraft 74.3 h (C) | `hs-people-budget-lofi-pilot.participant_h_*` |
| Compensation rate | $30/h (ASSUMED) | Each participant is paid at least the national median wage of the occupation (ASSUMED rule): aircraft mechanics $37.83/h, biological technicians $25.00/h, or clinical laboratory technologists $29.75/h (May 2024, E) | `hs-wage-bls-*` |
| Compensation | $4,515 | **$4,718-5,081** (C) | `.compensation_usd` |
| Annotation | 627 h x $25/h = $15,675 (rate and ratio ASSUMED) | 627 h x $27.11-29.81/h (social science research assistants, E) = **$16,998-18,691** (C); the 3 h per video hour stays ASSUMED until Phase 0 | `.annotation_usd` |
| Experimenters (missing from the protocol) | none | Experimenter 1 at every participant hour (150.5 h), staging 0.5 h per session (ASSUMED) x 92 = 46 h, and the wizard 13.8 h: 210.3 h x $27.11-29.81 = **$5,701-6,269** (C) | `.staff_usd` |
| IRB fees | $0-2,000 (ASSUMED) | **$1,000-6,099** (E; WCG CONFLICT) | `.irb_fee_usd` |
| **Total** | about $22,190 | **$28,417-36,140** (C; wages only, with no fringe or overhead) | `.total_usd` |
| De-identification, only if video is kept or shared beyond the study | none | 163-326 h of labour: 104.5-209 h of video x 1.56 h per video hour. The ratio comes from Ego4D (780 h for 500 h of video, R) and is a transfer from in-the-wild footage (ASSUMED to hold here). | `.deidentification_h_if_kept` |

**Still ASSUMED.**
- The rule of paying each participant at their occupation's median wage.
- 0.5 h per session for consent and fitting.
- 3 h of annotation per video hour.
- 0.5 h of staging per session.
- The hours of the false-alarm adjudicators and voice annotators (not estimated).

Phase 0 measures the three time figures. The IRB sets the rate. Every budget spec therefore says "ASSUMED input" and
grades 0, except the IRB fee range, which grades 0.5.

**HiFi.** The HiFi pilot has about 1.5x the participants (`data/pilot-protocol.yaml#pilot-plan-hifi`: 36 + 33). It
is not costed here. It sends no images to a cloud model (`designs/hifi/params.yaml` `ai.offline_capable` true), so
its consent drops the cloud paragraph.

## 7. Decisions only the user can make

1. **Funding.** Is any federal money involved? That alone decides whether 45 CFR 46 binds the pilot (46.101(a)).
2. **IRB of record.** Use a host IRB with a faculty co-investigator, or a commercial IRB? Get two dated written quotes,
   and cover both sites with one protocol.
3. **Review request.** Ask for exempt (d)(3)(i)(C) with expedited categories 6 and 7 as the fallback, or go straight to
   expedited review?
4. **Cloud images in the pilot (B-53(3), P6).** If yes, the consent names Anthropic and its retention terms, and the
   user decides whether to ask Anthropic sales for ZDR. If no, the LoFi VLM path is off and the report says so (Gate 0).
5. **Retention of identifiable video.** Delete it at the analysis freeze, or keep it 3 years with the IRB file
   (46.115(b))?
6. **Pay and staffing.** The participant rate (subject to IRB approval), who pays it, and whether experimenters and
   annotators are paid staff or volunteers. Volunteers would cut the total to the participant and IRB lines.
7. **Sites.** Which states are the two hosts in (all-party audio consent)? Are the participants the host's employees
   or its students?

Site decisions (the host's, not the user's) are listed in `designs/data-handling.md` section 8.

## Implications

**LoFi**
- Gate 0's ethics item can be met for $1,000-6,099 in fees (extracts) and 1-14 business days of review (vendor and university claims, E), plus
  the time to draft the protocol. It cannot be met without the user's cloud decision (decision 4), because that
  decision changes the consent text and the measured design.
- The people budget for the LoFi pilot is $28.4k-36.1k (wages only, section 6), not about $22k. The largest line is
  annotation, at $17.0k-18.7k (`hs-people-budget-lofi-pilot.annotation_usd`).
- `designs/data-handling.md` is the privacy plan the IRB reads for 46.111(a)(7), and the sheet a site's IT or security
  review signs.

**HiFi**
- No cloud images. The data-handling review is on-device only: storage encryption, access, retention and incident
  handling.
- The pilot is about 1.5x larger (not costed). Its review can be an amendment to the LoFi protocol (ASSUMED: the IRB
  decides).

## Open questions

1. **Hosts that would verify the E rows** (each answered 000 or was refused today; only unblock.federalregister.gov is on `cycle/refused_hosts.txt`):
   - www.hhs.gov: OHRP QI and exempt FAQs, and the HHS cloud guidance;
   - research.rutgers.edu and www.bumc.bu.edu: the Advarra, BRANY and WCG fee PDFs;
   - www.wcgclinical.com;
   - www.bls.gov and www.onetonline.org: the wage rows;
   - the 2018 rule's preamble on unfunded research (82 FR 7149, 2017-01-19, per the www.federalregister.gov API): its
     full text redirects to the refused unblock.federalregister.gov, so a copy on an allowed host is needed;
   - privacy.claude.com: Anthropic's commercial retention article, which would settle the 30-day CONFLICT;
   - trust.anthropic.com: the subprocessor list.
2. **Advarra's single-site initial-review fee.** It is not in the extracts. A written quote replaces it.
3. **Will an IRB treat 55.4-minute sessions (`pilot-plan-lofi`) with a head-worn display and camera as "benign" (46.104(d)(3)(ii))?** Only the
   IRB can say. Ask in the pre-submission call.
4. **The annotation ratio and session overheads** (all ASSUMED: 3 h per video hour; 0.5 h per session; 0.5 h of
   staging). Phase 0
   times them; record the result in `hs-people-budget-lofi-pilot`.
5. **State law.** Not researched: the employee electronic-monitoring notice statutes (for example New York Civil
   Rights Law 52-c and Connecticut 31-48d), the text of the all-party consent statutes, and Illinois BIPA. Name the
   host states first.
6. **Whether a commercial IRB covers a Part 147 school site without that school's own IRB.** A reliance agreement may
   be needed. Ask in the quote.

## Sources

1. 45 CFR 46.101, .102, .104, .109, .111, .115, .116, .117 (eCFR versioner API, current to 2026-12-03). https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-46/subpart-A (R)
2. 21 CFR 56.101. https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-56/subpart-A/section-56.101 (R)
3. FDA/OPRR, Categories of research that may be reviewed through expedited review (63 FR 60364). https://www.fda.gov/science-research/clinical-trials-and-human-subject-protection/categories-research-may-be-reviewed-institutional-review-board-irb-through-expedited-review (R)
4. OHRP quality improvement FAQ. https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/quality-improvement-activities/index.html (E)
5. OHRP exempt-determination FAQ. https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/exempt-research-determination (E)
6. Final-rule overview (Colorado College). https://www.coloradocollege.edu/other/irb/_documents/Final-Rule-Material-Overview-of-the-Final-Rule-Revisions.pdf (E)
7. Advarra fee schedules, 2025 and 2023. https://research.rutgers.edu/system/files/2025-04/advarra-standard-irb-fee-schedule.pdf ; https://research.rutgers.edu/system/files/2023-02/Advarra-IRB-Fee-Schedule-2023.pdf (E)
8. WCG fee schedule (BU copy) and UIC fees page. https://www.bumc.bu.edu/irb/files/2026/01/WCG-IRB-Standard-Fee-Schedule.pdf ; https://research.uic.edu/compliance/human-subjects-irbs-2/investigator/irb-fees/ (E)
9. BRANY multisite fee schedule 2025. https://research.rutgers.edu/system/files/2025-10/brany-multisite-irb-fee-schedule.pdf (E)
10. WVU IRB review fees. https://human.research.wvu.edu/files/d/83030dd3-6899-47b8-b66f-c6c9b35ebfca/irb-review-fees-2.pdf (E)
11. Georgetown, Pitt, Saint Luke's and Iowa IRB fees. https://researchservices.georgetown.edu/irb-fees/ ; https://www.orp.pitt.edu/node/638 ; https://www.saintlukeskc.org/medical-professionals/institutional-review-board-irb-review-fee-schedule ; https://hso.research.uiowa.edu/sites/hso.research.uiowa.edu/files/2025-08/FY26_IRB_FEES.pdf (E)
12. Turnaround claims. https://advarra.com/info-sheet/institutional-review-board-irb-services ; https://www.wcgclinical.com/insights/how-long-does-irb-approval-take/ ; https://viceprovost.tufts.edu/sber-irb-turnaround-times (E)
13. BLS Occupational Outlook Handbook: aircraft mechanics, biological technicians, clinical laboratory technologists; OEWS May 2023 19-4061. https://www.bls.gov/ooh/installation-maintenance-and-repair/aircraft-and-avionics-equipment-mechanics-and-technicians.htm ; https://www.bls.gov/ooh/life-physical-and-social-science/biological-technicians.htm ; https://www.bls.gov/ooh/healthcare/clinical-laboratory-technologists-and-technicians.htm ; https://www.bls.gov/oes/2023/may/oes194061.htm (E)
14. Grauman K et al. Ego4D. arXiv:2110.07058, PDF p.17 ("Time costs"). https://arxiv.org/pdf/2110.07058 (R)
15. Meyer LE et al. Res Ethics 2022;18(1):64-83, PMID 35874047. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=35874047 (R abstract; full text S)
16. Kelly P et al. Am J Prev Med 2013;44(3):314-9, PMID 23415131. https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=23415131 (R)
17. Employee-subject guidance. https://hsrp.research.northeastern.edu/wp-content/uploads/2023/05/Research-involving-employees-04.19.2024.pdf ; https://www.hrpo.pitt.edu/node/683 (E)
18. Recording-consent surveys. https://www.rcfp.org/introduction-to-reporters-recording-guide/ (E)
19. Anthropic, API and data retention; Human Review; Data residency; Vision. https://platform.claude.com/docs/en/manage-claude/api-and-data-retention ; https://platform.claude.com/docs/en/manage-claude/enterprise-frontier-safeguards/human-review-and-access-transparency ; https://platform.claude.com/docs/en/manage-claude/data-residency ; https://platform.claude.com/docs/en/build-with-claude/vision (R)
20. Anthropic Commercial Terms (effective Jun 17, 2025) and Data Processing Addendum (effective Feb 24, 2025). https://www.anthropic.com/legal/commercial-terms ; https://www.anthropic.com/legal/data-processing-addendum (R)
