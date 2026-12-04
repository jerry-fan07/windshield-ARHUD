# Cycle 2 item g2-display-path: De-risk the LoFi display path before the $599 purchase: G2 enterprise enablement (M27), Even Hub cloud path, a Linux BLE host, and sourced fallback glasses

## Summary

The fixer checked every refuted claim and every problem from the three red-team lenses (sources, engineering, integrity) against the primary pages and code on 2026-12-04. Nearly all held and were applied to the two owned files. The verdict on kill fact (a) stays **narrowed**. The main corrections:

- **Returns.** The 14-day return has conditions (like-new, restocking fee or reduced refund if used, shipping not refunded), so the purchase is only partly de-risked.
- **Rental.** A $49-a-month G2 A rental exists (contiguous US, administered by Whim).
- **Gateway queue.** The recommended Pi gateway queues text for 0-100 ms at its default setting, which takes the 4a paper sum to 583 ms mean and 633 ms worst.
- **M1 pass lines.** Photon M1 pass lines are now 250 and 260 ms; 233 and 243 ms are kept as the conservative variant.
- **even-g2-js.** Its 62.5 ms figure is a timer cap, not an ack period.
- **Ranking.** Frame and Halo swap ranks, and Frame is probably not sold new.
- **Baselines.** Every baseline moves to LoFi rev 1.1 (132.2 g, $949.07, Pi 5 2 GB).
- **Fallback contrast.** Fallback contrast and T now include the OG110AF protector, as the G2 row does. Three candidates compute all five R-DSP rows, using an ASSUMED T.

## Files

- `research/g2-display-path.md` (rewritten in full; owned)
- `data/g2-display-path.yaml` (43 patched blocks, 1 new record `g2path-g2a-rental`; 19 records; owned)
- `cycles/c002/g2-display-path.md` (this report)

No design, side-lane (`data/cots-display-glasses.yaml`, `research/cots-display-glasses.md`) or `research/INDEX.md` file was touched.

Note: an orchestrator WIP commit (6586481, 23:18) already holds the patched YAML and the pre-fix note. The note's rewrite shows as a working-tree change.

## Claims

Lens columns: S = sources, E = engineering, I = integrity. C = confirmed, R = refuted, U = unverifiable.

| # | Claim | Source | S | E | I | Fixer verdict and fix |
|---|---|---|---|---|---|---|
| 1 | Enterprise SDK is alpha by application; Enterprise-enabled firmware is a post-approval item; firmware must have the enterprise service | flutter_enterprise_sdk README | C | C | C | Confirmed; no change |
| 2 | Enterprise route is GATT …8450, not 5450; "No old-service fallback" | enterprise-android-sdk.md, enterprise-ios-sdk.md | C | C | C | Confirmed; no change |
| 3 | SDK OTA needs READY, so `startOta` cannot install the first image; design.md step 6 assumes a ruled-out route | Android guide G2 OTA; designs/lofi/design.md (now lines 384-385) | C | C | C | Confirmed; no change (designer follow-up) |
| 4 | Licence is a per-SN proof (14 ASCII bytes) checked on the glasses; 3 free licences; production price unpublished | Android guide; Even blog | C (wording) | C | C | Confirmed. F1 licence row reworded: the 14 bytes are the SN; the proof is a signature |
| 5 | The only published real-device READY was one lab-serial unit on beta.14; dual-temple OTA pending | VALIDATION.md | R ("only" too strong; iOS 37 heartbeat ACKs on beta.9) | C | C (lab = inference) | **Refuted in part (re-read).** `real_device_ready_evidence` and the F1 row now say "the LAB in the serial suggests a lab unit; the page does not say". They add the beta.9 iOS heartbeat record and the pending Android acceptance on official firmware |
| 6 | Android SDK beta.15 on Maven Central conflicts with README beta.14 / release.json pending | maven-metadata.xml | C (Flutter README also pins beta.15) | C | C | Confirmed. Tag CONFLICT → null; src notes that only the enterprise_sdk README and release.json lag |
| 7 | Non-prescription G2 A returnable within 14 days; Rx cancel 24 h; 1-year warranty | /products/g2-a | C (omits conditions) | C (omits conditions) | C (omits conditions) | Confirmed but incomplete. **Fixed:** conditions added from the page's schema.org policy (re-read): `return_condition`, `used_unit_refund`, `restocking_fee_usd` (ASSUMED), `shipping_refunded` false, `return_shipping_paid_by_buyer`, `return_authorization`, and `handling_time_business_days` [10, 15]. Summary changed to "only partly de-risked" |
| 8 | Even app is in the Hub runtime path; vendor cloud unknown; FAQs conflict | even_hub_sdk 0.0.16 README; /ai-glasses | C | C | C | Confirmed; no change |
| 9 | Hub `textContainerUpgrade` about 83 ms, call to reply | even-g2-notes performance.md | C | C | C | Confirmed; no change |
| 10 | men-g2-ble-gateway MIT, no cloud, stock firmware, POST /api/display fast text | gateway README, LICENSE | C (queue default noted) | C (queue adds 0-100 ms) | C | Confirmed. **Queue fixed (client.py re-read):** `_display_fast_text` only enqueues, and `_text_queue_loop` sleeps `text_queue_interval_ms` (100) before each send. New spec `text_queue_wait_max_ms` 100 and notes |
| 11 | even-g2-rs drives G2 over Linux BlueZ (MIT OR Apache-2.0) | even-g2-rs README, Cargo.toml | C | C | C | Confirmed; no change |
| 12 | even-g2-js on 2.4.0.24, about 16 fps, an ack-paced period of 62.5 ms | even-g2-js README | R | R | C | **Refuted (g2.js re-read).** Effects use `fps: Math.min(16, …)` and `setTimeout(tick, 1000 / effect.fps)`. `text_update_period_ms` became `text_ack_roundtrip_max_ms` (a ≤ 62.5 ms bound, only if 16 fps is reached); F2 row 4a reworded |
| 13 | 176 ms is a stock 2.2.2 image-ack median; ack precedes present (lower bound) | damage-wm CLAIMS.md | C (2.2.6.10 note) | C | C (add qualifier) | Confirmed. `ack_precedes_present` src now says the finding is from 2.2.6.10 and assumed for 2.2.2 |
| 14 | Fast path 543 ms; display budget 233/243 ms; sums 533/450/419 ms | params.yaml latency.fast; requirements R-AI-1 | C (caveats) | R (photon double count; gateway queue) | C (419.5; conservative) | **Refuted in part.** Arithmetic is right; 419 → 419.5. Added `photon_budget_with_relay_ms` 250 and `photon_budget_pi_host_ms` 260 as the M1 photon pass lines, keeping 233/243 as the conservative variant. Added `fast_path_pi_gateway_default_mean_ms` 583 and `…_max_ms` 633. Relay is now marked derived (rev 1.1) |
| 15 | Mentra BT SDK on Android/iOS/macOS/RN, no Linux; PostHog analytics on by default with the serial | starter-kit README; api-reference.md | C (omits Mentra-Live-only docs, update check) | C | C | Confirmed but incomplete. **Fixed (re-read):** new specs `bt_sdk_g2_documented` (CONFLICT) and `bt_sdk_update_check`; row 4c now reads "partly met at best" |
| 16 | R-DSP-3 needs L ≥ 125·T, R-DSP-4 L ≥ 1200·T | calc/metrics.py; requirements.yaml | C | C | C | Confirmed. New spec `t_glasses_min_for_r_dsp_5_with_protector` 0.667; notes give the protector convention |
| 17 | Halo 256 px: 18.0 ppd at 20°, 25 ppd needs ≤ 14.4°, cannot pass both | Halo hardware.md | C | C | C | Confirmed; ranked 2 now (see ranking) |
| 18 | Frame 20°, 640x400 → 37.6 ppd; only open-API Linux fallback passing R-DSP-1/2 | cots record; docs.brilliant.xyz; PyPI | C (stock doubtful) | C ("only" holds for text API) | C (qualify "only") | Confirmed. Changed "only open-API" to "only BLE text-API" and noted that XREAL passes R-DSP-1/2 as a video display. New spec `new_stock` "probably not sold new" (2 fixer searches, UNVERIFIED). `bom_delta_usd` tag → UNVERIFIED |
| 19 | ENGO 3: 304x256 BLE GATT API, cannot pass R-DSP-1/2; category-2 lens fails R-DSP-5 | ActiveLook API doc; display-human-factors record | C | C | C (carry UNVERIFIED) | Confirmed. `luminance_eye_nits` renamed `luminance_claim_nits` (at eye or panel unknown), and the cr srcs now start "if at the eye". Visible area about 268x250 added from the re-read Pranen README; "platform figure, UNVERIFIED" carried into the note |
| 20 | Z100 26.4 ppd at 30°; Android 12+ with Vuzix Connect, proprietary; URL 301s | Vuzix SDK README; curl | C | C | C | Confirmed. Contrast and T now computed with an ASSUMED waveguide-class T (see acceptance 3) |
| 21 | XREAL 1S passes R-DSP-1-4, fails R-DSP-5, head mass 190.4 g | cots xreal-1s; calc | C (stale baseline) | C (no protector factor; cable) | C (cycle-start baseline) | Confirmed; recomputed with the protector: T 0.225, cr 13.4 / 1.39. Head mass 178.2 g on rev 1.1, cable not counted. `pi5_video_out` sourced (Pi docs re-read); `bom_delta_usd` tag → ASSUMED (unpriced adapter) |
| 22 | G2 A computes 23.3 ppd < 25 | eval/scorecard.md; calc | C | C | C | Confirmed; no change |
| 23 | (reviewer) Rokid total $1,088.57 | rev 1 BOM | — | R (stale: $1,049.07) | — | Fixed to $1,049.07 (rev 1.1 BOM recomputed as $949.07 from bom.csv) |
| 24 | (reviewer) Everysight "needs ≥ 550 px" | derived | — | R (bound reversed) | R | Fixed: `res_h_needed_for_25_ppd_max` 550; 442 px at 4:3, 481 px at 16:9 (recomputed) |
| 25 | (reviewer) Halo rank 1, Frame rank 2 | note F3 | — | R | R | Fixed: Frame 1, Halo 2; the tie-break rule is now stated |
| 26 | (reviewer) "Pi 5 on-board BLE already in BOM (rpi-5-4gb)" | lofi-parts record | — | U | (stale) | Fixed: new spec `pi5_onboard_radio` (sbc-models.adoc re-read: "Bluetooth 5.0 and Bluetooth Low Energy (BLE)"); cites the bom.csv Pi 5 2 GB line |
| 27 | (reviewer) "only the excluded Rokid publishes vendor luminance" | note F3 | — | — | R | Fixed: XREAL 1S 700 nits (www.xreal.com/us/1s) is vendor-published |
| 28 | (reviewer) UUID map "lists 5401, 5402, 5450, 6402 only" | i-soxi ble-uuids.md | — | — | R | Fixed (re-read): the map also has 0000 and notify handle 0x0884 (UUID "?") |
| 29 | (reviewer) Summary "almost certainly cannot" | note | — | — | U | Fixed: "probably cannot"; no source shows a retail unit's services |
| 30 | (reviewer) Vendor blog runtime and OTA quotes | Even blog | — | C | — | Confirmed |

## Rule changes

none

## Fixes made

**Return terms and rental (B-53)**

- `g2path-g2a-purchase-terms` gains seven specs from the /products/g2-a schema.org `hasMerchantReturnPolicy` and `shippingDetails` (curl re-read):
  - return condition;
  - used-unit refund (restocking fee or reduced refund);
  - restocking fee amount (ASSUMED);
  - shipping not refunded;
  - return postage paid by the buyer;
  - return authorization;
  - handling time of 10-15 business days.
- Holiday-extension src reworded. Notes say a used unit may draw a deduction and a flash may count as use.
- New record `g2path-g2a-rental`, from /products/g2-a-rent (re-read): $49 a month, cancel and return anytime, new or like new, contiguous US only, non-prescription only. Whim administers it, and Even's after-sales policies do not apply. Whim's terms and whether a rental can be enterprise-enabled are ASSUMED.
- New spec `enterprise_purchase_channel` from /enterprise-purchase (re-read).
- Note changes:
  - Summary: "only partly de-risked"; rental mentioned.
  - F1 returns row expanded; new rows for the rental and the enterprise purchase channel.
  - Row 4d BOM delta now nets shipping and any deduction.
  - F4 question 2 extended (refund after use or flash, restocking fee); new questions 8 (enterprise purchase) and 9 (rental).
  - F5 step 1: rent first where possible; no firmware flash on a bought unit before Even confirms returnability; keep the box.

**Latency (R-AI-1, B-11)**

- `g2path-men-g2-ble-gateway`: new spec `text_queue_wait_max_ms` 100, sourced to client.py (`_text_queue_loop`, `_display_fast_text`, `queued: True`). The `text_queue_interval_ms` src now also cites client.py. Notes give the fix and the M1 protocol.
- `g2path-even-g2-js`: `text_update_period_ms` renamed `text_ack_roundtrip_max_ms`, with a src citing the 16 fps cap in g2.js. The `_R_` temple note was added.
- `g2path-lofi-fast-latency-by-branch`:
  - new specs: `photon_budget_with_relay_ms` 250, `photon_budget_pi_host_ms` 260, `fast_path_pi_gateway_default_mean_ms` 583 and `fast_path_pi_gateway_default_max_ms` 633;
  - `fast_path_pi_host_proxy_ms` 419 → 419.5;
  - srcs for the 233/243 budgets say `display_frame` is kept separate;
  - `fast_path_today_ms` src says the relay is derived in rev 1.1;
  - notes rewritten.
- Note changes:
  - F2 common bullets give the 250/260 photon pass lines and the 233/243 variant.
  - Row 4a gives the latency cell, the 533/583/633/419.5 sums and the Pi citation.
  - New tree note on the gateway queue.
  - F5 step 3: M1 median ≤ 260 ms timestamped at the POST call, with the queue at its minimum and at the default, on a worn unit or with wear detection off. Step 4: ≤ 250 ms.
  - Implications R-AI-1 now names the gateway exception.
- `g2path-damage-wm-g2-latency`: new spec `refresh_gate_drops_refresh` (CLAIMS.md row, UNVERIFIED conditions). The `ack_precedes_present` src gets the 2.2.6.10 qualifier.

**Linux host evidence**

- `linux_bluez_host` v/src:
  - eveng2-g2 depends on bleak only (pyproject re-read);
  - the damage-wm never-bonded BlueZ host authenticated against a stock 2.2.2.20 pair on hardware (CLAIMS.md line 356 re-read);
  - text display on stock firmware from Linux remains unpublished.
- New spec `pi5_onboard_radio`.
- `current_consumer_firmware` src now has the full 9to5google URL (fixer search).
- F2 row 4a and F5 "settled" list updated.

**Enterprise enablement evidence**

- `stock_firmware_lists_enterprise_service` v corrected (0000, 0x0884).
- `real_device_ready_evidence` reworded.
- `android_sdk_latest` tag CONFLICT → null.
- `retail_unit_enabled_out_of_box` src now points to "M27 step 2 (F5)" and "F4".
- F1 licence row reworded. Summary: "probably cannot".

**MentraOS**

- New specs `bt_sdk_g2_documented` (CONFLICT) and `bt_sdk_update_check` (overview.md and api-reference.md re-read). Row 4c updated.

**Even Hub**

- Notes no longer claim a "no-vendor-app half" of kill fact (a), which reads "Text path with no vendor cloud".

**Fallback glasses (acceptance 3)**

- **Baselines.**
  - The data header and F3 now use LoFi rev 1.1: 132.2 g head sum, $949.07 BOM (recomputed from the working-tree params and bom.csv), with the rev 1 figures noted.
  - Every `head_mass_lofi_g` was recomputed and tagged ASSUMED, because the head sum holds ASSUMED leaves: Halo 136.2, Frame 135.2, ENGO 135.2, Z100 131.2, XREAL 178.2, Everysight 139.2, Rokid 145.2.
  - R-WER-1 (≤ 130 g) is marked failed for every candidate and for the G2.
- **Protector convention.**
  - T is the glasses' T × 0.90 (OG110AF), as `designs/lofi/params.yaml` does for the G2, so R-DSP-5 needs the glasses' T ≥ 0.667.
  - Contrast lower bounds were recomputed: ENGO ≥ 14.3/1.42; Everysight ≥ 5.44/1.14; XREAL 13.4/1.39 at T 0.225.
- **Z100 and Rokid.**
  - New ASSUMED T range 0.80-0.98. The ends are cited to `data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna.transmittance` and `data/cots-display-glasses.yaml#even-realities-g2.transmittance`.
  - With the protector, T is 0.72-0.88, which passes R-DSP-5.
  - Contrast at the worst end: Z100 6.44/1.17, Rokid 7.80/1.21.
  - The old no-protector minimum specs were replaced.
- **Ranking.**
  - Frame is rank 1 and Halo rank 2; the tie-break is the display rows.
  - New spec `new_stock` for Frame: probably not sold new.
  - "Only open-API" became "only BLE text-API"; XREAL is noted as a video-display pass on R-DSP-1/2.
  - The luminance sentence was corrected.
- **Everysight bound.** Renamed `res_h_needed_for_25_ppd_max`, and the note text was fixed.
- **ENGO 3.**
  - Key renamed `luminance_claim_nits`; cr srcs made conditional.
  - Visible area about 268 x 250 px added (18.2 ppd at 20°).
  - Platform-figure caveat carried into the note.
- **XREAL 1S.**
  - New specs `pi5_video_out` and `transmittance_with_protector`.
  - `sdk_host` src now starts with ASSUMED, limited to the DP-alt input.
  - `bom_delta_usd` tag → ASSUMED; the cable head share is noted as not counted.
- **Other tags and rules.**
  - Frame `bom_delta_usd` tag → UNVERIFIED.
  - F3 now states the Z87 fit gate (repeat M12; a candidate that cannot be worn under Z87+ is excluded).
  - F3 states acceptance-3 coverage plainly.
- **Rokid** `bom_delta_usd` src → $1,049.07.

**Sources list:** item 31 URL fixed; new items 32-38 (rental, enterprise purchase, g2.js, client.py, Mentra overview, Pi 5 docs, Brilliant stock extracts).

## Rejected review points

- **Integrity lens, even-g2-js "ack-paced period" (confirmed):** overruled. g2.js caps effects at 16 fps with a timer, so the sources and engineering refutations stand. 62.5 ms is a bound on the ack round trip, not a period.
- **Integrity lens, keep 233/243 ms as the M1 lines:** only partly adopted.
  - design.md defines M1 as photon latency from the host call, which contains the refresh wait. So 250/260 ms are the decision lines, which is engineering's fix.
  - 233/243 ms are kept and labelled as the conservative variant for a measure that replaces `ble_display` alone.
- **Integrity lens, rental has "no restocking-fee exposure":** qualified, not adopted as stated.
  - The rental page (re-read) says Whim administers rentals and Even's after-sales policies do not apply.
  - Whim's damage, minimum-term and firmware-modification terms were not readable.
  - The rental is recommended for M27 steps 2-3, which change no firmware. An enterprise flash on a rental needs consent (F4 question 9).
- **Engineering lens, Option A with a single T 0.98 proxy for the Z100 and the Rokid:** modified.
  - A single 0.98 would assert the G2's vendor figure for other products.
  - A cited class range, 0.80 (a sourced waveguide-module figure) to 0.98, is used instead. Contrast is quoted at the worst-case end, and R-DSP-5 passes at both ends.
- **Engineering lens, "set `text_queue_interval_ms` ≤ 20":** no number adopted. The gateway does not document stable lower values. F5 says "lowest stable value" and measures both it and the default.
- **Sources lens, real-device READY "refuted":** partly rejected. The beta.9 iOS record is 37 heartbeat ACKs in the EvenHub section, with no READY statement, tester or firmware given. It is recorded as additional real-device evidence, not as a second READY. "Only" was removed, and the "LAB" reading is marked as an inference.
- **Engineering lens, the physical contrast with the protector (cr = 1 + L/(bg·T_glasses), G2 5.90/1.153):** correct, but outside this item's files, since the convention is the calc's and the design's. It is recorded in `g2path-contrast-thresholds` notes and as a designer follow-up. The F3 rows keep the calc convention so they compare with the G2 row.

## Checks

| Check | Command | Result |
|---|---|---|
| YAML parse | `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" data/g2-display-path.yaml` | parses; 19 records; ids unique across data/ |
| Spec completeness | script: every spec has v (never null) and src; derived srcs that mention ASSUMED are tagged ASSUMED | 0 problems |
| Data references in the item's specs | `calc.sources.check` on every `data/...` src (with value match) | 0 errors (after fixing the XREAL `sdk_host` src to start with ASSUMED) |
| Source lint | `python3 -m calc.sources` | 0 source errors; 635 data records |
| Grades | per-spec `src_form_grade` × tag | zeros only on deliberate ASSUMED unknowns and derived sums with ASSUMED inputs |
| Tests | `python3 -m pytest -q` | **309 passed**. A first run showed 1 transient failure in `assistant/tests/test_sim_honesty.py` (another item's file, edited concurrently); it passed on rerun (22/22) and the full suite then passed |
| Computed values | python recompute | ENGO visible 18.24 ppd; Everysight 442 / 481 px; Z100 6.442/1.170 (7.667/1.208); Rokid 7.803/1.213 (9.333/1.260); XREAL 13.444/1.389; ENGO 14.333/1.417; Everysight 5.444/1.139; T_glasses min 0.667; BOM $949.07; head 132.2 g; fast 543 ms |
| Summary length | word count | 136 words (limit 150) |
| Private sim/score check | `ARGLASSES_OUT=$(mktemp -d) … eval.score` | **not run**: this item changes no design and no sim model (no score effect expected) |
| File ownership | `git status` | only the two owned files plus this report; designs/, the side lane and INDEX untouched by this item |
| Search budget | fixer limit 4 | 2 used (9to5google URL; Brilliant Frame stock) |

## Issues left

1. **Acceptance 3 rests on ASSUMED T.** XREAL 1S, Z100 and Rokid compute all five R-DSP rows, but every T is ASSUMED, and the Rokid is over the price cap. *Acceptance:* a lux-meter session (L at the eye, T through the lens) for any candidate bought. Its `transmittance` and `luminance_eye_nits` specs in `data/g2-display-path.yaml` then carry `MEASURED:` srcs, and the F3 rows are recomputed.
2. **Even's answers (B-53).** *Acceptance:* the F4 answers (questions 1-9) are recorded as sourced specs in `g2path-enterprise-enablement`, `g2path-g2a-purchase-terms` (`restocking_fee_usd`) and `g2path-g2a-rental` (`enterprise_enablement_on_rental`), replacing the ASSUMED values.
3. **M27 bench.** *Acceptance:* a `MEASURED:` log under the repo records:
   - the firmware version and whether 8450 is present;
   - the community text path from the Pi 5 in the closed pouch for ≥ 1 h;
   - M1 photon median and p95 (100 updates) at the gateway's minimum queue interval and at the default;
   - the keep-or-return or rent-or-buy decision.
4. **Whim rental terms.** *Acceptance:* minimum term, damage fees and the firmware-change policy recorded in `g2path-g2a-rental.rental_terms` with a source, or the user's written answer from Whim.
5. **Frame stock and ENGO 3 lens.** These need www.brilliant.xyz and us.engoeyewear.com. *Acceptance:* `new_stock` and the ENGO `transmittance` are sourced from the vendor page, and their UNVERIFIED/ASSUMED tags are removed.

## Follow-ups

- **Designer (LoFi):**
  - Fix design.md section 6 step 6 (lines 384-385) and the M27 row (line 499): `startOta` cannot install the first enterprise image.
  - Add the Pi-hosted community BLE path as option A-fallback 0, ahead of Even Hub, citing `data/g2-display-path.yaml#g2path-community-ble-path` and `#g2path-men-g2-ble-gateway`.
  - State which M1 convention the design uses: a photon figure replacing `ble_display` + `display_frame` (lines 250/260 ms), or `ble_display` alone (233/243 ms).
  - Decide whether the calc should attenuate display L by the protector (physical cr 5.90/1.153 for the G2).

  *Acceptance:* design.md no longer claims `startOta` installs the first image; the trade table has a Pi-host row with sourced phone, cloud and latency cells; `calc.sources` 0 errors.
- **Builder (B-11):** write the G2 display adapter against an interface with two backends:
  - the local gateway `POST /api/display`, with `text_queue_interval_ms` configurable and logged, or the queue bypassed;
  - the Android enterprise-SDK relay.

  *Acceptance:* a dry run replays a JSONL session through a mock HTTP backend, logs per-cue host timestamps, and tests pass.
- **User (B-53):** register an Even developer account, apply for alpha access, send the F4 message, and in the contiguous US consider the $49 rental for M27 steps 2-3 before buying. *Acceptance:* as issues 2 and 4.
- **Side lane (cots-display-glasses):**
  - Set `#even-realities-g2-enterprise-sdk` to Android 0.1.0-beta.15 on Maven Central (the Flutter README also pins it).
  - Upgrade `#even-hub-sdk` grey levels and `#even-realities-g2.grey_bits` with the evenhub-templates README ("4-bit greyscale (16 shades of green)").

  *Acceptance:* `calc.sources` 0 errors and the tags are removed.
- **Integrator:**
  - Rebuild `research/INDEX.md` (`python3 research/make_index.py`); *acceptance:* a g2-display-path entry with 19 records.
  - If LoFi rev 1.1 does not land, add 12.2 g to every `head_mass_lofi_g` and use $988.57 as the BOM base (the data header says so).

## Open questions

- Does a retail G2 A advertise …8450, and how does Even install the first enterprise image? Does a flash or bench use reduce the refund?
- Will Even approve a small-lab alpha application? What do production licences cost, and can Even ship an enabled unit through Enterprise Purchase?
- Does enterprise firmware keep the consumer 5450 protocol, the Even app and Even Hub? Can it be reverted?
- What is M1 photon latency on each path?
- How low can the gateway's `text_queue_interval_ms` go and stay stable?
- Does the Pi 5 hold both lens links for ≥ 1 h from the belt pouch? Bonded or unbonded?
- Does the gateway fit the 2 GB RAM budget beside OCR (M28)?
- Does first-time G2 setup force the Even app and a firmware update?
- Is Even Hub usable offline?
- Whim rental terms.
- Even app terms on reverse engineering (a user and legal question).
- Hosts to allow:
  - hub.evenrealities.com
  - enterprise.evenrealities.com
  - support.evenrealities.com
  - us.engoeyewear.com
  - www.brilliant.xyz
  - everysight.github.io
  - whim.com
