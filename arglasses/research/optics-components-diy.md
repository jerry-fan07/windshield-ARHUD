# DIY optical engines and display components buyable in late 2026

- **Topic:** micro-OLED / microLED / LCoS / DLP microdisplays with drivers, bought optical engines (birdbath, waveguide, prism, reflector), Project North Star, dimming films, near-focus options; three LoFi and three HiFi optical stacks
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebSearch only. WebFetch failed DNS for every host tried (panoxdisplay.com, tindie.com, ti.com), so values come from search-engine extracts of the cited pages, not full page reads. Treat reseller listings (Tindie, reach.dog, Walmart, eBay, DisplayModule) as single-seller claims. The shared web-search budget ran out before Aledia, Raontech, Optinvent, Sunny Optical, Goertek, free-form prisms and push-pull lens parts could be searched; these are listed under Open questions, not filled in. "derived" = arithmetic in this note (formulas given). `ASSUMED` = design input, not a sourced fact. All values seen 2026-12-04.

## Summary

Individuals can buy: micro-OLED panels with HDMI/USB-C driver boards ($109-$400; Sony ECX335S/ECX336C, BOE 0.39", SeeYA 0.49"); TI DLP evaluation modules ($99-$359); and complete modules from the reseller DisplayModule: birdbath ($999-$1,499, 20-40% see-through; all three birdbath pages return 404 on 2026-12-04, so treat them as delisted) and LCoS or micro-OLED waveguides ($899-$4,599; vendor: >80-85% see-through, 500-1,000 nits). JBD microLED kits, Himax/OmniVision LCoS and Lumus, DigiLens, Dispelix, Cellid and Vuzix waveguides are B2B with no public price. North Star kits are sold out or discontinued; only the $15 combiner is in stock. At the bench (250 cd/m2 background) every option reaches contrast >=3. On the sunlit ramp (8,000 cd/m2) only microLED (6,000-8,000 nits, vendor) or a 1,000-nit waveguide dimmed to T <=0.15 reaches 1.4. Best HiFi buy: 2x ARM-105 ($3,398; 40 deg, 55 ppd); but on 2026-12-04 ARM-105 and ARM-102 are no longer in the DisplayModule store (product .js 404, absent from products.json [122]), so of the waveguides only ARM-101, DMGTX0068WUNA and the 26° DMGTX0023WGNA ($499) can be bought there now [122]. Best LoFi: DIY micro-OLED plus plate beamsplitter (about 30 deg H, about 60 ppd, T 0.5-0.7).

## Findings

Formulas used for derived columns: horizontal FOV from a panel of width w behind an eyepiece of focal length f is `2*atan(w/2f)`; horizontal FOV from a diagonal FOV is `2*atan(tan(d/2) * rh/hypot(rh,rv))` (same as `calc/metrics.py`); ppd = horizontal pixels / horizontal FOV; contrast `CR = 1 + L_eye / (L_bg * T)` with L_bg = 250 cd/m² (lab) and 8,000 cd/m² (ramp) from `requirements/requirements.yaml` (both `ASSUMED` there) [92].

### F1. Micro-OLED panels (the image source for birdbath, prism, plate-beamsplitter and some waveguide engines)

| Part | Diag (in) | Res | Pitch µm (derived) | Max luminance (cd/m²) | Interface | Price USD (what is included) | Where sold | Availability 2026-12-04 | src |
|---|---|---|---|---|---|---|---|---|---|
| Sony ECX336C (ECX336CN) | 0.23 | 640x400 | 7.8 (vendor; was 7.7 derived) | 3,000 typ. (DisplayModule DMGTX0023WGNA page naming ECX336CN [95]; FRAMOS). The 2,400 (DM-ADTTR-024; reach.dog title) and 1,600 (DisplayModule $139 panel) figures are the Mode-4 max and min of the different ECX336BF grade (2,000 typ), per the Sony ECX336BF sheet and its rebadged copy linked from those listings [142]. CONFLICT resolved | parallel RGB 24-bit / YCbCr [95] | 315 panel module (reach.dog; host refused) `UNVERIFIED` | reach.dog, Tindie, FRAMOS, DisplayModule | listed | [1][2][3][95][142] |
| Sony ECX335S (ECX335SN-6 sheet) | 0.71 (Sony "Type 0.71") | 1920x1080 | 8.23 (vendor; was 8.2 derived) | 3,000 typ. (Sony ECX335SN-6 sheet, Mode 4: 2,400 min / 3,000 typ / 3,600 max [141]); the reach.dog 2,400 is the Mode-4 minimum, so the CONFLICT is resolved | LVDS [141] | 399 bare panel (DisplayModule DM-OLEDC070-661, store JSON, available; its linked datasheet is the Sony ECX335SN-6 [141]); 235 module and 395 with HDMI board (reach.dog); 245-253 kit (Walmart); 233.99 kit + about 40 shipping + 35 customs (eBay buyer review) `UNVERIFIED` | DisplayModule, reach.dog, Walmart, eBay, Tindie, Panox | listed | [5][6][8][9][10][11][141] |
| Sony ECX335B (older) | 0.7 | 1920x1080 | 8.2 | 500 | n/a | not found | n/a | legacy | [7] |
| Sony ECX343E (ECX343ENA) | 0.68 | 1920x1200 | 7.65 (vendor) | 5,000 (DisplayModule DMGTX0068WUNA spec table, which names this panel [46]) | LVDS (as used in the DMGTX module) | not published | FRAMOS (distributor) | listed | [13][46] |
| Sony ECX348E | 0.55 | 1920x1080 | 6.3 | 5,000 at 90% duty; 100,000:1 | LVDS, sub-LVDS | not published | now via RESTAR FRAMOS; Macnica | listed | [14][15] |
| Sony ECX350F | 0.44 | 1920x1080 | 5.1 (Sony) | 10,000 at 100% duty; ≥100,000:1; 120 fps | MIPI DSI | sample price 40,000 JPY before tax (Sony press release, samples planned Oct 2024) | Sony / distributors | sampling since 2024 (current retail listings not found) | [16] |
| Sony ECX339A | 0.5 | 1600x1200 | n/a | 1,000 | not in extract | not published. Alternative: DisplayModule sells a SeeYA SY050WGM01 0.5" 1600x1200 1,000 cd/m² panel (6.3 µm, MIPI + I2C; maker named in its linked datasheet) at 299 screen only / 499 with adapter [137]. It is not the Sony part | FRAMOS | listed | [17][137] |
| BOE 0.39" FHD (BO039M1920M at Panox; B039FH8A0; DisplayModule does not name the maker) | 0.39 | 1920x1080 | 4.5 (5,644 PPI, vendor) | 1,500 typical (DisplayModule page [21]; aeri); 3,500 at 90 Hz was a SID 2018 demo, not this part | MIPI DSI + I2C | 139 bare panel (DisplayModule store JSON, available) | Panox, DisplayModule, Alibaba, Tindie | listed | [18][19][20][21] |
| SeeYA 0.49" FHD (SY049WDM02; the DM-OLED049-686 product page does not name the maker, but its linked datasheet is SeeYA's "0.49 inch Micro-OLED Specification", model SY049WDM02, 1,350 / 1,800 / 2,250 cd/m² [143]; the SEY049 alias is from a search extract) | 0.49 | 1920x1080 (2/3 SPR) | 5.616 (vendor) | 1,800 (DM-OLED049-686) or 3,000 (DM-OLED049-1003, $299) grades [23][96]; "20,000 nits" listings `UNVERIFIED` | MIPI DSI + I2C | 149 bare panel (DisplayModule store JSON); the $299 variant on that page is the DM-ADTTR-036 HDMI-to-MIPI adapter alone, so panel + adapter is about 448 (derived; was "299 with adapter"); 109 bare (Tindie, host refused) `UNVERIFIED`; 273.58 with HDMI board (Youritech) `UNVERIFIED` | Tindie, DisplayModule, Youritech, Alibaba (MOQ 1,000 at 97-114) | listed | [22][23][25][26][96][143] |

Derived eyepiece trade-off (horizontal FOV ° / ppd) for a simple magnifier, panel width from diagonal and aspect:

| Panel | f = 12 mm | f = 15 mm | f = 20 mm | f = 25 mm |
|---|---|---|---|---|
| ECX336C (w 4.95 mm) | 23.3 / 27 | 18.8 / 34 | 14.1 / 45 | 11.3 / 57 |
| BOE 0.39" (w 8.63 mm) | 39.6 / 48 | 32.1 / 60 | 24.4 / 79 | 19.6 / 98 |
| ECX350F (w 9.74 mm) | 44.2 / 43 | 36.0 / 53 | 27.4 / 70 | 22.0 / 87 |
| SeeYA 0.49" (w 10.85 mm) | 48.6 / 40 | 39.8 / 48 | 30.3 / 63 | 24.5 / 78 |
| ECX348E (w 12.18 mm) | 53.8 / 36 | 44.2 / 43 | 33.9 / 57 | 27.4 / 70 |
| ECX335S (w 15.72 mm) | 66.4 / 29 | 55.3 / 35 | 42.9 / 45 | 34.9 / 55 |

### F2. Driver boards (HDMI or USB-C to panel)

| Board | Panels | Price USD | Notes | src |
|---|---|---|---|---|
| reach.dog "Display Adapter HDMI Controller Board" | Sony ECX336A/B/C | 104 | HDMI and CVBS | [4] |
| Tindie HDMI driver for ECX335A/ECX335S (single and dual) | ECX335 | 135, 229, 255.97 shown; dual 219 or 499; which price belongs to which option is unclear `UNVERIFIED` | dual board drives two panels (binocular) | [12] |
| DisplayModule DMRXHMB / DMRXHMA / DMRXHRB / DMRXHRA micro driver | "compatible DisplayModule screens" (not listed) | 199 each (store JSON, 2026-12-04) | Micro-HDMI in, USB-C 5 V / ≥1 A power | [24] |
| Panox HDMI / Type-C to MIPI controller boards | Panox BOE / Sony panels | not published ("contact us") | site recommends its online store for small quantities | [18] |
| DisplayModule USB-C binocular driver board for DMGTX0068WUNA | 2x DMGTX0068WUNA | not published; not a store item (absent from products.json, 2026-12-04) | the module itself takes LVDS (1920x1200 at 60 Hz). The product-page FAQ says DisplayModule "can provide a USB-C input binocular driver board for evaluation"; one board drives both modules and needs no USB-PD negotiation [46]. (Audit 2026-12-04: a verifier had rewritten this row as "not USB-C, none listed"; the FAQ supports the original USB-C board, so it is restored.) The store also sells a generic "Display Adapter for HDMI to LVDS", double screen $149 (DM-ADTTR-028), with no stated DMGTX compatibility [122] | [46][122] |

### F3. MicroLED (JBD and others)

| Item | Type | Key numbers | Individual can buy? | Price | src |
|---|---|---|---|---|---|
| JBD JBD4UM480P ("Hummingbird" panel) | 0.13" (3.3 mm) monochrome R, G or B | 640x480 | dev kits announced (mono R/G/B, mono projector, polychrome projector); no store listing found | panels "tens of dollars" (JBD claim) `UNVERIFIED`; kit price not published | [28] |
| JBD Hummingbird Mini II | mono green projector | 0.15 cc, 0.3 g, 8 lm, 60 mW typical; 8,000 nits to eye with a diffractive waveguide (vendor) | inquiry only | not published | [29] |
| JBD Hummingbird polychrome projector | X-cube RGB, 3 panels | 640x480, 30° FOV (25-45° adjustable, press) `UNVERIFIED`, 3-5 lm `UNVERIFIED`, 1.3 cc, 2.3 g | inquiry only | not published | [32][33] |
| JBD Hummingbird I optical module development kit | polychrome projector + partner diffractive waveguide | 30° FOV, 640x480, eyebox 15x10 mm; 6,000 nits through diffractive waveguides (JBD) `UNVERIFIED` | listed on JBD site as a dev kit; ordering by inquiry | not published | [31][34] |
| JBD Phoenix | single-chip full colour | 2,000,000 nits white-balanced (panel); mass production from Q3 2025 for selected customers | no | not published | [30] |
| Coretronic green module | JBD 640x480 green + waveguide | 32° FOV | not stated | not published | [63] |
| Shipping products using JBD | Rokid Glasses 2 (mono green JBD) | n/a | buy the glasses (see `cots-display-glasses`) | n/a | [64][94][93] |

Context: KGOnTech reports that all working microLED-waveguide headsets it had seen used JBD's 640x480 green-only panels [64].

### F4. LCoS and DLP

| Item | Res | Key numbers | Individual can buy? | Price USD | src |
|---|---|---|---|---|---|
| Himax HX7319FL front-lit LCoS (with AUO; Vuzix reference design) | 720x720 | projector module about 0.34 cc and 0.79 g; up to 350,000 nits and 1 lm; about 200 mW; 140% sRGB; about 0.09 cc / 0.21 g without collimator `UNVERIFIED` | no: evaluation units "to select OEM partners" | not published | [41][42][43] |
| OmniVision OP02220 | 1920x1080 at 60 fps (720p at 120) | 0.39", 4.5 µm pixel, integrated driver; evaluation kit with reference board announced 2018 | eval kit via sales | not published | [44] |
| OmniVision OP03021 | 1632x1536 at 90 Hz (1632x1472 display area) | samples now; mass production 1H 2026 | samples via sales | not published | [45] |
| Avegant full-colour LCoS projectors | n/a | inside Vuzix Ultralite Pro OEM platform (Vuzix's OEM page says only "dual full-color LCoS"; Avegant not named there, ir.vuzix.com refused `UNVERIFIED`) | OEM only | not published | [62][123] |
| TI DLPDLCR230NPEVM | 1920x1080 (0.23" DLP230NP DMD, DLPC3436, DLPA2005) | up to 100 lm plug-and-play optical engine | **yes** (DigiKey, Mouser, Arrow) | 358.80 (DigiKey US); 12-week lead time on one listing | [36][35] |
| TI DLPDLCR2000EVM | 640x360 (nHD) | 20 lm (TI cross-reference) | **yes** | 99 (TI store, via aggregator) `UNVERIFIED`; 128.71 Mouser; 221.98 DigiKey; Element14 lead time 55 weeks | [37][38][39][40] |

DLP EVMs are projectors with a throw lens. Using one in a see-through display means building your own relay and combiner, or a rear screen and combiner. No buyable waveguide is matched to them.

### F5. Bought optical engines a person or small team can order (vendor numbers)

| Product | Image source | Optics | FOV diag (H x V) | Res | ppd (derived) | Eye luminance (nits) | See-through T | Eyebox / virtual image | Price USD | Availability | src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DisplayModule DM-AR07-47-1 binocular birdbath | 0.7" OLED, 3,000 cd/m² max, LVDS 1 ch 6-bit, 60 Hz `UNVERIFIED` | birdbath | 47 (41.5 H, derived) | 1920x1080 | 46 | not published; 300-450 at 10-15% birdbath efficiency (derived from [70]) | 0.20-0.40 (customizable) `UNVERIFIED` | 14x8 mm; 136" at 4 m `UNVERIFIED` | 999 `CONFLICT` 1,099 (collection page), both from search extracts `UNVERIFIED` | **not listed on 2026-12-04**: product and collection URLs return 404 and the store catalog no longer has it | [52] |
| DisplayModule binocular birdbath dev kit (same module) | as above | birdbath | 48 `CONFLICT` 47 | 1920x1080 | 46 | not published | 0.20-0.40 | as above | 1,499 `UNVERIFIED` | not listed (404 on 2026-12-04) | [53] |
| DisplayModule 42° birdbath module, LVDS | OLED | birdbath | 42 | 1920x1080 | 52 (derived) | not published | 0.26 (customizable) | not published | 1,499 `UNVERIFIED` | not listed (404 on 2026-12-04) | [54] |
| Tindie 0.49" FHD birdbath module | 0.49" micro-OLED | birdbath | ">39.8" | 1920x1080 | about 55 at 40° (derived) | not published | not published | not published | 558 (HDMI double driver optional) `UNVERIFIED` | listed; ships to some countries only | [27] |
| Tindie 0.71" ECX335 birdbath, "FOV 50" | Sony ECX335SN, dual HDMI board | birdbath | 50 (title only) | 1920x1080 | 44 (derived) | not published (panel "3,000 nits") | not published | not published | about 528-579 shown, mapping unclear `UNVERIFIED` | listed | [55] |
| DisplayModule ARM-101 (sheet labelled "AW70s") | full-colour RGB LCoS (sheet p.4-5: LCoS specs, OVP0921 panel; read by the audit [131]) | waveguide (type not published) | 30 (26.16 x 14.71) | 1280x720 | 49 | 800 | 0.85; 500:1 | 10 x 10 mm eye movement range; imaging distance "Optical infinity" (sheet [131]; the page's "55 in @ 3 m" reads as a screen-size equivalent) | 999 lens; 1,499 lens + driver board; 2,699 binocular dev kit (2 lenses + board) | listed (store JSON, available) | [48] |
| DisplayModule ARM-105 "1920x1080 Vertical" | 0.55" LCoS (Raontech RDP551F, RDC200A driver; MIPI or LVDS in) | waveguide (type not published; sheet speaks of an "LOE"), focal length 21.5 mm, F/0.51 | 40 (35.2 x 20.2) | 1920x1080 | 55 | 1,000 | >0.85; 200:1 | 12 mm (height) x 10 mm (width) eye movement range, 22 mm exit-pupil distance (was "not published", recalled); virtual image not published | 1,299 lens; 1,699 with driver board (cycle-0 extracts; page gone) `UNVERIFIED` | **not listed on 2026-12-04** (URL redirects home; .js 404) | [50][120][122] |
| DisplayModule ARM-102 | LCoS, full-colour RGB, 8-bit | waveguide (type not published; sheet speaks of an "LOE") | 60 (52.3 x 29.4) | 1920x1080 | 37 | 500 | 0.85; 500:1 | 12 x 8 mm eye movement range (axes not labelled); imaging distance "optically infinite"; 4.4 cc | 3,999 lens only; 4,599 with driver board (cycle-0 extracts; page gone) `UNVERIFIED` | **not listed on 2026-12-04** (.js 404) | [49][121][122] |
| DisplayModule DMGTX0068WUNA | Sony ECX343ENA 0.68" micro-OLED, 5,000 nits panel, LVDS, 60 Hz (vendor spec table, read 2026-12-04) | "array optical waveguide" (page wording; "array" is the reflective class, our gloss), 1.5 mm | 50 (42.4 x 26.5) | 1920x1200 at 60 Hz | 45 | 0-700 (adjustable) | >0.80; 100,000:1 | 9 mm H x 10 mm V eye box (datasheet [132]), 22 mm eye relief; 105-inch image "projected at a distance of three meters" (datasheet); about 25 g (table) `CONFLICT` about 19.5 g (datasheet text); TV distortion < 2%, MTF > 0.2 full field / > 0.3 centre (frequency not stated), engine 47 x 22 x 19 mm, panel active area 14.688 x 9.18 mm, 64 mm recommended IPD, rails 1.8 / 3.3 / -6.6 V, cathode current 86 mA typ at 5,000 cd/m² (datasheet [132], read by verifier B round 2) | 899 (store JSON: available, published 2025-12-02); lead time not published (the recalled "samples immediately, bulk 3 weeks" is not on the page) | listed; -40 to +70 °C module `CONFLICT` with the panel's own -20 to +70 °C operating range (datasheet sec. 3.4 [132]) | [46][132] |
| DisplayModule DMLXX0070WUNA | micro-OLED, LVDS | waveguide | not in extract | not in extract | n/a | not published | not in extract | not in extract | 2,999 (recalled; product page returns 404 on 2026-12-04) `UNVERIFIED` | not listed (404) | [47] |
| Other supplier, LCoS waveguide module with optional USB-C DP board (Global Sources) | LCoS | waveguide | not in extract | not in extract | n/a | not published | not published | n/a | 298-2,198 per unit | listed | [51] |

DisplayModule does not name the waveguide OEM. The ARM sheets are the same PDFs that search results tie to Lingxi AR; the ARM-105 sheet itself (p.9) says "Based on the reference schematic provided by Lingxi" [120], which supports but does not prove that Lingxi makes the optics. Mass is not published for any ARM module. Store check 2026-12-04 (verifier B, store JSON [122], vendor numbers not yet checked further): DisplayModule also lists a DMHYX0060FHNA 0.60" OLED AR optical module, 1920x1080, 45° ± 0.5° diagonal, virtual image 2.4 m, eyebox > 14 x 7 mm, $1,099 (optics type, nits and see-through not stated) [129]; a DMGTX0023WGNA 0.23" ECX336CN array waveguide, 26°, 0-400 nits, >80% T, $499 [95]; and a 0.40" 1440x1080 near-eye (non-see-through) module, 32° design FOV, $599. The DMHYX0060FHNA is the only listed module at the 45° HiFi FOV target and is worth a follow-up. Verifier B round 2 re-read its store JSON (available, $1,099, published 2025-12-02) and datasheet [140]: the page adds MTF > 0.4 at 4 ppL, TV distortion < 2%, horizontal superimposed image distance 3.5-4.9 m, -40 to +70 °C (module level) and IPX2 / IP5X; neither the page nor the text of the 9-page datasheet (basic specs, handling, inspection, environment and reliability; its module drawings are images and were not read) states the optics type, eye luminance, see-through T, interface, eye relief or mass, so it cannot yet be scored against R-DSP-3/5.

### F6. OEM waveguides and engines (B2B; no individual purchase found)

| Vendor / product | Type | FOV | Efficiency / brightness | T | Buyable by an individual? Price | Rainbow | src |
|---|---|---|---|---|---|---|---|
| Lumus Z-30 (2026 update) | reflective (geometric) | 30 | >5,500 nits/W (GamesBeat) `CONFLICT` >8,000 nits/W (Auganix); 40% brighter than the previous Z-30; 11 g. Earlier spec: 720x720, 14.5 g, >3,000 nits/W `UNVERIFIED` | not published | no; licensed to OEMs (for example Quanta). The DK-50 (2016-17) was a "licensable" kit at about $3,000 | not published | [56][57] |
| DigiLens (Insight30 tabletop dev kit, ARGO) | holographic diffractive | 30 (Insight30) | not in extract | not in extract | sales@digilens.com only; ARGO price not public; ARGO Next program from Oct 2025 | not published | [58] |
| Dispelix DPX 30° (dev kit), Selvä | diffractive | 30 | 200 nit/lm and 82% T (AWE deck, date not shown) `UNVERIFIED` | 0.82 `UNVERIFIED` | "dev kit available for ordering" (B2B press release); price not published | not published | [59][60] |
| Cellid (2026 reference designs; Jorjin J9) | diffractive; plastic (green mono, mass-produced) and glass (full colour) | 60 (2021 sample module) | not published | not published | evaluation reference design "available now" to companies; price not published | not published | [61] |
| Vuzix Ultralite Pro OEM platform; Vuzix + Himax Rx-ready reference design (CES 2026) | Vuzix CI-30 dual full-colour waveguide + dual full-colour LCoS (Avegant per [62], not named on [123]) / Himax HX7319FL; Snapdragon AR1 Gen 1 | CI-30 (30 implied by the name `ASSUMED`) | not published | not published | OEM engagement only ("Talk to Our OEM Team"); no price on the Vuzix OEM page (2026-12-04); no public dev-kit price as of late Sep 2026 | not published | [42][62][123] |
| LetinAR (PinTILT FrontiAR / FrontiAR Pro, PinMR) | pin-mirror / reflective | not in extract | 33% light efficiency (company claim) | not published | no listing found | n/a (non-diffractive) | [66] |
| Lochn Optics (Shenzhen) | diffractive waveguides and modules | not published | not published | not published | no listing or price found; sales by phone | not published | [65] |
| Lingxi AR | 2D reflective (array) waveguide | 60 (2021 module) `UNVERIFIED` (SPIE talk not readable; Crossref confirms only title, author Yu Zheng, SPIE AR/VR/MR Industry Talks 2022 [128]) | not published | not published | possibly via DisplayModule ARM series: the ARM-105 sheet credits Lingxi for its reference schematic [120] | n/a | [67][120][128] |
| Raypai, Goolton | n/a | no product data found in search | | | | | n/a |

### F7. Project North Star (open-source reflector headset)

| Item | Value | Tag | src |
|---|---|---|---|
| Displays (reference design) | 2x BOE 3.5" VS035ZSM-NW0 120 Hz LTPS 1440x1600 (Leap BOM row #700-002, via Smart Prototyping); Leap blog: "two 120 fps, 1600×1440 displays" | | [124][125] |
| FOV | about 95° V x 70° H per eye, 65% stereo overlap, 20° downward tilt, over 100° combined (final design). Was "95 x 75, CONFLICT 105 x 105" (recalled): 105 high x 75 wide per eye and 105 x 105 combined describe the first 5.5-inch prototype. Community FAQ: about 110 x 70 | resolved (Leap blog mirror) | [125] |
| ppd (derived) | 1440 / 70 ≈ 21 H (was 19 from 75°); 1600 / 95 ≈ 17 V | derived | [124][125] |
| Combiner (v3.1SPC single piece) | polycarbonate; 50% reflective concave, broadband AR convex, oleophobic both sides; 30.7 g; **$15, in stock** (smart-prototyping.com refused 2026-12-04; not re-read `UNVERIFIED`) | | [73][74] |
| See-through T | about 0.5: Leap silvered its reflectors "to reflect 50% of light and transmit 50% of light" | vendor (Leap blog) | [125] |
| Eye luminance | 0.5 x LCD luminance; LCD luminance not published | derived | |
| Link | DisplayPort + USB (original); Northstar Next: single USB-C with DP Alt-Mode, LT7911D controller, same BOE 1440x1600 panels, 85-90 Hz | | [75][125] |
| Smart Prototyping Kit A (no printed parts) | $299 (listing dates from about 2018-19) | UNVERIFIED current | [76] |
| Kit B / Kit C / Electronics & Optics kit | $399 / $499 / $244, all DISCONTINUED | not re-read 2026-12-04 (smart-prototyping.com refused) | [76] |
| Deck X Kit A / Kit B | $349 / $499, SOLD OUT; Rebuild Kit to Deck X $129 BACKORDER | not re-read 2026-12-04 (smart-prototyping.com refused) | [77] |
| North Star Outfitters CR single-cable kit | $130, sold out | not re-read 2026-12-04 (shop.shenzhenlab.com refused) | [78] |
| Northstar Next kits | from Combine Reality, shop.combinereality.com (host refused; price and stock not read) | | [75][125] |
| Licence | Leap's 2018 open-source post: "published under an Apache license"; the LICENSE file now in both leapmotion/ProjectNorthStar and CombineReality/ProjectNorthStar is GPL-3.0 (read 2026-12-04) | changed over time | [79][124][125] |

### F8. Dimming for daylight

| Option | Clear T | Dark T | Response | Price | Catch | src |
|---|---|---|---|---|---|---|
| Adafruit 3627 small LC light valve (TN + polarizers) | about 0.25 (2 EV measured loss at 0 V; derived) `UNVERIFIED` | about 0.05 (blocks ~95% at about 4 V) | not in extract; darkening starts at about 1.0 V, max 5 V | AU$6.30 (Little Bird); £2.90 (Pi Hut) | resting state is tinted grey; output polarized; holds charge (needs a drain resistor) | [80][81][82] |
| Adafruit 3330 large LC light valve | as above | as above | | $7.50 (Adafruit) | as above | [83] |
| LC-Tec PolarView ND212-AR (nematic, normally black) | 0.125 at the top of its recommended range | 0.00098 (ND1024) | not in extract | not published (2015-18 datasheets) | camera ND filter; too dark for see-through; production status unknown | [84][85] |
| LC-Tec guest-host (eND) | not published | not published | not published | not published | polarizer-free guest-host; normally black | [86] |
| Electrochromic (patent survey) | typical AR range 10-60%; one device about 85% clear `UNVERIFIED` (patents not readable: USPTO refused); research Zn-WO3 AR dimmer 85.3% bleached at 633 nm [130] | contrast about 6:1; one device 1.5% dark | about 5 s `UNVERIFIED`; research device 8.1 s colour / 5.8 s bleach at 5 x 5 cm [130] | n/a | slow; clear state may cost 15-40% of see-through | [87][88][130] |
| Liquid-crystal dimmer (same patent survey) | range about 2-20% stated | | ≤100 ms | n/a | value from a patent, not a product | [87] |

### F9. Near focus (virtual image at 0.5-1 m for bench work)

| Option | Number | src / derivation |
|---|---|---|
| Required vergence | 0.45 m = 2.22 D; 0.55 m = 1.82 D; 0.75 m = 1.33 D; 1 m = 1.0 D | derived; working distance 0.45 m from requirements.yaml |
| Virtual-image window for R-DSP-6 | HiFi ≤ 0.6 D → 0.36-0.62 m; LoFi ≤ 1.5 D → 0.26-1.39 m | derived from requirements.yaml targets |
| Fixed shift of a micro-OLED / LCoS panel inside the focal point (Newton, Δz ≈ f²/d) | f = 20 mm: 0.89 mm (0.45 m), 0.53 mm (0.75 m), 0.40 mm (1 m). f = 21.5 mm (ARM-105): 1.03 / 0.62 / 0.46 mm | derived; f of ARM-105 from [50] |
| Waveguides (output near infinity) | push-pull pair: -1.33 D eye-side + +1.33 D world-side lens sets about 0.75 m without changing the world view | derived `ASSUMED`; lens parts not priced this cycle |
| Optotune EL-10-30 tunable lens | focal range +50 to +120 mm (TC) or +100 to +200 mm (C/Ci); +5 to +10 D Ci variants (Edmund); settling 15 ms (step) / 6 ms (controlled); 0-300 mA; -20 to +65 °C; €378 for an EL-10-30-CI-NIR-LD (Edmund EU) `UNVERIFIED`; mass not found. Not re-read 2026-12-04 (pyramidimaging.com, archive.optotune.com, edmundoptics.eu refused; edmundoptics.com Cloudflare 403). Optotune's EL series page no longer lists the EL-10-30; the current EL-12-30-TC is -6 to +10 dpt, 11.6 mm aperture, 3 ms response, 10 ms settling (conditioned) / 20 ms (step), ±250 mA nominal, -20 to 65 °C, 10.5 g | [89][90][91][127] |

### F10. Optical efficiency rules of thumb

| Stat | Value | Tag | src |
|---|---|---|---|
| Diffractive waveguide light efficiency | 1-10%; peer-reviewed example: 2024 SRG full-colour demos at 4,500 nits/lm (~10%) for 20° FoV and 1,300 nits/lm (~3%) for 30° FoV. Review: "a typical value for the diffractive waveguide combiner is around 50-200 nit/lm" (about 50° FoV, about 15 mm eyebox), against a lossless bound of about 17,000 nit/lm at 60° and a 10 mm pupil, i.e. roughly 0.3-1.2% (derived at the bound's 60°, 10 mm square geometry; the table row is for about 50° and a 15 mm eyebox, so order-of-magnitude only) [138] | 10% upper value confirmed [126]; 50-200 nit/lm confirmed [138]; 1% floor UNVERIFIED (inside the derived 0.3-1.2%, not its floor) | [68][126][138] |
| Geometric (reflective) waveguide efficiency | 30-50% (secondary source). Review: Lumus partial-mirror combiner about 650 nit/lm with 2D EPE (about 4% of the 17,000 nit/lm bound, derived); its Table 2 gives achromatic (partial- and skew-mirror) waveguides 650-1,000 nit/lm with 2D EPE and 1,500-3,000 nit/lm with 1D EPE, about 4-6% and 9-18% of the bound (derived, same geometry caveat); and "a typical AR combiner whose optical efficiency is lower than 10%" [138]. A 2026 simulation reaches 33.5% only after coating optimisation, from 4.1% at a random initialisation (a genetic-algorithm baseline reaches 7.9%) [139] | 30% `CONFLICT` (optimised simulation, not a shipping value); 50% UNVERIFIED | [68][138][139] |
| Early WaveOptics 40° module | about 200 nit/lm averaged over the FOV (2018); equals the top of the review's 50-200 nit/lm diffractive range, which does not name WaveOptics [138] | UNVERIFIED (tomshardware.com refused) | [69][138] |
| Birdbath panel-to-eye efficiency / see-through | 10-15% / about 25% | UNVERIFIED (existing record `stat-birdbath-transmittance`) | [70] |
| Lumus Z-30 | >5,500 `CONFLICT` >8,000 nits/W | CONFLICT | [56] |

### F11. See-through contrast and resolution per option (derived; bench background 250 cd/m², ramp background 8,000 cd/m²)

| Option | L_eye (nits) | T clear | ppd | CR bench | CR ramp, undimmed | CR ramp at T = 0.15 | CR ramp at T = 0.05 |
|---|---|---|---|---|---|---|---|
| ARM-105 waveguide | 1,000 | 0.85 | 55 | 5.7 | 1.15 | 1.83 | 3.5 |
| ARM-101 waveguide | 800 | 0.85 | 49 | 4.8 | 1.12 | 1.67 | 3.0 |
| ARM-102 waveguide | 500 | 0.85 | 37 | 3.4 | 1.07 | 1.42 | 2.25 |
| DM-AR07 birdbath (3,000 x 10-15%) | 300-450 | 0.25 | 46 | 5.8-8.2 | 1.15-1.23 | 1.25-1.38 | 1.75-2.1 |
| DIY plate beamsplitter 50/50, 1,800-nit SeeYA (x 0.5 x 0.9) | 810 `ASSUMED` | 0.5 | 63 at f = 20 | 7.5 | 1.20 | 1.68 | 3.0 |
| DIY plate beamsplitter 70T/30R, 3,000-nit SeeYA (x 0.3 x 0.9) | 810 `ASSUMED` | 0.7 | 63 at f = 20 | 5.6 | 1.14 | 1.68 | 3.0 |
| JBD Hummingbird I + diffractive waveguide | 6,000 (vendor) | 0.8 `ASSUMED` | 26 | 31 | 1.94 | 6.0 | 16 |
| JBD Mini II (green) + diffractive waveguide | 8,000 (vendor) | 0.8 `ASSUMED` | 26 | 41 | 2.25 | 7.7 | 21 |
| North Star with a 500-nit LCD `ASSUMED` | 250 | 0.5 | 21 (was 19) | 3.0 | 1.06 | 1.21 | 1.62 |

Reading: everything passes at the bench. On the ramp, only microLED passes without dimming. Every LCoS/OLED option needs a dimmer at T ≤ 0.15 to reach the HiFi target of 1.4.

### F12. Buildable stacks

| Stack | Parts (price USD) | Optics cost | FOV diag | ppd | Nits to eye | T clear | Mass on head | Focus | Main risk |
|---|---|---|---|---|---|---|---|---|---|
| **LoFi-A** DIY monocular micro-OLED + plate beamsplitter (glanceable, head-locked) | SeeYA 0.49" FHD + HDMI-MIPI adapter, DisplayModule (149 + 299 = 448; was 299, recalled) [23]; eyepiece lens f = 20 mm + 50/50 or 70/30 plate beamsplitter + printed mount (not priced; `ASSUMED` < 100) | about 450-550 | about 34 (30.2 H, from the vendor 10.783 x 6.065 mm active area) derived | 64 | about 800 `ASSUMED` | 0.5-0.7 | not published; about 25-40 g module `ASSUMED` | set to 0.75 m by moving the panel 0.53 mm | eyebox small; DIY alignment; ghost from the plate's second surface |
| **LoFi-B** donor birdbath glasses as the engine (binocular, head-locked) | VITURE Luma (399) or RayNeo Air 4 Pro (299), records in `cots-display-glasses` [93] | 299-399 | 50 (Luma) / 47 (Air 4 Pro) | 44 (Luma, 1920 px) | 1,000 (Luma) / 1,200 (Air 4 Pro) `UNVERIFIED` | about 0.25 `ASSUMED` | 76 g (Air 4 Pro) | about 4 m fixed; refocus by modification only | fails the LoFi see-through target (0.6); hard to fit over Z87 eyewear |
| **LoFi-C** North Star reflector (world-locked prototyping) | v3.1SPC combiner (15) + 2x 3.5" 1440x1600 LCD + driver (source not found; kits sold out) + 3D print | 15 + display (unknown) | over 100 combined; 95 V x 70 H per eye | 17-21 | 0.5 x LCD (not published) | about 0.5 | combiner 30.7 g; headset not published | 25 cm or 75 cm, set by the display tray (Leap BOM #111/#112) [124] | no in-stock display kit; low ppd; large; not eyewear-compatible |
| **HiFi-A** 2x DisplayModule ARM-105 LCoS waveguide + dimmer + push-pull lenses | 2x 1,699 with driver boards = 3,398; LC or EC dimmer; ±1.8 D lens pair (not priced) | about 3,400-3,600 | 40 (35.2 x 20.2) | 55 | 1,000 | >0.85 (about 0.8 with lenses `ASSUMED`) | not published | 0.55 m with push-pull (0.40 D mismatch) | **not in the DisplayModule store on 2026-12-04**; waveguide type and rainbow unknown; needs a dimmer at T ≤ 0.15 for the ramp; eye box 12 x 10 mm and 22 mm eye relief per sheet [120]; the sheet recommends 64 mm between the two display centres, "corresponding to the interpupillary distance" (p.10 [120]; was "IPD fit not published"); no IPD adjustment range is given. Store re-checked by verifier B round 2 (products.json, 278 products, no ARM-105, ARM-102 or ARM-105 driver board) [122] |
| **HiFi-B** 2x DisplayModule DMGTX0068WUNA micro-OLED waveguide | 2x 899 = 1,798 + DisplayModule USB-C binocular driver board (offered in the page FAQ, price not published; modules take LVDS [46]) + dimmer | about 2,000-2,500 | 50 (42.4 x 26.5) | 45 | 700 (vendor spec table [46]) | >0.80 | about 2 x 25 g (vendor table; datasheet text says about 19.5 g each, `CONFLICT` [132]) | push-pull | driver-board price and latency not published (the board is not in the store catalog [122]); 9 x 10 mm eye box; 64 mm recommended IPD; engine 47 x 22 x 19 mm; panel cathode path about 0.85 W per eye at the 5,000 cd/m² panel rating (86 mA typ x 9.9 V, derived from datasheet sec. 3.4 and 3.6 [132]), logic and board power not published |
| **HiFi-C** JBD Hummingbird I dev kit (monocular, daylight-first) | JBD kit (price by inquiry) | unknown, probably within 4k `ASSUMED` | 30 | 26 (below the HiFi 35 target) | 6,000 (vendor) | about 0.8 `ASSUMED` | projector 2.3 g + waveguide (not published) | waveguide near infinity, push-pull | individual purchase not confirmed; diffractive rainbow; low resolution |

## Implications

### LoFi (≤ $1k complete build)
- The only optics under $400 that keep see-through at or above 0.5 are DIY: a SeeYA/BOE micro-OLED with an HDMI board (DisplayModule: $149 panel + $299 HDMI-to-MIPI adapter, about $448 for both [23]; was "$299 for both", a misreading of the adapter variant) plus an eyepiece and plate beamsplitter. Expect about 30° H, about 60 ppd and about 800 nits. Budget a focus/alignment jig. This is LoFi-A; it meets R-DSP-1/2/3 on paper.
- Donor birdbath glasses (LoFi-B) are the lowest-risk bright engine, but about 25% see-through sits near the R-DSP-5 zero (0.2). Use them only if the bench overlay matters more than seeing the work.
- Set the near focus at assembly. Moving the panel about 0.5 mm toward an f = 20 mm eyepiece puts the image at 0.75 m (0.89 D mismatch at 0.45 m, inside the LoFi 1.5 D target).
- Ramp daylight with LoFi-A: a clip-on passive tint or the $3-8 Adafruit LC valve (clear about 0.25, so flip-up only) brings stack T to 0.15-0.05 and raises ramp CR from 1.2 to 1.7-3.0.
- Skip North Star for LoFi. Kits are sold out, ppd is 17-21 (below 25), and it does not fit over safety eyewear.

### HiFi (≤ $10k complete build)
- HiFi-A (2x ARM-105, $3,398) was the only buyable binocular optic that meets FOV ≥ 40°, ppd ≥ 35 and T ≥ 0.85 together; on 2026-12-04 ARM-105 is no longer in the DisplayModule store [122]. It needs (a) a dimmer at T ≤ 0.15 for ramp CR ≥ 1.4, and (b) a push-pull lens pair to bring the image in from near infinity. The R-DSP-6 HiFi target (≤ 0.6 D from 0.45 m) needs the virtual image between 0.36 m and 0.62 m. 0.75 m (±1.33 D) gives 0.89 D and fails; 0.55 m (±1.8 D) gives 0.40 D and passes.
- Electrochromic film is too slow (about 5 s) for walking from hangar to ramp. If its clear state is about 60%, see-through falls to about 0.5 and fails R-DSP-5. Prefer guest-host LC (≤100 ms) if a buyable part can be found (open question).
- MicroLED is the only daylight-native path (6,000-8,000 nits to eye per JBD), but it is 640x480 (26 ppd) and sold only by inquiry. Keep it as a monocular "alert channel" option, not the main display.
- None of the Lumus, DigiLens, Dispelix, Cellid or Vuzix OEM parts can be planned on without an NDA or OEM relationship. Design around the DisplayModule parts and treat the OEM parts as an upgrade path.
- Eye tracking (a HiFi requirement) needs space behind or under a waveguide. ARM module mass and thickness are not published, so the mechanical fit is unknown until a sample is measured.
- Any head-worn IR illuminator (eye tracking, IR fiducials) must stay under the IEC 62471 Exempt-group (RG0) cornea/lens IR limit of 100 W/m² (record `iec-62471-exempt-ir-eye-limit`). That value is read from a peer-reviewed secondary source, PMC13196475 [133], which states that "the IEC 62471 infrared hazard is defined directly in terms of irradiance" and that 349 W/m² at 0.1 m "exceeds the Exempt Group limit of 100 W·m⁻²". It matches the primary ICNIRP 2013 long-exposure limit: 100 W/m² for t ≥ 1000 s over 780-3000 nm, and 18,000·t^-0.75 W/m² below 1000 s [134]. ICNIRP 2020 says that IEC 62471's RG0-RG3 classes are "based on established exposure limits", and that its retinal-thermal limits are the pre-2013 (1997) ones [135]. The IEC table itself is unread (webstore.iec.ch refused). The retinal-thermal weak-stimulus exempt value (recalled as 6000/α) is not confirmed; ICNIRP 2013's own value is 6300/α for t ≥ 100 s (errata to eqn 9) [134]. Assess at the real eye position (15-30 mm), not at 200 mm.

## Open questions

1. ~~What eye luminance and mass does the DMGTX0068WUNA deliver, and is its panel the Sony ECX343E?~~ Answered by the vendor spec table [46] (read 2026-12-04): Sony ECX343ENA, 0-700 nits to the eye, about 25 g. Still open: the binocular driver-board price, and a luminance-meter check of the 700 nits through the eye box.
2. Are ARM-101/102/105 geometric (array) or diffractive waveguides, who is the OEM (Lingxi?), and what are the eyebox (mm), virtual-image distance and rainbow behaviour? (Partly answered 2026-12-04 from the sheets [120][121]: ARM-105 eye box 12 x 10 mm, ARM-102 12 x 8 mm and "optically infinite"; the ARM-105 sheet credits Lingxi for its reference schematic; type and rainbow still open. ARM-102 and ARM-105 are no longer in the store.) Request the full ARM-10x datasheets, and check whether the cdn.shopify.com ARM-103 and DM-ARM-104 PDFs describe other variants.
3. Can an individual order the JBD Hummingbird I development kit, and at what price and lead time? Email JBD sales through jb-display.com and check distributors.
4. Aledia microLED: is any dev kit sold, with what resolution and nits? (not searched; budget ran out)
5. Raontech LCoS (for example RDP550F/RDP551F), Optinvent, Sunny Optical and Goertek reference engines: buyable samples, FOV, efficiency, MOQ? (not searched)
6. Free-form prism modules for 0.39-0.49" micro-OLEDs on AliExpress or Alibaba: FOV, see-through T, mass and price? (not searched)
7. Is any Northstar Next or Deck X kit in stock at Combine Reality (shop.combinereality.com, host refused 2026-12-04) in Dec 2026, and what does its LCD measure in nits?
8. Is a polarizer-free guest-host LC dimmer cell (LC-Tec eND, or AliExpress "dimming film for glasses") buyable in single units, with clear T ≥ 0.7, dark T ≤ 0.15 and response ≤ 100 ms? Search LC-Tec, Gauzy, Merck licrivision and AliExpress.
9. Prices of a matched ±1.5 to ±2.0 D push-pull lens pair (Rx lab blanks or Edmund) cut to ARM-105 size, and the added mass.
10. Current list price and stock of the Sony ECX350F and ECX348E in single units (RESTAR FRAMOS, Macnica, Panox, AliExpress).
11. Measure the real see-through T of the Adafruit 3627 valve in its clear state with a lux meter (the 0.25 here comes from a 2 EV loss).
12. The ISO 12312-1 transmittance bands for a passive clip-on tint (category 2 or 3), to use as a no-power ramp option.

## Sources

1. https://framos.com/microdisplays
2. https://framos.com/products/microdisplays/ecx336c-23552/
3. https://reach.dog/shop/screensmodule/products/sony-microdisplay-0-23-oled-display-640x400-2400nits-60hz
4. https://reach.dog/shop/screensmodule/products/display-adapter-hdmi-controller-board-for-micro-oled-display
5. https://www.oled-info.com/sony-announces-new-high-brightness-oled-microdisplays
6. https://www.framos.com/news/small-bright-high-contrast-framos-offers-new-high-resolution-oled-microdisplay-for-ar-applications
7. https://photonics.com/Products/OLED_Microdisplay/pr62259
8. https://reach.dog/shop/screensmodule/products/micro-oled-0-71-display-module-1920x1080-2400nits
9. https://reach.dog/shop/microdisplay-and-optical-lenses/products/0-71-inch-micro-oled-display-1920x1080-3000-nits-hdmi-driver-board
10. https://www.walmart.com/ip/17467856337
11. https://www.ebay.com/itm/405218782818
12. https://www.tindie.com/products/oled-modules/hdmi-driver-board-for-071-inch-micro-oled-display
13. https://framos.com/products/microdisplays/sony-ecx343e-26859/
14. https://framos.com/products/microdisplays/sony-ecx348e-27287/
15. https://stg-publish.macnica.com/americas/mai/en/products/displays/Sony/sony-oled-microdisplay.html
16. https://sony.mediaroom.com/2024-09-24-Sony-Semiconductor-Solutions-to-Release-0-44-Type-Full-HD-OLED-Microdisplay-with-Industrys-Smallest-Pixels-and-Highest-Brightness
17. https://framos.com/products/microdisplays/ecx339a-22582/
18. https://www.panoxdisplay.com/micro-display/0-39-inch-micro-amoled-1920x1080-mipi.html
19. https://oled-info.com/boe-unveils-039-fhd-oled-microdisplay-sid-2018
20. https://www.aeri.com/pn/BOE/b039fh8a0/
21. https://www.displaymodule.com/products/0-39-inch-micro-oled-display-1920x1080-with-mipi-i2c
22. https://marketplace.oled-info.com/view/194/SEY049-19201080
23. https://www.displaymodule.com/products/0-49-inch-micro-oled-display-1920x1080-with-mipi
24. https://www.displaymodule.com/products/dmrxhmb-hdmi-micro-driver-board-typec-oled-amoled-evaluation-demo
25. https://www.tindie.com/products/oled-module/049-micro-oledos-display-1920x1080-1800nits-mipi/
26. https://youritech-online.com/products/0-49-inch-micro-oled-display-mipi-1920-1080-1800nits-high-brightness-oled-display-with-hdmi-driver-board-for-evf-ar-red-dot-sight-display-solutions
27. https://www.tindie.com/products/oled-module/049-micro-oled-display-birdbath-optics-module/
28. https://ledinside.com/node/31680 (also https://displaydaily.com/jbd-s-0-13-microled-display-in-mass-production/)
29. https://www.jb-display.com/product_des/5.html
30. https://www.jb-display.com/newsdetails/69.html (also https://www.microled-info.com/jbd-developed-2-million-nits-full-color-microled-microdisplay-start-production)
31. https://www.jb-display.com/development_kit/111.html
32. https://prnewswire.com/news-releases/jbd-launches-hummingbird-polychrome-microled-projector-an-industry-supremacy-for-consumer-ar-market-equipped-with-sid-2023-display-of-the-year-award-winning-0-13-microled-panels-in-mass-production-now-301833241.html
33. https://www.digitimes.com/biz/news.asp?feed=7875
34. https://www.jb-display.com/newsdetails/73.html
35. https://azcus.digikey.com/en/products/detail/texas-instruments/DLPDLCR230NPEVM/13531286
36. https://ti.com/tool/DLPDLCR230NPEVM
37. https://www.digikey.com/en/products/detail/texas-instruments/DLPDLCR2000EVM/7598640
38. https://www.ti.com/product/DLPDLCR2000EVM/part-details/DLPDLCR2000EVM
39. https://www.mouser.in/new/texas-instruments/ti-dlpdlcr2000-evm/
40. https://nz.element14.com/texas-instruments/dlpdlcr2000evm/evaluation-module-display/dp/3009788
41. https://www.nasdaq.com/press-release/himax-and-auo-partner-unveil-ultra-slim-high-brightness-lcos-microdisplay-ces-2026
42. https://ir.vuzix.com/news-events/press-releases/detail/2160/vuzix-and-himax-to-introduce-a-lightweight
43. https://kalkinemedia.com/us/stocks/technology/himax-nasdaqhimx-and-auo-unveil-next-generation-lcos-microdisplay-for-ar-devices-at-ces-2026
44. https://www.ovt.com/products/op02220/
45. https://www.ovt.com/products/op03021/ (brief: https://www.ovt.com/wp-content/uploads/2025/12/OP03021-PB-v1.0-WEB.pdf)
46. https://displaymodule.com/products/dmgtx0068wuna-0-68-micro-oled-optical-waveguide-module-ar-smart-glasses
47. https://www.displaymodule.com/products/dmlxx0070wuna
48. https://www.displaymodule.com/products/ar-module-arm-101 (sheet: https://cdn.shopify.com/s/files/1/0264/7629/files/ARM-101.pdf)
49. https://www.displaymodule.com/products/ar-module-arm-102 (sheet: https://cdn.shopify.com/s/files/1/0264/7629/files/ARM-102.pdf)
50. https://www.displaymodule.com/products/ar-optical-module-1920x1080 (sheet: https://cdn.shopify.com/s/files/1/0264/7629/files/ARM-105.pdf)
51. https://www.globalsources.com/product/ar_1208738250f.htm
52. https://www.displaymodule.com/products/binocular-araugmented-reality-glasses-birdbath-1920-1080-47-fov-optical-module-with-lvds (collection-page price: https://www.displaymodule.com/collections/all-products/products/binocular-araugmented-reality-glasses-birdbath-1920-1080-47-fov-optical-module-with-lvds)
53. https://www.displaymodule.com/products/binocular-birdbath-ar-headset-development-kit
54. https://www.displaymodule.com/products/birdbath-1920rgb-x-1080-araugmented-reality-optical-module-fov-42-degree-lvds
55. https://www.tindie.com/products/oled-modules/bird-bath-lenses-ar-glasses-optical-module-fov50
56. https://gamesbeat.com/lumus-unveils-next-gen-waveguides-for-ar-glasses/ ; https://www.auganix.org/?p=17983 ; https://www.auganix.org/?p=17189 ; https://www.photonicsonline.com/doc/lumus-announces-z-optical-engine-to-address-near-term-market-of-augmented-reality-ar-glasses-0001 ; https://www.engadget.com/wearables/lumus-brought-a-massively-wider-fov-to-smartglasses-at-ces-2026-233245949.html
57. https://prnewswire.com/news-releases/lumus-unveils-breakthrough-augmented-reality-development-kit-at-ces-2016-300198795.html ; https://www.androidheadlines.com/2017/01/lumus-unveils-dk-50-ar-development-kit-at-ces-2017.html
58. https://www.digilens.com/wp-content/uploads/2022/04/Insight30-2nd-Gen-Tech-Specs-v4.2212.pdf ; https://digilens.com/argo
59. https://news.cision.com/dispelix/r/dispelix-launches-the-dpx-30--an-ultra-thin--high-performance--and-mass-manufacturable-near-eye-ar-w,c2797079 ; https://es.slideshare.net/AugmentedWorldExpo/antti-sunnari-dispelix-ltd-fullcolor-singlewaveguide-neareye-displays-for-ar-glasses-and-mr-headsets
60. https://www.auganix.org/?p=12223
61. https://www.auganix.org/ar-news-cellid-ar-reference-designs/ ; https://en.prnasia.com/releases/global/cellid-supplies-latest-waveguide-for-jorjin-technologies-next-generation-ai-smart-glasses-j9--530871.shtml ; https://www.businesswire.com/news/home/20211109005906/en/Cellid-Inc.-to-Start-Shipping-Samples-of-FOV-60-degree-Waveguide-Display-Module
62. https://ir.vuzix.com/news-events/press-releases/detail/2109/vuzix-to-unveil-cutting-edge-ultralite-odmoem-reference ; https://ir.vuzix.com/news-events/press-releases/detail/2167/leading-global-online-retailer-expands-vuzix-smart-glasses ; https://www.arcompare.com/ar-glasses/vuzix-ultralite-pro/
63. https://www.insightmedia.info/coretronic-show-microled-and-dlp-ar-waveguide-solutions/
64. https://kguttag.com/2023/03/12/microleds-with-waveguides-ces-ar-vr-mr-2023-pt-7/
65. https://www.cbinsights.com/company/lochn-optics ; https://equalocean.com/analysis/2022071918533-future-technology-players-upstream-china-ar-industry-chain
66. https://omdia.tech.informa.com/om123473/display-dynamics--august-2024-ar-optical-modules-with-high-light-efficiency-should-increase-oledos-applications-in-the-ar-market ; https://www.roadtovr.com/letinar-pinhole-effect-optics-larger-fov-mwc-2019/
67. https://biomedicaloptics.spiedigitallibrary.org/conference-proceedings-of-spie/11932/119321U/Development-and-application-of-two-dimensional-reflective-waveguide-technology/10.1117/12.2632539.full
68. https://metavert.io/compare/microled-vs-waveguide-displays
69. https://www.tomshardware.com/news/waveoptics-waveguides-augmented-reality-glasses,36409.html
70. https://vrarwiki.com/wiki/Birdbath_optics (see record `stat-birdbath-transmittance` in data/cots-display-glasses.yaml)
71. https://www.leapmotiontechnology.com/blog-sub/our-journey-to-the-north-star
72. https://www.tomshardware.com/news/leap-motion-augmented-reality-headset,36849.html
73. https://www.smart-prototyping.com/AR-VR-MR-XR/AR-VR-Module/Project-North-Star-Lenses-Single-Piece-Set-v3_1-SPC (and https://www.smart-prototyping.com/blog/Project-North-Star-Lens-Update-2019-Dec-11th)
74. https://www.smart-prototyping.com/Project-North-Star-Single-Piece-Combiner-Set-v3_1SPC-Bad-Lens-Replacement
75. https://docs.projectnorthstar.org/northstar-next/introduction
76. https://www.smart-prototyping.com/Project-North-Star-Kit ; https://www.smart-prototyping.com/Project-North-Star-Kit-B ; https://www.smart-prototyping.com/AR-VR-MR-XR/AR-VR-Kits-Bundles/Project-North-Star-Kit-C ; https://www.smart-prototyping.com/Project-North-Star-Electronic-Optics-Kit
77. https://www.smart-prototyping.com/AR-VR-Kits-Bundles/North-Star-Deck-X-Kit-A ; https://www.smart-prototyping.com/North-Star-Deck-X-Kit-B ; https://www.smart-prototyping.com/Rebuild-Kit-to-Deck-X
78. https://shop.shenzhenlab.com/
79. https://www.leapmotiontechnology.com/developer-sub/northstar ; https://github.com/CombineReality/ProjectNorthStar
80. https://littlebirdelectronics.com.au/products/small-liquid-crystal-light-valve-controllable-shutter-glass
81. https://thepihut.com/products/small-liquid-crystal-light-valve-controllable-shutter-glass
82. https://aggregate.org/DIT/LC/paper.pdf
83. https://www.adafruit.com/product/3330
84. https://www.lc-tec.se/wp-content/uploads/2019/05/PolarView®-ND212-AR-product-description-1611.pdf
85. https://www.lc-tec.se/wp-content/uploads/2015/12/PolarView®-ND-AR-specification-1511.pdf
86. https://mono.ipros.com/product/detail/2000877153
87. https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12092830 (AR glasses patent; which patent gave the EC/LC survey numbers is `UNVERIFIED` from the search extract)
88. https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10359647
89. https://pyramidimaging.com/uploads/Media/5372.pdf (Optotune EL-10-30 datasheet copy)
90. https://www.edmundoptics.com/knowledge-center/application-notes/optics/using-c-mount-focus-tunable-lenses/
91. https://www.edmundoptics.eu/p/low-dispersion-nir-coated-electrically-focus-tunable-lens/4065 (also https://edmundoptics.eu/p/5-to-10-diopters-vis-optotune-industrial-focus-tunable-lens/31417)
92. /home/user/windshield-ARHUD/arglasses/requirements/requirements.yaml (reference backgrounds and working distance, internal, ASSUMED)
93. /home/user/windshield-ARHUD/arglasses/data/cots-display-glasses.yaml (records `viture-luma`, `rayneo-air-4-pro`, `stat-birdbath-transmittance`)
94. https://www.techtimes.com/articles/330507/20261111/rokid-glasses-2-ships-china-device-ai-national-intelligence-law-still-applies.htm
95. https://www.displaymodule.com/products/dmgtx0023wgna-0-23-micro-oled-optical-waveguide-module-ar-smart-glasse (DisplayModule DMGTX0023WGNA spec table naming the Sony ECX336CN; read 2026-12-04)
96. https://www.displaymodule.com/products/0-49-micro-oledos-display-1920x1080-90hz-3000nits-mipi-1003 (DisplayModule DM-OLED049-1003, 0.49-inch 3,000-nit grade, $299; read 2026-12-04)
120. https://www.displaymodule.com/cdn/shop/files/ARM-105.pdf (ARM-105 sheet, 12 pages, read 2026-12-04; same file as the cdn.shopify.com URL in [50], which the proxy refuses)
121. https://www.displaymodule.com/cdn/shop/files/ARM-102.pdf (ARM-102 sheet, read 2026-12-04; same file as in [49])
122. https://www.displaymodule.com/products.json?limit=250&page=1 and page=2 (DisplayModule store catalog, 278 products, read 2026-12-04; per-product https://www.displaymodule.com/products/<handle>.js returns 404 for ar-module-arm-102, ar-optical-module-1920x1080 and dmlxx0070wuna)
123. https://www.vuzix.com/pages/vuzix-ultralite-oem-platform (Vuzix Ultralite OEM platforms, read 2026-12-04)
124. https://raw.githubusercontent.com/leapmotion/ProjectNorthStar/master/Mechanical/BOM%20North%20Star%20Update%203.1.tsv ; https://raw.githubusercontent.com/leapmotion/ProjectNorthStar/master/LICENSE ; https://raw.githubusercontent.com/CombineReality/ProjectNorthStar/master/LICENSE
125. https://raw.githubusercontent.com/projectnorthstar/Documentation/master/blogs/our-journey-to-the-north-star.md (mirror of [71]) ; https://raw.githubusercontent.com/projectnorthstar/Documentation/master/blogs/project-north-star-is-now-open-source.md ; https://raw.githubusercontent.com/projectnorthstar/Documentation/master/getting-started/faq.md ; https://raw.githubusercontent.com/projectnorthstar/Documentation/master/northstar-next/introduction.md (source of [75])
126. https://pmc.ncbi.nlm.nih.gov/articles/PMC11317523/ (Ding Y. et al., "Breaking the in-coupling efficiency limit in waveguide-based AR displays with polarization volume gratings", Light: Science & Applications, 2024, doi 10.1038/s41377-024-01537-8; read via the PMC OAI API)
127. https://www.optotune.com/products/focus-tunable-lenses/el-series/ ; https://www.optotune.com/wp-content/uploads/OptotuneEL-12-30-TCdatasheet.pdf
128. https://api.crossref.org/works/10.1117/12.2632539 (Zheng Y., "Development and application of two-dimensional reflective waveguide technology", SPIE AR, VR, MR Industry Talks 2022, p. 64, 2022-03-17)
129. https://www.displaymodule.com/products/dmhyx0060fhna-0-60-inch-ar-optical-module-fhd-45fov-smart-glasses (read 2026-12-04 via the store catalog [122])
130. https://pmc.ncbi.nlm.nih.gov/articles/PMC11837896/ (Wang et al., "Electro- and Photo- Dual Responsive Chromatic Devices for High-Contrast Dimmers", Advanced Materials, 2024, doi 10.1002/adma.202410703; read via the PMC OAI API)
131. https://www.displaymodule.com/cdn/shop/files/ARM-101.pdf (ARM-101 "AW70s" sheet, 14 pages, read by the auditor 2026-12-04; same file as the cdn.shopify.com URL in [48])
132. https://www.displaymodule.com/cdn/shop/files/DMGTX0068WUNA_Datasheet.pdf (DMGTX0068WUNA "M3050" datasheet, 11 pages, read by the auditor 2026-12-04; same file as the cdn.shopify.com link on [46])
133. https://pmc.ncbi.nlm.nih.gov/articles/PMC13196475/ (Labuda, Kuchta, Wohlmuthova, Seleng, "A low-cost three-wavelength illumination system for camera-based photoplethysmography imaging", HardwareX 26, e00787, 2026, doi 10.1016/j.ohx.2026.e00787 (Crossref confirmed); read via the PMC OAI API 2026-12-04, verifier A round 2)
134. https://www.icnirp.org/cms/upload/publications/ICNIRPVisible_Infrared2013.pdf (ICNIRP guidelines on limits of exposure to incoherent visible and infrared radiation, Health Phys 105(1):74-96, 2013, with errata sheet; read 2026-12-04)
135. https://www.icnirp.org/cms/upload/publications/ICNIRPled2020.pdf (ICNIRP statement, Light-emitting diodes (LEDs): implications for safety, Health Phys 118(5):549-561, 2020; read 2026-12-04)
136. https://www.displaymodule.com/blogs/knowledge/why-do-ar-waveguides-cost-so-much (DisplayModule blog, Nov 9, 2026; table of listed module prices checked Oct 28, 2026; read 2026-12-04)
137. https://www.displaymodule.com/products/0-5-micro-oledos-display-1600x1200-120hz-1000nits-mipi-1005 (DisplayModule DM-OLED050-1005 0.5-inch 1600x1200 OLEDoS panel; store catalog products.json read 2026-12-04; its linked datasheet https://www.displaymodule.com/cdn/shop/files/DM-OLED050-1005.pdf names SeeYA, model SY050WGM01)
138. https://pmc.ncbi.nlm.nih.gov/articles/PMC8546092/ (Xiong J., Hsiang E.-L., He Z., Zhan T., Wu S.-T., "Augmented reality and virtual reality displays: emerging technologies and future perspectives", Light: Science & Applications 10, 216, 2021, doi 10.1038/s41377-021-00658-8, confirmed on api.crossref.org; read via the PMC OAI API 2026-12-04; Table 2 and the combiner-efficiency section)
139. https://arxiv.org/abs/2601.04370 (Yang X. et al. (KAUST, Meta), "End-to-end differentiable design of geometric waveguide displays", arXiv preprint, 7 Jan 2026; read 2026-12-04: simulated eyebox throughput 4.1% at a random initialisation and 33.5% after coating optimisation; genetic-algorithm baseline 7.9%)
140. https://www.displaymodule.com/cdn/shop/files/DMHYX0060FHNA_Datasheet.pdf (DMHYX0060FHNA datasheet, 9 pages, read 2026-12-04; same file as the cdn.shopify.com link on [129])
141. https://www.displaymodule.com/cdn/shop/files/DM-OLED071-682datasheet.pdf (Sony ECX335SN-6 datasheet Ver0.5 LV, 45 pages, linked from DisplayModule's $399 DM-OLEDC070-661 listing https://www.displaymodule.com/products/0-7-inch-micro-oled-high-brightness-display-1920x1080-3000nits-with-lvds; read 2026-12-04, verifier A round 2)
142. https://www.displaymodule.com/cdn/shop/files/DM-OLED023-683datasheet.pdf (Sony ECX336BF datasheet Ver.0.3E, 36 pages, linked from the $139 0.23-inch panel listing https://www.displaymodule.com/products/0-23-inch-micro-oled-display-640x400); https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-024datasheet.pdf (rebadged "OL23 BF" copy, 15 pages, linked from DM-ADTTR-024); both read 2026-12-04, verifier A round 2
143. https://www.displaymodule.com/cdn/shop/files/DM-OLED049-686datasheet.pdf (SeeYA Technology, "SeeYA 0.49” Micro-OLED Specification", model SY049WDM02, 54 pages, linked from the DM-OLED049-686 listing [23]; read by verifier A round 2 and re-read by the auditor 2026-12-04)

## Verification log (2026-12-04)

Two verifiers (A: micro-OLED panels, drivers, microLED, LCoS/DLP, birdbaths, DMGTX; B: ARM waveguides, OEM waveguides, North Star, dimming, focus, statistics, stacks) reported 86 checks. Outcomes: **31 confirmed, 22 corrected, 6 not found, 27 unreachable** (host refused by the proxy).

**Audit.** The auditor re-opened the source for all 53 confirmed or corrected checks with curl, on allowed hosts only, and used no web searches. Files read: the DMGTX0068WUNA page and `.js`; the ARM-101 page and `.json`; the ARM-105, ARM-102 and ARM-101 sheets and the DMGTX0068WUNA datasheet at www.displaymodule.com/cdn/shop/files/; `products.json` pages 1-3 (278 products); the `.js` and page URLs for ARM-105, ARM-102, DMLXX0070WUNA and the three birdbaths (all 404, and ARM-105's page redirects home); the 0.49-inch, 0.39-inch, 0.23-inch (two listings), DMGTX0023WGNA and DMRXHMB pages and their store JSON; the Type-C-to-MIPI adapter JSON; the Leap North Star BOM, the "Journey" and open-source blog posts, both LICENSE files and the Northstar Next introduction (raw.githubusercontent.com); PMC11317523 through the PMC OAI API; Crossref 10.1117/12.2632539; the Vuzix OEM page; and the Optotune EL-series page. **Result: 51 upheld as written and 2 fixed.** The checks cited by designs were included: `displaymodule-dmgtx0068wuna.price_usd` 899 and `.transmittance` 0.8, `displaymodule-arm-101.fov_diag_deg` 30, and ARM-105 not in the store.

| Check | Re-read value | Verdict |
|---|---|---|
| DMGTX0068WUNA price (cited by `designs/hifi/bom.csv`) | `.js`: one variant, SKU DMGTX0068WUNA, 89900 cents, available | upheld |
| DMGTX0068WUNA transmittance (cited by `designs/hifi/params.yaml`) | spec table "Waveguide Transmittance > 80%" | upheld |
| DMGTX0068WUNA resolution, FOV, ppd | 1920 × 1200; 50° diagonal (H 42.4° / V 26.5°); 1920 / 42.4 = 45.3 | upheld |
| DMGTX0068WUNA new specs | 5000 nits panel (Sony ECX343ENA); 0-700 nits to the eye; 7.65 µm; 60 Hz; LVDS; 105" @ 3 m; 22 mm; 9 × 10 mm²; 1.5 mm; 100,000:1; ~25 g; -40 to +70 °C | upheld |
| DMGTX0068WUNA optics "array (reflective)" | the page says "array optical waveguide technology", not "reflective" | **fixed**: value now uses the page wording; "reflective class" is marked as our gloss |
| Note F2 / F12: DMGTX driver "input LVDS, not USB-C, none listed" | module input is LVDS, but the page FAQ says DisplayModule "can provide a USB-C input binocular driver board for evaluation" (one board for two modules, no PD) | **fixed**: the USB-C board is restored in F2, F12 HiFi-B and the `stack-hifi-b` notes; price not published, not a store item |
| ECX336C via DMGTX0023WGNA | Sony ECX336CN, 0.23", 640 × 400, 3000 nits typ., 7.8 µm, 60 Hz, parallel RGB/YCbCr; 0.23" listings: $139 / $119 / $239 at 1600 nits, and DM-ADTTR-024 $599 at 1600 min / 2000 typ / 2400 max | upheld (CONFLICT kept) |
| ECX343E (via DMGTX table) | 0.68", 1920 × 1200, 5000 nits, 7.65 µm | upheld |
| BOE 0.39" | DM-OLED039-694 $139 available; 1500 cd/m² typical; 5644 PPI (→ 4.50 µm); MIPI DSI + I2C; 0.39" | upheld |
| SeeYA 0.49" price, pitch, $299 variant | variants Panel DM-OLED049-686 $149 and "HDMI-MIPI adapter" DM-ADTTR-036 $299; FAQ: DM-ADTTR-036 converts HDMI to MIPI; 5.616 µm; active area 10.783 × 6.065 mm; MIPI DSI + I2C. The store names combo variants explicitly elsewhere ("Panel and Adapter" $239 on the 0.23" listing), so reading $299 as the adapter alone is sound | upheld (448 stays labelled derived) |
| stack-lofi-a FOV and ppd | 2·atan(10.783/40) = 30.2°; diagonal 12.37 mm → 34.4°; 1920 / 30.2 = 63.6 | upheld |
| DMRXHMB | `.js` $199 available; Micro-HDMI video, USB-C 5 V power | upheld |
| ARM-101 (cited by `designs/hifi/design.md`) | 30° = 26.16 (H) × 14.71 (V); 1280 × 720; 800 nits; 85%; 500:1; 10 × 10 mm; "55 inch @ 3M" next to "optically infinite"; $999 / $1,499 / $2,699 | upheld |
| ARM-105 sheet values | p.3: 40° = 35.2 × 20.2; 21.5 mm; F/0.51; 0.55" LCoS 1920 × 1080, 6.4 µm; 1000 nits; 200:1; 22 mm; 12 mm height × 10 mm width; > 85%. p.5 stereo driver; p.9 Lingxi; p.10 symmetric L/R, 64 mm | upheld |
| ARM-105 / ARM-102 availability (ARM-105 cited by `designs/hifi/design.md`) | ARM-105 URL gives 301 to the home page and `.js` 404; `ar-module-arm-102` page and `.js` 404; neither is in `products.json` (278 products) | upheld |
| ARM-102 sheet | 60° = 52.3 × 29.4; 1920 × 1080; 500 nits; 500:1; > 90% uniformity; 12 × 8 mm; 85%; "Optically Infinite"; 4.4 cc; 63.5 mm | upheld |
| North Star display, FOV, T, focus, licence, Northstar Next | BOM #700-002: BOE VS035ZSM-NW0, 120 Hz, 1440×1600, qty 2; trays #111/#112 at 75 cm or 25 cm; blog "sweet spot around 95° x 70°" and "reflect 50% ... transmit 50%"; both LICENSE files GPL-3.0; 2018 post "Apache license"; Next: USB-C DP Alt-Mode, LT7911D, 85-90 Hz | upheld. The blog does not label the axes of "95 x 70"; the src now says they are read as high × wide, like the post's earlier "105° high by 75° wide" |
| stat-waveguide-efficiency max 0.10 | PMC11317523: "20° FoV ... 4500 nits lm⁻¹ (~10%) ... 30° FoV ... 1300 nits lm⁻¹ (~3%)", doi 10.1038/s41377-024-01537-8 | upheld |
| Vuzix Ultralite Pro | "Full-color binocular", "CI-30 dual full-color waveguide", "Dual full-color LCoS", "Snapdragon AR1 Gen 1"; Avegant not named | upheld |
| Optotune EL-10-30 availability | the EL-series page lists only EL-3-10, EL-3.1-10.8, EL-7-20-TC, EL-12-30-TC and EL-16-40-TC | upheld |
| Lingxi citation | Crossref: Yu Zheng, "Development and application of two-dimensional reflective waveguide technology", SPIE AR, VR, MR Industry Talks 2022, p. 64, 2022-03-17 | upheld |

**Other audit edits.**
- The Summary said only ARM-101 and DMGTX0068WUNA were the store's waveguides. The store also lists the 26° DMGTX0023WGNA at $499, and the Summary now says so.
- The verifiers listed the DMGTX0068WUNA and ARM-101 datasheets as unreachable on cdn.shopify.com. Both are served from the allowed mirror www.displaymodule.com/cdn/shop/files/, the same path the verifiers already used for ARM-102 and ARM-105, so the auditor read them [131][132]:
  - **DMGTX0068WUNA:** the eye box is 9 mm horizontal x 10 mm vertical, so the `UNVERIFIED` tag is dropped. The image is "projected at a distance of three meters", so that `UNVERIFIED` tag is dropped too, with a caution to measure a sample. Mass is now `CONFLICT`: about 25 g in the table vs about 19.5 g in the datasheet text. The datasheet also names the optics maker, Good Display Technology.
  - **ARM-101:** the "AW70s" sheet confirms LCoS (OVP0921 panel). It gives imaging distance as "Optical infinity", which resolves the "55 inch @ 3M" `CONFLICT`.

**Hosts the verifiers wanted.** A wider allowlist would let a later cycle re-read these:
- framos.com and www.framos.com: Sony ECX336C, ECX343E, ECX348E and ECX339A specs.
- sony.mediaroom.com or www.sony-semicon.com: ECX350F values and its 40,000 JPY sample price.
- reach.dog: the ECX336C $315, ECX335S $235/$395 and $104 HDMI-board prices.
- www.tindie.com: the SeeYA $109 panel, the $558 birdbath and ECX335 birdbath/driver prices.
- www.jb-display.com: JBD Hummingbird I, Mini II and Phoenix figures.
- www.ti.com, www.digikey.com and www.mouser.com: DLP EVM prices, lumens and lead times.
- www.ovt.com: OP02220 and OP03021.
- ir.vuzix.com or www.himax.com.tw: HX7319FL figures, Avegant in Ultralite Pro, and OEM order dates.
- cdn.shopify.com: no longer needed. The datasheets are on the allowed www.displaymodule.com/cdn/shop/files/ mirror.
- www.oled-info.com and marketplace.oled-info.com: ECX335S 3,000 nits and the SeeYA grade mapping.
- web.archive.org: the archived DM-AR07-47 birdbath page.
- archive.optotune.com, pyramidimaging.com, www.edmundoptics.eu, and www.edmundoptics.com (Cloudflare 403): EL-10-30 datasheet, price and stock.
- image-ppubs.uspto.gov or patents.google.com: the US 12092830 EC/LC dimmer values (`stat-ar-dimmer-ec-vs-lc`, cited by a design).
- www.lc-tec.se: the PolarView ND212-AR range (cited by a design).
- www.adafruit.com, littlebirdelectronics.com.au, thepihut.com and aggregate.org: LC light valve price, dark state and clear-state loss.
- www.smart-prototyping.com and shop.combinereality.com: combiner and North Star / Northstar Next kit prices and stock.
- gamesbeat.com and www.auganix.org: Lumus Z-30.
- www.digilens.com: Insight30.
- news.cision.com and es.slideshare.net: Dispelix DPX.
- www.businesswire.com and en.prnasia.com: Cellid.
- omdia.tech.informa.com: LetinAR's 33%.
- www.insightmedia.info: Coretronic.
- metavert.io and www.tomshardware.com: waveguide rules of thumb.
- heise.de, www.uploadvr.com and www.bhphotovideo.com: the stack-lofi-b values.
- photonics.com, www.panoxdisplay.com and www.globalsources.com: reseller rows.

**Still UNVERIFIED (or search-extract only) after this cycle:**
- **Prices:** ECX336C $315, ECX335S $235 and $395, the reach.dog $104 board, Tindie prices ($109, $558, $528-579, driver boards), the DLPDLCR230NPEVM $358.80 and DLPDLCR2000EVM $99, the North Star kit prices and combiner $15, and the Adafruit $7.50.
- **Delisted DisplayModule items:** ARM-105 $1,299 / $1,699, so `stack-hifi-a` $3,398; ARM-102 $3,999 / $4,599; DM-AR07-47 $999 (CONFLICT $1,099) and all its specs; the dev kit $1,499; the 42° birdbath $1,499; DMLXX0070WUNA $2,999.
- **DMGTX0068WUNA:** the mass (`CONFLICT`: 25 vs 19.5 g), the measured virtual-image distance, and the USB-C binocular driver price.
- **ARM-101:** its OEM (Lingxi?).
- **Panels:** the luminance CONFLICT for ECX336C (3,000 / 2,400 / 1,600) and ECX335S (3,000 / 2,400).
- **Other parts:** Avegant in Ultralite Pro; JBD Hummingbird polychrome 3 lm and Hummingbird I 6,000 nits; Lumus Z-30 efficiency (CONFLICT); Dispelix 200 nit/lm and 0.82; DigiLens 30° (ASSUMED).
- **Statistics:** the diffractive-efficiency 1% floor (the peer-reviewed example gives 3% at 30°), geometric 30-50%, WaveOptics 200 nit/lm, LetinAR 33%, all four `stat-ar-dimmer-ec-vs-lc` values (cited by a design), the Adafruit 3627 clear T 0.25, and the LC-Tec ND212-AR 0.125 / 0.00098 (cited by a design).
- **Values only read from search extracts:** the Optotune EL-10-30 values, and every value whose src host is listed above as refused.

## Verification log (2026-12-04)

Second verify lane (verifiers A and B, round 2), audited the same day. It covers the checks reported after the first log above.

**Outcomes.** 55 checks: **32 confirmed, 6 corrected, 7 not found, 10 unreachable** (host refused by the proxy). The corrections: ECX335S pitch 8.2 → 8.23 µm plus `interface: LVDS`; ECX335S price 235 (reach.dog extract) → 399 (DisplayModule bare panel, readable); DMGTX0068WUNA `operating_temp_c` tag null → `CONFLICT`; the F12 HiFi-A "IPD fit not published" → 64 mm recommended; `stat-waveguide-efficiency.geometric_efficiency_min` `UNVERIFIED` → `CONFLICT`; and the F10 rows. The verifiers also added the `iec-62471-exempt-ir-eye-limit` record, new DMGTX0068WUNA specs and three nit/lm keys on `stat-waveguide-efficiency`.

**Audit.** The auditor re-opened the source of **all 38 confirmed or corrected checks**, with curl on allowed hosts only and no web searches. That includes every value a design cites: `displaymodule-dmgtx0068wuna.price_usd` (bom.csv), `.transmittance` (params.yaml), `displaymodule-arm-101.fov_diag_deg` (design.md) and `stack-hifi-a-2x-arm-105` not in the store (design.md). **Result: all 38 upheld on value, unit and product/variant. None was reverted.** Four wording or context fixes were made; none changes a value.

| Check | Re-read value | Verdict |
|---|---|---|
| DMGTX0068WUNA price (cited by `designs/hifi/bom.csv`) | `.js`: one variant, SKU DMGTX0068WUNA, 89900 cents, available, published 2025-12-02; the vendor blog [136] also lists $899 (checked Oct 28, 2026) | upheld |
| DMGTX0068WUNA transmittance (cited by `designs/hifi/params.yaml`) | page "Waveguide Transmittance > 80%"; datasheet PDF p.3 ">80%" and p.4 table [132] | upheld |
| DMGTX0068WUNA FOV, resolution, 60 Hz, LVDS, 7.65 µm, 5,000 / 0-700 nits, 100,000:1, 9 x 10 mm, 22 mm, 105" @ 3 m, ppd 45.3 | page spec table; datasheet p.3-4 ("M3050"); panel Sony ECX343ENA | upheld |
| DMGTX0068WUNA mass `CONFLICT` | page and p.4 table "~25 g"; p.3 text "about 19.5g" | upheld |
| DMGTX0068WUNA operating temperature (corrected to `CONFLICT`) | page and p.4 table -40 to +70 °C; p.7 sec. 3.4 panel Tpnl -20 / 40 / 70 °C; sec. 3.3 storage -30 to 80 °C | upheld |
| DMGTX0068WUNA new specs | p.4 sec. 2: distortion ≤ 2%, MTF > 0.2 full field / > 0.3 centre; page: 1.5 mm (1.2-1.8 custom), engine 47 x 22 x 19 mm, "fits glasses arms ≤8mm thick"; p.4: 14.688 x 9.18 mm; p.7: 1.62-1.98 / 3.0-3.6 / -6.9 to -6.3 V; p.9 sec. 3.6: IVCATH 86 mA typ (same at 60 and 120 Hz), 100 mA max at 5,000 cd/m²; p.10 sec. 4.1: "about 64mm (recommended)"; page FAQ: USB-C binocular board, no USB-PD; 86 mA x 9.9 V = 0.85 W | upheld. The record's notes said verifier B's srcs used printed page numbers; every src now uses PDF pages, so that remark was corrected |
| ARM-105 and `stack-hifi-a` not in store (cited by `designs/hifi/design.md`) | both product URLs answer 301 to the home page; both `.js` answer 404; `products.json` pages 1-3 hold 278 products with no ARM-105, ARM-102 or birdbath | upheld |
| ARM-105 sheet, and the F12 IPD correction | p.3: 40° = 35.2 x 20.2, 21.5 mm, F/0.51, 0.55" LCoS 1920 x 1080, 1000 nits, 200:1, 22 mm, 12 mm height x 10 mm width, > 85%; p.10 note 3: 64 mm "corresponding to the interpupillary distance of the human eye" | upheld |
| ARM-102 sheet | p.3: 60° = 52.3 x 29.4, 1920 x 1080, 500 nits, 500:1, 12 x 8 mm, 85%, "Optically Infinite", 4.4 cc | upheld |
| ARM-101 FOV and prices (FOV cited by `designs/hifi/design.md`) | `.js`: DM-ARM-101 99900, DM-ADTTR-101 149900, DM-ARM-101-K 269900, all available; 30° = 26.16 (H) x 14.71 (V), 800 nits, 85%, 10 x 10 mm | upheld |
| ECX335S: price 399 and pitch 8.23 µm (both corrected), luminance 3,000, Type 0.71, 1920 x 1080, LVDS | `.js` DM-OLEDC070-661 39900 cents, available; page 8.23 µm, 15.8 x 8.99 mm, LVDS; Sony ECX335SN-6 sheet p.1, p.3 sec. 5.2 and p.33 (Mode 4: 2,400 / 3,000 / 3,600 cd/m²) [141] | upheld. The page FAQ itself now says the listing "use[s] the Sony ECX335SN-6 display"; added to the record notes |
| ECX336C luminance 3,000 (tag dropped) | DMGTX0023WGNA datasheet p.3 "Screen Brightness 3000 Nit, Sony ECX336CN"; ECX336BF sheet p.30 Mode 4 1,600 / 2,000 / 2,400 [142] | upheld |
| SeeYA 0.49" maker and 1,800 nits | DM-OLED049-686 datasheet p.1 "SeeYA 0.49" Micro-OLED Specification, Model Name: SY049WDM02"; brightness 1,350 / 1,800 / 2,250 cd/m² | upheld. F1 still said "DisplayModule does not name the maker"; fixed, with source [143] |
| DM-OLED050-1005 (ECX339A alternative) | `products.json` $299, available; linked sheet "SeeYA 0.5inch Micro-OLED (1600x1200)", model SY050WGM01 | upheld |
| DMRXHMB $199 | `products.json` DMRXHMB 199.00, available | upheld |
| DMHYX0060FHNA paragraph; DMLXX0070WUNA and the birdbaths not listed | `.js` $1,099, available, published 2025-12-02; datasheet sec. 2: MTF > 0.4 @ 4 ppl, TV distortion < 2%, 45° ± 0.5°, 2.4 ± 0.2 m, > 14 x 7 mm, horizontal superimposed image distance 3.5-4.9 m; IPX2 / IP5X [140]; `dmlxx0070wuna.js` 404 | upheld |
| IEC 62471 exempt IR limit 100 W/m² (new record) | PMC13196475 via the OAI API: "exceeds the Exempt Group limit of 100 W·m⁻²"; Crossref: HardwareX 26, e00787, Labuda, Kuchta, Wohlmuthova, Seleng | upheld (secondary source; the IEC table is still unread) |
| ICNIRP 2013 E_IR 100 W/m² (t ≥ 1000 s), 18,000·t^-0.75 below, 780-3000 nm; L_WVS 6300/α; ICNIRP 2020 statement | 2013 PDF p.88 eqns 19-21; p.86 printed eqn 9 "0.63 α^-1"; errata sheet 6300 α^-1 for t ≥ 100 s [134]; 2020 p.550 "based on established exposure limits", "pre-2013 ICNIRP (ICNIRP 1997) exposure limits for retinal thermal hazards" [135] | upheld. One src had quoted the eqn-19 band as the section header, which reads "Cornea and lens (780 nm–1 mm)"; src corrected |
| `stat-waveguide-efficiency`: `geometric_efficiency_min` `CONFLICT`, the three new nit/lm keys, F10 rows | Xiong et al. via the PMC OAI API: "around 50–200 nit/lm", "around 650 nit/lm (2D EPE)", "around 17,000 nit/lm (Eq. S2)", "lower than 10%" [138]; arXiv 2601.04370 abstract and PDF: 4.1% → 33.5%, genetic-algorithm baseline 7.9% [139] | upheld. Context added to F10 and the record notes: Table 2 gives achromatic waveguides 650-1,000 nit/lm (2D EPE) and 1,500-3,000 nit/lm (1D EPE), about 4-6% and 9-18% of the bound (derived); the % conversions assume the bound's 60° / 10 mm geometry; the 4.1% is a random initialisation, not a baseline design |
| `stack-hifi-b` price, FOV, ppd, T, eye nits | same `.js` and spec table as the DMGTX0068WUNA rows | upheld |

**Hosts the verifiers wanted.** A wider allowlist would let a later cycle check these:
- webstore.iec.ch: IEC 62471:2006 Table 6.1 exempt-group limits (the IR cornea/lens 100 W/m² at 1000 s, and the retinal-thermal weak-stimulus 6000/α).
- eur-lex.europa.eu (answers HTTP 202 with an AWS WAF challenge): Directive 2006/25/EC Annex I, the IR exposure limit values.
- framos.com: Sony ECX336C, ECX343E, ECX348E and ECX339A datasheets.
- reach.dog: the ECX336C $315, ECX335S $235 / $395 and $104 HDMI-board prices.
- www.jb-display.com: JBD Hummingbird I 30° FOV and 6,000 nits, Mini II and Phoenix figures.
- www.ti.com, www.digikey.com and www.mouser.com: DLP EVM prices, lumens and lead times.
- www.ovt.com: OP02220 and OP03021.
- sony.mediaroom.com or www.sony-semicon.com: ECX350F values and its 40,000 JPY sample price.
- www.tindie.com: the $558 birdbath and the ECX335 driver-board prices.
- web.archive.org: the delisted DM-AR07-47 birdbath and ARM-105 product pages (price and specs).
- www.edmundoptics.com (still a Cloudflare 403 to curl) and archive.optotune.com: EL-10-30 datasheet, price and stock, and push-pull lens prices.
- www.smart-prototyping.com: North Star v3.1SPC combiner price, stock, 50% reflectance and 30.7 g; Deck X kit prices.
- gamesbeat.com, www.auganix.org or www.lumusvision.com: Lumus Z-30 FOV, 11 g, and 5,500 vs 8,000 nits/W.
- www.digilens.com: Insight30 spec sheet (FOV).
- news.cision.com, es.slideshare.net or www.dispelix.com: Dispelix DPX-30 200 nit/lm and 82% T.
- www.businesswire.com, en.prnasia.com or www.cellid.com: Cellid 60° sample module and J9 reference design.
- www.insightmedia.info: Coretronic 640x480 green 32° module.
- omdia.tech.informa.com or www.letinar.com: LetinAR 33% light efficiency.
- ir.vuzix.com: Avegant in Ultralite Pro, and OEM order dates.
- www.arcompare.com: Ultralite Pro price status.
- littlebirdelectronics.com.au, www.adafruit.com and aggregate.org: LC light valve price, dark state and clear-state loss.
- metavert.io and www.tomshardware.com: waveguide efficiency rules of thumb (30-50% geometric, 1% floor, WaveOptics 200 nit/lm).
- www.uploadvr.com, heise.de and www.bhphotovideo.com: the `stack-lofi-b` donor-glasses values.

**Resolved since the first log.** The ECX336C and ECX335S luminance `CONFLICT`s (the lower figures are the ECX336BF grade and the ECX335SN Mode-4 minimum); the ECX335S price (now a readable $399 bare panel); the SeeYA maker (SY049WDM02); the ARM-105 IPD (64 mm recommended).

**Still UNVERIFIED, `CONFLICT` or search-extract only after this lane:**
- **Prices:** ECX336C $315; the ECX335S $235 / $395 reseller prices (notes only); the reach.dog $104 board; Tindie prices ($558 birdbath, $528-579, driver boards); DLPDLCR230NPEVM $358.80 and DLPDLCR2000EVM $99; the North Star combiner $15 and kit prices; Adafruit $7.50; the DMGTX0068WUNA USB-C binocular driver board (not published).
- **Delisted DisplayModule items:** ARM-105 $1,299 / $1,699, so `stack-hifi-a` $3,398; ARM-102 $3,999 / $4,599; DM-AR07-47 $999 (`CONFLICT` $1,099) and all its specs; the birdbath dev kit $1,499; the 42° birdbath $1,499; DMLXX0070WUNA $2,999.
- **DMGTX0068WUNA (core of HiFi-B):** mass `CONFLICT` (25 vs 19.5 g); operating temperature `CONFLICT` (module -40 °C vs panel -20 °C); the measured virtual-image distance; logic, LVDS and driver-board power; driver latency.
- **Safety limits:** the IEC 62471:2006 table itself (the 100 W/m² rests on a peer-reviewed secondary source plus the ICNIRP limit); the IEC retinal-thermal weak-stimulus value 6000/α (ICNIRP 2013 gives 6300/α); Directive 2006/25/EC Annex I.
- **Panels and engines:** ECX339A price; ECX348E, ECX350F, JBD (Hummingbird I 6,000 nits and 30°, polychrome 3 lm, Mini II resolution `ASSUMED`), Himax, OmniVision and TI values (search extracts); the BOE maker of the 0.39" panel (DisplayModule's sheet names none); the ARM-101 OEM (Lingxi?).
- **OEM waveguides:** Lumus Z-30 (efficiency `CONFLICT`, FOV and mass from a refused host); DigiLens 30° (`ASSUMED`); Dispelix 200 nit/lm and 0.82; Cellid, Lochn and Coretronic values; LetinAR 33%; Avegant in Ultralite Pro.
- **Statistics:** diffractive 1% floor, geometric 30% (`CONFLICT`) and 50%, WaveOptics 200 nit/lm. All four `stat-ar-dimmer-ec-vs-lc` values and the LC-Tec ND212-AR 0.125 / 0.00098 are still unread. A design cites both records (`designs/hifi/design.md`), and www.lc-tec.se and the US 12092830 patent hosts are refused.
- **Other parts:** the Optotune EL-10-30 values (no page on optotune.com; Edmund 403); the Adafruit 3627 clear T 0.25 and the light valves' 0.05 dark state; the North Star 50% reflectance and 30.7 g; the `stack-lofi-b` donor values.
