# DIY optical engines and display components buyable in late 2026

- **Topic:** micro-OLED / microLED / LCoS / DLP microdisplays with drivers, bought optical engines (birdbath, waveguide, prism, reflector), Project North Star, dimming films, near-focus options; three LoFi and three HiFi optical stacks
- **Date researched:** 2026-12-04
- **Role:** researcher
- **Cycle:** 0
- **Method note:** WebSearch only. WebFetch failed DNS for every host tried (panoxdisplay.com, tindie.com, ti.com), so values come from search-engine extracts of the cited pages, not full page reads. Treat reseller listings (Tindie, reach.dog, Walmart, eBay, DisplayModule) as single-seller claims. The shared web-search budget ran out before Aledia, Raontech, Optinvent, Sunny Optical, Goertek, free-form prisms and push-pull lens parts could be searched; these are listed under Open questions, not filled in. "derived" = arithmetic in this note (formulas given). `ASSUMED` = design input, not a sourced fact. All values seen 2026-12-04.

## Summary

Individuals can buy: micro-OLED panels with HDMI/USB-C driver boards ($109-$400; Sony ECX335S/ECX336C, BOE 0.39", SeeYA 0.49"); TI DLP evaluation modules ($99-$359); and complete modules from the reseller DisplayModule: birdbath ($999-$1,499, 20-40% see-through) and LCoS or micro-OLED waveguides ($899-$4,599; vendor: >80-85% see-through, 500-1,000 nits). JBD microLED kits, Himax/OmniVision LCoS and Lumus, DigiLens, Dispelix, Cellid and Vuzix waveguides are B2B with no public price. North Star kits are sold out or discontinued; only the $15 combiner is in stock. At the bench (250 cd/m2 background) every option reaches contrast >=3. On the sunlit ramp (8,000 cd/m2) only microLED (6,000-8,000 nits, vendor) or a 1,000-nit waveguide dimmed to T <=0.15 reaches 1.4. Best HiFi buy: 2x ARM-105 ($3,398; 40 deg, 55 ppd). Best LoFi: DIY micro-OLED plus plate beamsplitter (about 30 deg H, about 60 ppd, T 0.5-0.7).

## Findings

Formulas used for derived columns: horizontal FOV from a panel of width w behind an eyepiece of focal length f is `2*atan(w/2f)`; horizontal FOV from a diagonal FOV is `2*atan(tan(d/2) * rh/hypot(rh,rv))` (same as `calc/metrics.py`); ppd = horizontal pixels / horizontal FOV; contrast `CR = 1 + L_eye / (L_bg * T)` with L_bg = 250 cd/m² (lab) and 8,000 cd/m² (ramp) from `requirements/requirements.yaml` (both `ASSUMED` there) [92].

### F1. Micro-OLED panels (the image source for birdbath, prism, plate-beamsplitter and some waveguide engines)

| Part | Diag (in) | Res | Pitch µm (derived) | Max luminance (cd/m²) | Interface | Price USD (what is included) | Where sold | Availability 2026-12-04 | src |
|---|---|---|---|---|---|---|---|---|---|
| Sony ECX336C | 0.23 | 640x400 | 7.7 | 3,000 (FRAMOS) `CONFLICT` 2,400 (reach.dog title) | not in extract | 315 panel module (reach.dog) `UNVERIFIED` | reach.dog, Tindie, FRAMOS | listed | [1][2][3] |
| Sony ECX335S | 0.71 (Sony "0.7") | 1920x1080 | 8.2 | 3,000 (OLED-info; FRAMOS: nominal ≥3,000 needed for projection losses) `CONFLICT` 2,400 (reach.dog listing) | not in extract | 235 module; 395 with HDMI board (reach.dog); 245-253 kit (Walmart); 233.99 kit + about 40 shipping + 35 customs (eBay buyer review) `UNVERIFIED` | reach.dog, Walmart, eBay, Tindie, Panox | listed | [5][6][8][9][10][11] |
| Sony ECX335B (older) | 0.7 | 1920x1080 | 8.2 | 500 | n/a | not found | n/a | legacy | [7] |
| Sony ECX343E | 0.68 | 1920x1200 | 7.6 | 5,000 | not in extract | not published | FRAMOS (distributor) | listed | [13] |
| Sony ECX348E | 0.55 | 1920x1080 | 6.3 | 5,000 at 90% duty; 100,000:1 | LVDS, sub-LVDS | not published | now via RESTAR FRAMOS; Macnica | listed | [14][15] |
| Sony ECX350F | 0.44 | 1920x1080 | 5.1 (Sony) | 10,000 at 100% duty; ≥100,000:1; 120 fps | MIPI DSI | sample price 40,000 JPY before tax (Sony press release, samples planned Oct 2024) | Sony / distributors | sampling since 2024 (current retail listings not found) | [16] |
| Sony ECX339A | 0.5 | 1600x1200 | n/a | 1,000 | not in extract | not published | FRAMOS | listed | [17] |
| BOE 0.39" FHD (BO039M1920M at Panox; B039FH8A0) | 0.39 | 1920x1080 | 4.5 | 3,500 at 90 Hz (SID 2018 demo) `CONFLICT` 1,500 (aeri distributor, B039FH8A0) | MIPI (+I2C) | 139 bare panel (DisplayModule) | Panox, DisplayModule, Alibaba, Tindie | listed | [18][19][20][21] |
| SeeYA 0.49" FHD (SY049 / SEY049) | 0.49 | 1920x1080 | 5.6 | 1,800 or 3,000 grades (OLED Marketplace); "20,000 nits" listings `UNVERIFIED` | MIPI | 109 bare 1,800-nit panel (Tindie) `UNVERIFIED`; 149 bare / 299 with HDMI-MIPI adapter (DisplayModule); 273.58 with HDMI board (Youritech) | Tindie, DisplayModule, Youritech, Alibaba (MOQ 1,000 at 97-114) | listed | [22][23][25][26] |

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
| DisplayModule DMRXHMB / DMRXHMA / DMRXHRB micro driver | DisplayModule micro-OLEDs | 199 each | Micro-HDMI in, USB-C 5 V power | [24] |
| Panox HDMI / Type-C to MIPI controller boards | Panox BOE / Sony panels | not published ("contact us") | site recommends its online store for small quantities | [18] |
| DisplayModule USB-C binocular driver for DMGTX0068WUNA | 2x DMGTX0068WUNA | not published | needed for a binocular build | [46] |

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
| Avegant full-colour LCoS projectors | n/a | inside Vuzix Ultralite Pro OEM platform | OEM only | not published | [62] |
| TI DLPDLCR230NPEVM | 1920x1080 (0.23" DLP230NP DMD, DLPC3436, DLPA2005) | up to 100 lm plug-and-play optical engine | **yes** (DigiKey, Mouser, Arrow) | 358.80 (DigiKey US); 12-week lead time on one listing | [36][35] |
| TI DLPDLCR2000EVM | 640x360 (nHD) | 20 lm (TI cross-reference) | **yes** | 99 (TI store, via aggregator) `UNVERIFIED`; 128.71 Mouser; 221.98 DigiKey; Element14 lead time 55 weeks | [37][38][39][40] |

DLP EVMs are projectors with a throw lens. Using one in a see-through display means building your own relay and combiner, or a rear screen and combiner. No buyable waveguide is matched to them.

### F5. Bought optical engines a person or small team can order (vendor numbers)

| Product | Image source | Optics | FOV diag (H x V) | Res | ppd (derived) | Eye luminance (nits) | See-through T | Eyebox / virtual image | Price USD | Availability | src |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DisplayModule DM-AR07-47-1 binocular birdbath | 0.7" OLED, 3,000 cd/m² max, LVDS 1 ch 6-bit, 60 Hz | birdbath | 47 (41.5 H, derived) | 1920x1080 | 46 | not published; 300-450 at 10-15% birdbath efficiency (derived from [70]) | 0.20-0.40 (customizable) | 14x8 mm; 136" at 4 m | 999 `CONFLICT` 1,099 (collection page) | listed; 15% off 200-499 pcs, 20% off >500 | [52] |
| DisplayModule binocular birdbath dev kit (same module) | as above | birdbath | 48 `CONFLICT` 47 | 1920x1080 | 46 | not published | 0.20-0.40 | as above | 1,499 | listed | [53] |
| DisplayModule 42° birdbath module, LVDS | OLED | birdbath | 42 | 1920x1080 | 52 (derived) | not published | 0.26 (customizable) | not published | 1,499 `UNVERIFIED` | listed | [54] |
| Tindie 0.49" FHD birdbath module | 0.49" micro-OLED | birdbath | ">39.8" | 1920x1080 | about 55 at 40° (derived) | not published | not published | not published | 558 (HDMI double driver optional) `UNVERIFIED` | listed; ships to some countries only | [27] |
| Tindie 0.71" ECX335 birdbath, "FOV 50" | Sony ECX335SN, dual HDMI board | birdbath | 50 (title only) | 1920x1080 | 44 (derived) | not published (panel "3,000 nits") | not published | not published | about 528-579 shown, mapping unclear `UNVERIFIED` | listed | [55] |
| DisplayModule ARM-101 (sheet labelled "AW70s") | LCoS | waveguide (type not published) | 30 (26.16 x 14.71) | 1280x720 | 49 | 800 | 0.85 | not published | 999 | listed | [48] |
| DisplayModule ARM-105 "1920x1080 Vertical" | 0.55" LCoS | waveguide (type not published), focal length 21.5 mm | 40 (35.2 x 20.2) | 1920x1080 | 55 | 1,000 | >0.85 | not published | 1,299 lens; 1,699 with driver board | listed | [50] |
| DisplayModule ARM-102 | LCoS | waveguide (type not published) | 60 (52.3 x 29.4) | 1920x1080 | 37 | 500 | 0.85 | not published | 3,999 lens only; 4,599 with driver board | listed | [49] |
| DisplayModule DMGTX0068WUNA | 0.68" micro-OLED (size and res match Sony ECX343E `ASSUMED`) | waveguide (type not published) | 50 | 1920x1200 at 60 Hz (FAQ only) `UNVERIFIED` | 44 | not published | >0.80; 100,000:1 | 105" virtual image (distance not given) | 899; samples ship immediately, bulk 3 weeks | listed; -40 to +70 °C | [46] |
| DisplayModule DMLXX0070WUNA | micro-OLED, LVDS | waveguide | not in extract | not in extract | n/a | not published | not in extract | not in extract | 2,999 | listed | [47] |
| Other supplier, LCoS waveguide module with optional USB-C DP board (Global Sources) | LCoS | waveguide | not in extract | not in extract | n/a | not published | not published | n/a | 298-2,198 per unit | listed | [51] |

DisplayModule does not name the waveguide OEM. The ARM sheets are the same PDFs that search results tie to Lingxi AR, but this is not confirmed. Mass is not published for any module.

### F6. OEM waveguides and engines (B2B; no individual purchase found)

| Vendor / product | Type | FOV | Efficiency / brightness | T | Buyable by an individual? Price | Rainbow | src |
|---|---|---|---|---|---|---|---|
| Lumus Z-30 (2026 update) | reflective (geometric) | 30 | >5,500 nits/W (GamesBeat) `CONFLICT` >8,000 nits/W (Auganix); 40% brighter than the previous Z-30; 11 g. Earlier spec: 720x720, 14.5 g, >3,000 nits/W `UNVERIFIED` | not published | no; licensed to OEMs (for example Quanta). The DK-50 (2016-17) was a "licensable" kit at about $3,000 | not published | [56][57] |
| DigiLens (Insight30 tabletop dev kit, ARGO) | holographic diffractive | 30 (Insight30) | not in extract | not in extract | sales@digilens.com only; ARGO price not public; ARGO Next program from Oct 2025 | not published | [58] |
| Dispelix DPX 30° (dev kit), Selvä | diffractive | 30 | 200 nit/lm and 82% T (AWE deck, date not shown) `UNVERIFIED` | 0.82 `UNVERIFIED` | "dev kit available for ordering" (B2B press release); price not published | not published | [59][60] |
| Cellid (2026 reference designs; Jorjin J9) | diffractive; plastic (green mono, mass-produced) and glass (full colour) | 60 (2021 sample module) | not published | not published | evaluation reference design "available now" to companies; price not published | not published | [61] |
| Vuzix Ultralite Pro OEM platform; Vuzix + Himax Rx-ready reference design (CES 2026) | Vuzix waveguide + Avegant LCoS / Himax HX7319FL | not in extract | not published | not published | OEM programs only; no public dev-kit price as of late Sep 2026 | not published | [42][62] |
| LetinAR (PinTILT FrontiAR / FrontiAR Pro, PinMR) | pin-mirror / reflective | not in extract | 33% light efficiency (company claim) | not published | no listing found | n/a (non-diffractive) | [66] |
| Lochn Optics (Shenzhen) | diffractive waveguides and modules | not published | not published | not published | no listing or price found; sales by phone | not published | [65] |
| Lingxi AR | 2D reflective (array) waveguide | 60 (2021 module) | not published | not published | possibly via DisplayModule ARM series `UNVERIFIED` | n/a | [67] |
| Raypai, Goolton | n/a | no product data found in search | | | | | n/a |

### F7. Project North Star (open-source reflector headset)

| Item | Value | Tag | src |
|---|---|---|---|
| Displays (reference design) | 2x 1600x1440 at 120 Hz; later 2x 3.5" fast-switch BOE LCDs | | [71][72] |
| FOV | 95° V x 75° H per eye, 65% overlap, >100° H combined `CONFLICT` 105° x 105° combined | CONFLICT | [71][72] |
| ppd (derived) | 1440 / 75 ≈ 19 H; 1600 / 95 ≈ 17 V | derived | |
| Combiner (v3.1SPC single piece) | polycarbonate; 50% reflective concave, broadband AR convex, oleophobic both sides; 30.7 g; **$15, in stock** | | [73][74] |
| See-through T | ≤0.5 (one pass through a 50% reflector) | derived `ASSUMED` | [73] |
| Eye luminance | 0.5 x LCD luminance; LCD luminance not published | derived | |
| Link | DisplayPort + USB (original); Northstar Next: single USB-C, 85-90 Hz display board | | [75] |
| Smart Prototyping Kit A (no printed parts) | $299 (listing dates from about 2018-19) | UNVERIFIED current | [76] |
| Kit B / Kit C / Electronics & Optics kit | $399 / $499 / $244, all DISCONTINUED | | [76] |
| Deck X Kit A / Kit B | $349 / $499, SOLD OUT; Rebuild Kit to Deck X $129 BACKORDER | | [77] |
| North Star Outfitters CR single-cable kit | $130, sold out | | [78] |
| Northstar Next kits | "from Combine Reality" shop; price not found | | [75] |
| Licence | Apache 2.0 (Leap Motion page) `CONFLICT` GPL-3.0 (CombineReality fork) | CONFLICT | [79] |

### F8. Dimming for daylight

| Option | Clear T | Dark T | Response | Price | Catch | src |
|---|---|---|---|---|---|---|
| Adafruit 3627 small LC light valve (TN + polarizers) | about 0.25 (2 EV measured loss at 0 V; derived) `UNVERIFIED` | about 0.05 (blocks ~95% at about 4 V) | not in extract; darkening starts at about 1.0 V, max 5 V | AU$6.30 (Little Bird); £2.90 (Pi Hut) | resting state is tinted grey; output polarized; holds charge (needs a drain resistor) | [80][81][82] |
| Adafruit 3330 large LC light valve | as above | as above | | $7.50 (Adafruit) | as above | [83] |
| LC-Tec PolarView ND212-AR (nematic, normally black) | 0.125 at the top of its recommended range | 0.00098 (ND1024) | not in extract | not published (2015-18 datasheets) | camera ND filter; too dark for see-through; production status unknown | [84][85] |
| LC-Tec guest-host (eND) | not published | not published | not published | not published | polarizer-free guest-host; normally black | [86] |
| Electrochromic (patent survey) | typical AR range 10-60%; one device about 85% clear | contrast about 6:1; one device 1.5% dark | about 5 s | n/a | slow; clear state may cost 15-40% of see-through | [87][88] |
| Liquid-crystal dimmer (same patent survey) | range about 2-20% stated | | ≤100 ms | n/a | value from a patent, not a product | [87] |

### F9. Near focus (virtual image at 0.5-1 m for bench work)

| Option | Number | src / derivation |
|---|---|---|
| Required vergence | 0.45 m = 2.22 D; 0.55 m = 1.82 D; 0.75 m = 1.33 D; 1 m = 1.0 D | derived; working distance 0.45 m from requirements.yaml |
| Virtual-image window for R-DSP-6 | HiFi ≤ 0.6 D → 0.36-0.62 m; LoFi ≤ 1.5 D → 0.26-1.39 m | derived from requirements.yaml targets |
| Fixed shift of a micro-OLED / LCoS panel inside the focal point (Newton, Δz ≈ f²/d) | f = 20 mm: 0.89 mm (0.45 m), 0.53 mm (0.75 m), 0.40 mm (1 m). f = 21.5 mm (ARM-105): 1.03 / 0.62 / 0.46 mm | derived; f of ARM-105 from [50] |
| Waveguides (output near infinity) | push-pull pair: -1.33 D eye-side + +1.33 D world-side lens sets about 0.75 m without changing the world view | derived `ASSUMED`; lens parts not priced this cycle |
| Optotune EL-10-30 tunable lens | focal range +50 to +120 mm (TC) or +100 to +200 mm (C/Ci); +5 to +10 D Ci variants (Edmund); settling 15 ms (step) / 6 ms (controlled); 0-300 mA; -20 to +65 °C; €378 for an EL-10-30-CI-NIR-LD (Edmund EU) `UNVERIFIED`; mass not found | [89][90][91] |

### F10. Optical efficiency rules of thumb

| Stat | Value | Tag | src |
|---|---|---|---|
| Diffractive waveguide light efficiency | 1-10% | UNVERIFIED | [68] |
| Geometric (reflective) waveguide efficiency | 30-50% | UNVERIFIED | [68] |
| Early WaveOptics 40° module | about 200 nit/lm averaged over the FOV (2018) | UNVERIFIED | [69] |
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
| North Star with a 500-nit LCD `ASSUMED` | 250 | 0.5 | 19 | 3.0 | 1.06 | 1.21 | 1.62 |

Reading: everything passes at the bench. On the ramp, only microLED passes without dimming. Every LCoS/OLED option needs a dimmer at T ≤ 0.15 to reach the HiFi target of 1.4.

### F12. Buildable stacks

| Stack | Parts (price USD) | Optics cost | FOV diag | ppd | Nits to eye | T clear | Mass on head | Focus | Main risk |
|---|---|---|---|---|---|---|---|---|---|
| **LoFi-A** DIY monocular micro-OLED + plate beamsplitter (glanceable, head-locked) | SeeYA 0.49" FHD + HDMI-MIPI adapter, DisplayModule (299) [23]; eyepiece lens f = 20 mm + 50/50 or 70/30 plate beamsplitter + printed mount (not priced; `ASSUMED` < 100) | about 300-400 | about 35 (30.3 H) derived | 63 | about 800 `ASSUMED` | 0.5-0.7 | not published; about 25-40 g module `ASSUMED` | set to 0.75 m by moving the panel 0.53 mm | eyebox small; DIY alignment; ghost from the plate's second surface |
| **LoFi-B** donor birdbath glasses as the engine (binocular, head-locked) | VITURE Luma (399) or RayNeo Air 4 Pro (299), records in `cots-display-glasses` [93] | 299-399 | 50 (Luma) / 47 (Air 4 Pro) | 44 (Luma, 1920 px) | 1,000 (Luma) / 1,200 (Air 4 Pro) `UNVERIFIED` | about 0.25 `ASSUMED` | 76 g (Air 4 Pro) | about 4 m fixed; refocus by modification only | fails the LoFi see-through target (0.6); hard to fit over Z87 eyewear |
| **LoFi-C** North Star reflector (world-locked prototyping) | v3.1SPC combiner (15) + 2x 3.5" 1440x1600 LCD + driver (source not found; kits sold out) + 3D print | 15 + display (unknown) | about 100 H combined `CONFLICT` | 17-19 | 0.5 x LCD (not published) | about 0.5 | combiner 30.7 g; headset not published | fixed by design | no in-stock display kit; low ppd; large; not eyewear-compatible |
| **HiFi-A** 2x DisplayModule ARM-105 LCoS waveguide + dimmer + push-pull lenses | 2x 1,699 with driver boards = 3,398; LC or EC dimmer; ±1.8 D lens pair (not priced) | about 3,400-3,600 | 40 (35.2 x 20.2) | 55 | 1,000 | >0.85 (about 0.8 with lenses `ASSUMED`) | not published | 0.55 m with push-pull (0.40 D mismatch) | waveguide type and rainbow unknown; needs a dimmer at T ≤ 0.15 for the ramp; eye-box and IPD fit not published |
| **HiFi-B** 2x DisplayModule DMGTX0068WUNA micro-OLED waveguide | 2x 899 = 1,798 + USB-C binocular driver (not published) + dimmer | about 2,000-2,500 | 50 | 44 | not published (open question) | >0.80 | not published | push-pull | unknown eye luminance; resolution from FAQ only |
| **HiFi-C** JBD Hummingbird I dev kit (monocular, daylight-first) | JBD kit (price by inquiry) | unknown, probably within 4k `ASSUMED` | 30 | 26 (below the HiFi 35 target) | 6,000 (vendor) | about 0.8 `ASSUMED` | projector 2.3 g + waveguide (not published) | waveguide near infinity, push-pull | individual purchase not confirmed; diffractive rainbow; low resolution |

## Implications

### LoFi (≤ $1k complete build)
- The only optics under $400 that keep see-through at or above 0.5 are DIY: a SeeYA/BOE micro-OLED with an HDMI board ($299 for both from DisplayModule [23]) plus an eyepiece and plate beamsplitter. Expect about 30° H, about 60 ppd and about 800 nits. Budget a focus/alignment jig. This is LoFi-A; it meets R-DSP-1/2/3 on paper.
- Donor birdbath glasses (LoFi-B) are the lowest-risk bright engine, but about 25% see-through sits near the R-DSP-5 zero (0.2). Use them only if the bench overlay matters more than seeing the work.
- Set the near focus at assembly. Moving the panel about 0.5 mm toward an f = 20 mm eyepiece puts the image at 0.75 m (0.89 D mismatch at 0.45 m, inside the LoFi 1.5 D target).
- Ramp daylight with LoFi-A: a clip-on passive tint or the $3-8 Adafruit LC valve (clear about 0.25, so flip-up only) brings stack T to 0.15-0.05 and raises ramp CR from 1.2 to 1.7-3.0.
- Skip North Star for LoFi. Kits are sold out, ppd is 17-19 (below 25), and it does not fit over safety eyewear.

### HiFi (≤ $10k complete build)
- HiFi-A (2x ARM-105, $3,398) is the only buyable binocular optic that meets FOV ≥ 40°, ppd ≥ 35 and T ≥ 0.85 together. It needs (a) a dimmer at T ≤ 0.15 for ramp CR ≥ 1.4, and (b) a push-pull lens pair to bring the image in from near infinity. The R-DSP-6 HiFi target (≤ 0.6 D from 0.45 m) needs the virtual image between 0.36 m and 0.62 m. 0.75 m (±1.33 D) gives 0.89 D and fails; 0.55 m (±1.8 D) gives 0.40 D and passes.
- Electrochromic film is too slow (about 5 s) for walking from hangar to ramp. If its clear state is about 60%, see-through falls to about 0.5 and fails R-DSP-5. Prefer guest-host LC (≤100 ms) if a buyable part can be found (open question).
- MicroLED is the only daylight-native path (6,000-8,000 nits to eye per JBD), but it is 640x480 (26 ppd) and sold only by inquiry. Keep it as a monocular "alert channel" option, not the main display.
- None of the Lumus, DigiLens, Dispelix, Cellid or Vuzix OEM parts can be planned on without an NDA or OEM relationship. Design around the DisplayModule parts and treat the OEM parts as an upgrade path.
- Eye tracking (a HiFi requirement) needs space behind or under a waveguide. ARM module mass and thickness are not published, so the mechanical fit is unknown until a sample is measured.

## Open questions

1. What eye luminance (nits) and mass (g) does DisplayModule's DMGTX0068WUNA deliver, and is its panel the Sony ECX343E? Ask DisplayModule or measure with a luminance meter through the eyebox.
2. Are ARM-101/102/105 geometric (array) or diffractive waveguides, who is the OEM (Lingxi?), and what are the eyebox (mm), virtual-image distance and rainbow behaviour? Request the full ARM-10x datasheets, and check whether the cdn.shopify.com ARM-103 and DM-ARM-104 PDFs describe other variants.
3. Can an individual order the JBD Hummingbird I development kit, and at what price and lead time? Email JBD sales through jb-display.com and check distributors.
4. Aledia microLED: is any dev kit sold, with what resolution and nits? (not searched; budget ran out)
5. Raontech LCoS (for example RDP550F/RDP551F), Optinvent, Sunny Optical and Goertek reference engines: buyable samples, FOV, efficiency, MOQ? (not searched)
6. Free-form prism modules for 0.39-0.49" micro-OLEDs on AliExpress or Alibaba: FOV, see-through T, mass and price? (not searched)
7. Is any Northstar Next or Deck X kit in stock at Combine Reality in Dec 2026, and what does its LCD measure in nits?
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
