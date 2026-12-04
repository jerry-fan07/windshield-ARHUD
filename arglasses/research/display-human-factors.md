# Human factors of see-through head-worn displays for close manual work

- **Topic:** luminance and contrast against real backgrounds, see-through transmittance, virtual image distance and vergence-accommodation conflict at 30-60 cm, monocular vs binocular, text size and ppd, FOV, registration and latency, peripheral vision, mass, prescription, IR eye safety, attention tunnelling, alert modality; ends with numeric design targets for LoFi and HiFi
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note (read first):** No web page was read for this topic. The turn's shared WebSearch budget (200 calls) was already used up by the other cycle-0 topics when this one started, and WebFetch failed DNS for `jov.arvojournals.org` and `pmc.ncbi.nlm.nih.gov` (both hosts must be allowed in the session's network settings before a re-run). Values therefore come from three places, each marked: (a) **sibling** = a value another cycle-0 note sourced on 2026-12-04 (URL and tag carried over unchanged); (b) **derived** = arithmetic in this note, formula given; (c) **recall** = a standard or peer-reviewed result from the researcher's background knowledge, not re-read on 2026-12-04. Every recall value is tagged `UNVERIFIED`. DOIs are given only where the researcher is confident of them, and none was resolved this cycle; sources with no URL are cited bibliographically. Open question 1 is a verification pass over every recall value. `ASSUMED` = design input.

## Summary

Focus, not brightness, limits bench overlays. Work at 30-60 cm needs 1.7-3.3 D. COTS glasses image at 2-6 m (0.2-0.5 D), so each glance needs about 2 D of refocus, four times the ~0.5 D comfort rule. From about age 45, users cannot comfortably hold both in focus. A fixed image plane at 0.45-0.5 m stays inside the stereo comfort zone for about 36-72 cm (derived from Shibata 2011; coefficients read 2026-12-04, recalled range was 34-69 cm). Bench backgrounds are 10-300 cd/m², so 400-600 nits gives contrast ≥ 3 even at 80% see-through. On a sunlit ramp, contrast 1.5 against 10,000 cd/m² needs about 4,000 nits or dimming to ≤ 15%. Birdbath (~25%) and Magic Leap 2 (≤ 22%) see-through equal category-2 sunglasses. Well-level registration at 40 cm needs ≤ 0.3° total error, so about ≤ 10 ms uncompensated motion-to-photon at 30°/s. Literature values were recalled in cycle 0; a verification pass on 2026-12-04 re-read or corrected many of them (see the verification log at the end), and the rest stay `UNVERIFIED`.

## Findings

`[n]` = numbered source. Seen: `sib` = seen 2026-12-04 by a sibling note through search extracts; `der` = derived here 2026-12-04; `rec` = recall, not opened 2026-12-04. Structured records: `data/display-human-factors.yaml` (36 records). OSHA noise limits reuse `data/sensing-compute-power.yaml#osha-1910-95-noise`; Z87.1 impact values are in `data/aviation-mx-domain.yaml#ansi-isea-z87-1-2020`.

### F1. Background luminance the overlay must beat (L = ρ·E/π for a matte surface)

| Setting | Illuminance E (lx) | Surface, reflectance ρ | L_bg (cd/m²) | Tag | Src | Seen |
|---|---|---|---|---|---|---|
| Lab bench, white paper / white bench | 500-1,000 | 0.85 `ASSUMED` | 135-271 | derived | [84][40] | der |
| Lab bench, black epoxy top | 500-1,000 | 0.05 `ASSUMED` | 8-16 | derived | [84] | der |
| Lab general lighting norm | 500 (laboratories) | — | — | `UNVERIFIED` | EN 12464-1 [40] | rec |
| Biosafety cabinet interior, stainless | 800-1,200 (use-cases) | 0.5 diffuse `ASSUMED` | 127-191 (use-cases says 200-350) | derived / `ASSUMED` | [84] | der |
| Hangar, white paint | 300-1,000 | 0.8 `ASSUMED` | 76-255 | derived | [84] | der |
| Hangar, grey primer | 300-1,000 | 0.3 `ASSUMED` | 29-95 | derived | [84] | der |
| Ramp, sunlit asphalt | 100,000 | 0.1 `ASSUMED` | 3,180 | derived | [84] | der |
| Ramp, sunlit concrete | 100,000 | 0.25-0.35 `ASSUMED` | 7,960-11,140 (requirements.yaml uses 8,000) | derived | [84] | der |
| Ramp, sunlit white fuselage (Lambertian approx.) | 100,000 | 0.8 `ASSUMED` | 25,500 | derived | — | der |
| Clear sky away from the sun | — | — | 5,000-10,000 `ASSUMED` | `ASSUMED` | [84] | — |
| HUD design ambient (sunlit cloud), 10,000 fL | — | — | 34,263 (10,000 × 3.4263) | null (FAA AC 25-11B App. F, F.4.7.1.1: 5 to 10,000 fL "as specified in SAE AS8055") | SAE AS8055 [38] | 2026-12-04 |

Indoor backgrounds span about 8-300 cd/m² (35×). Outdoor backgrounds span 3,000-34,000 cd/m² (10×). The ramp-to-bench ratio is about 30-250×, so one fixed display luminance cannot serve both. Auto-brightness from an ambient sensor is required.

### F2. Contrast formulas and legibility thresholds

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| AR/HUD contrast ratio (used in `calc/metrics.py` and the windshield HUD plan) | CR = (L_d + T·L_bg) / (T·L_bg) = 1 + L_d/(T·L_bg); L_d = virtual-image luminance at the eye, T = see-through transmittance | definition | [85] | der |
| Weber contrast of the overlay | C_W = L_d/(T·L_bg) = CR − 1 (CR 1.15 ⇔ C_W 0.15) | definition | — | der |
| Windshield HUD plan in this repo | CR ≥ 1.15 vs 10,000 cd/m² sky (≥ 1,500 cd/m² at the eye) | `ASSUMED` there | [85] | der |
| Airborne HUD minimum (symbology) | CR 1.2 against 10,000 fL | `UNVERIFIED` (not found 2026-12-04: AS8055 text not reachable; FAA AC 25-11B and AC 90-106 cite AS8055 but give no CR value) | SAE AS8055 [38] | rec |
| HUD / HWD contrast values tabulated by the FAA (DOT/FAA/AM-25/07, report date January 2025, table pp. 25-26 of the PDF) | HUD minimum 1.15:1 over 0-8,000 fL and HUD contrast "required (monochromatic)" 1.5:1 (both Weintraub & Ensing 1992); HWD 1.4:1 (Rash et al. 1998); HWD 1.2:1 (Patterson et al. 2006); HWD day symbology > 1.5:1 against 3,000 fL and ≤ 7:1 at 1 fL (Rash et al. 1996) | null (secondary review; the cited primaries not opened) | [38] (FAA report URL there) | 2026-12-04 |
| Common design values for HMD symbology in daylight | 1.3 minimum, 1.5 desirable | `UNVERIFIED` | source not identified (recall) | rec |
| Emissive-display text, WCAG 2.1 AA | 4.5:1 normal text, 3:1 large text (AAA 7:1); ratio = (L1+0.05)/(L2+0.05) of relative luminance | null (SC 1.4.3, 1.4.6 and the contrast-ratio definition read in the W3C source repository) | [35] | 2026-12-04 |
| Requirements now in force | R-DSP-3 bench CR ≥ 1.5 (LoFi) / 2.0 (HiFi); R-DSP-4 ramp CR ≥ 1.15 / 1.4 | `ASSUMED` | requirements.yaml | der |

Caveats for the CR formula: it ignores veiling glare and haze inside the combiner, the display's own black level (an LCoS/DLP "black" adds to L_bg), and colour. Additive optics cannot draw dark text or dark fills. Every cue is light added on top of the work, so fills hide the well or fastener underneath. Detection (an arrow or ring) works at CR 1.15-1.5. Reading text needs more. This note uses ≥ 3 for text indoors (`ASSUMED`, between the HUD floor and WCAG large text).

### F3. Display luminance at the eye needed for a target CR (derived: L_d = (CR − 1)·T·L_bg)

Cells give L_d in nits for CR 1.15 / 1.5 / 3.

| L_bg (cd/m²) | T = 0.80 (waveguide) | T = 0.40 (HL2-class) | T = 0.25 (birdbath) | T = 0.15 (dimmed) | T = 0.05 (dimmed) |
|---|---|---|---|---|---|
| 135 (paper, 500 lx) | 16 / 54 / 216 | 8 / 27 / 108 | 5 / 17 / 68 | 3 / 10 / 40 | 1 / 3 / 14 |
| 250 (requirements bench ref) | 30 / 100 / 400 | 15 / 50 / 200 | 9 / 31 / 125 | 6 / 19 / 75 | 2 / 6 / 25 |
| 8,000 (sunlit concrete) | 960 / 3,200 / 12,800 | 480 / 1,600 / 6,400 | 300 / 1,000 / 4,000 | 180 / 600 / 2,400 | 60 / 200 / 800 |
| 10,000 (bright sky) | 1,200 / 4,000 / 16,000 | 600 / 2,000 / 8,000 | 375 / 1,250 / 5,000 | 225 / 750 / 3,000 | 75 / 250 / 1,000 |
| 25,500 (white fuselage) | 3,060 / 10,200 / 40,800 | 1,530 / 5,100 / 20,400 | 956 / 3,190 / 12,750 | 574 / 1,910 / 7,650 | 191 / 638 / 2,550 |
| 34,263 (10,000 fL) | 4,112 / 13,705 / 54,821 | 2,056 / 6,853 / 27,410 | 1,285 / 4,283 / 17,132 | 771 / 2,570 / 10,279 | 257 / 857 / 3,426 |

Published devices against these backgrounds (derived CR at 250 / 8,000 / 10,000 / 34,263 cd/m²; T = 0.8 `ASSUMED` where not published):

| Device | L_d (nits) | T | CR bench | CR concrete | CR sky | CR 10,000 fL | Src |
|---|---|---|---|---|---|---|---|
| Even G2 (green microLED waveguide) | 1,200 | 0.8 `ASSUMED` | 7.0 | 1.19 | 1.15 | 1.04 | [51] sib |
| Rokid Glasses (green) | 1,500 `UNVERIFIED` | 0.8 `ASSUMED` | 8.5 | 1.23 | 1.19 | 1.05 | [54] sib |
| RayNeo X3 Pro (colour microLED) | 6,000 peak / 3,500 avg | 0.8 `ASSUMED` | 31 / 18.5 | 1.94 / 1.55 | 1.75 / 1.44 | 1.22 / 1.13 | [50] sib |
| Vuzix M4000 (monocular) | 5,000 `CONFLICT` >1,000 | 0.8 `ASSUMED` | 26 | 1.78 | 1.62 | 1.18 | [49] sib |
| Meta Ray-Ban Display (monocular) | up to 5,000 `UNVERIFIED` | 0.8 `ASSUMED` (Transitions lens darkens outdoors; % not published) | 26 | 1.78 | 1.62 | 1.18 | [75] sib |
| HoloLens 2 | ~500 claim (`CONFLICT` 16-538 measured; 2,366 max in one study) | 0.40 `CONFLICT` 0.286 | 6.0-8.0 | 1.16-1.22 | 1.12-1.17 | 1.04-1.05 | [45][46] sib |
| Magic Leap 2 | 2,000 `UNVERIFIED` | 0.20 clear / 0.003 darkest (`CONFLICT` 0.22 max) | 41 | 2.25 / 84 | 2.0 / 68 | 1.29 / 20 | [47][48] sib |
| XREAL 1S (birdbath) | 700 `UNVERIFIED` | 0.25 `ASSUMED` | 12.2 | 1.35 | 1.28 | 1.08 | [42] sib |

Reading: indoors every device passes, and most are far too bright at full output (CR 7-41 against a 250 cd/m² bench), so auto-dimming is needed to avoid masking the work. Outdoors only a 5,000-6,000-nit engine or ML2-style dimming reaches CR ≥ 1.4 on concrete. Nothing reaches 1.3 against a 10,000 fL cloud or a sunlit white fuselage without dimming.

### F4. See-through transmittance: standards, devices, effect on seeing the work

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| ANSI/ISEA Z87.1 clear lens luminous transmittance | ≥ 85% | `UNVERIFIED` (not found 2026-12-04; only a search extract of a 1976 OSHA interpretation giving ≥ 89% for the superseded Z87.1-1968) | [18] | rec |
| ISO 12312-1 filter categories (luminous transmittance) | cat 0: > 80%; cat 1: 43-80%; cat 2: 18-43%; cat 3: 8-18%; cat 4: 3-8% (not for driving at any time) | null (Table 1 of [17]'s reproduction, read 2026-12-04) | [17] | 2026-12-04 |
| ISO 12312-1 twilight/night driving | lenses < 75% not suitable | null (same source) | [17] | 2026-12-04 |
| Birdbath glasses (XREAL, VITURE, RayNeo Air class) | ~25% → ISO cat 2 sunglasses (derived) | `UNVERIFIED` | [42] sib | sib |
| HoloLens 2 | ~40% (blocks ~60%) `CONFLICT` 28.6% | `CONFLICT` | [45][46] sib | sib |
| Magic Leap 2 dimmer range | 0.3-20% `CONFLICT` 0.3-22% (clear state is about cat 2) | `CONFLICT` | [47][48] sib | sib |
| Geometric waveguide (Meta Ray-Ban Display) | each partial mirror reflects ~5% | null | [43] sib | sib |
| Diffractive waveguide | 97% claim, not measured | `UNVERIFIED` | [42] sib | sib |
| DisplayModule waveguide modules; dimmer speed | > 80-85% (vendor); electrochromic ~5 s, LC ≤ 100 ms (patent survey) | sibling note | [86] | sib |
| Effective task illuminance behind the combiner, 500 lx bench | T 0.85 → 425 lx; 0.40 → 200; 0.25 → 125; 0.20 → 100; 0.15 → 75 | derived | — | der |
| T needed to keep ≥ 500 lx effective (EN 12464-1 lab level) | 0.63 at an 800 lx bench; 0.50 at 1,000 lx; impossible at 300-500 lx | derived | [40] | der |

Effects (reasoning from the numbers above, not measured): a 25% combiner turns a 500 lx bench into a 125 lx scene. Pupils dilate, which shrinks depth of field at 30-40 cm. Dark, low-contrast details (meniscus, bubbles in a tip, safety-wire twist, FOD on a dark floor) lose visibility first. A dimmer that fails dark blinds the wearer mid-task. The design rule is fail-clear: the unpowered state must be the clearest state. ML2's unpowered dimmer state is not published (sibling open question). Tinted combiners also shift colour, which matters for phenol-red medium, cap colours, torque stripe and wire colours. ISO 12312-1:2013 sets requirements for the transmittance of red, yellow, green and blue traffic signals (Q factors) as well as luminous transmittance [17] (confirmed 2026-12-04 in the reproduction cited there; Q limits not copied here).

### F5. Virtual image distance (VID), vergence-accommodation conflict (VAC), refocus cost

Dioptric mismatch |1/VID − 1/d_work| (D), derived:

| VID (m) | work 0.30 m | 0.40 m | 0.45 m | 0.60 m | 1.0 m |
|---|---|---|---|---|---|
| 0.45 | 1.11 | 0.28 | 0.00 | 0.56 | 1.22 |
| 0.50 | 1.33 | 0.50 | 0.22 | 0.33 | 1.00 |
| 0.75 | 2.00 | 1.17 | 0.89 | 0.33 | 0.33 |
| 1.0 | 2.33 | 1.50 | 1.22 | 0.67 | 0.00 |
| 2.0 (HoloLens 2, recall [9]) | 2.83 | 2.00 | 1.72 | 1.17 | 0.50 |
| 4.0 (XREAL One Pro [55]; `CONFLICT` 6 m [56]) | 3.08 | 2.25 | 1.97 | 1.42 | 0.75 |
| 6.0 (RayNeo Air 4 Pro upper, `UNVERIFIED` [57]) | 3.17 | 2.33 | 2.06 | 1.50 | 0.83 |

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Stereo "zone of comfort" (Shibata et al. 2011, Eq. 2), focal distance D_f vs vergence distance D_v, both in D | far boundary D_f = 1.129·D_v + 0.442; near boundary D_f = 1.035·D_v − 0.626. For a focal plane D_f, comfortable vergence runs from (D_f − 0.442)/1.129 (far) to (D_f + 0.626)/1.035 (near); about ±0.5 D at far distances, wider in D at near | null (read 2026-12-04; was recalled as v = 1.129·A + 0.442 near / 1.035·A − 0.626 far, i.e. near and far swapped and the relation inverted) | [1] | 2026-12-04 |
| Comfort-zone coverage of a fixed focal plane (derived from the line above) | 0.40 m → 33-55 cm; 0.45 m → 36-63 cm; 0.50 m → 39-72 cm; 0.60 m → 45-92 cm; 1 m → 64-202 cm; 2 m → 92 cm-19 m (was 31-51, 34-60, 37-69, 43-91, 64-244 cm, 99 cm-∞ from the recalled form) | derived | [1] | der |
| Focal plane needed for content at 40 cm | 0.31-0.51 m (at 60 cm: 0.43-0.91 m); was 0.33-0.55 m (0.45-0.92 m) | derived | [1] | der |
| "0.5 D rule" (VAC tolerated without discomfort) | ~0.5 D, consistent with [1] at far distances | `UNVERIFIED` | [1][2] | rec |
| VAC effects (Hoffman et al. 2008) | conflicts slow binocular fusion, reduce stereo performance and cause visual fatigue | null: abstract (https://pmc.ncbi.nlm.nih.gov/articles/PMC2879326/) reports that with correct or nearly correct focus cues the time to identify a stereo stimulus fell, time-limited stereoacuity rose, depth distortions fell, and fatigue and discomfort fell | [2] | abstract, read 2026-12-04 |
| Depth of focus of the eye | about ±0.3 D (pupil size not stated in the secondary source) | null (secondary: Shibata 2011 [1] uses 0.3 D as the eye's depth of focus, citing [6]; [6] itself not reachable) | [1][6] | 2026-12-04 |
| Accommodation dynamics | latency ~0.3-0.4 s, then ~0.5-1 s to settle | `UNVERIFIED` (citation confirmed via Crossref; scanned text on PMC not readable by curl) | [7] | rec |
| AR-to-world focal switching (Gabbard, Mehra, Swan 2019) | switching context and focal distance between AR text and real text lowered task performance and raised eye fatigue | `UNVERIFIED` (finding not read; citation confirmed: IEEE TVCG 25(6):2228-2241, https://api.crossref.org/works/10.1109/tvcg.2018.2832633) | [5] | rec |
| Varifocal vs monovision (Koulieris 2017; Konrad 2016) | focus-tunable optics drove accommodation and improved comfort; monovision gave little or no benefit | Koulieris confirmed: abstract (https://api.crossref.org/works/10.1145/3072959.3073622) says only the focus-adjustable-lens design drove accommodation (DoF rendering and monovision did not) and it improved comfort significantly more than the others. Konrad: citation confirmed (CHI 2016:1211-1220, https://api.crossref.org/works/10.1145/2858036.2858140), finding `UNVERIFIED` | [3][4] | abstract, read 2026-12-04 |
| Microsoft HoloLens guidance | display focal distance ~2.0 m; place holograms ~1.25-5 m | `UNVERIFIED` (URL recalled; unreachable 2026-12-04: learn.microsoft.com refused) | [9] | rec |
| Amplitude of accommodation (Hofstetter) | min 15 − 0.25·age; mean 18.5 − 0.30·age; max 25 − 0.40·age (D) | null (secondary: clinical review Table 1, see [8]) | [8] | 2026-12-04 |
| Mean amplitude by age (derived) | 30 y: 9.5 D; 40 y: 6.5; 45 y: 5.0; 50 y: 3.5; 55 y: 2.0; 60 y: 0.5 | derived | [8] | der |
| Sustainable fraction (rule of thumb: use ≤ half the amplitude) | 40 cm (2.5 D) is comfortable only to about age 45 (mean); minimum-amplitude users fail from about 40 | `UNVERIFIED` rule; derived ages | [8] | der |
| Product VIDs | XREAL One Pro 4 m `CONFLICT` 6 m; RayNeo Air 4 Pro 4-6 m `UNVERIFIED`; Even G2, Rokid, Meta Ray-Ban Display, Vuzix Z100: not published | sib | [55][56][57] | sib |
| Ways to bring a VID in to 0.45-0.75 m | panel shift ~0.5-1 mm toward an f = 20 mm eyepiece; push-pull lens pair (−D eye side / +D world side) on a waveguide; tunable lens (Optotune, 6-15 ms settling) | sibling note | [86] | sib |

Consequences: (1) COTS glasses at 2-6 m force ~2 D refocus per glance at 40 cm. That is 4× the 0.5 D rule and ≥ 1 s of accommodation per round trip. (2) A presbyope wearing single-vision readers for 40 cm sees a 2-6 m image blurred by about 2 D. A near VID (0.45-0.5 m) puts the work and the cue in the same focus and so serves the older worker best. Progressive lenses put the near zone low, so the display must sit where the wearer looks through the matching zone. (3) Head-locked text at a near VID blurs when the wearer looks far (ramp walk-around, reading a placard at 3 m). For mixed near and far use, HiFi needs varifocal optics or two planes.

### F6. Monocular vs binocular display

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Binocular rivalry with monocular see-through HMDs (Laramee & Ware 2002) | rivalry and interference between the display eye and the world; worse with busy or moving backgrounds | null: abstract (https://api.crossref.org/works/10.1145/568513.568516) reports large rivalry and visual-interference effects (roughly additive) over a moving TV background, smaller over a static bookshelf, and concludes monocular transparent HMDs may be unsuitable for visually dynamic environments | [10] | abstract, read 2026-12-04 |
| Visual issues of head-mounted monocular displays (Peli 1990) | rivalry, eye-dominance effects and discomfort; alignment and focus matter | `UNVERIFIED` (finding not read; citation confirmed: Opt Eng 29(8):883-892, https://api.crossref.org/works/10.1117/12.55674) | [11] | rec |
| Near-eye vs desktop display (Sheedy & Bergstrom 2002) | near-eye (monocular) display: lower reading performance and more discomfort than a desktop monitor | `UNVERIFIED` (finding not read; citation confirmed on Crossref, doi 10.1097/00006324-200205000-00010) | [12] | rec |
| Devices in the survey | monocular: Meta Ray-Ban Display (right), Vuzix Z100 (right), Vuzix M400/M4000, RealWear (occluding boom), Brilliant Frame. Binocular: Even G2, Rokid Glasses, RayNeo X3 Pro, XREAL, Magic Leap 2, HoloLens 2, Snap Spectacles/Specs | sib | [44][49][51][54][50] | sib |
| Binocular alignment tolerances (vertical, convergence, divergence) | not retrieved this cycle | — | open question 8 | — |

Design reading: a monocular display has no vergence cue, so it has no vergence conflict, but it still needs refocus. It allows only 2D cues at one depth. It frees the other eye completely, which is safer if the display fails. Rivalry rises when the display eye looks at bright, busy content, so keep monocular cues sparse and on dark backgrounds. Let the user pick the eye. Binocular is needed for world-locked overlays at the right depth (HiFi). Binocular sets need tight left-right alignment; the tolerance values are not yet sourced.

### F7. Text size, angular resolution (ppd), legibility

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| 20/20 (Snellen) letter | 5 arcmin tall, 1 arcmin stroke → 1 px/arcmin = 60 ppd | definition | — | — |
| Minimum character height, office displays (ANSI/HFES 100-2007; ISO 9241-303) | ≥ 16 arcmin; preferred 20-22 arcmin | `UNVERIFIED` (not found 2026-12-04: neither standard is on an allowed host) | [13] | rec |
| Minimum dot-matrix glyph | 5×7 (numerals, short labels); 7×9 for continuous text | `UNVERIFIED` (not found 2026-12-04) | [13] | rec |
| ppd needed (derived = glyph px / height in degrees) | 7-px glyph: 26 ppd at 16′, 21 at 20′, 18 at 24′. 9-px glyph: 34 ppd at 16′, 27 at 20′, 23 at 24′ | derived | — | der |
| Physical size at 0.45 m | 16′ = 2.1 mm; 20′ = 2.6 mm; 24′ = 3.1 mm; 30′ = 3.9 mm | derived | — | der |
| Device ppd | Meta Ray-Ban Display 42 (published); XREAL 1S ~43; XREAL One Pro ~38; Vuzix M4000 ~35; Magic Leap 2 ~32; Rokid ~27; RayNeo X3 Pro ~26; Even G2 ~23 (576-px canvas) to ~26 (640 px) | sib / derived (calc/metrics.py split) | [44][47][49][50][51][53][54] | der |
| Glance budget (NHTSA in-vehicle guideline) | single glance ≤ 2 s; total ≤ 12 s per task | `UNVERIFIED` (federalregister.gov refused; values match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC12329158/) | [34] | sec, read 2026-12-04 |

Reading: at ~26 ppd (Rokid, RayNeo X3, Even G2) the smallest legible text is about 20-24 arcmin with a 7-9 px glyph. That allows about 3-5 short lines in a 15-20° window. 35 ppd allows 16-arcmin text with a 9-px glyph. 4-bit green (Even G2) limits anti-aliasing and rules out red/green coding.

### F8. Field of view: glanceable cues vs world-locked overlays (derived geometry)

| Target | Size | Distance | Angle (H × V) | Src |
|---|---|---|---|---|
| SBS 96-well plate footprint | 127.76 × 85.48 mm | 40 cm | 18.1° × 12.2° (21.8° diag) | footprint read 2026-12-04 in https://raw.githubusercontent.com/Opentrons/opentrons/edge/shared-data/labware/definitions/2/biorad_96_wellplate_200ul_pcr/1.json (record `ansi-slas-microplate-standards`); [14] not opened; der |
| Same plate | — | 30 cm | 24.0° × 16.2° (28.7° diag) | der |
| Bench work zone (plate + reservoir + tip box) | 300 mm `ASSUMED` | 40 cm | 41° | der |
| Biosafety-cabinet work zone | 600 mm `ASSUMED` | 40 cm | 74° | der |
| Aircraft access panel | 500 mm `ASSUMED` | 60 cm | 45° | der |
| Glance text block: 3 lines × 24′ at 1.5 line pitch, 25 characters at 0.7 aspect | — | — | ~7° × 2° | der |
| Narrow-FOV AR effects (Ren 2016; Trepkowski 2019) | narrower FOV slows visual search and increases head movement; information density interacts | `UNVERIFIED` (findings not read; citations confirmed: IEEE VR 2016:93-102, https://api.crossref.org/works/10.1109/vr.2016.7504692; IEEE VR 2019:575-584, https://api.crossref.org/works/10.1109/vr.2019.8798312) | [39] rec |
| Magic Leap 2 eye-tracking accuracy | best within ~15° of neutral gaze | sib | [74] |
| Natural gaze shifts (N = 110) | used ~30.8° of head rotation; head rotation ~4× slower in video passthrough | sib | [67] |

Reading: glanceable cues need about 10-15° diagonal. Registering one 96-well plate needs ≥ 22° diagonal plus margin for head motion (≥ 25-30°). Overlays across a whole bench or BSC (41-74°) exceed any buyable see-through FOV (max 70°), so off-screen pointers are mandatory.

### F9. Registration accuracy and the latency it implies (derived)

| Quantity | Value | Basis |
|---|---|---|
| 96-well pitch at 40 cm (9.0 mm, ANSI/SLAS 4-2004) | 1.29° full pitch; 0.64° half (wrong-well boundary); 0.32° quarter | atan(pitch/d) [14] |
| 384-well (4.5 mm) / 1536-well (2.25 mm) at 40 cm | half pitch 0.32° / 0.16° | der |
| Well diameter ~6.4 mm `ASSUMED` at 40 cm (top diameter is vendor-specific: Corning 96 flat 6.86 mm, Bio-Rad 96 PCR 5.46 mm, read in https://raw.githubusercontent.com/Opentrons/opentrons/edge/shared-data/labware/definitions/2/corning_96_wellplate_360ul_flat/1.json and biorad_96_wellplate_200ul_pcr/1.json) | 0.92° | der |
| Error 1 / 2 / 3 mm at 40 cm | 0.14° / 0.29° / 0.43° | der |
| Fastener pitch 25 mm `ASSUMED` at 60 cm | full 2.39°, half 1.19°; 12.5 mm pitch: half 0.60° | der |
| Rotational lag error = head rate × latency (Azuma 1997: 50°/s × 1 ms = 0.05°) | 0.30° allows 30 / 10 / 6 / 3 ms at 10 / 30 / 50 / 100 °/s; 0.64° allows 64 / 21 / 13 / 6 ms | der (arithmetic exact; [15] citation confirmed at https://api.crossref.org/works/10.1162/pres.1997.6.4.355, its 50°/s example not re-read: www.cs.unc.edu refused) |
| Translational lag error at 40 cm, head translating 0.1 m/s `ASSUMED` | 10 ms → 1 mm → 0.14°; 20 ms → 0.29°; 50 ms → 0.72° | der |
| Total budget 0.3° with static pose + calibration 0.2° (rss) | lag share 0.22° → motion-to-photon × prediction residual ≤ 7.5 ms at 30°/s, i.e. ≤ 25 ms MTP if prediction removes 70% of lag | der (same model as calc/metrics.py) |
| Eye-position error Δ in an OST display: angular error = Δ·\|1/d_obj − 1/VID\| rad | Δ = 3 mm, object at 40 cm: VID ∞ → 0.43°; 2 m → 0.34°; 1 m → 0.26°; 0.5 m → 0.09°; 0.45 m → 0.05° | der (same formula as the windshield HUD plan [85]) |
| Delay as the dominant registration-error source (Holloway 1997) | abstract: "even for moderate head velocities, system delay causes more registration error than all other sources combined"; it also concludes "eye tracking is probably not necessary" (optical STHMD, surgery planning). The ~1 mm of error per ms of delay rule of thumb is not in the abstract (`UNVERIFIED`) | [16] abstract read 2026-12-04 at https://api.crossref.org/works/10.1162/pres.1997.6.4.413 |
| Measured or claimed motion-to-photon | Snap Spectacles 5: 13 ms (OST, claim); Vision Pro: 12 ms photon-to-photon (VST) | sib [58][59] |

Reading: well-level pointing at 40 cm needs ≤ 0.3° total error and ≤ 0.64° in the worst case. That is ≤ 2 mm at the plate. It needs low-latency pose with prediction and late-stage reprojection (≤ ~10 ms uncompensated). It also needs either eye-position knowledge to ≤ ~1 mm (eye tracking or per-user calibration) or a VID near the work. At 40 cm, a VID of 0.45 m cuts eye-position error 7-9× compared with 2 m or infinity. Fastener-level pointing at 60 cm (≥ 12.5 mm pitch) tolerates about 0.6°, which is 2× easier.

### F10. Peripheral vision and safety standards

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Normal monocular field (textbook) | temporal ~90-100°, nasal ~60°, superior ~50-60°, inferior ~70-75° | `UNVERIFIED` | textbook | rec |
| EU driving licence, group 1 (Directive 2006/126/EC Annex III) | horizontal field ≥ 120°, ≥ 50° left and right, ≥ 20° up and down; no defect within 20° of centre | `UNVERIFIED` (eur-lex.europa.eu refused; all four values match the secondary review https://pmc.ncbi.nlm.nih.gov/articles/PMC9561926/) | [19] | sec, read 2026-12-04 |
| HMD-specific numeric limit on peripheral occlusion | none retrieved this cycle | — | open question 15 | — |
| ANSI/ISEA Z87.1 | impact-rated spectacles need lateral (side) coverage; Rx safety lenses marked Z87-2 | `UNVERIFIED` | [18] | rec |
| HoloLens 2 visor | meets basic impact of ANSI Z87.1, CSA Z94.3, EN 166 | sib | [60] | sib |
| Trimble XR10 visor | Z87.1-2015 basic impact; not full peripheral coverage | sib | [61] | sib |
| Magic Leap 2 | Z87.1 testing "ongoing"; lenses pass 21 CFR 801.4 impact | sib | [63] | sib |
| UL 8400 (AR/VR/MR equipment safety) | product-safety standard; ML2 first certified; not an eye-protection standard | sib | [62] | sib |
| Apple Vision Pro guidance | do not use while operating heavy machinery or in uncontrolled environments | sib | [66] | sib |
| FAA OAM report on head-worn display operational human factors | exists; content not read | sib | [73] | sib |

### F11. Mass and comfort for multi-hour wear

| Class | Head-borne mass, g (tag) | Src |
|---|---|---|
| Waveguide display glasses | Vuzix Z100 35-38 (`CONFLICT`); Even G2 36; Rokid Glasses 49 (`UNVERIFIED`); Meta Ray-Ban Display 69 (`CONFLICT` 68); RayNeo X3 Pro 76 | [83][52][54][75][50] sib |
| Birdbath / prism and tethered XR glasses | XREAL One Pro 87 (`UNVERIFIED`); XREAL Aura 95 (+265 g puck) | [82][78] sib |
| Standalone OST glasses and headsets | Snap Specs 2026 132-136; RealWear Arc 3 179 (`CONFLICT` 175); Snap Spectacles 5 226; Magic Leap 2 260 (`CONFLICT` 248; +420 g compute pack) | [77][79][58][76] sib |
| Visor and passthrough headsets | Meta Quest 3 515; HoloLens 2 566; Vision Pro 750-800 | [80][60][81] sib |

No peer-reviewed nose-pad or ear load limit was retrieved this cycle (open question 7). Consumer all-day display glasses cluster at 35-50 g, and everything above ~95 g in the survey uses a headband, a puck or a pack. As `ASSUMED` design rules until sourced: ≤ 50 g for all-shift nose and ear wear; 50-100 g for 1-3 h sessions with good nose pads; > ~100 g needs a crown band or rear counterweight. PPE worn with the display adds its own mass. The current R-WER-1 target (LoFi ≤ 130 g) is a headband number, not a glasses-form number.

### F12. Prescription and age

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Global myopia prevalence (Holden 2016) | 22.9% in 2000; ~34% in 2020; 49.8% (4.76 billion) projected for 2050; high myopia 9.8% in 2050 | `UNVERIFIED` (primary abstract not readable; 2000 and 2050 figures match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC5859838/; ~34% in 2020 still recalled) | [36] | sec, read 2026-12-04 |
| Global presbyopia (Fricke 2018) | ~1.8 billion presbyopes in 2015; ~826 million with near-vision impairment from uncorrected presbyopia | `UNVERIFIED` (primary abstract not readable; both match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC7536603/) | [37] | sec, read 2026-12-04 |
| Rx insert options on display glasses | Even G2 Rx lenses +$159 (record `even-realities-g2`); Vuzix M-series Rx-ready safety frame kit; Brilliant Halo diopter adjust +2 to −6 D; Rokid Max 2 diopter adjust | sib / `UNVERIFIED` | [64][65][87] | sib |
| Over-glasses fit | HoloLens 2-style visor fits over glasses (recall); needs eye relief ≥ ~20 mm `ASSUMED` | `UNVERIFIED` | [60] | rec |
| Rx safety marking | Z87-2 for prescription safety lenses | `UNVERIFIED` | [18] | rec |

Design reading: plan for both myopes (distance Rx, which they may remove for near work) and presbyopes (near add). Eye-side Rx inserts correct the display and the world equally. Only a near VID keeps a presbyope's reading add correct for both the work and the cue.

### F13. Eye safety of IR illuminators (eye tracking)

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Standard | IEC 62471:2006 (= CIE S 009) photobiological safety of lamps and lamp systems; risk groups Exempt, RG1, RG2, RG3 | `UNVERIFIED` (webstore.iec.ch refused 2026-12-04) | [20] | rec |
| Exempt limit, IR eye hazard (cornea/lens, 780-3,000 nm) | E_IR ≤ 100 W/m² for exposure > 1,000 s | `UNVERIFIED` (not readable: webstore.iec.ch and icnirp.org refused, no copy on an allowed host) | [20][21] | rec |
| Exempt limit, retinal thermal, weak visual stimulus (780-1,400 nm) | L_IR ≤ 6,000/α W·m⁻²·sr⁻¹ (α = source angle, rad) | `UNVERIFIED` (webstore.iec.ch refused) | [20] | rec |
| ICNIRP 2013 incoherent visible/IR guideline | corneal IR ≤ 100 W/m² for long exposures | `UNVERIFIED` (citation confirmed on Crossref; text not readable, journals.lww.com and icnirp.org refused) | [21] | rec |
| Measurement distance | IEC 62471 rates non-general-lighting sources at 200 mm. A near-eye illuminator at 15-30 mm must be assessed at the real eye position | `UNVERIFIED` (rule recalled) / `ASSUMED` (consequence) | [20] | rec |
| VCSEL or laser illuminators | fall under IEC 60825-1 (Class 1 needed) | `UNVERIFIED` | — | rec |
| Device IR irradiance | ML2 (4 IR eye cameras), HoloLens 2 (2 IR cameras): not published | sib | [74][60] | sib |

### F14. Attention tunnelling, cognitive capture and AR-induced errors

| Study / source | Setting | Finding | Tag | Src |
|---|---|---|---|---|
| Tang et al. 2003 | assembly, spatially registered AR in HMD vs paper / monitor / HMD text | AR cut assembly errors by ~82% vs paper and lowered workload; authors flag attention tunnelling | `UNVERIFIED` (primary not readable: dl.acm.org refused, no abstract on Crossref; the 82% vs screen or paper matches the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC6668604/; workload and tunnelling points still recalled) | [22] rec; sec read 2026-12-04 |
| Henderson & Feiner 2011 | USMC mechanics, armoured-vehicle turret, HMD AR vs LCD manual | faster to locate tasks, less head movement | `UNVERIFIED` (finding not read; citation confirmed: IEEE TVCG 17(10):1355-1368, https://api.crossref.org/works/10.1109/TVCG.2010.245) | [23] rec |
| Funk, Kosch, Schmidt 2016 | assembly; HMD vs tablet vs paper vs in-situ projection | head-mounted instructions did not beat paper and were slower than projection | `UNVERIFIED` (finding not read; citation confirmed: UbiComp 2016:934-939, https://api.crossref.org/works/10.1145/2971648.2971706) | [27] rec |
| Dixon et al. 2013 | surgical navigation with AR | AR improved accuracy but lowered detection of unexpected findings in the field (inattentional blindness) | `UNVERIFIED` (finding not read: PubMed serves curl a proof-of-work page; citation confirmed: Surg Endosc 27(2):454-461, https://api.crossref.org/works/10.1007/s00464-012-2457-3) | [24] rec |
| Fischer, Haines & Price 1980 (NASA TP-1711) | pilots landing with a HUD | some pilots missed an aircraft on the runway (cognitive capture) | `UNVERIFIED` (counts not recalled; ntrs.nasa.gov refused) | [26] rec |
| Wickens & Alexander 2009 | synthetic vision displays | attentional tunnelling slowed detection of unexpected off-display events | `UNVERIFIED` (finding not read; citation confirmed: Int J Aviat Psychol 19(2):182-199, https://api.crossref.org/works/10.1080/10508410902766549) | [25] rec |
| Würzburg AR pipetting (HoloLens 2 vs tablet vs paper, 96-well) | wet lab | AR and tablet both cut errors vs paper; tablet fastest | sib | [68] |
| GE Aviation / Upskill (Glass + Wi-Fi torque wrench) | engine assembly | efficiency +8-12%; 85% believed it reduces errors; no measured error rate | sib | [69] |
| IIUM AR vs paper (students) | aircraft maintenance | completion time −54% to −71%; 1 error total in AR group | sib | [70] |
| Aviation AR/VR review | maintenance | time −30-40%, errors −20-25% (pooled) | `UNVERIFIED` sib | [71] |

Reading: AR cuts procedural errors (wrong step, wrong location). It can also pull attention from unexpected hazards (a spill, a tool left in a bay, FOD). Overlays should be sparse, outline-only, and gone when not needed. Errors outside the overlay need their own detectors.

### F15. Alert modality and interrupt thresholds

| Item | Value | Tag | Src | Seen |
|---|---|---|---|---|
| Multiple-resource theory (Wickens 2008) | visual-manual work competes with visual cues; auditory and tactile alerts draw on separate resources | `UNVERIFIED` for the modality claim; the abstract (https://api.crossref.org/works/10.1518/001872008X288394, read 2026-12-04) confirms a 4-D multiple-resource model that predicts dual-task overload but does not name the modalities | [28] | abstract |
| Ambient noise by setting | lab 50-67 dBA; hangar 75-95 dBA; ramp 85-110 dBA near APU/engines | `ASSUMED` (use-cases) | [84] | der |
| OSHA 29 CFR 1910.95 | 85 dBA 8-h TWA action level; 90 dBA PEL (8 h, Table G-16) | null | https://www.ecfr.gov/current/title-29/section-1910.95#p-1910.95(c)(2) and Table G-16 [31] | read 2026-12-04 (eCFR API) |
| ISO 7731 auditory danger signal | A-weighted signal > 15 dB above ambient (or masked-threshold criteria in octave bands) | `UNVERIFIED` (ISO 7731:2003 is the current edition, https://www.iso.org/standard/33590.html, which answers curl with a Cloudflare challenge; the criteria are not in the public abstract) | [32] | rec |
| Consequence (derived) | a hangar at 95 dBA needs > 110 dBA for an open-air audible alert, which is not acceptable at the ear. Use in-ear or hearing-protector audio, or haptic | derived | — | der |
| Vibrotactile sensitivity peak | ~200-300 Hz (Pacinian) | `UNVERIFIED` (not found on an allowed host; a 1979 Bolanowski & Verrillo abstract puts the Pacinian U-shaped range at 50-700 Hz without a best frequency) | [41] | rec |
| Alert hierarchy (14 CFR 25.1322) | warning = immediate awareness and response (red); caution = immediate awareness, later response (amber/yellow); advisory = awareness, may need later response (any colour except red or green); warnings and cautions must use at least two senses (aural, visual, tactile); monochrome displays must code the levels by other visual means; minimise false and nuisance alerts | null | https://www.ecfr.gov/current/title-14/section-25.1322 (b), (c)(2), (d), (e) [33] | read 2026-12-04 (eCFR API) |
| Interruptions (Westbrook 2010, nurses) | each interruption +12.1% procedural failures and +12.7% clinical errors | `UNVERIFIED` (primary abstract not readable: PubMed proof-of-work page, jamanetwork.com refused; citation confirmed on Crossref; figures match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC3437811/) | [29] | sec, read 2026-12-04 |
| Alarm fatigue (Sendelbach & Funk 2013) | 72-99% of clinical alarms are false (review range) | null | [30] abstract at https://api.crossref.org/works/10.4037/nci.0b013e3182a903f9 | abstract, read 2026-12-04 |
| Requirements now in force | false alarms ≤ 2/h (LoFi), ≤ 1/h (HiFi); fast check ≤ 600 / 250 ms | `ASSUMED` | requirements.yaml | der |

Proposed mapping (`ASSUMED`, from the hierarchy above): a **warning** (irreversible step imminent: wrong well, wrong reagent, torque out of range before the next fastener) uses visual + haptic, plus audio where noise allows, and must arrive before the commit point. A **caution** (step out of order, a check is missing) uses visual + a single haptic tick. An **advisory** (next step, count) is visual only and the user pulls it. Never interrupt during a commit motion (dispense, torque pull) unless the alert is a warning.

### F16. Numeric design targets

| # | Parameter | LoFi target | HiFi target | Source / basis |
|---|---|---|---|---|
| 1 | Virtual image distance | 0.5 m fixed (bench); 0.6-0.75 m for aircraft | 0.45-0.5 m fixed, or varifocal 0.3-2 m tracking fixation | F5: Shibata zone [1] (coefficients read 2026-12-04), derived coverage 0.45 m → 36-63 cm, 0.5 m → 39-72 cm |
| 2 | Focus mismatch at the 0.45 m reference (R-DSP-6) | ≤ 0.5 D (now 1.5) | ≤ 0.3 D (now 0.6) | F5: 0.5 D rule [1][2]; depth of focus ±0.3 D [6] |
| 3 | Luminance at the eye, indoors | ≥ 400 nits, auto-dimmed to CR 3-5 | ≥ 400 nits, auto-dimmed | F3: CR 3 at 250 cd/m², T 0.8 |
| 4 | Luminance and dimming for the ramp | ≥ 1,500 nits (symbol-only use; CR ≥ 1.2 on concrete) | ≥ 3,000 nits with dimming to T ≤ 0.15 (CR 3.0 at 10,000 cd/m², 1.58 at 34,263), or ≥ 4,000 nits undimmed (CR 1.5 at 10,000 only) | F3 derived; [38] `UNVERIFIED` |
| 5 | CR, text, bench | ≥ 3 | ≥ 3 | F2: between HUD floor and WCAG large text [35] |
| 6 | CR, symbols, ramp | ≥ 1.2 | ≥ 1.5 | F2: [38][85] |
| 7 | Clear-state transmittance | ≥ 0.6 (≥ 0.63 keeps 500 lx at an 800 lx bench) | ≥ 0.80 (ISO cat 0), aim 0.85 (Z87.1 clear) | F4: [17][18][40] |
| 8 | Dimmer failure state | fail-clear | fail-clear; switch ≤ 100 ms (LC, not electrochromic) | F4; [86] |
| 9 | Angular resolution | ≥ 26 ppd | ≥ 34 ppd | F7: 7-px glyph at 16′ / 9-px glyph at 16′ [13] |
| 10 | Minimum text height | 24 arcmin (≈ 3.1 mm at 0.45 m) | 20 arcmin; 16 arcmin floor | F7 [13] |
| 11 | FOV, diagonal | ≥ 15° (glance block ~7° × 2°) | ≥ 30° (one 96-well plate at 30-40 cm plus margin); 45° preferred | F8 derived |
| 12 | Registration error at the work | n/a (head-locked) | ≤ 0.3° total (96-well at 40 cm); ≤ 0.16° for 384-well; ≤ 0.6° fastener at 60 cm | F9 derived [14] |
| 13 | Motion-to-photon (pose to photon) | n/a | ≤ 10 ms uncompensated, or ≤ 25 ms with prediction removing ≥ 70% | F9 derived; benchmark 13 ms [58] |
| 14 | Eye-position knowledge | n/a | ≤ 1 mm if VID ≥ 1 m (0.09-0.14° at 40 cm); ≤ 5 mm if VID ≈ 0.45 m (0.08° at 40 cm, 0.16° at 60 cm) | F9 derived |
| 15 | Display eyes | monocular OK; user-selectable eye | binocular, stereo rendered at the VID | F6 [10][11] |
| 16 | Head-borne mass | ≤ 50 g nose/ear-borne, or ≤ 130 g with a band | ≤ 200 g with a crown band; pack off-head | F11 (`ASSUMED`, sibling device survey) |
| 17 | Peripheral field kept clear | ≥ 120° horizontal binocular, ≥ 50° temporal each side; no opaque part within 20° of the line of sight except the display aperture | same | F10: [19] by analogy (`ASSUMED`) |
| 18 | Eye protection | Z87.1 impact with side coverage, or worn under rated eyewear without gaps; Rx via Z87-2 | same | F10 [18][60][61] |
| 19 | Prescription | inserts −6 to +4 D sphere `ASSUMED` + near add | same + over-glasses fit or inserts | F12 [36][37] |
| 20 | IR illuminator exposure | n/a | IEC 62471 Exempt at the real eye position; design ≤ 10 W/m² corneal IR (10× margin) | F13 [20][21] |
| 21 | Alert modality | warning: visual + haptic (+ audio indoors); caution: visual + haptic tick; advisory: visual, pulled | same; audio via hearing protection on the ramp | F15 [28][33] |
| 22 | False alarms | ≤ 2 per hour | ≤ 1 per hour | requirements.yaml; [29][30] |
| 23 | Cue reading time | ≤ 1 s per cue; ≤ 3 lines | same | F7 [34] (2 s single-glance ceiling) |

## Implications

### LoFi (≤ $1,000)

- **Fix the focus first.** Buy-and-wear glasses image at 2-6 m, which is ~2 D from a 40 cm bench. For the LoFi bench use case, prefer a DIY or modified engine with the panel moved to put the image at ~0.5 m. That gives 0.22 D mismatch at 45 cm instead of ~2 D, and it suits presbyopic users. If COTS glasses are used, keep cues to large (≥ 30′), short, glance-and-return text, and accept refocus cost.
- **See-through over brightness.** The bench needs only 100-400 nits. A 25% birdbath fails R-DSP-5 and cuts a 500 lx bench to 125 lx. Waveguide glasses (Even G2, Rokid, Vuzix Z100, Meta Ray-Ban Display) are the right class indoors. Run them auto-dimmed.
- **Ramp is symbol-only.** 1,200-1,500-nit green waveguides give CR ~1.2 on sunlit concrete and ~1.05 against bright cloud. Use large single symbols and haptic or audio alerts, or add a flip-down tint (T ≈ 0.15 brings a 1,200-nit display to CR 2.0 on concrete).
- **Monocular is acceptable** for head-locked cues. It frees one eye and avoids vergence conflict. Make the eye selectable and keep content sparse to limit rivalry.
- **Text at 26 ppd:** ≥ 24′ glyphs (~3 mm at 45 cm), 3 lines maximum. No colour-only coding on green-mono displays.
- **Mass:** glasses-form ≤ 50 g if worn all shift. The current 130 g LoFi target implies a band.
- **Alerts:** haptic is the only channel that works in all three settings. Budget a wrist or temple vibration motor.

### HiFi (≤ $10,000)

- **Near or varifocal focal plane is a requirement, not a nicety.** A fixed 0.45-0.5 m plane covers ~36-72 cm in the comfort zone (Shibata coefficients read 2026-12-04). At 40 cm it cuts eye-position-induced misregistration 7-9× compared with a 2 m or infinite VID. Add varifocal (tunable lens, 6-15 ms settling) or a second plane for far placards and walk-arounds.
- **Registration budget:** ≤ 0.3° total at 40 cm means ≤ 2 mm at the plate. Plan 6DoF tracking with ≤ 0.2° static error, ≤ 10 ms uncompensated motion-to-photon (or ≤ 25 ms with good prediction and late reprojection), and eye tracking or per-user eye-position calibration (≤ 1 mm with a far VID, ≤ 5 mm with a 0.45 m VID). 384-well plates (0.16°) are out of reach for cycle-1 targets and should be declared out of scope.
- **Daylight:** to reach CR 1.5 at 10,000 cd/m², use ≥ 4,000 nits undimmed or ≥ 750 nits with a fail-clear LC dimmer at T ≤ 0.15. Do not use an electrochromic dimmer (~5 s) for hangar-to-ramp transitions.
- **Clear state ≥ 0.80:** ML2-class 20% clear state is unacceptable for bench and hangar even though ML2 is the benchmark for dimming.
- **Eye tracking IR** must be rated Exempt (IEC 62471) at the real eye position, not at the 200 mm default.
- **Binocular alignment** tolerances must be sourced (open question 8) before the optics are frozen.

## Open questions

1. **Verify every `rec` value** by opening the primary source: Shibata 2011 coefficients [1]; SAE AS8055 contrast value [38]; Z87.1-2020 clear-lens transmittance and Z87-2 marking [18]; ISO 12312-1 category bounds and the 75% night limit [17]; IEC 62471 Exempt limits and the 200 mm rule [20]; ISO 7731 15 dB margin [32]; ANSI/HFES 100-2007 character height [13]; Westbrook 2010 percentages [29]; Holden 2016 and Fricke 2018 prevalence [36][37]; Hofstetter formulas [8]; Microsoft HoloLens comfort page [9]. Allow `jov.arvojournals.org`, `pmc.ncbi.nlm.nih.gov` and `doi.org` in the session network, or use a fresh search budget.
2. Measure the VID of Even G2, Rokid Glasses, Meta Ray-Ban Display and Vuzix Z100. Method: focus a camera with a calibrated focus scale through the eyebox, or use a dioptre telescope. None is published.
3. Measure see-through T (lux meter behind the combiner, 500 lx and daylight) and luminance at the eye (spot meter, full-white patch) for LoFi candidates. Compute CR at 250 and 8,000 cd/m².
4. What lighting does NSF/ANSI 49 require inside a biosafety cabinet (lx), and what is the sash-glass transmittance? Search NSF/ANSI 49 Annex lighting test; measure in our cabinet.
5. What hangar and inspection lighting levels does the FAA Human Factors Guide for Aviation Maintenance (or IES) recommend? Search FAA HFACS maintenance lighting chapter.
6. Measure head angular and translational velocity distributions during pipetting, plate loading and fastener torque (IMU on glasses, 1 kHz). This sets `head_rate_dps` (30 °/s now `ASSUMED`) and the MTP target.
7. Nose-pad and ear load comfort limit for 4-8 h wear (g or kPa). Search "nasal bridge pressure eyeglasses comfort" and "smart glasses weight distribution study"; or measure with pressure film on 3 frames.
8. Binocular HMD alignment tolerances (vertical, convergence, divergence, in mrad). Search Self 1986 AAMRL-TR-86-019 and MIL-STD-1472H HMD section.
9. Corneal IR irradiance of candidate eye-tracking modules (Pupil Labs Neon, Tobii OEM, DIY 850/940 nm LEDs) at 20 mm. Measure with a thermopile radiometer; request vendor IEC 62471 reports.
10. Ear-level noise on the ramp under hearing protection, and whether bone-conduction or in-protector audio is audible. Measure in situ.
11. Age distribution of target users. Search BLS CPS median age for SOC 49-3011 (aircraft mechanics) and lab technicians. This gives the presbyopia share.
12. Aviation-maintenance AR studies with measured error rates (not just time). Read FAA OAM head-worn display report [73]; search the FAA A11G.HF project outputs.
13. Does Gabbard et al. 2019 [5] (or Arefin et al. 2022) give a time cost per AR-to-world focal switch at 0.7 m vs 6 m? Read the result tables.
14. Is red/amber/green alert coding possible on green-mono displays without colour? Test shape and blink coding for detection time in a bench mock-up.
15. Is there an HMD-specific peripheral-occlusion requirement? Search MIL-STD-1472H §5 (HMD), IEC 63145 series and ANSI Z87.1-2020 field-of-view clauses.

## Sources

`rec` sources were not opened on 2026-12-04; their DOIs are from recall and were not resolved. `sib` sources were seen 2026-12-04 by a sibling cycle-0 note through search-engine extracts.

1. Shibata T, Kim J, Hoffman DM, Banks MS. The zone of comfort: predicting visual discomfort with stereo displays. J Vis 2011;11(8):11. https://doi.org/10.1167/11.8.11 — full text read 2026-12-04 at https://pmc.ncbi.nlm.nih.gov/articles/PMC3369815/ (via the PMC OAI API; Eq. 2, Fig. 17 and Fig. 23 captions); citation confirmed at https://api.crossref.org/works/10.1167/11.8.11; jov.arvojournals.org returned HTTP 403
2. Hoffman DM, Girshick AR, Akeley K, Banks MS. Vergence-accommodation conflicts hinder visual performance and cause visual fatigue. J Vis 2008;8(3):33. https://doi.org/10.1167/8.3.33 — verifier B 2026-12-04: abstract read at https://pmc.ncbi.nlm.nih.gov/articles/PMC2879326/
3. Koulieris GA, Bui B, Banks MS, Drettakis G. Accommodation and comfort in head-mounted displays. ACM TOG 2017;36(4):87. https://doi.org/10.1145/3072959.3073622 — verifier B 2026-12-04: abstract read at https://api.crossref.org/works/10.1145/3072959.3073622
4. Konrad R, Cooper EA, Wetzstein G. Novel optical configurations for virtual reality: evaluating user preference and performance with focus-tunable and monovision near-eye displays. CHI 2016:1211-1220. https://doi.org/10.1145/2858036.2858140 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1145/2858036.2858140; findings not read (dl.acm.org refused)
5. Gabbard JL, Mehra DG, Swan JE II. Effects of AR display context switching and focal distance switching on human performance. IEEE TVCG 2019;25(6):2228-2241. https://doi.org/10.1109/TVCG.2018.2832633 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1109/tvcg.2018.2832633; findings not read
6. Campbell FW. The depth of field of the human eye. Optica Acta 1957;4:157-164. No URL retrieved (rec; primary not reachable 2026-12-04; the 0.3 D value is confirmed only as cited by [1])
7. Campbell FW, Westheimer G. Dynamics of accommodation responses of the human eye. J Physiol 1960;151:285-295. https://doi.org/10.1113/jphysiol.1960.sp006438 (citation confirmed at https://api.crossref.org/works/10.1113/jphysiol.1960.sp006438; PMC1363238 is a scanned PDF that pmc.ncbi.nlm.nih.gov serves to curl as a browser check, so the values stay rec)
8. Hofstetter HW. Useful age-amplitude formula. Optom World 1950 (as cited in optometry texts). Primary not online. Formulas confirmed 2026-12-04 in a peer-reviewed clinical review, Cureus 2026;18(3):e105684, Table 1, https://pmc.ncbi.nlm.nih.gov/articles/PMC13102466/ (secondary)
9. Microsoft Learn, Mixed reality design: Comfort. https://learn.microsoft.com/en-us/windows/mixed-reality/design/comfort (rec; URL recalled, not opened; host refused 2026-12-04)
10. Laramee RS, Ware C. Rivalry and interference with a head-mounted display. ACM TOCHI 2002;9(3):238-251. https://doi.org/10.1145/568513.568516 — verifier B 2026-12-04: abstract read at https://api.crossref.org/works/10.1145/568513.568516
11. Peli E. Visual issues in the use of a head-mounted monocular display. Opt Eng 1990;29(8):883-892. https://doi.org/10.1117/12.55674 — verifier B 2026-12-04: citation confirmed by a Crossref bibliographic query; findings not read
12. Sheedy J, Bergstrom N. Performance and comfort on near-eye computer displays. Optom Vis Sci 2002;79(5):306-312. https://doi.org/10.1097/00006324-200205000-00010 — verifier B 2026-12-04: citation confirmed by a Crossref bibliographic query; findings not read
13. ANSI/HFES 100-2007 Human Factors Engineering of Computer Workstations; ISO 9241-303:2011 Requirements for electronic visual displays. No URL retrieved (rec; not found on an allowed host 2026-12-04)
14. ANSI/SLAS 1-2004 (footprint) and ANSI/SLAS 4-2004 (well positions) microplate standards. No URL retrieved (rec; 9 mm pitch also in requirements.yaml). Standards not opened (www.slas.org refused); footprint and 96/384-well pitch read 2026-12-04 in Opentrons labware definitions, e.g. https://raw.githubusercontent.com/Opentrons/opentrons/edge/shared-data/labware/definitions/2/corning_96_wellplate_360ul_flat/1.json
15. Azuma RT. A survey of augmented reality. Presence 1997;6(4):355-385. https://doi.org/10.1162/pres.1997.6.4.355 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1162/pres.1997.6.4.355; full text not read (www.cs.unc.edu, direct.mit.edu refused)
16. Holloway RL. Registration error analysis for augmented reality. Presence 1997;6(4):413-432. https://doi.org/10.1162/pres.1997.6.4.413 — verifier B 2026-12-04: abstract read at https://api.crossref.org/works/10.1162/pres.1997.6.4.413
17. ISO 12312-1:2013 (+A1:2015) Eye and face protection, sunglasses for general use. Standard not opened (www.iso.org serves a JavaScript challenge). Category limits, the 75% twilight/night-driving limit and the traffic-signal (Q factor) requirement read 2026-12-04 in Mello et al., Biomed Eng Online 2021, doi 10.1186/s12938-021-00881-9, Table 1 and Background, https://pmc.ncbi.nlm.nih.gov/articles/PMC8086354/ (secondary reproduction of the standard's table)
18. ANSI/ISEA Z87.1-2020 Occupational and educational personal eye and face protection devices. No URL retrieved (rec; not found 2026-12-04: no allowed host carries the clear-lens clause)
19. Directive 2006/126/EC on driving licences, Annex III (minimum standards of physical and mental fitness). https://eur-lex.europa.eu/eli/dir/2006/126/oj (rec; eur-lex.europa.eu refused 2026-12-04; visual-field values match the secondary review https://pmc.ncbi.nlm.nih.gov/articles/PMC9561926/)
20. IEC 62471:2006 / CIE S 009:2002 Photobiological safety of lamps and lamp systems. https://webstore.iec.ch/en/publication/7076 (rec; webstore.iec.ch refused 2026-12-04, no readable copy of the limits on an allowed host)
21. ICNIRP. Guidelines on limits of exposure to incoherent visible and infrared radiation. Health Phys 2013;105(1):74-96. https://doi.org/10.1097/HP.0b013e318289a611 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1097/HP.0b013e318289a611; limits not read (journals.lww.com, www.icnirp.org refused)
22. Tang A, Owen C, Biocca F, Mou W. Comparative effectiveness of augmented reality in object assembly. CHI 2003:73-80. https://doi.org/10.1145/642611.642626 (rec; citation confirmed at https://api.crossref.org/works/10.1145/642611.642626; 82% matches https://pmc.ncbi.nlm.nih.gov/articles/PMC6668604/)
23. Henderson SJ, Feiner S. Exploring the benefits of augmented reality documentation for maintenance and repair. IEEE TVCG 2011;17(10):1355-1368. https://doi.org/10.1109/TVCG.2010.245 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1109/TVCG.2010.245; findings not read
24. Dixon BJ et al. Surgeons blinded by enhanced navigation: the effect of augmented reality on attention. Surg Endosc 2013;27(2):454-461. https://doi.org/10.1007/s00464-012-2457-3 — verifier B 2026-12-04: citation confirmed at https://api.crossref.org/works/10.1007/s00464-012-2457-3; findings not read
25. Wickens CD, Alexander AL. Attentional tunneling and task management in synthetic vision displays. Int J Aviat Psychol 2009;19(2):182-199. https://doi.org/10.1080/10508410902766549 — verifier B 2026-12-04: citation confirmed by a Crossref bibliographic query; findings not read
26. Fischer E, Haines RF, Price TA. Cognitive issues in head-up displays. NASA TP-1711, 1980. No URL retrieved (rec; ntrs.nasa.gov refused 2026-12-04)
27. Funk M, Kosch T, Schmidt A. Interactive worker assistance: comparing the effects of in-situ projection, head-mounted displays, tablet, and paper instructions. UbiComp 2016:934-939. https://doi.org/10.1145/2971648.2971706 — verifier B 2026-12-04: citation confirmed by a Crossref bibliographic query; findings not read
28. Wickens CD. Multiple resources and mental workload. Hum Factors 2008;50(3):449-455. https://doi.org/10.1518/001872008X288394 — verifier B 2026-12-04: abstract read at https://api.crossref.org/works/10.1518/001872008X288394
29. Westbrook JI et al. Association of interruptions with an increased risk and severity of medication administration errors. Arch Intern Med 2010;170(8):683-690. https://doi.org/10.1001/archinternmed.2010.65 (rec; citation confirmed at https://api.crossref.org/works/10.1001/archinternmed.2010.65; abstract not readable 2026-12-04: PubMed serves curl a proof-of-work page and jamanetwork.com is refused; the 12.1% / 12.7% figures match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC3437811/)
30. Sendelbach S, Funk M. Alarm fatigue: a patient safety concern. AACN Adv Crit Care 2013;24(4):378-386. https://doi.org/10.4037/NCI.0b013e3182a903f9 — verifier B 2026-12-04: abstract read at https://api.crossref.org/works/10.4037/nci.0b013e3182a903f9
31. OSHA 29 CFR 1910.95 Occupational noise exposure. https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.95 — read 2026-12-04 as https://www.ecfr.gov/current/title-29/section-1910.95 via the eCFR API ((c)(2) action level 85 dB TWA; Table G-16 90 dBA for 8 h)
32. ISO 7731:2003 Ergonomics, danger signals for public and work areas, auditory danger signals. https://www.iso.org/standard/33590.html (rec; current edition per search results; the page answers curl with a Cloudflare challenge and the criteria are not in the public abstract)
33. 14 CFR 25.1322 Flightcrew alerting. https://www.ecfr.gov/current/title-14/section-25.1322 — read 2026-12-04 via the eCFR API (Amdt. 25-131)
34. NHTSA Visual-Manual Driver Distraction Guidelines for In-Vehicle Electronic Devices, 78 FR 24818 (2013-04-26). No URL retrieved (rec; www.federalregister.gov and www.nhtsa.gov refused 2026-12-04; 2 s / 12 s match the secondary https://pmc.ncbi.nlm.nih.gov/articles/PMC12329158/)
35. W3C Web Content Accessibility Guidelines 2.1. https://www.w3.org/TR/WCAG21/ (w3.org not an allowed host). SC 1.4.3, SC 1.4.6 and the contrast-ratio definition read 2026-12-04 in the W3C source repository: https://raw.githubusercontent.com/w3c/wcag/main/guidelines/sc/20/contrast-minimum.html, .../contrast-enhanced.html and https://raw.githubusercontent.com/w3c/wcag/main/guidelines/terms/20/contrast-ratio.html (main = WCAG 2.2; these criteria are unchanged from 2.1)
36. Holden BA et al. Global prevalence of myopia and high myopia and temporal trends from 2000 through 2050. Ophthalmology 2016;123(5):1036-1042. https://doi.org/10.1016/j.ophtha.2016.01.006 (rec; citation confirmed on Crossref 2026-12-04; abstract not readable: PubMed proof-of-work page, sciencedirect.com refused; figures match https://pmc.ncbi.nlm.nih.gov/articles/PMC5859838/)
37. Fricke TR et al. Global prevalence of presbyopia and vision impairment from uncorrected presbyopia. Ophthalmology 2018;125(10):1492-1499. https://doi.org/10.1016/j.ophtha.2018.04.013 (rec; citation confirmed on Crossref 2026-12-04; abstract not readable; figures match https://pmc.ncbi.nlm.nih.gov/articles/PMC7536603/)
38. SAE AS8055 Minimum performance standard for airborne head up display (HUD). Standard not opened (sae.org not allowed). Its 5-10,000 fL ambient range is quoted in FAA AC 25-11B, App. F, F.4.7.1.1, https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25-11B.pdf#page=120 (read 2026-12-04); App. C.19 defines HUD contrast ratio per AS8055 without a value. AC 90-106 (2010 edition), https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC%2090-106.pdf, requires HUD readability from 0 to 10,000 fL (read 2026-12-04; not in 90-106A/B). FAA DOT/FAA/AM-25/07 (report date January 2025), Operational human factors considerations for head-worn display usage in civil aviation, contrast table at https://www.faa.gov/data_research/research/med_humanfacs/oamtechreports/media/202507.pdf#page=25 and #page=26 (read 2026-12-04). The CR 1.2 value stays rec
39. Ren D et al. Evaluating wide-field-of-view augmented reality with mixed reality simulation, IEEE VR 2016; Trepkowski C et al. The effect of narrow field of view and information density on visual search performance in augmented reality, IEEE VR 2019. https://doi.org/10.1109/VR.2016.7504692 (pp. 93-102) and https://doi.org/10.1109/VR.2019.8798312 (pp. 575-584) — verifier B 2026-12-04: citations confirmed on Crossref; findings not read
40. EN 12464-1 Light and lighting, lighting of work places, indoor work places (laboratories 500 lx). No URL retrieved (rec; not found 2026-12-04: paywalled, on no allowed host)
41. Verrillo RT. Vibrotactile sensitivity and the frequency response of the Pacinian corpuscle. Psychon Sci 1966;4(1):135-136. https://doi.org/10.3758/BF03342215 (rec; citation confirmed on Crossref 2026-12-04, no abstract deposited)
42. https://vrarwiki.com/wiki/Birdbath_optics (sib)
43. https://www.ifixit.com/News/113543 (sib)
44. https://uploadvr.com/meta-ray-ban-display-review (sib)
45. https://kguttag.com/2020/08/01/hololens-display-evaluation-part-5-poor-intensity-control/ (sib)
46. https://par.nsf.gov/servlets/purl/10275660 (sib)
47. https://www.tdsynnex.com/na/us/magic-leap/wp-content/uploads/sites/85/2024/05/Magic-Leap-2_Full-Technology-Specifications_190224_English_5.9.pdf (sib)
48. https://www.roadtovr.com/magic-leap-2-details-dynamic-dimming-kevin-curtis/ (sib)
49. https://www.vuzix.com/products/m4000-smart-glasses (sib)
50. https://www.tomshardware.com/peripherals/wearable-tech/rayneo-x3-pro-ar-glasses-review (sib)
51. https://heise.de/-11076939 (sib)
52. https://www.evenrealities.com/en-NL/smart-glasses (sib)
53. https://hub.evenrealities.com/docs/guides/display (sib)
54. https://www.notebookcheck.net/Rokid-Glasses-are-lightweight-AR-smart-glasses-with-Micro-LED-displays-and-a-499-price-tag.1098756.0.html (sib)
55. https://us.shop.xreal.com/products/xreal-one-pro (sib)
56. https://heise.de/-10475644 (sib)
57. https://www.bhphotovideo.com/c/product/803487403-USE/rayneo_rayneo_air_4_pro_air_4_pro_ar.html/reviews (sib)
58. https://newsroom.snap.com/sps-2024-spectacles-snapos (sib)
59. https://www.apple.com/newsroom/2025/10/apple-vision-pro-upgraded-with-the-m5-chip-and-dual-knit-band/ (sib)
60. https://learn.microsoft.com/hololens/hololens2-hardware (sib)
61. https://trimble.com/en/products/building-construction-field-systems/xr10 (sib)
62. https://www.ul.com/news/ul-solutions-issues-first-virtual-augmented-and-mixed-reality-technology-equipment-safety (sib)
63. https://www.magicleap.care/hc/en-us/article_attachments/33734272340493 (sib)
64. https://www.vuzix.com/products/m-series-safety-frame-kit-prescription-ready (sib)
65. https://www.brilliant.xyz/products/halo (sib)
66. https://support.apple.com/guide/apple-vision-pro/c0c84db82a44/ (sib)
67. https://arxiv.org/pdf/2609.25002 (sib)
68. https://hci.uni-wuerzburg.de/topics/20230620-mt-lange-ar-pipetting-assistance (sib)
69. https://www.ge.com/news/reports/smart-specs-ok-glass-fix-jet-engine (sib)
70. https://irep.iium.edu.my/130940/ (sib)
71. https://www.researchgate.net/publication/394402997_A_Review_and_Innovation_Proposal_on_VRAR_Technologies_for_Aircraft_Maintenance_Training_and_Operations (sib)
72. https://www.biorxiv.org/content/10.1101/2025.10.16.679418v1.full (sib)
73. https://www.faa.gov/dataresearch/research/medhumanfacs/oamtechreports/operational-human-factors-considerations-head (sib)
74. https://developer-docs.magicleap.cloud/docs/guides/features/eye-tracking/ (sib)
75. https://www.tomsguide.com/computing/smart-glasses/meta-ray-ban-display-glasses-features-neural-link-price-and-availability (sib)
76. https://www.shi.com/product/45289423/Magic-Leap-2-Smart-glasses (sib)
77. https://roadtovr.com/snap-specs-2026-ar-glasses-release-date-price/ (sib)
78. https://mixed-news.com/en/xreal-aura-spec-sheet-1920x1200-1050-nits-95g-48-tops-puck/ (sib)
79. https://shop.realwear.com/products/realwear-arc-3 (sib)
80. https://www.meta.com/in/quest/quest-3/ (sib)
81. https://www.apple.com/ca/apple-vision-pro/specs/ (sib)
82. https://www.tomshardware.com/peripherals/wearable-tech/xreal-one-pro-review (sib)
83. https://mixed-news.com/en/the-new-vuzix-z100-are-rugged-36g-smart-glasses-designed-to-streamline-workflow/ (sib)
84. arglasses/requirements/use-cases.md, environment table (repository file; illuminance, background and noise ranges are `ASSUMED` there)
85. docs/ARHUD-PLAN-TFT-SPEC.md, windshield HUD plan (repository file; CR ≥ 1.15 vs 10,000 cd/m²; parallax formula)
86. arglasses/research/optics-components-diy.md (sibling note: panel-shift and push-pull focus, Optotune settling time, dimmer speeds, waveguide transmittance)
87. https://vrarwiki.com/wiki/Rokid_Max_2 (sib; diopter adjustment, `UNVERIFIED`)

## Verification log (2026-12-04)

Two verifiers (A and B) checked the recalled and `UNVERIFIED` values of this note and `data/display-human-factors.yaml` against primary sources; an auditor then re-opened a sample of their changes. Hosts are the sandbox allowlist in `cycle/BRIEF.md`; the auditor used no web search.

**Outcomes reported by the verifiers (49 checks):** 19 confirmed, 7 corrected, 8 not found, 15 unreachable.

- **Corrected (7):** Shibata 2011 coefficients and the form of the relation (near/far were swapped and the relation inverted; now the paper's Eq. 2, D_f = m·D_v + T, with m_near 1.035, T_near −0.626, m_far 1.129, T_far 0.442); the derived comfort coverages (0.45 m → 36-63 cm, 0.5 m → 39-72 cm, 2 m → 92 cm-19 m); the F5 rows, Summary, F16 #1 and HiFi implications that use them; the src text of `lofi_virtual_image_m` / `hifi_virtual_image_m` (values 0.5 / 0.45 m unchanged); `fov_diag_deg_plate_30cm` 28.6 → 28.7°; the design-target FOV src; the Holloway 1997 row (abstract wording, the 1 mm/ms rule left `UNVERIFIED`).
- **Confirmed (19):** Campbell 1957 depth of focus 0.3 D (through Shibata 2011) and `hifi_focus_mismatch_d_max`; Hofstetter formulas (6 values); ISO 12312-1 categories 0-4 and the 75 % twilight/night limit (through Mello et al. 2021) and `hifi_transmittance_min` 0.80; SAE AS8055 ambient 10,000 fL (through FAA AC 25-11B) and the derived 34,263 cd/m²; WCAG 4.5 / 3 / 7; SLAS footprint and 96/384-well pitch (Opentrons labware files); `err_deg_per_ms_at_50dps` (now plain arithmetic); Azuma/Holloway citations; 14 CFR 25.1322 (3 levels); Sendelbach 72-99 %; OSHA 1910.95 85/90 dBA; Hoffman 2008, Laramee & Ware 2002 and Koulieris 2017 abstracts.
- **Not found (8):** Z87.1-2020 clear-lens 85 %; AS8055 CR 1.2; ANSI/HFES 100 character heights; EN 12464-1 500 lx; IEC 62471 / ISO 7731 (verifier A); SLAS 1536-well pitch (PyLabRobot gives 2.3 mm rounded); Verrillo 250 Hz peak; Wickens 2008 modality claim.
- **Unreachable (15):** Campbell & Westheimer 1960; HoloLens comfort page; Tang 2003 (A and B); Westbrook 2010 (A and B); Directive 2006/126/EC; Holden 2016; Fricke 2018; IEC 62471; ICNIRP 2013; ISO 7731 (B); NHTSA 2013; Gabbard, Peli, Sheedy, Ren, Trepkowski, Henderson & Feiner, Funk, Dixon, Wickens & Alexander (citations confirmed on Crossref, findings unread); Fischer et al. 1980.

**Auditor sample (25 of the 26 confirmed or corrected checks, favouring values the requirements and design targets use; only `requirements/requirements.yaml` R-DSP-3 cites this note, and no design or `assistant/sim/model.yaml` cites it):** every source re-opened by curl on 2026-12-04.

| # | Check (verifier outcome) | Re-opened at | Result |
|---|---|---|---|
| 1 | Shibata coefficients and Eq. 2 form (corrected) | PMC OAI full text of PMC3369815: Eq. 2 "D_f = m_far·D_v + T_far, D_f = m_near·D_v + T_near"; Fig. 17 caption m_near 1.035, T_near −0.626, m_far 1.129, T_far 0.442 (Fig. 23: 1.0352 / −0.6257 / 1.1286 / 0.4420) | upheld |
| 2 | Derived coverages 36-63, 39-72, ≥ 92 cm (corrected) | recomputed: 36.3-63.4, 39.4-72.5, 91.9 cm-19.5 m; 0.40 m → 33.1-54.9; 0.60 m → 45.1-92.2; 1 m → 63.7-202 cm; the paper's own mobile example (0.33 m → 0.28-0.44 m) reproduces | upheld |
| 3 | F5 rows, Summary, F16 #1, HiFi implications (corrected) | recomputed: content at 40 cm needs a focal plane at 0.306-0.510 m, at 60 cm 0.430-0.910 m | upheld |
| 4 | `lofi/hifi_virtual_image_m` src (corrected) | same arithmetic | upheld |
| 5 | Campbell 1957 depth of focus 0.3 D (confirmed) | PMC3369815: "We chose 0.3 D for the minimum because it corresponds to the eye's depth of focus (Campbell, 1957)"; reference list gives J Mod Opt 1957;4:157-164 (secondary only; pupil size not stated) | upheld |
| 6 | `hifi_focus_mismatch_d_max` 0.3 (confirmed) | as #5 | upheld |
| 7 | Hofstetter 15 − 0.25·age, 18.5 − 0.30·age, 25 − 0.40·age (confirmed) | PMC OAI full text of PMC13102466, Table 1 (Cureus 2026;18(3):e105684, doi 10.7759/cureus.105684) | upheld |
| 8 | ISO 12312-1 categories > 80 / 43 / 18 / 8 / 3 % (confirmed) | PMC OAI full text of PMC8086354, Table 1 "adapted from ISO 12312-1:2013" (lower bounds exclusive; ≤ 2 % overlap between categories 0-3) | upheld |
| 9 | 75 % twilight/night-driving limit; traffic-signal Q factors (confirmed) | PMC8086354 Background and abstract | upheld |
| 10 | `hifi_transmittance_min` 0.80 (confirmed) | as #8 (category 0 is τv > 80 %) | upheld |
| 11 | AS8055 ambient 10,000 fL (confirmed) | AC 25-11B PDF p. 120, F.4.7.1.1 "5 to 10,000 foot Lamberts (fL) as specified in SAE AS8055"; AC 90-106 also checked: the 0-10,000 fL clause is in the 2010 edition only, not 90-106A/B | upheld; edition and URL added to the record and to [38] |
| 12 | 34,263 cd/m² (confirmed, derived) | 10,000 × 3.426259 = 34,262.6 | upheld |
| 13 | WCAG 4.5 / 3 / 7 and the ratio definition (confirmed) | raw.githubusercontent.com w3c/wcag main: contrast-minimum.html, contrast-enhanced.html, terms/20/contrast-ratio.html | upheld |
| 14 | SLAS footprint 127.76 × 85.48 mm (confirmed) | Opentrons biorad_96_wellplate_200ul_pcr/1.json (Corning files 85.47) | upheld |
| 15 | 96 / 384-well pitch 9.0 / 4.5 mm; well tops 6.86 / 5.46 mm (confirmed) | Opentrons corning_96_wellplate_360ul_flat, corning_384_wellplate_112ul_flat, biorad_96 files | upheld |
| 16 | `fov_diag_deg_plate_30cm` 28.7° (corrected) | 2·atan(76.86/300) = 28.74°; 24.0° × 16.2° also reproduce | upheld |
| 17 | Design-target FOV src 28.7° (corrected) | as #16 | upheld |
| 18 | `err_deg_per_ms_at_50dps` 0.05 as arithmetic (confirmed) | 50°/s × 1 ms | upheld |
| 19 | Holloway 1997 row (corrected) | Crossref abstract, 10.1162/pres.1997.6.4.413: "Even for moderate head velocities, system delay causes more registration error than all other sources combined"; "eye tracking is probably not necessary" | upheld |
| 20 | 14 CFR 25.1322, 3 levels, (c)(2), (d), (e)(1)-(2) (confirmed) | eCFR versioner API, title 14 part 25 section 25.1322 (Amdt. 25-131) | upheld |
| 21 | Sendelbach & Funk 72-99 % (confirmed) | Crossref abstract, 10.4037/nci.0b013e3182a903f9 | upheld |
| 22 | OSHA 1910.95 action level 85 dBA, PEL 90 dBA for 8 h (confirmed) | eCFR versioner API, 1910.95 (c)(1)-(2) and Table G-16 | upheld |
| 23 | Hoffman et al. 2008 (confirmed) | PMC OAI (oai_dc) abstract of PMC2879326 | upheld |
| 24 | Laramee & Ware 2002 (confirmed) | Crossref abstract, 10.1145/568513.568516 | upheld |
| 25 | Koulieris et al. 2017 (confirmed) | Crossref abstract, 10.1145/3072959.3073622 | upheld |

Not sampled: the Azuma/Holloway citation-only check. Also re-opened (outcome "not found"): FAA DOT/FAA/AM-25/07 contrast table. The verifier's values are right, but the table starts on p. 25, and the report date is January 2025 (page footers say November 2024). The auditor added two rows from that table: HUD contrast "required (monochromatic)" 1.5:1 (Weintraub & Ensing 1992) and HWD 1.4:1 (Rash et al. 1998). With them, both ends of R-DSP-3's "1.15-1.5" HUD floor have a (secondary) source. Spot-checked secondaries for unreachable items: PMC6668604 (Tang 82 %), PMC12329158 (NHTSA 2 s / 12 s) and PMC3437811 (Westbrook 12.1 % / 12.7 %) say what the records quote. Those tags rightly stay `UNVERIFIED` until the primaries are read.

**Fixes by the auditor:** no verifier edit was wrong, so nothing was reverted. The auditor made three edits. (1) Record `sae-as8055-hud` and source [38] now give the AC 90-106 edition and URL, the AM-25/07 report date and pages, and the two added table rows. (2) The F2 row was changed to match. (3) The stale Summary sentence ("recalled, not re-read") and the YAML header now point to this log.

**Hosts the verifiers wanted (open questions for the session's network settings):**

- `www.sae.org`: SAE AS8055 HUD contrast ratio (is it 1.2 against 10,000 fL?), behind R-DSP-3.
- `www.isea.org` or `webstore.ansi.org`: ANSI/ISEA Z87.1-2020 clear-lens luminous transmittance (85 %?), behind R-DSP-5.
- `www.osha.gov`: on the allowlist, but CloudFront returns 403 to curl. Wanted for the 1976-01-07 Z87.1 clear-lens interpretation (≥ 89 % for Z87.1-1968, search extract only) and the computer-workstation monitor eTool (character height).
- `learn.microsoft.com`: HoloLens comfort page (2.0 m focal distance, 1.25-5 m hologram zone).
- `www.iso.org`: on the allowlist, but serves a JavaScript/Cloudflare challenge. Wanted for the ISO 7731 15 dB criterion and the ISO 12312-1 and ISO 9241-303 abstracts.
- `jov.arvojournals.org`: on the allowlist, but CloudFront returns 403. Worked around through the PMC OAI API.
- `pubmed.ncbi.nlm.nih.gov` and `pmc.ncbi.nlm.nih.gov` article and PDF pages: on the allowlist, but curl gets a browser check or JavaScript proof-of-work page. Wanted for the Westbrook 2010, Holden 2016, Fricke 2018 and Dixon 2013 abstracts and the Campbell & Westheimer 1960 scanned PDF (PMC1363238).
- `dl.acm.org`: Tang et al. 2003 (82 %), Konrad 2016 and Funk 2016 findings.
- `www.tandfonline.com`: Campbell 1957 depth of field (primary).
- `hfes.org`: ANSI/HFES 100-2007 character height.
- `webstore.iec.ch`, `www.icnirp.org`, `journals.lww.com`: IEC 62471 Exempt-group IR limits (100 W/m², 6,000/α, 200 mm) and the ICNIRP 2013 corneal IR limit.
- `eur-lex.europa.eu`: Directive 2006/126/EC Annex III visual-field text.
- `jamanetwork.com`: Westbrook 2010 abstract (12.1 % / 12.7 %).
- `www.sciencedirect.com`: Holden 2016 and Fricke 2018 abstracts.
- `www.federalregister.gov` or `www.nhtsa.gov`: NHTSA 2013 glance limits (2 s / 12 s).
- `www.cs.unc.edu` or `direct.mit.edu`: the Azuma 1997 lag example and the Holloway 1997 full text (1 mm per ms rule).
- `www.slas.org`: ANSI/SLAS 4-2004 1536-well pitch.
- `ntrs.nasa.gov`: Fischer, Haines & Price 1980, NASA TP-1711.

**Still `UNVERIFIED` after this pass (49 spec values in the YAML):**

- `stat-bg-luminance-lab-bench.illuminance_lx_min`: EN 12464-1, 500 lx.
- `sae-as8055-hud.contrast_ratio_min`: 1.2.
- `ansi-isea-z87-1-2020-lens-transmittance.transmittance_clear_min`: 0.85.
- `accommodation-dynamics-campbell-westheimer-1960`: 4 values.
- `hofstetter-accommodation-amplitude`: the two age limits from the half-amplitude rule.
- `microsoft-hololens-2-focal-guidance`: 3 values.
- `stat-focus-mismatch-cots-vs-near.mismatch_d_vid_6m`: its 6 m VID input is unverified.
- `ansi-hfes-100-2007-character-height`: 5 values, and the 4 `stat-ppd-for-legible-text` values derived from them.
- `ansi-slas-microplate-standards.well_pitch_1536_mm`.
- `eu-directive-2006-126-visual-field`: 4 values.
- `holden-2016-myopia-prevalence`: 4 values.
- `fricke-2018-presbyopia-prevalence`: 2 values.
- `iec-62471-photobiological-safety`: 3 values.
- `icnirp-2013-incoherent-optical-radiation`: 1 value.
- `tang-2003-ar-assembly-errors`: 1 value.
- `iso-7731-auditory-danger-signals`: 1 value.
- `westbrook-2010-interruption-errors`: 2 values.
- `nhtsa-2013-visual-manual-glance`: 2 values.
- `stat-vibrotactile-peak-sensitivity`: 1 value.
- In `stat-display-hf-design-targets`: `lofi_focus_mismatch_d_max` (0.5 D rule), `lofi_ppd_min`, `hifi_ppd_min`, `hifi_text_height_min_arcmin` and `peripheral_field_h_min_deg`.

Of these, Directive 2006/126/EC, Holden, Fricke, Tang, Westbrook and NHTSA match a peer-reviewed secondary source. Rows that exist only in the note and are still `UNVERIFIED`:

- the "0.5 D rule"
- the Campbell 1957 primary and its pupil condition
- the Konrad 2016, Gabbard 2019, Peli 1990, Sheedy 2002, Ren 2016, Trepkowski 2019, Henderson & Feiner 2011, Funk 2016, Dixon 2013, Wickens & Alexander 2009 and Fischer 1980 findings
- the Wickens 2008 modality claim
- the Azuma 50°/s example and Holloway's 1 mm/ms rule
- the "1.3 minimum / 1.5 desirable" HMD contrast values
- the textbook monocular field
- Z87.1 side coverage and the Z87-2 marking
- IEC 60825-1 Class 1 for VCSELs
- the 2020 myopia figure (~34 %)

Requirement owners should note two things. R-DSP-5's "clear Z87.1 lenses are ≥ 0.85" is still unsourced; ISO 12312-1 category 0 (> 80 %) is the sourced alternative. R-DSP-3's 1.15-1.5 HUD floor can now cite the FAA AM-25/07 table, a secondary source.
