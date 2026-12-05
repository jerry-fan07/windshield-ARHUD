# Spectacle and presbyopic wearers: correction routes per tier, costs, return terms and a pilot inclusion rule

- **Topic:** how a wearer who needs glasses (myopia, hyperopia, astigmatism) or a reading add (presbyopia) can use each
  tier. Covers the Even G2 prescription options and their price, lead time and return terms, the effect on the LoFi
  $1,000 cap, HiFi's eye-side lens route, Z87.1 routes (OTG, inserts, readers), the population shares behind the P33(b)
  reference wearers, and the rule that should replace the pilot's "without spectacles".
- **Date researched:** 2026-12-05
- **Role:** researcher (side lane `rx-wearers`, critique c005 #10; P33 owner item (2), `cycles/c005/rule-review/P33.md`)
- **Cycle:** 5
- **Method note (read first):** two scouts researched first; I re-read every decisive fact on 2026-12-05.
  - Even pages were read with curl from www.evenrealities.com. The host is allowed; only enterprise., hub. and support.
    are refused, so the lane spec's "UNVERIFIED" instruction is out of date, as P33 says. Variant prices, SKUs and
    delivery estimates were decoded from the Shopify variant data embedded in /products/g2-a and /g2-b. The schema.org
    Offer list on the same pages gives the same four prices.
  - Papers were read as full text through the PMC OAI API (Vitale 2008, Katibeh 2024, Zebardast 2017, He 2014,
    Berdahl 2020, Deepu 2021). CDC MMWR 64(32) and FAA AM-05/21 were read with curl.
  - I used 4 web searches: CDC contact-lens wearers, Lensabl Rx limits, Even CYL/prism limits, Even progressive price.
  - Marks: **R** = read here on 2026-12-05. **E** = search extract only (host refused or not allowed), `UNVERIFIED`.
    `derived` = arithmetic shown. `ASSUMED` = unknown, with what would replace it.
  - Records: `data/rx-options.yaml` (17 records, ids `rxopt-*`). Nothing here is a params leaf, a requirement or a BOM
    line (P33(a), (d)).

## Summary

Even sells the G2 online with **distance-only single-vision** lenses: +$159, +$229 or +$349 by index, SPH −12 to +12,
delivered in 2-3 weeks, cancellable only within 24 h and **not returnable**. A reading add is never
applied online, because the display images at 2 m. Progressive G2s come only from partner opticians, at no published
price. There is no clip-in insert.

The cheapest Rx tier takes the LoFi kit to **$1,111.44, $1,143.27 worst case**, so no G2 Rx route fits under $1,000.
Each extra Rx wearer needs a $758-948 unit.

HiFi can merge any prescription and add into its per-user eye-side lens (about $127 a pair, UNVERIFIED). Corners A
and D fall outside FM-1's ±5 D test lenses.

The pilot rule "near vision without spectacles" excludes at least about two-thirds of 50-59-year-olds and admits
uncorrected myopes who cannot see the 2 m display. Replace it with an as-worn functional test.

## Findings

### F1. Even G2 online prescription lenses (LoFi)

All rows are mark R. `data/rx-options.yaml#rxopt-even-g2-online-rx` holds each value with its source.

| Fact | Value | Source |
|---|---|---|
| Prices, G2 A (Grey1 / Green1 / Brown1) | plano $599 (S200M1XNAH); **Essential Slim $758** (S200M1XAAH); **Enhanced Slim $828** (S200M1XBAH); **Superior Slim $948** (S200M1XCAH); all `availableForSale` | [1] variant data and schema.org Offers |
| Rx surcharge | **$159 / $229 / $349** (derived from the prices). The lens selector reads "Single vision From $159 / Distance vision correction" | [1] |
| G2 B | same four prices (S200M1XNBH, XABH, XBBH, XCBH) | [2] |
| Brown2 colour | +$50 in every tier: $649 / $808 / $878 / $998 | [1] |
| Index guide | 1.60 for SPH +2.00 to −3.00; 1.67 for +4.00 to −6.00; 1.74 "for strong prescriptions". The FAQ's "(above +12.00 or lower than −12.00)" for 1.74 contradicts the stated range: `CONFLICT` | [3], [4] |
| SPH range | −12.00 to +12.00, "single-vision lenses for myopia, hyperopia, and astigmatism" | [4] |
| CYL limit, prism | **not published** on any page read, nor found in a search: `ASSUMED` until Even answers | [1]-[5] |
| Reading add | "If your prescription includes a reading addition, only the distance Rx will be applied. Near vision correction is NOT applicable with Even G2 as the waveguide lenses project imagery 2 meters away, requiring adequate distance vision to see the display"; "We do not provide prescription glasses for reading glasses" | [1] |
| Presbyopes | "If you only have presbyopia and only require distance vision, you can purchase our non-prescription online. If your prescription includes an 'ADD' value or you need both near and distance vision, please visit our partner opticians for progressive lens options" | [1] |
| Lead time (variant estimates) | plano 1 week; Rx **2-3 weeks**; Brown2 plano 6-8 weeks, Brown2 Rx 7-9 weeks. **CONFLICT** with the schema.org handling time of 10-15 business days (`data/g2-display-path.yaml#g2path-g2a-purchase-terms.handling_time_business_days`) | [1] |
| Cancel and return | Rx "custom-made, orders cannot be cancelled after 24 hours". schema.org: "Prescription glasses cannot be returned after 24 hours of order placement due to customization". Plano: 14-day return | [1] |
| Wrong-Rx remedy | Return Policy: "lens defects or overall device defects will be handled in accordance with the ... Limited Warranty Policy". Whether a wrong-power lens is remade free is not published. One complaint reports a sign-reversed sphere and a refused refund (single account) | E [17] |
| Warranty | 1 year (2 years in Europe) | [4] |
| Clip-in or insert | none: "no clip-in inserts" [5]. The only G2 clip is the sun clip, $99 tinted or $149 polarized [1] | [1], [5] |
| Optical stack | "We fuse your custom prescription lens with our ... display waveguide — forming one seamless bonded unit" [3], against "The waveguide sits behind the prescription lens" [5]. Which side the Rx lens is on is not stated: `CONFLICT` | [3], [5] |
| Later conversion of a plano unit | "may be upgradeable to prescription lenses later either through our optician partners or our reglaze service (additional fees apply)". Lenses can be replaced when an Rx changes "without replacing the frame". **Fee and turnaround not published** | [1], [4] |
| Plano with contact lenses | the plano option is for "20/20 vision" or wear "over contact lenses" | [1] |
| Over own spectacles | not published. The G2 is itself a 48-23 full frame (`data/eye-protection-integration.yaml#eyepro-dims-even-g2-a`). `ASSUMED` infeasible until a try-on | — |
| FSA/HSA | Rx G2 eligible (Flex). Plano G2 not eligible | [1] |
| Rental | plano only (`data/g2-display-path.yaml#g2path-g2a-rental.lenses`) | — |
| Impact rating | none published, so an Rx G2 is not Z87-2 eyewear and still goes under the rated protector (`data/eye-protection-integration.yaml#eyepro-dims-even-g2-a.lens_impact_resistance`) | — |

**Progressive G2** (`rxopt-even-g2-progressive-partner`):
- Sold only at partner opticians ("Progressive lenses and highly individualized UltraFit Lenses are exclusively
  available at our optician partners") [3].
- US showrooms: Alexander Daas Opticians, 2248 Chestnut St, San Francisco; and 280 Columbus Ave, New York (store data
  on [6]).
- **No price, lead time or return terms published.**
- A Japan distributor lists ¥120,800-150,800 against a ¥99,800 frame (E, mixed-news.com refused).
- Even's general guide says progressives add "$150 - $400" to ordinary spectacles [7]. That is not a G2 price.
- Which progressive zone the display is seen through is not published (`ASSUMED`: the distance zone).

**Repo errors found.**
- `designs/lofi/bom.csv` line 1 and `designs/lofi/design.md` §5b call the $758, $828 and $948 offers "bundles". They
  are the three Rx lens tiers of the same product.
- `research/display-human-factors.md:222` cites "+$159 (record `even-realities-g2`)", but no record held a G2 Rx price
  until `rxopt-even-g2-online-rx`.

### F2. Effect on the LoFi $1,000 cap (unscored; P33(d))

From `rxopt-lofi-budget-effect`. The BOM sums to $952.44 (14 lines, summed here) and the §5b worst case is $984.27.
The G2 line's worst price equals its list price, so the surcharge adds unchanged.

| Kit with | List | Worst case | Over $1,000 (list / worst) |
|---|---|---|---|
| plano G2 (today) | $952.44 | $984.27 | headroom $47.56 / $15.73 |
| Essential Slim 1.60 (+$159) | **$1,111.44** | **$1,143.27** | $111.44 / $143.27 |
| Enhanced Slim 1.67 (+$229; Even's recommendation for −6.00 and +4.00) | $1,181.44 | $1,213.27 | $181.44 / $213.27 |
| Superior Slim 1.74 (+$349) | $1,301.44 | $1,333.27 | $301.44 / $333.27 |

This confirms the critique's $984.27 + $159 = $1,143.27 (worst) and P33's $952.44 + $159 = $1,111.44 (list).

Two cases:
- **The owner's kit G2 is ordered with Rx.** Add the surcharge. The kit also loses the 14-day return that M27 relies on
  (`data/g2-display-path.yaml#g2path-g2a-purchase-terms` notes).
- **A pilot adds a spectacle wearer.** Each Rx participant needs a whole Rx G2 at $758-948 plus $15 shipping. The unit
  is custom to one prescription and PD and is not shareable.

Contact lenses cost the kit nothing; they are the wearer's own. No G2 Rx route fits under $1,000.

### F3. Routes per P33(b) corner

The corners are A −6.00 DS / −1.50 DC; B +4.00 / −1.50; C plano / +2.50 add; D −6.00 / +2.50 add; E +4.00 / +2.50 add.
All five are ASSUMED in P33. "Usable" means reading the reference label at 40-45 cm and the cue in one session.

**LoFi** (G2 A under the OG110AF). Expected results are derived from F1 and F5 below, or ASSUMED where stated.

| Corner | Route | Display (2 m) | Label at 0.40-0.45 m | Per-wearer cost | Terms, sharing | Test |
|---|---|---|---|---|---|---|
| A | Rx G2, Enhanced Slim (or contact lenses + plano G2) | corrected (vendor claim; CYL limit unpublished, `ASSUMED` accepted) | yes if accommodation ≥ 2.5 D (Hofstetter mean to about age 53, derived from `data/display-human-factors.yaml#hofstetter-accommodation-amplitude`) | +$229 on the kit unit, or $828 + $15 for a second unit; contact lenses $0 to the kit | Rx: 24 h cancel, no return, 2-3 weeks, one wearer. Plano: 14-day return, shared | M12-style try-on of the Rx G2 under the OG110AF, then label and cue read |
| B | as A | as A | as A | as A | as A | as A |
| C | **not served online.** Plano G2 + multifocal or monovision contact lenses, or a progressive G2 at a partner | plano: needs about 0.5 D of accommodation, borderline for a wearer with none (0.5 D vs ±0.3 D depth of focus, `ASSUMED` legible until tried) | **no** without near correction; readers cannot be stacked with the G2 (`ASSUMED`) | progressive: unpublished (`ASSUMED`) | unknown for partner orders | — |
| D | Rx G2 distance-only + near via contact lenses, or a progressive G2 | corrected | **no** with distance-only Rx | +$229 / $828, or unpublished | as A | — |
| E | as D | as D | as D | as D | as D | — |

**HiFi** (eye-side lens of the push-pull pair; `rxopt-hifi-eye-side-lens-route`, derived):
- Rule: eye-side power = wearer Rx − 2.00 D (+ add if wanted). The +2.00 world lens is unchanged.
- The lens is already per user for PD centration (designs/hifi/design.md §7), so the per-wearer cost is the pair:
  $127, UNVERIFIED, plus unpublished high-index or cylinder upcharges.

| Corner | Eye-side lens | Inside FM-1's ±5.0 D test lenses? | Cue and label |
|---|---|---|---|
| A | −8.00 DS / −1.50 DC | **no** | both at about 0.44-0.45 m; needs normal accommodation (~2.2 D) |
| B | +2.00 DS / −1.50 DC | yes | as A |
| C | +0.50 DS (add merged) | yes | both in focus: the add cancels, so they stay 0.11 D apart (2.333 − 2.222 D; −0.22 D if the engine image is at infinity, UNVERIFIED). The far world is blurred by the add (2.50 D): bench only |
| D | −5.50 DS (add merged) | **no** | as C |
| E | +4.50 DS (add merged) | yes | as C |

Other HiFi routes:
- Contact lenses with the standard −2.00 pair work for any corner.
- Own spectacles under the goggle are **not served**: the eye-side lens at ~15 mm and the waveguide at 22 mm leave no
  room (`ASSUMED` until FM-1).
- Moving a high-power lens from a typical 12 mm vertex (`ASSUMED`) to 15 mm changes the power needed by F/(1 + 0.003 F)
  − F: −0.20 D at −8.00 (derived).
- Lensabl's Rx limits and return terms are not published (lensabl.com refused). An extract recommends high index above
  ±4.00 (E).
- Lead time is about 10 days (UNVERIFIED, design.md order sheet).

### F4. Z87.1 routes for spectacle wearers (context)

| Route | Rule or product | Fit with display glasses | Mark |
|---|---|---|---|
| Protector over own spectacles | Z87.1-2003 §6.2.4.2 / 2020 K.6: protection that "incorporates the prescription ... or that can be worn over prescription lenses without disrupting either" (`data/eye-protection-integration.yaml#eyepro-ansi-isea-z87-1-2020-text.rx_over_eyewear_rule`) | LoFi: the plano G2 already takes the spectacle plane. The four OTG protector records are fit-unknown over the G2 (0 of 28 cells decided, `#eyepro-fit-matrix`) | R (repo) |
| Rx lens carrier behind a plano goggle lens | Z87.1-2020 §5.3.3: the carrier carries the maker's mark only. 3M GG500-PI insert $12.45; Pyramex V2G Plus insert about $10-12; PMXTREME insert −3.0 to +3.0 D | sits where the G2 or the HiFi eye-side lens sits: `ASSUMED` mutually exclusive with display glasses | standard R (scout); prices E |
| Reader goggle | Z87.1-2020 defines "reader" and marks it Z87 / Z87+. Pyramex V2G Readers +1.5 / +2.0 / +2.5 D at $9.64-15.00; edition `CONFLICT` 2003 / 2010; D3 not stated | a +2.5 D segment in front of a 2 m image gives +2.0 D vergence, which no eye can focus (derived). Only useful if the display sits above the segment | E |
| Rx G2 under OTG | an Rx G2 has no impact rating, so it still needs the OTG protector over it | same fit question (M12) | R |

### F5. Near demand and who needs near correction

| Fact | Value | Source | Mark |
|---|---|---|---|
| Near demand 1/d | 3.33 D at 0.30 m; 2.50 at 0.40; 2.22 at 0.45; 1.67 at 0.60; 1.97-1.31 at 20-30 in | derived | — |
| Mean amplitude (Hofstetter, 18.5 − 0.30 × age) | 5.0 D at 45, 3.5 at 50, 2.0 at 55, 0.5 at 60 | `data/display-human-factors.yaml#hofstetter-accommodation-amplitude` | R (repo) |
| Reserve kept when prescribing an add | theory one third; practice 62.01% under 50 and 90.93% over 50. `CONFLICT` with the repo's recalled "half" rule | [13] | R |
| Mean reader power by age (Kenya, n = 31,474) | 1.50 (40-44), 1.83, 2.19, **2.51 (55-59)**, **2.81 (60-64)**, 2.90 (65-69). Most common +2.00 / +2.50 / +3.00. Test distance not stated | [9] Table 4 | R |
| US adults 50+, NHANES 1999-2008 | 78.7% wore near correction at the exam, 8.8% reported use but did not wear it, 12.5% none. So 87.5% report near-correction use (derived). Comfortable reading distance mean 16.6 in (42 cm) | [10] | R |
| Correctable near impairment at 40 cm, 7-site cohort including Los Angeles | rises from 40 to "approximately 80% by 55 years of age at most sites". In Los Angeles, 95.9% of those needing near correction wore spectacles | [11] | R |
| US presbyopia, adults 45+ | 83.0-88.9% (a review citing primaries) | [12] | R, `UNVERIFIED` (secondary) |
| US adults wearing contact lenses (2014) | 16.7%. Derived by age: 19.9% (40-49), 12.6% (50-59), 7.3% (60-69). Whether Table 1 is weighted is not stated | [14] | R; per-age `UNVERIFIED` |
| Aircraft inspectors | "a substantial percentage of time" at 20-30 in; NDI/NDT workforce average age 45; near standards Jaeger #1/#2 at ≥ 12 in | [15] | R |
| Workforce ages | aircraft mechanics 39.6; clinical lab techs 40.4 (men) and 42.3 (women); certificated mechanics 54 (another population) | Data USA / NBC extracts | E |
| Eye-to-task distance, pipetting and torque | not published (one search). Repo bench 300-500 mm and cabinet 400-600 mm are `ASSUMED` | `data/wetlab-domain.yaml#derived-wetlab-environment` | — |

### F6. Refractive-error shares and candidate corner bounds for P33(b)

**Vitale 2008, NHANES 1999-2004** [8], `rxopt-vitale-2008-nhanes-refraction`. Method: non-cycloplegic autorefraction,
each person classed by the eye with the larger |SphEq|.

| Ages | SphEq ≤ −1.0 D | ≤ −5.0 D | ≥ +3.0 D | cyl ≥ 1.0 D | any |
|---|---|---|---|---|---|
| 20-39 | 36.2% | 7.4% | 1.0% | 23.1% | 46.3% |
| 40-59 | 37.6% | 7.8% | 2.4% | 27.6% | 50.6% |
| 60+ | 20.5% | 3.1% | 10.0% | 50.1% | 62.7% |
| 20+, age-standardised | 33.1% | 6.5% | 3.6% | 36.2% | — |

Candidate bounds (`rxopt-p33-candidate-corners`, derived):
- **SphEq window (−5.0, +3.0) D.** Covers 89.8% of US adults 40-59 and 91.6% of 20-39 with both eyes inside. The two
  outside groups are exclusive, so the shares add.
- **Cylinder below 1.0 D.** Covers 72.4% at 40-59.
- **Joint coverage.** At least 62.2% at 40-59 (union bound; no independence assumed).
- **P33's corners** (SphEq −6.75 and +3.25, cylinder 1.50) enclose this window, so they cover at least these shares.
  Vitale publishes no finer cut, so how much more is unknown.
- **Add.** +2.50 (= 1/0.40 m) equals the 55-59 mean (2.51 D). +3.00 covers the 60-64 mean (2.81 D) and the 65-69 mean
  (2.90 D), and is one of the three most common powers. A full presbyope at 0.30 m needs 3.33 D (geometry; the
  distance is `ASSUMED`).

Two candidate sets:
1. **Keep P33** (A −6.00/−1.50, B +4.00/−1.50, add +2.50), stated as "≥ 89.8% on SphEq, ≥ 72.4% on cylinder, ≥ 62.2%
   jointly at 40-59, add = the 55-59 mean".
2. **Exact at the published cuts:** SphEq −5.00 and +3.00 with 1.00 DC (for example −4.50 / −1.00 and +3.50 / −1.00),
   add +3.00.

Neither population is a workforce sample. P33(b) prefers the pilot site's own staff refractions.

### F7. What the current pilot rule excludes (`rxopt-pilot-excluded-share`)

The rule is at `research/pilot-protocol.md:112`: "adequate near vision at 30-50 cm without spectacles (contact lenses
allowed)".

- **Presbyopes.** At 50-59, at least about **67%** are excluded: about 80% need near correction by 55 [11], minus at
  most 12.6% contact-lens wearers [14], counting every contact-lens wearer as passing. This is `ASSUMED` to transfer to
  the workforce: the inputs are a multi-site cohort and a US panel. NHANES puts near-correction use at 87.5% of adults
  50+ [10]. The 40-49 share is unknown.
- **Uncorrected myopes are admitted wrongly.** A myope without contact lenses reads near uncorrected and passes the
  rule, but the G2 needs "adequate distance vision to see the display" at 2 m [1]. Myopia ≤ −1.0 D is 37.6% at 40-59
  [8], an upper bound: a −1 D myope may still read large cue text (0.5 D blur, `ASSUMED` until tried).
- **The target workforce is middle-aged.** The NDI/NDT average age is 45 [15]. The exclusion therefore lands on the
  experienced staff whose errors the pilot measures, which is a selection bias in every pilot-derived row (P33(e)).

## Proposed pilot inclusion rule (replaces "without spectacles"; for the owner of research/pilot-protocol.md)

> **Eligibility (vision).** A participant is eligible if, wearing the arm's complete as-worn stack, they read in one
> screening session both (i) the reference label (`label_char_mm` at `label_distance_mm`) and (ii) the smallest cue
> text on the display (P33(b) "usable").
>
> - The stack is the tier's display unit, the rated protector, and the correction route assigned to the participant:
>   none, their own contact lenses, or a per-wearer item from `data/rx-options.yaml` that the user has funded under
>   B-53.
> - Screening records the age band, the distance Rx class at the Vitale cuts (SphEq ≤ −5.0, ≤ −1.0, ≥ +3.0 D;
>   cylinder ≥ 1.0 D), any near-correction use, the route and the result.
> - Spectacle wearers with no funded route are excluded and counted.
> - Every pilot-derived row reports the excluded share by age band as a selection bias.
> - For LoFi, the display test is the binding one: the G2 needs distance vision at 2 m, so an uncorrected myope who
>   reads near still fails.

This keeps the current "contact lenses allowed" route and adds the funded routes. It turns an untracked exclusion
into a counted one.

## Implications

### LoFi (≤ $1k)
- **Myopes and hyperopes without an add (corners A, B)** are served by an Rx G2: +$159 to +$349 on the kit, or a whole
  $758-948 unit per extra wearer. The order is non-returnable after 24 h and takes 2-3 weeks. Every such route breaks
  $1,000 ($1,111.44 list / $1,143.27 worst at the cheapest tier). Contact lenses remain the $0 route.
- **Presbyopes (corners C-E) have no priced route.** Online lenses never carry an add. A progressive G2 needs a partner
  quote. Readers cannot be stacked with the G2. Multifocal or monovision contact lenses are the only route available
  today.
- **Order sequence.** Buy or rent the plano G2 for M27 first, so the 14-day return holds. Move to Rx (a second unit, or
  the reglaze at an unknown fee) only after M27 passes.
- **Fit.** An Rx G2 still goes under the OG110AF, with the same unknown fit (M12).

### HiFi (≤ $10k)
- Every corner can be served by changing the per-user eye-side lens (about $127 a pair, UNVERIFIED, plus unpublished
  upcharges). Merging the add keeps the cue and the work co-focal at the bench, at the cost of a blurred far world.
- Corners A and D need eye-side lenses (−8.00, −5.50) outside FM-1's ±5.0 D test lenses. designer-hifi states whether
  that is a departure (P33(c)).
- Own spectacles cannot go under the head unit. Contact lenses with the standard pair are the alternative.

## User decisions (for B-53; the integrator files them)

1. **Budget.** Does R-BUD-1 count per-wearer vision correction (LoFi $1,111.44 list, $1,143.27 worst at the cheapest
   tier; $1,181.44 / $1,213.27 at the 1.67 tier Even recommends for −6 / +4), or is it reported unscored (P33(d))?
2. **Pilot routes.** Should the pilot admit spectacle wearers, and by which route? Options:
   - (a) contact lenses only (no kit cost; most non-lens-wearing presbyopes stay excluded);
   - (b) also a per-participant Rx G2 for distance-only wearers ($758-948 each, non-returnable);
   - (c) also a progressive G2 from a partner optician, after a quote.
3. **Owner's own correction.** If the owner needs an Rx: keep the plano or rented G2 for M27 and order the Rx after it?
4. **Questions to send.**
   - To Even support: CYL and prism limits; reglaze fee and turnaround; whether a wrong-power lens is remade; whether
     the lead time is 2-3 weeks or 10-15 business days; which progressive zone the display is seen through; which side
     of the waveguide the Rx lens sits on.
   - To Alexander Daas Opticians: a progressive G2 quote, lead time and return terms.
5. **Hosts.** Whether to allow `support.evenrealities.com` (to read the full Return and Warranty Policy) and
   `www.lensabl.com` (Rx limits, upcharges, returns). Both are refused today; allowing them is a P24 user decision.

## Open questions

1. Even G2 CYL and prism limits and minimum fitting height. Not published; ask Even support.
2. Reglaze or lens-replacement fee and turnaround for converting a plano G2. Not published.
3. Progressive G2 price, lead time and return terms at a US partner (Alexander Daas, SF or NY). Which zone shows the
   display?
4. Is a wrong-power Rx lens remade under warranty? Only a refused-host extract and one complaint exist.
5. Rx lead time: the variant estimate (2-3 weeks) against the schema.org handling time (10-15 business days).
6. Optical stack: "bonded unit" against "waveguide behind the prescription lens". Does the display light pass through
   the Rx lens at high powers? Test: an Rx G2 at −6 D reading cue text at screening.
7. Does a plano or Rx G2 fit under the OG110AF, Uvex Stealth OTG, SecureFit 3700 or 3M 334? (M12; all 28 cells
   unknown.)
8. Lensabl Rx limits and price for −8.00 / −1.50 polycarbonate at CT ≥ 2.0 mm, and its return terms (lensabl.com
   refused).
9. Measured eye-to-task distance for pipetting (bench and cabinet) and for reading a torque-wrench scale. Measure with
   a tape or head-camera depth in the pilot.
10. The share of US workers aged 40-49 who need near correction, and the share of presbyopes who use multifocal or
    monovision contact lenses. Neither was found; the site's screening counts would replace both.
11. Is the 2 m G2 cue legible for a −1.00 D uncorrected myope (0.5 D blur) and for a 60+ emmetrope with no
    accommodation left (0.5 D)? Test at screening.
12. Hosts that returned 000 or were refused for scouts but are not on `cycle/refused_hosts.txt`:
    even-support-com.zendesk.com, 9to5google.com, www.complaintsboard.com, www.bls.gov, www.pyramexsafety.com,
    rx-safety.com, datausa.io, www.norc.org and data.cdc.gov. Probe them under P24.

## Sources

1. https://www.evenrealities.com/products/g2-a — variant data, schema.org Offers, lens text, policies (R 2026-12-05)
2. https://www.evenrealities.com/products/g2-b (R 2026-12-05)
3. https://www.evenrealities.com/prescription-smart-glasses (R 2026-12-05)
4. https://www.evenrealities.com/smart-glasses — FAQ (R 2026-12-05)
5. https://www.evenrealities.com/blogs/buyers-guide/prescription-smart-glasses-even-g2-optical-barrier — May 29, 2026
   (R 2026-12-05)
6. https://www.evenrealities.com/retail (R 2026-12-05)
7. https://www.evenrealities.com/blogs/buyers-guide/prescription-glasses-cost — Aug 31, 2025 (R 2026-12-05)
8. Vitale S et al. Arch Ophthalmol 2008;126:1111-9. https://pmc.ncbi.nlm.nih.gov/articles/PMC2772054/ and
   https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=18695106
   (R 2026-12-05)
9. Katibeh M et al. Eye 2024;38:2150-2155. https://pmc.ncbi.nlm.nih.gov/articles/PMC11269744/ (R 2026-12-05)
10. Zebardast N et al. Am J Ophthalmol 2017;174:134-144. https://pmc.ncbi.nlm.nih.gov/articles/PMC5253305/
    (R 2026-12-05)
11. He M et al. Ophthalmology 2014;121:417-422. https://pmc.ncbi.nlm.nih.gov/articles/PMC6029939/ (R 2026-12-05)
12. Berdahl J et al. Clin Ophthalmol 2020;14:3439-3450. https://pmc.ncbi.nlm.nih.gov/articles/PMC7588278/
    (R 2026-12-05; secondary for the US figures)
13. Deepu S et al. Indian J Ophthalmol 2021;69:1702-1706. https://pmc.ncbi.nlm.nih.gov/articles/PMC8374824/
    (R 2026-12-05)
14. CDC, MMWR 2015;64(32). https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6432a2.htm (R 2026-12-05)
15. Nakagawara, Montgomery, Good. DOT/FAA/AM-05/21 (2005).
    https://www.faa.gov/sites/faa.gov/files/data_research/research/med_humanfacs/oamtechreports/0521.pdf (R 2026-12-05)
16. ANSI/ISEA Z87.1-2020. https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf (§5.3.3, Table 3,
    definitions; read by scout 2 on 2026-12-05)
17. Search extracts only, `UNVERIFIED`; each host is refused or not allowed:
    - https://support.evenrealities.com/hc/en-us/articles/13558573961999 (Return Policy)
    - https://mixed-news.com/en/?p=34842
    - https://www.complaintsboard.com/even-realities-even-g2-prescription-smart-glasses-order-24479712011-c2014125
    - https://www.zoro.com/3m-prescription-inserts-plastic-clear-works-with-500-gg500-pi/i/G3881020/
    - https://www.fishersci.com/shop/products/v2g-plus-rx-insert/19155501
    - https://arbill.com/product/pyramex-gb1810str25
    - https://www.levitt-safety.com/Product/3886287
    - https://datausa.io/profile/soc/493011 and https://datausa.io/profile/soc/292010
    - https://www.wareable.com/wearable-tech/even-realities-g2-r1-review
    - https://9to5google.com/2026/02/19/review-even-realities-g2-smart-glasses/
    - the Lensabl lens page extract (search, 2026-12-05)
