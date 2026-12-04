# Wet lab domain: bench workflows, error taxonomy, existing aids, record rules and physical constraints

- **Topic:** the wet lab bench as the operating domain of a proactive AR error-catching assistant. Covers workflows, errors and their frequency and cost, existing aids and their measured effect, ELN integration, record regulations, physical constraints, and a ranked list of the errors worth catching.
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note (read first):** The turn's shared web-search budget (200 calls) was used up before this topic started, so no WebSearch ran. WebFetch could not resolve `journals.plos.org` or `www.biorxiv.org` because they are outside this session's allowed network. Following the tool's instruction, no further non-GitHub hosts were tried. Primary material read this session: GitHub pages and repositories (WebFetch and `git clone`), PyPI (`pip`), and the full 116-page Würzburg master's thesis on AR pipetting, taken from its author's GitHub Pages repository [1]. Values read this way carry no tag. All other values come from the researcher's prior knowledge of the named primary source (paper, standard or regulation), which was **not reopened this cycle**. They are tagged `UNVERIFIED`. Their URLs are DOIs or regulator pages; "URL not retrieved" means no URL could be confirmed. "derived" means computed here. `ASSUMED` marks a design assumption that must be measured. Cycle 1 must verify the `UNVERIFIED` rows (see Open questions); `journals.plos.org`, `www.biorxiv.org`, `arxiv.org` and vendor hosts need to be allowed.

## Summary

Manual plate work is where errors concentrate and where aids have been measured. In a 208-step 96-well task, 48 lab professionals made 1.0 wrong-well, skip or repeat errors per run on paper (about 0.5% per step). A HoloLens 2 world-locked overlay cut this to 0.19. A tablet lighting the wells from below cut it to 0.13 and was 29% faster; AR was no faster [1]. A well highlight alone therefore does not justify glasses. They must add what a tablet cannot: tube and reagent identity, pipette volume, omitted steps, timers, arithmetic, and the record. Reading 6-pt label text at 40 cm needs about 4,200 px across a 70° camera. Plan a 12 MP autofocus camera with a close-up "show me" gesture, or a narrow second camera. Gloves rule out touch. Records fall under 21 CFR 11/58 and ALCOA+. Many values are UNVERIFIED because web search was unavailable.

## Findings

All rows seen 2026-12-04. `[n]` = numbered source below. Structured records: `data/wetlab-domain.yaml`. Records already filed by other cycle-0 notes are cited by id, not duplicated: `labos-ai-xr-copilot`, `wurzburg-ar-pipetting-study`, `microsoft-dynamics-365-guides` and `vr-hmd-microbial-reservoir-study` (in `enterprise-ar-headsets.yaml`); `gilson-trackman-connected`, `gilson-pipetman-m-connected`, `sartorius-picus-2`, `mettler-toledo-mt-sics` and `nsf-ansi-49-bsc-noise` (in `sensing-compute-power.yaml`); `benchling-api-v2` and `elabftw-elabftw` (in `software-platforms.yaml`); `ansi-slas-microplate-standards`, `stat-bg-luminance-lab-bench`, `stat-bg-luminance-biosafety-cabinet`, `stat-registration-budget-96-well-40cm` and `ansi-isea-z87-1-2020-lens-transmittance` (in `display-human-factors.yaml`); `ansi-isea-z87-1-2020-impact-tests` (in `aviation-mx-domain.yaml`). The plate-geometry values read here confirm the recalled ones in `ansi-slas-microplate-standards`, and the derived well-angle budgets match `stat-registration-budget-96-well-40cm`.

### F1. Bench workflows that matter (structure, opportunity count, commit points)

Step structures are standard protocol practice (`ASSUMED` typical, not from one source). Opportunity counts are derived from plate formats.

| Workflow | Core steps | Error opportunities per run (derived) | Commit point (error becomes expensive) | Dominant error classes |
|---|---|---|---|---|
| Serial dilution (1:10 × 6–8 tubes) | label tubes → diluent to all → transfer → mix ×10 → next | 6–8 transfers + 6–8 mixes + 1 plan calculation | the transfer into the next tube (errors propagate down the series) | calculation, mix skipped, tip reuse, tube order |
| Master mix (qPCR/PCR, N+10%) | thaw/vortex → water → buffer/mix → primer F → primer R → probe → mix | 5–7 additions + 1 calculation; each a different tube and volume | the mix is split into wells (one omission ruins every well) | component omitted or doubled, wrong tube, volume setting, calculation |
| qPCR plate setup (96-well) | dispense mix to wells → template per sample → NTC gets water → seal → spin | about 96 mix dispenses + 96 template additions, about 200 acts. Lange's comparable task had 208 steps [1] | sealing the plate | wrong, skipped or double well; template in NTC; tip not changed |
| ELISA (96-well) | coat → wash → block → wash → standards and samples (often in duplicate) → wash → detection Ab → wash → HRP → wash → substrate (timed) → stop → read | 96–192 sample transfers, 4–5 wash cycles, 4–6 timed incubations | each reagent addition; substrate timing until stop | plate map, wash skipped, timing, standard-curve dilution |
| Cell passaging in a BSC | aspirate medium → PBS wash → trypsin (3–5 min, 37 °C) → neutralise → count → calculate seeding → seed → label | 1 count calculation; 3–5 reagent bottles; 1 timer; aseptic handling throughout | adding reagent to the flask; trypsin time elapsed | wrong bottle, trypsin over-time, aseptic break, arithmetic, flask label |
| Buffer preparation | calculate → weigh → dissolve → pH → bring to volume → filter → label | 3–8 solids or stocks, each with a mass, a molecular weight and a hydrate form | the solid goes into the vessel | wrong chemical or hydrate, wrong mass, unit or concentration slip, pH not checked |
| Sample accessioning and labelling | receive → match ID to manifest → aliquot → label → store → record | 1 identity match + 1 label per tube | the aliquot leaves the bench or is pooled | mislabel, swap, transcription error, missing record |
| Gel loading | ladder → samples in lane order → run | 8–15 lanes | the gel runs | lane order (wrong-well analogue), ladder omitted |

Derived hydrate example (standard molar masses): using MgCl2·6H2O (203.30 g/mol) where the recipe means anhydrous MgCl2 (95.21 g/mol), or the reverse, is a 2.14× mass error. The same slip with Na2HPO4·7H2O vs anhydrous (268.07 vs 141.96 g/mol) is 1.89×. With the dodecahydrate (358.14 g/mol) it is 2.52×. These are silent errors that only an assistant reading the bottle's formula can catch.

### F2. Error taxonomy with incidence data

| Error class | Incidence (number, unit) | Setting / denominator | Src | Tag |
|---|---|---|---|---|
| Wrong-well placement, skipped step, unnecessary repetition (plate map) | **1.000 errors per run** (sum 16; median 1; max 2) on a paper protocol | 16 lab professionals × 208-step 96-well protocol (about 27 min) | [1] Table 5.4 | — |
| same, per step | **0.48% per step** (16 / (16 × 208)) | as above | derived from [1] | derived |
| same, runs with ≥1 error | **11 of 16 runs (69%)** | from mean 1.0, SD 0.816, values 0–2 | derived from [1] | derived |
| same, smaller pilot | 5 errors in 9 paper runs (mean 0.55) vs 0 with AR | 9 microbiology PhD students, 30-transfer layout | [1] Table 2.1 | — |
| Self-reported causes of pipetting errors | monotony (lost position, forgot tip change, redoing steps): 14 mentions; disruptions: 13; concentration loss in complex protocols: 12 | interviews, n = 48 | [1] Table 5.14 | — |
| Self-reported challenges | pipette operation (strain, small volumes, difficult liquids): 20; finding and keeping track of well positions: 18; holding concentration: 17 | interviews, n = 48 | [1] Table 5.14 | — |
| Self-made aids in use | coloured permanent-marker marks on plates: 25 mentions; printed or digital plate layout: 10 | interviews, n = 48 | [1] Table 5.14 | — |
| Omission of a procedure step (generic human-reliability data) | 0.001 per item (≤10-item list with check-off); 0.003 (long list with check-off); 0.003 / 0.01 (no check-off, short / long); 0.05 (procedure available but not used) | THERP handbook, nuclear operations | [41] | `UNVERIFIED` |
| Reading a digital display wrongly | 0.001 per reading | THERP handbook | [41] | `UNVERIFIED` |
| Pipette volume set wrong (decimal or 10× slip, not re-set between steps) | Incidence **not retrieved** (no web search this cycle; no study known to the researcher). Size of error: a 10× slip is 900% off, against an ISO 8655 limit of ≤ 4% (2 µL) to 0.8% (≥ 100 µL) | — | [59] | MPE `UNVERIFIED` |
| Pipetting imprecision (technique) | Imprecision rises as volume falls, within and between operators (no numbers retrieved). Short training improves accuracy | clinical lab studies | [67] (via [1]) | `UNVERIFIED` |
| Sample identity: wrong blood in tube (clinical proxy) | about 1 in 2,000 samples | multi-centre transfusion study | [39] | `UNVERIFIED` |
| Sample identity: datasets with at least one sex-misannotated sample | 46% of human transcriptomics datasets checked | public expression data | [40] | `UNVERIFIED` |
| Clinical lab errors by phase | pre-analytical 46–68% of all lab errors (sample collection, labelling, handling) | clinical labs (review) | [38]; also quoted in [1] | `UNVERIFIED` |
| Cell line misidentification | 18–36% of cell lines | survey estimates | [37] | `UNVERIFIED` |
| Papers using misidentified cell lines | 32,755 articles, cited about 500,000 times | literature analysis | [34] | `UNVERIFIED` |
| Mycoplasma contamination of cultures | 15–35% of continuous cell cultures | culture-collection testing | [36] | `UNVERIFIED` |
| Mycoplasma in public RNA-seq | about 11% of 884 series (9,395 samples) | NCBI SRA screen | [35] | `UNVERIFIED` |
| Spreadsheet calculation and conversion errors | 704 of 3,597 papers (19.6%) with Excel gene lists had gene names converted to dates or numbers | genomics supplements | [33] | `UNVERIFIED` |
| Timing deviations (incubation, trypsin, ELISA substrate) | **not retrieved** (no web search this cycle; no incidence study known) | — | — | — |
| Missing lot, expiry or record entries | **not retrieved** for research benches (regulators cite data-integrity gaps in warning letters; no rate known) | — | [44] | — |
| Aseptic breaks in a BSC | **not retrieved** as a rate; outcome proxies are the contamination rows above | — | — | — |

### F3. Consequences: reproducibility and cost

| Measure | Value | Src | Tag |
|---|---|---|---|
| US preclinical research spending judged irreproducible | **US$28 billion/year** of US$56.4 billion; cumulative irreproducibility rate > 50% | [28] | `UNVERIFIED` |
| Irreproducibility by root cause | biological reagents and reference materials 36.1%; study design 27.6%; data analysis and reporting 25.5%; laboratory protocols 10.8% | [28] | `UNVERIFIED` |
| Researchers who failed to reproduce another scientist's experiment | > 70% (n = 1,576); > 50% failed to reproduce their own | [29] | `UNVERIFIED` |
| Landmark oncology findings confirmed by Amgen | 6 of 53 (11%) | [30] | `UNVERIFIED` |
| Bayer in-house target validation consistent with literature | about 20–25% of 67 projects | [31] | `UNVERIFIED` |
| Reproducibility Project: Cancer Biology | 50 experiments from 23 papers repeated (193 planned); replication effect sizes about 85% smaller (median) | [32] | `UNVERIFIED` |
| Hands-on time lost to a re-run of one 96-well manual plate | 1,153–1,633 s (19–27 min) mean execution, not counting reagents or upstream work | [1] Table 5.1 | — |
| Manual 96-well filling with a two-operator cross-check | ≥ 2 h per plate | [5] via [64] (WellLit preprint) | — |
| Cost of one failed qPCR or ELISA plate (reagents) | **not retrieved**; measure from the site's price list | — | — |

### F4. Existing aids and their measured effect

| Aid | Type | Measured effect | Status 2026-12-04 | Src |
|---|---|---|---|---|
| Paper protocol (baseline) | printed steps and plate schema | 1.000 errors per run; 1,633 s mean | — | [1] |
| **Pipette Show** (Falk et al. 2022, open source) | web app; wells lit from below on an 11-inch iPad Pro under the plate | **0.125 errors per run** (2 in 16 runs); **1,153 s, 29% faster than paper** (p < .001); lower workload than paper | open source (Vue.js); planner at pipette-show.de | [1][27] |
| **ARPAS v2** (Würzburg, HoloLens 2) | world-locked well rings and step text; plate tracked by a Vuforia image target on a magnetic 3D-printed frame | **0.188 errors per run** (3 in 16 runs); 1,620 s, no faster than paper (p = .995) and 466 s slower than the tablet (p = .001) | research prototype | [1] |
| ARPAS v2 user complaints (16 AR users) | — | physical strain of the HMD 11; jittery tracking 8; limited FoV 8; no haptic feedback 6; hand tracking unreliable 4 | — | [1] Table 5.13 |
| **WellLit** (CZ Biohub) | screen under the plate + barcode scanner + Windows mini PC; tube-to-well and well-to-well modes; 96 or 384 wells | Error controls: plate holder fits one way only; optional allow-list of tube barcodes; re-scans highlighted; undo, skip and discard; timestamped CSV record of every transfer. No error rate on GitHub; baseline ≥ 2 h per plate with a two-operator check | open source (BSD-3-Clause); build files on OSF | [3][4][5][64] |
| iPipet (Zielinski et al. 2014) | tablet under the plate lights the wells | effect size not retrieved | status unknown | [63] `UNVERIFIED` |
| PlatR (BioSistemika) | commercial tablet pipetting aid | not retrieved | listed 2022; 2026 status unknown | [26] `UNVERIFIED` |
| Gilson TRACKMAN Connected + PIPETMAN M Connected | tablet-guided pipetting with Bluetooth pipettes; records each step | not retrieved; no public API known | page live 2023; 2026 status in records `gilson-*` | [25][64] `UNVERIFIED` |
| Sartorius Picus 2 / Picus NxT | electronic pipettes (Picus NxT 5–120 µL used in [1]) | connectivity and API not verified | record `sartorius-picus-2` | [1][64] |
| Andrew Alliance OneLab / Pipette+ / Andrew+ (Waters) | protocol software + camera-guided pipetting station + pipetting robot | not retrieved | ownership and 2026 status not verified | [69] `UNVERIFIED` |
| Eppendorf, Integra, Mettler-Toledo Rainin connected pipettes | electronic pipettes with software or asset tracking | not retrieved | not verified (Open question 6) | — |
| Opentrons OT-2 / Flex | open-source liquid-handling robots (Python Protocol API, Apache-2.0) | removes manual error for programmed steps; price not retrieved | software active: `opentrons` 10.1.0 on PyPI | [16] |
| Connected balance (MT-SICS) | documented serial command set | turns buffer-prep masses into exact values | record `mettler-toledo-mt-sics` | [64] |
| LabTwin, LabVoice (voice lab assistants) | speech capture of notes and values into an ELN | not retrieved | 2026 status unknown | [68] `UNVERIFIED` |

### F5. AR, smart glasses and AI-vision studies in labs

| Study / system | Device | Result | Evidence | Src |
|---|---|---|---|---|
| Lange 2023 (Würzburg), 48 professionals, between subjects | HoloLens 2 vs tablet vs paper | errors: AR −81%, tablet −88% vs paper; time: tablet −29%, AR ±0 | master's thesis (thorough statistics) | [1][2] |
| LabOS (Stanford / Princeton, 2025) | Viture glasses (<85 g, about 2 h) streaming video at 4 fps to a local GPU VLM | Repo claim: **wet-lab error detection > 90% vs about 40% for commercial models** (self-reported). Agents run on Gemini 3. LabSuperVision benchmark (size not stated on GitHub). Feedback loop about 5–10 s `UNVERIFIED` | preprint + code (3 commits) | [6][7][8]; record `labos-ai-xr-copilot` |
| FineBio dataset | 1 egocentric + up to 5 third-person cameras | 32 participants, 7 protocols; step, atomic-operation, manipulated- and affected-object and hand annotations; no error labels stated; non-commercial licence | IJCV 2025, 133:7352–7367 | [9] |
| ProBio dataset | multimodal, protocol-linked | dense hierarchical annotations; ambiguous-action file; error labels not stated | NeurIPS 2023 D&B | [10] |
| Hile, Kim & Borriello 2004 | projector + camera tracking of plate and pipette | UI ran at 4 fps; tracking forced an unnatural pipette grip | LNCS paper (via [1]) | [65] |
| Scholl et al. 2015 | Google Glass | documenting and recalling steps; RFID identification of compounds | workshop papers (via [1]) | [66] |
| Microsoft Dynamics 365 Guides | HoloLens 2 procedure app | apps stop on 2026-12-31 | vendor | record `microsoft-dynamics-365-guides` |
| Shared VR headsets | foam face interfaces | carried viable pathogenic microbes | pilot study | record `vr-hmd-microbial-reservoir-study` |

### F6. ELN / LIMS integration surface (where the assistant writes)

| System | Deployment | Write surface relevant to the assistant | Src |
|---|---|---|---|
| Benchling (record `benchling-api-v2`) | cloud SaaS | Python `benchling-sdk` **1.25.0** (Apache-2.0, Python ≥ 3.9): 56 service modules including `entry` (create/update entries, templates), `assay_result` (create in **transactions**), `container` (create, transfer, **print_labels**, check in/out), `plate`, `box`, `label_template`, `printer`, `event` (list), **`audit` (get_audit_log)**, `instrument_query`, `lab_automation`, `workflow_task`. Apps authenticate with client credentials, receive webhooks and draw UI in App Canvas | [19][20][21] |
| eLabFTW (record `elabftw-elabftw`) | **self-hosted** (Docker on any GNU/Linux server; 512 MB RAM minimum, 1 GB recommended) | REST API v2 (v1 retired); trusted timestamping and blockchain timestamping; resources database (reagents, equipment, storage, cell lines); AGPL-3.0. Python client `elabapi-python` 6.0.1 | [22] |
| SciNote | self-hostable (Docker files in repo) | open-source ELN core, MPL-2.0. The README does not mention an API or Part 11 features | [23] |
| WellLit records | local CSV | one timestamped row per transfer; discards and skips logged | [4] |

### F7. Rules for an assistant that writes records (GLP / GMP / Part 11 / ALCOA+)

All rows `UNVERIFIED` (primary text known, not reopened this cycle).

| Rule | Requirement (paraphrase) | Design consequence | Src |
|---|---|---|---|
| 21 CFR 11.10(e) | secure, computer-generated, time-stamped audit trails that record the date and time of operator entries and of actions that create, modify or delete records. Changes must not obscure earlier entries. Kept as long as the record | append-only event log; never overwrite; server time source | [42] |
| 21 CFR 11.10(f) | operational system checks that enforce the permitted sequencing of steps and events | the step tracker is itself a Part 11 control. It must be validated (11.10(a)) | [42] |
| 21 CFR 11.10(a), (d), (g), (i) | validation; limit system access; authority checks; trained users | per-user login on the glasses; no shared accounts | [42] |
| 21 CFR 11.50 / 11.70 | a signature shows the printed name, date/time and meaning (review, approval, authorship). It is linked to its record | sign-off happens in the ELN with meaning; the assistant never signs | [42] |
| 21 CFR 11.200(a) | non-biometric e-signature uses two distinct identification components. In one continuous session, the first signing uses both and later signings at least one | voice alone is not a signature; confirm on a second factor | [42] |
| 21 CFR 58.130(e) (GLP) | data recorded directly, promptly and legibly, dated and signed. Changes keep the original and give a reason. In automated data collection, **the individual responsible for direct data input is identified at the time of input** | every assistant-captured value carries the wearer's ID and the source channel (camera, instrument, voice) | [43] |
| 21 CFR 58.3(k) (GLP raw data) | raw data = original observations necessary to reconstruct the study | if video or photos support a recorded value, they may become raw data and need retention. Decide per site | [43] |
| ALCOA+ | Attributable, Legible, Contemporaneous, Original, Accurate + Complete, Consistent, Enduring, Available | log at capture time; keep the original image of each OCR'd value | [44][46] |
| FDA Part 11 scope guidance (2003) | enforcement discretion on validation, audit trails, retention and copies; predicate rules still apply | a risk-based scope argument is possible for research (non-GLP) use | [45] |
| OECD GLP No. 17 (2016) | computerised systems in GLP: risk-based validation, data integrity, audit trail | same as Part 11 for EU/OECD GLP sites | [47] |
| EU GMP draft Annex 22 "Artificial Intelligence" (consultation July 2025, with revised Annex 11) | critical GMP applications only for static, deterministic models. Dynamic or generative (LLM) models are excluded from critical use; in non-critical use a human stays in the loop | in GMP labs, keep the deterministic checks (barcode match, arithmetic, instrument values) as the critical layer and the VLM as advisory. 2026 status unknown | [48] |
| FDA draft AI guidance (Jan 2025) | risk-based credibility assessment of an AI model for its context of use | document the context of use and the model's credibility evidence | [49] |
| ISO/IEC 17025:2017 cl. 7.5 | technical records identify who performed each activity and when; amendments traceable | same as above for accredited labs | [50] |

### F8. Physical constraints at the bench

#### Labware geometry (read from Opentrons labware definitions; units mm)

| Item | Footprint | Well / tube | Pitch | Depth | Src |
|---|---|---|---|---|---|
| Corning 96-well 360 µL flat | 127.76 × 85.47 × 14.22 | Ø 6.86 | 9.00 × 9.00 | 10.67 | [11] |
| Bio-Rad HSP9601 96-well PCR | 127.76 × 85.48 × 16.06 | Ø 5.46 | 9.00 | 14.81 | [12] |
| Corning 384-well 112 µL flat | 127.76 × 85.47 × 14.22 | 3.63 × 3.63 (square) | 4.50 | 11.43 | [13] |
| Eppendorf Safe-Lock 1.5 mL in a 24-tube rack | rack 127.75 × 85.5 × 79.85 | Ø 8.7 (as modelled) | 19.89 × 19.28 (rack) | 37.8 | [14] |
| 0.2 mL PCR strip in a 96 aluminium block | 127.75 × 85.5 × 19.5 | Ø 5.46 | 9.00 | 20.3 | [15] |
| ANSI/SLAS microplate standards | footprint 127.76 × 85.48 is the standard; 1536-well pitch 2.25 `UNVERIFIED` | — | 9 / 4.5 / 2.25 | — | [24] |

Derived angular sizes at the eye: a 9 mm pitch subtends 1.29° at 40 cm and 1.72° at 30 cm. A 4.5 mm pitch (384) subtends 0.64° at 40 cm. A well marker must land within half a pitch: ≤ 0.64° (96) and ≤ 0.32° (384) at 40 cm. R-DSP-1's 0.3° target is therefore enough for 384 only with no margin.

#### Text, codes and the sizes the camera must read

| Target | Size | Basis | Tag |
|---|---|---|---|
| Printed tube-label text, 6 pt | em 2.12 mm; cap height ≈ 1.5 mm; x-height ≈ 1.06 mm | derived from 1 pt = 0.3528 mm, cap ≈ 0.7 em, x ≈ 0.5 em | `ASSUMED` 6 pt is typical; measure |
| Printed tube-label text, 4 pt (smallest seen on cryo labels) | x-height ≈ 0.71 mm | derived | `ASSUMED` |
| 0.2 mL PCR tube lid | Ø ≈ 5.5 mm (block well 5.46 mm [15]), so handwriting ≤ 2 mm per character, about 2–3 characters | derived | `ASSUMED` |
| 1.5 mL tube lid / side | body Ø ≈ 8.7–11 mm; handwritten marker characters about 2–3 mm | [14] + `ASSUMED` | `ASSUMED` |
| Pipette volume window (mechanical counter) | digits ≈ 3–4 mm (requirements use 3.5 mm); often angled and partly covered by the thumb | not published by vendors | `ASSUMED` |
| Reagent bottle hazard label, EU CLP revision | minimum x-height 1.2 mm on small packaging (≤ 0.5 L); label ≥ 52 × 74 mm for ≤ 3 L; pictogram ≥ 10 × 10 mm | [61] | `UNVERIFIED` |
| US HazCom (2024 update) small containers | reduced label content on containers ≤ 100 mL; product identifier only on ≤ 3 mL | [62] | `UNVERIFIED` |
| 2D codes on tubes (SBS racks) | Data Matrix ECC200; smallest symbol 10 × 10 modules (6 digits); usually on the **tube bottom**, read from below by a rack scanner. Some tubes add side codes. Module ≈ 0.25–0.35 mm | [60] + `ASSUMED` sizes | `UNVERIFIED` / `ASSUMED` |
| OCR text-size rule (Tesseract) | x-height ≈ 20 px at 10 pt × 300 dpi; accuracy drops below that; "below an x-height of 10 pixels, you have very little chance"; below about 8 px most text is removed as noise. LSTM engine maximum about 30 px | [17] | — |

#### Light, distance, gloves, eye protection, BSC, cleaning, cold

| Constraint | Value | Src | Tag |
|---|---|---|---|
| General lab illuminance (EN 12464-1) | 500 lx maintained | [58] | `UNVERIFIED` |
| BSC work-surface illuminance (EN 12469) | ≥ 750 lx | [57] | `UNVERIFIED` |
| BSC lighting (NSF/ANSI 49) | a lighting-intensity test exists; threshold not retrieved | [56] | — |
| Bench background luminance | 135–271 cd/m² for white surfaces at 500–1,000 lx (ρ = 0.85, L = Eρ/π); dark epoxy bench about 8–16 cd/m² | record `stat-bg-luminance-lab-bench` (display-human-factors) | `ASSUMED` ρ |
| Working distance | 30–50 cm seated bench; 40–60 cm from eye to BSC work zone, through the sash | use-cases.md | `ASSUMED` |
| BSC Class II A2 inflow (NSF/ANSI 49) | ≥ 100 fpm (0.51 m/s); A1 ≥ 75 fpm (0.38 m/s) | [56] | `UNVERIFIED` |
| BSC Class II inflow (EN 12469) | ≥ 0.4 m/s | [57] | `UNVERIFIED` |
| BSC front opening | sash at 8 in (203 mm) or 10 in (254 mm), model-specific | [56] | `UNVERIFIED` |
| BSC noise | ≤ 67 dBA (NSF/ANSI 49); ≤ 65 dB(A) (EN 12469) | [56][57] | `UNVERIFIED` |
| BSC practice | head stays outside the sash plane; rapid arm movements disrupt the air curtain; front grille kept clear. UV lamps are not recommended as the sole decontamination | [55] | `UNVERIFIED` |
| Gloves | nitrile exam gloves; gloved hands must not touch face, eyewear or "clean" surfaces. A touch UI or adjusting the glasses mid-procedure is a contamination path | [55] | `UNVERIFIED` |
| Eye protection, US | OSHA 1910.133 requires eye and face protection meeting ANSI Z87.1 (editions incorporated by reference). Lab Standard 1910.1450 adds a Chemical Hygiene Plan | [51][52] | `UNVERIFIED` |
| ANSI/ISEA Z87.1-2020 | Basic impact: 25.4 mm steel ball dropped 127 cm. High impact (Z87+): 6.35 mm ball at 45.7 m/s (spectacles), 91.4 m/s (face shields). Goggles: `CONFLICT` 76.2 m/s (250 ft/s, this note) vs 68.6 m/s (225 ft/s, `ansi-isea-z87-1-2020-impact-tests`); both from recall. Markings: D3 droplet/splash (goggles: droplet; face shields: splash), D4 dust, D5 fine dust, U/L/R filters, V photochromic, S special tint, H small head | [53] | `UNVERIFIED` |
| EN 166:2001 | mechanical: S (increased robustness), F 45 m/s, B 120 m/s, A 190 m/s. Spectacles max F. Field of use 3 = liquids (droplets: goggles; splashes: face shield), 4 coarse dust, 5 gas and fine dust. ISO 16321-1:2021 is the successor series | [54] | `UNVERIFIED` |
| When goggles, not glasses | chemical splash hazards (corrosives, larger volumes) need splash goggles (Z87.1 D3) or a face shield over glasses. BSL-2 work outside a BSC with splash risk needs eye and face protection | [52][55] | `UNVERIFIED` |
| Disinfectants used on surfaces and PPE | 70% ethanol or IPA; 10% household bleach (≈ 0.5% NaOCl) with 10 min contact; quaternary ammonium; hydrogen peroxide; UV-C 254 nm inside BSCs | lab SOP practice | `ASSUMED` |
| Material compatibility | polycarbonate lenses: alcohols are acceptable for short contact; ketones attack them; stress cracking under load. Coatings (anti-fog, AR) can degrade with repeated alcohol or bleach. UV-C yellows many polymers. **No device-specific data found** | chemical-resistance practice | `ASSUMED` (test, see Open questions) |
| Cold room / warm-lab fogging | dew point 11.1 °C at 22 °C / 50% RH (7.8 °C at 40%; 13.9 °C at 60%). A device brought out of a 4 °C room fogs until its surfaces warm above the dew point | derived (Magnus formula) | room RH `ASSUMED` |
| Li-ion charging | typical cells charge only from 0 to 45 °C; do not charge in a cold room | typical cell datasheets | `ASSUMED` |

### F9. Derived sensing requirements (camera pixels across the horizontal field)

px/mm = W_px / (2 d tan(HFOV/2)). Required W_px = needed px/mm × 2 d tan(HFOV/2). Inputs: label x-height 1.06 mm (6 pt, `ASSUMED`); OCR ≥ 10 px minimum and ≥ 20 px good [17]; Data Matrix ≥ 2 px/module (`ASSUMED`); pipette digits 3.5 mm at ≥ 12 px (`ASSUMED`); well localisation 2–4 px/mm (`ASSUMED`).

| Target | Needed px/mm | W_px at HFOV 70°, d = 300 / 400 / 500 mm | W_px at HFOV 30°, d = 300 / 400 mm |
|---|---|---|---|
| 6-pt label at x-height 10 px (minimum) | 9.4 | 3,149 / 4,199 / 5,249 | 1,517 / 2,022 |
| 6-pt label at x-height 20 px (good) | 18.9 | 6,298 / 8,398 / 10,497 | 3,033 / 4,045 |
| Data Matrix module 0.25 mm at 2 px | 8.0 | 2,771 / 3,695 / 4,619 | 1,286 / 1,715 |
| Pipette digits 3.5 mm at 12 px | 3.4 | 1,188 / 1,584 / 1,979 | — |
| Well localisation 2 px/mm (96-well) | 2.0 | 693 / 924 / 1,155 | — |
| Well localisation 4 px/mm (384-well) | 4.0 | 1,386 / 1,848 / 2,309 | — |

What sensors deliver: a 12 MP sensor (4,032 px) at 70° gives 9.6 px/mm at 300 mm and 7.2 px/mm at 400 mm. That is a 6-pt x-height of 10.2 and 7.6 px: borderline at 30 cm, failing at 40 cm. Held up at 15–20 cm ("show me"), it gives 14–19 px/mm, which passes. A 1080p stream (1,920 px at 70°) gives 3.4 px/mm at 400 mm: 3.6 px x-height, unreadable, though fine for well localisation and pipette digits. Motion blur: at 10°/s residual head rotation and 400 mm, the scene moves about 70 mm/s. Keeping blur ≤ 0.33 mm (a third of the x-height) needs exposure ≤ 4.7 ms; at 30°/s it needs ≤ 1.6 ms (derived).

### F10. Ranked errors worth catching

Scores 1–5 (all `ASSUMED` judgments, anchored where data exist). **F** = frequency per run: 5 means most runs (anchor: plate-map errors at 1.0 per run on paper [1]); 3 means about 1 in 20 runs. **C** = consequence: 5 = silent wrong result or a whole batch lost; 4 = batch lost but caught downstream; 3 = degraded data; 2 = record or compliance gap. **D** = detectability by the glasses before the commit point: 5 = deterministic (instrument or arithmetic); 4 = barcode or printed OCR in clear view; 3 = needs mm-scale tracking; 2 = needs fine hand-object recognition; 1 = not observable.

| Rank | Error | F | C | D | F×C×D | Sensing needed | Best detection approach | Commit point |
|---|---|---|---|---|---|---|---|---|
| 1 | Wrong, skipped or double well; template into an NTC; gel lane order | 5 | 5 | 3 | 75 | plate pose (fiducial frame or plate edges) + pipette-tip position to < ½ pitch (4.5 mm / 2.25 mm); camera ≥ 2–4 px/mm at 40 cm (≥ 924–1,848 px at 70°); exposure ≤ 5 ms | **Light-guide under the plate** (tablet or WellLit screen; measured 0.125 errors per run) driven by the assistant's plate map. The glasses camera confirms each tip-in-well event and the voice "next" advances. HiFi: add a world-locked marker (0.188 per run measured) only if it adds the tube identity in view | next well; seal |
| 2 | Wrong reagent, tube or sample picked (identity) | 3 | 5 | 4 | 60 | Barcode: Data Matrix at ≥ 2 px/module (≥ 3,700 px at 70°/40 cm), or a ring/hand scanner. Printed label: x-height ≥ 10 px (≥ 4,200 px at 70°/40 cm, or 2,000 px at 30°). Handwriting: VLM, accuracy unknown | **Scan or show before aspirate** against an allow-list from the protocol (the WellLit pattern), with a close-up "show me" at 15–20 cm. A VLM read of handwritten lids is advisory only | aspirate from the tube |
| 3 | Pipette volume set wrong (10× slip, not re-set) | 3 | 4 | 5 (connected) / 4 (OCR) | 60 | Connected pipette (BLE), or OCR of the window: 3.5 mm digits at ≥ 12 px needs ≥ 1,600 px at 70°/40 cm, with the window unoccluded | **Connected electronic pipette that receives the volume from the protocol** (17 of 48 users asked for this [1]). Fallback: prompt the user to show the window before aspirating; OCR plus a range check | aspirate |
| 4 | Calculation error (dilution, master mix N+10%, seeding, molarity, hydrate) | 3 | 4 | 5 | 60 | none beyond inputs: spoken or typed counts; balance over MT-SICS; formula and MW OCR'd from the bottle | **The assistant computes; the user never does.** Show the worked numbers; check each entered value against a range; compare the bottle's formula and MW with the recipe | first weighing or first transfer |
| 5 | Lot, expiry or instrument ID not recorded | 5 | 2 | 5 | 50 | OCR of lot and expiry fields (6–8 pt at close range) or GS1/2D codes on kits | **Auto-capture** (photo + OCR) into the ELN entry at first use; the user confirms; a missing field blocks step close | end of run (record gap) |
| 6 | Vessel unlabelled or mislabelled at step end (flask, aliquot, plate) | 3 | 4 | 4 | 48 | label OCR or barcode at ≤ 30 cm | **Print the label from the assistant** (ELN `print_labels`) and scan it on the vessel before the step closes | the vessel leaves the bench or BSC |
| 7 | Component omitted or step skipped/repeated (master mix, ELISA wash, NTC water) | 3 | 5 | 3 | 45 | event chain: tube identity + "pipette in tube" + "dispense into mix"; wash-station use; action recognition (unvalidated for labs) | **State machine with explicit evidence per step**, plus a hard checkpoint before the commit ("5 of 5 components seen — split now?") | mix split into wells; next ELISA reagent |
| 8 | Timing deviation (incubation, trypsin, thaw, substrate) | 3 | 3 | 5 | 45 | step-start event (voice or detected) + clock | **Automatic timers** keyed to the detected step; warning at T−1 min; escalation (audio + display) at T | timer elapsed |
| 9 | Tip not changed between samples (carry-over) | 3 | 4 | 3 | 36 | see the pipette end: tip-eject motion or sound; tip-box access between aspirates from different sources | flag two aspirates from different sources with no eject event between them | next aspirate |
| 10 | Aseptic break in the BSC (arms in and out, open vessel outside, blocked grille) | 3 | 4 | 2 | 24 | wide-FOV camera through the sash glass; hand and vessel pose against the sash plane | limited rules only (open vessel outside the cabinet; hands crossing the plane without a spray); no full aseptic surveillance | immediate |
| 11 | Expired reagent used | 2 | 3 | 4 | 24 | expiry-date OCR or code | check at the first scan of each reagent | first use |
| 12 | Pipetting technique (angle, depth, pre-wet, speed, bubbles) | 4 | 2 | 1 | 8 | fine pose of the tip in liquid: not observable reliably | training mode only; not a real-time catch | — |

## Implications

### LoFi (≤ $1,000)

- Do not spend LoFi money on world-locked plate overlays. A backlit-well tablet or screen under the plate (Pipette Show / WellLit, both open source) gave 0.125 errors per run and was the fastest method [1][3]. Let the glasses drive it: send the plate map to the light-guide and use the head camera only to confirm tip-in-well events.
- Identity is the glasses' unique contribution. Give the camera a 12 MP sensor with autofocus focusing to ≤ 200 mm, and design a "show me" gesture (hold the tube at 15–20 cm: 14–19 px/mm). A 720p–1080p stream (e.g. Meta DAT 1.0, capped at 720×1280) cannot read 6-pt labels at 40 cm (≤ 3.6 px x-height). Add a cheap ring or hand barcode scanner as the deterministic identity channel, with a protocol allow-list.
- Make the first connected instrument a balance over MT-SICS (documented). Connected pipettes have no public API (Gilson, Sartorius); fall back to volume-window OCR with a "show the window" prompt.
- Put every calculation in the assistant (dilution, master mix, seeding, hydrate check); this check needs no sensor.
- Input must be hands-free: voice in 50–67 dBA, plus head nod or a foot pedal. No touch UI.
- The frame must be wipeable with 70% ethanol and have no foam pads. Fit must stay put so the user never touches the glasses with gloves.
- Records: self-host eLabFTW (AGPL-3.0, Docker; runs on an owned mini PC) through its REST API v2. The assistant writes timestamped draft entries attributed to the wearer, with the source channel and the original image; the human signs in the ELN.
- Eye protection: a LoFi display glass is probably not Z87.1-rated. It must work under or over rated eyewear. For splash work (D3) it must fit under goggles or be dropped from that step.

### HiFi (≤ $10,000)

- World-locked well markers must hold ≤ 0.32° error at 40 cm for 384-well plates (≤ 0.64° for 96), including head motion at 30°/s. HoloLens 2 users rated jittery tracking (8 of 16) and limited FoV (8 of 16) as the main faults [1]. Use a fiducial frame under the plate (as ARPAS v2 did) and fuse it with the camera's plate-edge pose.
- Value must come from combined checks: identity + volume + step state + records, with the overlay on the actual tube or well. The measured AR result (0.188 errors per run, no faster than paper) does not beat a tablet on its own.
- Plan two cameras: a wide one for hands and pipette (≥ 1,900 px at 70°) and a narrow one for labels (about 30° HFOV, ≥ 4,000 px for 20-px x-height at 40 cm), or a single 48–64 MP sensor cropped. Exposure ≤ 5 ms at ~500 lx needs a fast lens or sensor binning.
- Eye tracking can confirm that the user looked at the volume window or label before committing (`ASSUMED` benefit; no lab study found).
- On-prem AI: the LabOS preprint ran its VLM on a local GPU at 4 fps (`UNVERIFIED`), but the released agent code calls Gemini 3 in the cloud. Put every deterministic check (barcode match, arithmetic, instrument values, timers) on the device or on-prem, and keep the VLM advisory. That matches the EU draft Annex 22 line for GMP-critical use and supports the R-AI-3 offline requirement.
- Records stack for regulated sites: Part 11 controls (audit trail, sequencing checks, two-component e-signature) live in the ELN/LIMS. Benchling's SDK exposes entries, transactional results, label printing and audit-log export, but it is cloud-only. An on-prem option needs eLabFTW, SciNote or a validated LIMS.
- Integrate a connected pipette through a vendor agreement (Gilson TRACKMAN-class data) so the protocol sets the volume; users asked for this.
- Design for Z87+ impact and D3 compatibility (goggle-integrated or goggle-compatible). Make the display legible through BSC sash glass at 40–60 cm with the head kept outside the sash plane. Add an anti-fog coating and a cold-room mode.

## Open questions

1. Lange thesis [1]: what were the error types per condition (wrong well vs skip vs repeat)? Read §4.4.6 and the per-participant appendix if present, to split the 16/3/2 counts by class for the simulator's error mix.
2. WellLit preprint [5]: what error rate and throughput were measured with and without the light-guide, and with what screen and scanner models and BOM cost? Read bioRxiv 10.1101/2021.12.17.473010v2 and the OSF build files (osf.io/f9nh5); needs `www.biorxiv.org` and `osf.io` allowed.
3. LabOS [7][8]: what are the size and composition of LabSuperVision, the per-error-type recall, the end-to-end latency and the exact Viture model? Read arXiv 2510.14861 and the bioRxiv methods.
4. Is there any published incidence of pipette volume-setting errors or of plate-map errors in research (not clinical) labs? Search "pipette volume setting error incidence", "plate map error rate manual pipetting", and Artel/Eppendorf/Rainin proficiency-testing reports.
5. Verify every `UNVERIFIED` statistic in F2/F3 (Freedman, Baker, Begley, Prinz, Errington, Plebani, Dzik WBIT, Toker, Hughes, Drexler, Olarerin-George, Ziemann, THERP) against the DOI or PDF, and record the page and table.
6. Connected pipettes in 2026: which of Gilson PIPETMAN M Connected / TRACKMAN, Sartorius Picus 2, Eppendorf (Research 3 neo, Xplorer, VisioNize), Integra VIAFLO/VOYAGER and Rainin (RFID, E4 XLS+) still ship? Which expose a BLE or USB API or a data export, at what price? Check vendor pages and developer docs.
7. Status in 2026 of Andrew Alliance OneLab / Pipette+ (Waters), BioSistemika PlatR, LabTwin, LabVoice and the Opentrons OT-2 and Flex prices: vendor pages and press.
8. ANSI/ISEA Z87.1: is the 2020 edition still current in Dec 2026 or has a 2025 revision been published, and which edition does OSHA 1910.133 now incorporate? Is the goggle high-velocity test speed 250 ft/s or 225 ft/s (CONFLICT with `ansi-isea-z87-1-2020-impact-tests`)? Can safety spectacles carry D3? Check the ISEA standard text and the eCFR.
9. NSF/ANSI 49 current edition: what are the lighting-intensity threshold (lux), noise limit and vibration limit? EN 12469: confirm ≥ 750 lx and ≤ 65 dB(A). Read the standards' summaries or the cabinet makers' NSF test reports.
10. Measure, on our bench: lux at the bench and inside one BSC; the actual x-height of the smallest printed text on our tube labels, reagent-bottle lot fields and plate rim alphanumerics; and pipette-window digit height on the 3 most-used pipette models. Use calipers, a lux meter and photos at known distance.
11. Measure OCR and VLM accuracy against character x-height (px) on real tube labels and handwritten lids, from 6 to 30 px, with motion blur at 5, 10 and 30°/s. This replaces `ocr_min_px` (requirements: 12, `ASSUMED`) and backlog item B-3.
12. Measure Data Matrix decode rate against px/module (1.5, 2, 3) with zxing-cpp on tube-side and cap codes at 30–40 cm, including through BSC sash glass.
13. Does 70% ethanol, 10% bleach or a quat wipe (50 cycles) craze, haze or strip the coatings of polycarbonate Z87 lenses and the candidate display glasses? Run an ISO 22088-style wipe test and record haze or transmittance before and after.
14. EU GMP Annex 22 and revised Annex 11: were they finalised by Dec 2026, and what is the final wording on generative AI in critical vs non-critical GMP use? Check EudraLex Volume 4.
15. Does recorded egocentric video become GLP raw data (21 CFR 58.3(k)) when it supports a recorded value? Check FDA GLP Q&A and OECD GLP advisory documents, and the GDPR/works-council constraints on head-camera video in EU labs.
16. How well do glasses cameras see through BSC sash glass (reflection of overhead lights, IR-cut, tint)? Measure the contrast of a label photographed through the sash at 45° and at 90°.
17. How long does a 4 °C → 22 °C / 50% RH transition fog a polycarbonate lens and a waveguide? Measure in our cold room, with and without anti-fog coating.

## Sources

1. https://saschalange.github.io/res/Masterthesis_SaschaLange_Evaluating-the-Effect-of-AR-Assistance-on-Task-Performance-in-Manual-Liquid-Handling-Scenarios.pdf (Lange S., Univ. Würzburg master's thesis, 20 Dec 2023; read in full via `git clone` of github.com/saschalange/saschalange.github.io, commit 10bc20c)
2. https://hci.uni-wuerzburg.de/topics/20230620-mt-lange-ar-pipetting-assistance (via `enterprise-ar-headsets.md`)
3. https://github.com/czbiohub/WellLit
4. https://github.com/czbiohub-sf/WellLit-TubeToWell
5. https://www.biorxiv.org/content/10.1101/2021.12.17.473010v2 (WellLit preprint; host blocked here; content via source 64)
6. https://github.com/zaixizhang/LabOS
7. https://arxiv.org/abs/2510.14861 (LabOS; not opened, id from source 6)
8. https://www.biorxiv.org/content/10.1101/2025.10.16.679418v1.full (LabOS; via source 64)
9. https://github.com/aistairc/FineBio (arXiv 2402.00293; IJCV 133:7352–7367, 2025)
10. https://github.com/jiemingcui/probio
11. https://github.com/Opentrons/opentrons/blob/edge/shared-data/labware/definitions/2/corning_96_wellplate_360ul_flat/1.json
12. https://github.com/Opentrons/opentrons/blob/edge/shared-data/labware/definitions/2/biorad_96_wellplate_200ul_pcr/1.json
13. https://github.com/Opentrons/opentrons/blob/edge/shared-data/labware/definitions/2/corning_384_wellplate_112ul_flat/1.json
14. https://github.com/Opentrons/opentrons/blob/edge/shared-data/labware/definitions/2/opentrons_24_tuberack_eppendorf_1.5ml_safelock_snapcap/1.json
15. https://github.com/Opentrons/opentrons/blob/edge/shared-data/labware/definitions/2/opentrons_96_aluminumblock_generic_pcr_strip_200ul/1.json
16. https://github.com/Opentrons/opentrons and https://pypi.org/project/opentrons/ (version 10.1.0 seen via pip)
17. https://github.com/tesseract-ocr/tessdoc/blob/main/tess3/FAQ-Old.md
18. https://github.com/tesseract-ocr/tessdoc/blob/main/ImproveQuality.md
19. https://pypi.org/project/benchling-sdk/ (1.25.0; service list read from the wheel)
20. https://github.com/benchling/app-examples-python
21. https://github.com/benchling/integration-examples
22. https://github.com/elabftw/elabftw and https://pypi.org/project/elabapi-python/ (6.0.1)
23. https://github.com/scinote-eln/scinote-web
24. https://www.slas.org/education/ansi-slas-microplate-standards/ (URL from the source 1 bibliography; not opened)
25. https://de.gilson.com/trackman-connected.html (URL from the source 1 bibliography, retrieved there 2023-02-05; not opened)
26. https://biosistemika.com/platr/ (URL from the source 1 bibliography; not opened)
27. https://pipette-show.de/build (URL from the source 1 bibliography); Falk J., Mendler M., Kabisch J. ACS Synth. Biol. 11(2):996–999 (2022)
28. https://doi.org/10.1371/journal.pbio.1002165 (Freedman, Cockburn, Simcoe 2015; not opened)
29. https://doi.org/10.1038/533452a (Baker 2016; not opened)
30. https://doi.org/10.1038/483531a (Begley & Ellis 2012; not opened)
31. https://doi.org/10.1038/nrd3439-c1 (Prinz, Schlange, Asadullah 2011; not opened)
32. https://doi.org/10.7554/eLife.71601 (Errington et al. 2021; not opened)
33. https://doi.org/10.1186/s13059-016-1044-7 (Ziemann, Eren, El-Osta 2016; not opened)
34. https://doi.org/10.1371/journal.pone.0186281 (Horbach & Halffman 2017; not opened)
35. https://doi.org/10.1093/nar/gkv136 (Olarerin-George & Hogenesch 2015; not opened)
36. Drexler H.G., Uphoff C.C. Cytotechnology 39:75–90 (2002). URL not retrieved
37. Hughes P. et al. BioTechniques 43:575–586 (2007). URL not retrieved
38. Plebani M. Clin. Chem. Lab. Med. 44(6) (2006), "Errors in clinical laboratories or errors in laboratory medicine?" URL not retrieved (46–68% quoted in source 1)
39. Dzik W.H. et al. Vox Sanguinis 85:40–47 (2003). URL not retrieved
40. Toker L. et al. F1000Research 5:2103 (2016), "Whose sample is it anyway?" URL not retrieved
41. Swain A.D., Guttmann H.E. NUREG/CR-1278, Handbook of Human Reliability Analysis (THERP), US NRC (1983). URL not retrieved
42. https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-11 (not opened)
43. https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-58 (not opened)
44. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/data-integrity-and-compliance-drug-cgmp-questions-and-answers (FDA 2018; not opened)
45. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/part-11-electronic-records-electronic-signatures-scope-and-application (FDA 2003; not opened)
46. MHRA "GXP Data Integrity Guidance and Definitions" (March 2018); PIC/S PI 041-1 (July 2021). URLs not retrieved
47. OECD Series on Principles of GLP and Compliance Monitoring No. 17 (2016) and No. 22 (2021). URL not retrieved
48. European Commission, EudraLex Vol. 4, consultation drafts of revised Annex 11 and new Annex 22 "Artificial Intelligence" (July 2025). URL not retrieved
49. FDA draft guidance "Considerations for the Use of Artificial Intelligence to Support Regulatory Decision-Making for Drug and Biological Products" (January 2025). URL not retrieved
50. ISO/IEC 17025:2017. URL not retrieved
51. https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.133 (not opened)
52. https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450 (not opened)
53. ANSI/ISEA Z87.1-2020 Occupational and Educational Personal Eye and Face Protection Devices. URL not retrieved
54. EN 166:2001 Personal eye protection — Specifications; ISO 16321-1:2021. URLs not retrieved
55. CDC/NIH Biosafety in Microbiological and Biomedical Laboratories (BMBL), 6th ed. (2020). URL not retrieved
56. NSF/ANSI 49 Biosafety Cabinetry: Design, Construction, Performance, and Field Certification. URL not retrieved
57. EN 12469:2000 Biotechnology — Performance criteria for microbiological safety cabinets. URL not retrieved
58. EN 12464-1:2021 Light and lighting — Lighting of work places — Indoor work places. URL not retrieved
59. ISO 8655-2:2022 Piston-operated volumetric apparatus — Part 2: Pipettes. URL not retrieved
60. ISO/IEC 16022 Data Matrix bar code symbology specification. URL not retrieved
61. Regulation (EC) 1272/2008 (CLP) as amended by Regulation (EU) 2024/2865. URL not retrieved
62. OSHA Hazard Communication Standard final rule, 2024 update (29 CFR 1910.1200). URL not retrieved
63. https://doi.org/10.1038/nmeth.3028 (Zielinski D. et al., iPipet, Nat. Methods 2014; not opened)
64. This program's cycle-0 notes: `research/enterprise-ar-headsets.md` (F7, sources 124–131) and `data/sensing-compute-power.yaml` (records `gilson-*`, `sartorius-picus-2`, `mettler-toledo-mt-sics`)
65. Hile H., Kim J., Borriello G. "Microbiology tray and pipette tracking as a proactive tangible user interface", LNCS (2004), pp. 323–339 (via source 1)
66. Scholl P.M., Wille M., Van Laerhoven K. (2015) "Wearables in the wet lab"; Scholl P.M., Schultes T., Van Laerhoven K. (2015) "RFID-based compound identification in wet laboratories with Google Glass" (via source 1)
67. Lippi G. et al. Clin. Chem. Lab. Med. 55(7) (2017); Yamamoto T. et al. Accred. Qual. Assur. 19(6):459–463 (2014) (via source 1)
68. LabTwin (Berlin) and LabVoice voice lab assistants: names from prior knowledge; no URL retrieved; 2026 status unknown
69. Andrew Alliance (OneLab, Pipette+, Andrew+), reported as part of Waters: from prior knowledge; no URL retrieved
