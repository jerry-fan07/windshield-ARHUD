# LoFi display path before the $599 G2 A purchase: enterprise enablement (M27), Even Hub, a Linux BLE host, and fallback glasses

- **Topic:** whether a retail Even G2 A can run the Even enterprise SDK (LoFi kill fact (a), first measured by M27), what each M27 outcome leaves for the display path, and which glasses replace the G2 if every G2 path fails.
- **Date researched:** 2026-12-04
- **Role:** researcher (item `g2-display-path`, backlog B-53 and B-11)
- **Cycle:** 2
- **Method note (read first):** four scouts read the sources first; this worker re-read every decisive fact on 2026-12-04 from the primary file (raw.githubusercontent.com, the npm and Maven registries, PyPI, docs.brilliant.xyz, docs.mentraglass.com, www.evenrealities.com, www.vuzix.com) and used 6 web searches. hub.evenrealities.com, enterprise.evenrealities.com and support.evenrealities.com were refused by the sandbox (WebFetch also failed on hub.evenrealities.com). Marks:
  - **R** = re-read today by this worker from the cited page.
  - **S** = read today by a scout from the cited page, not re-read here.
  - **E** = search-engine extract only (host refused or not allowed): `UNVERIFIED`.
  - `derived` = arithmetic in this note with the `calc/metrics.py` formulas; `ASSUMED` = unknown, with the measurement or answer that replaces it.
- Records: `data/g2-display-path.yaml` (ids `g2path-*`).

## Summary

A retail G2 A almost certainly cannot use the enterprise SDK as shipped. The SDK talks only to a separate GATT service (…8450), has no fallback to the consumer service, and Even's own onboarding lists "Enterprise-enabled firmware" as something you obtain after alpha approval, separate from the licence. The SDK's OTA needs an already-enabled pair, so design.md step 6 (`startOta` onto a retail unit) cannot install the first image; how Even does that is unpublished. Even's approval policy is unknown, so reading cannot settle M27. The purchase is still de-risked. First, the G2 A has a 14-day return window (non-prescription only). Second, community code drives stock-firmware G2s over BLE with no phone and no cloud, and has a Linux BlueZ transport. It costs $0 on the Pi 5 already in the BOM. Kill fact (a) is **narrowed**, not resolved. No fallback glasses beat the G2 on the LoFi display rows.

## Findings

### F1. What makes a G2 "enterprise-enabled"

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Access model | Alpha, "access by application": register on the Even Hub portal, apply in its Enterprise tab, then "After approval, follow the onboarding instructions to obtain device licenses and Enterprise-enabled firmware" | [1] | 2026-12-04 | R |
| Firmware requirement | "glasses firmware with the enterprise service enabled"; "Firmware must expose the enterprise G2 service; a signed license for the exact glasses SN is required"; examples need "physical enterprise glasses" | [1], [2] | 2026-12-04 | R |
| Enterprise service | GATT `00002760-08C2-11E1-9073-0E8AC72E8450` (RX 8401, TX 8402, AUTH 8403). "It does not use the old 5450/5401/5402/5403 entry" | [3] | 2026-12-04 | R |
| Fallback to the consumer service | none: iOS error `enterpriseServiceMissing`, "No old-service fallback"; Android: a scan with no candidates is diagnosed as, among others, "enterprise firmware/advertisement" | [4], [3] | 2026-12-04 | R |
| Stock firmware advertises 8450? | Not in a community UUID map of stock firmware (5401, 5402, 5450, 6402 only); the map is partial and undated | [5] | 2026-12-04 | R, `UNVERIFIED` as evidence |
| Licence | Per serial number: exactly 14 ASCII bytes, case-sensitive, no fallback; proofs come from Even's signing portal; checked on the glasses through 8403 (results 1-3 terminal) | [3] | 2026-12-04 | R |
| Free licences | 3 per registered developer account, "for development and testing" | [6] | 2026-12-04 | R |
| Production licence price | not published | [6] | 2026-12-04 | R |
| SDK OTA | needs a READY pair ("The pair must be READY, with no current OTA, Even Hub work or pending time-sync operation"); input is a complete G2 firmware package whose `s200_` version matches the target | [3], [4] | 2026-12-04 | R |
| Real-device evidence | One unit with a lab serial (`S200LABJ270010`) reached whole-pair READY from an Android phone on local beta.14. Real-device dual-temple OTA is still pending | [7] | 2026-12-04 | R |
| 8403 wire format | `provisional-v1-awaiting-firmware-confirmation` (MTU ≥ 150, payload ≤ 145 B, timeout 3,000 ms) | [8] | 2026-12-04 | R |
| SDK scope | excludes "R1 rings, G1, consumer G2 connection entry points" | [3] | 2026-12-04 | R |
| Android SDK version | Maven Central latest and release `0.1.0-beta.15` (lastUpdated 2026-12-01). `CONFLICT`: the enterprise_sdk README says Android beta.14; `release.json` says Android publication "pending" | [9], [2] | 2026-12-04 | R |
| Vendor statements | "our servers are not part of the runtime connection"; the SDK "supports over-the-air firmware updates delivered through your app"; contact enterprise.evenrealities.com or enterprisesolutions@evenrealities.com | [6] | 2026-12-04 | R |
| G2 A returns | "Non-prescription glasses are eligible for returns within 14 days of receipt"; prescription orders can be cancelled only within 24 h; 1-year warranty; no holiday extension found | [10], [11] | 2026-12-04 | R (full policy on the refused Help Center: `UNVERIFIED`) |

**Reading.** A licence is a proof written to characteristic 8403, which lives inside the 8450 service. A licence therefore cannot switch the service on; the firmware must already expose it. The SDK's OTA cannot install the first enterprise image either, because OTA needs a READY pair and READY needs 8450. **design.md step 6 ("ask Even for an enterprise firmware image and flash it through the SDK (`startOta`)") assumes a route the documentation rules out.** The first-install route (Even app, an Even tool, or return to Even) is not published.

### F2. Decision tree over the M27 outcomes

Common to every row:

- **LoFi fast path today:** 543 ms against the 600 ms R-AI-1 target. Its parts are capture 70, transfer 15, OCR detect 183, OCR recognise 67, decide 5, relay 10, `ble_display` 176 and frame 17 (`designs/lofi/params.yaml`).
- **Display-term budget:** R-AI-1 holds while the measured display term stays at or under **233 ms** (phone paths) or **243 ms** (Pi host, no relay). That is derived from the same sum with every other term unchanged (`g2path-lofi-fast-latency-by-branch`).
- **R-AI-3:** LoFi is `offline_capable: false` because step, count and detail checks call Claude Haiku 5.5. The LoFi target is "no", so no display branch changes the R-AI-3 value. What can change is whether the *offline* deterministic cues (OCR, 2D codes) still reach the eye without internet. That column is given below.

| M27 outcome | Likelihood and evidence | Display path | Phone needed | Vendor app / cloud in runtime path | Text-update latency published | BOM delta vs $988.57 | R-AI-1 (`ble_display`) | R-AI-3 and offline cues | Kill fact (a) |
|---|---|---|---|---|---|---|---|---|---|
| **1. Enabled out of the box** (retail unit advertises 8450; a free licence connects it) | **Low.** Enterprise-enabled firmware is a post-approval onboarding item [1]. The SDK needs the enterprise service with no fallback [3][4]. The examples need "physical enterprise glasses" [2]. A partial stock UUID map shows no 8450 [5] (weak). No source says a retail unit ships enabled. | Enterprise SDK in an Android (or iOS) app; Pi → phone socket → BLE | Yes (Android/iOS only; Linux not documented [1]) | Even app: no ("no need to install the Even Realities consumer app" [6]). Cloud: **no**, first-party [6] | No. Proxy: 176 ms image ack on stock 2.2.2, sent before present, so a lower bound [12] | $0 (3 free development licences [6]) | 543 ms, unchanged; pass if M1 ≤ 233 ms | Unchanged (`false`); offline cues work (Pi + phone, no internet) | **Resolved** except latency (M1) |
| **2. Enabled by a licence alone** | **Low.** The licence is written to 8403, inside the 8450 service [3], so it cannot enable a service the firmware lacks. Same evidence as row 1. | as row 1 | Yes | as row 1 | as row 1 | $0 | as row 1 | as row 1 | as row 1 |
| **3. Needs an Even-supplied enterprise firmware image** | **The documented route; likely if Even approves.** Flutter README step 3: "obtain device licenses and Enterprise-enabled firmware" after approval [1]. Unknown: how the first image is installed on a retail unit (SDK OTA cannot [3]), how long that takes against the 14-day return window [10], whether consumer features survive, and whether the unit can go back. | as row 1, after Even's install step | Yes | as row 1 after enablement. The install step itself may use an Even tool or service (unknown) | as row 1 | $0 + unknown (e.g. shipping to Even if it is flashed there: `ASSUMED`, Even's answer replaces it) | as row 1 | as row 1 | Resolved after the flash, except latency; **conditional on approval** |
| **4. Refused, or no answer inside the 14-day window** | **Unknown.** Access is "by application" in an alpha [1]; no criteria, price or terms are published (enterprise portal unreadable). | 4a-4d below | | | | | | | |
| 4a. Community BLE, stock firmware, Pi 5 as host (**recommended fallback**) | Code-level available today: Linux BlueZ transport in even-g2-rs [13]; a Python HTTP gateway "works on official firmware(v2.2.20)" [14]; Web Bluetooth driver verified on firmware 2.4.0.24 [15]. No published hardware run from Linux on stock firmware. | Pi 5 BlueZ → G2 (e.g. `POST /api/display {text}` on a local gateway [14]) | **No** for display. Internet for Haiku still needs a hotspot or site Wi-Fi; G2 mic frames can also go to the Pi [14] | Even app: no. Cloud: **no** ("no cloud, no internet required" [14]) | No. Proxies: 62.5 ms ack-paced text period on macOS Chrome, derived from "about 16 frames per second" [15] (`UNVERIFIED`); 176 ms image ack [12] | $0 (Pi 5 and its on-board BLE are already in the BOM, `data/lofi-parts.yaml#rpi-5-4gb`) | 533 ms (relay removed); 419 ms on the 62.5 ms proxy; pass if M1 ≤ 243 ms | Unchanged (`false`); offline cues work with no phone at all | **Met unofficially.** No Even support; a stock OTA can break it [16]; Even's app terms reportedly bar reverse engineering (E, `UNVERIFIED`); bonding rules conflict [12][16][14] |
| 4b. Even Hub plugin (design option A-fallback) | Available to any developer; free MIT SDK [17] | Pi → LAN WebSocket → Hub page in the Even app WebView → BLE. A community LAN-WebSocket example exists but was tested only in the simulator [18] | Yes | Even app: **yes**, required ("Runtime: Even App WebView" [17]). Cloud: **unknown**. Even's offline FAQs conflict: "not supported" (E) vs "Limited offline functionality is available" [19] | No vendor figure. Community: about 83 ms per `textContainerUpgrade` call, JS call to host reply, not paint [20] (`UNVERIFIED`) | $0 | 450 ms on the call proxy (hop to phone stays ASSUMED 10 ms) | Value unchanged; if the Even app needs internet, offline cues also stop when the signal drops (unknown) | **Reopened**: a vendor app is in the path and the cloud question is open |
| 4c. MentraOS (G2 officially supported [21]) | Available; Apache-2.0 | Mentra Bluetooth SDK in your own Android/iOS/macOS app [22], or a miniapp inside the Mentra App | Yes (or a Mac); no Linux [22] | Mentra BT SDK: no Mentra server in the display path, but PostHog analytics on by default, carrying the glasses serial [23]. Miniapps: the Mentra App keeps a MentraOS cloud link; offline display unknown | No [22][23] | $0 | as row 1 (unmeasured) | Unchanged | Partly met (BT SDK, analytics opted out); not better than 4a |
| 4d. Return the G2 A within 14 days and switch glasses | see F3 | per F3 | per F3 | per F3 | none published for any candidate | −$99 to −$300 (F3) | unmeasured | per F3 | Depends on the glasses; the best open-API candidates fail R-DSP-1/2/5 (F3) |

Notes on the tree:

- **4a works in every branch, not only after a refusal.** It removes the phone from the display path, which is the design's largest scope risk (design.md section 7). Test it on day 1, *before* any enterprise flash: whether enterprise firmware keeps the consumer 5450 protocol the community code uses is unknown.
- **Firmware drift.** Current consumer firmware is 2.4.0 (G2 update of 2026-10-26, E, `UNVERIFIED`). The newest verified community run is 2.4.0.24 [15]. The Even app offers updates when it pairs. Record the firmware version on arrival, and do not update it until the community and enterprise checks are done.

### F3. Fallback display glasses (≤ about $650, open text API), ranked against the LoFi requirements

Formulas (as `calc/metrics.py`):

- `fov_h = 2 atan(tan(d/2) · rh / hypot(rh, rv))`, and `ppd = rh / fov_h`.
- `cr = 1 + L / (bg · T)`, with bg 250 (lab) and 8,000 (ramp) cd/m² (`requirements/requirements.yaml`).

Because cr falls as T rises and T ≤ 1:

- R-DSP-3 (≥ 1.5) needs L ≥ 125·T, and R-DSP-4 (≥ 1.15) needs L ≥ 1,200·T (`g2path-contrast-thresholds`).
- So L ≥ 1,200 nits at the eye passes both whatever T is. When T is unknown, the table gives the lower bound `cr ≥ 1 + L/bg`.

Head mass is the LoFi head sum, 144.4 g − 36 g (G2) + the glasses. No candidate publishes an ethanol-wipe permission, so R-SAF-2 is unknown for every candidate and fails for the G2 (its FAQ forbids alcohol).

| Rank | Glasses (record) | Price; BOM delta; stock | R-DSP-1 FOV ≥ 20° | R-DSP-2 ppd ≥ 25 | R-DSP-3 cr_lab ≥ 1.5 | R-DSP-4 cr_ramp ≥ 1.15 | R-DSP-5 T ≥ 0.6 | R-WER-1 glasses g → LoFi head g | Host, phone, cloud |
|---|---|---|---|---|---|---|---|---|---|
| ref | Even G2 A (current design) | $599; —; in stock | 27.5 pass | **23.3 fail** (576 / 24.7°) | 6.45 pass | 1.17 pass | 0.88 pass (with protector) | 36 → 144.4 | phone (enterprise SDK) or Pi (community) |
| 1 | Brilliant Labs Halo (`g2path-fb-brilliant-halo`) | $299 (`CONFLICT` 299/349/399); −$300; shipping (E) | not published | not published. **Computed:** a 256 × 256 drawable square gives 18.0 ppd at 20°, and 25 ppd needs a diagonal ≤ 14.4°, so **it cannot pass both R-DSP-1 and R-DSP-2** | L not published (panel 5,000-nit peak only) | L not published | not published | 40 (`UNVERIFIED`) → 148.4 | **Linux Python (BSD), no phone, no cloud** [24][25] |
| 2 | Brilliant Labs Frame (`g2path-fb-brilliant-frame`) | $349; −$250; new stock unconfirmed (sold-out reports) | **20 pass** (boundary; axis not stated) [26] | **37.6 pass** (640 / 17.0°) | L not published | L not published | not published | 39 (`UNVERIFIED`) → 147.4 | **Linux Python (BSD), no phone, no cloud** [25] |
| 3 | ENGO 3, ActiveLook (`g2path-fb-engo-3`) | ~$400 (E); −$199; shipping (E) | not published. **Computed:** at 304 × 256, 19.8 ppd at 20° and 25 ppd needs ≤ 15.9°, so **it cannot pass both** | (see R-DSP-1) | ≥ 13.0 if "over 3,000 nits" is at the eye (E) | ≥ 1.375 (same caveat) | tinted standard lens, category not published; a category-2 lens is ≤ 0.43 and **fails** | 39 (E) → 147.4 | public BLE GATT API, any central [27]; Linux not documented; no cloud |
| 4 | Vuzix Z100 (`g2path-fb-vuzix-z100`) | $499.99 earlier listing; −$99; **not sold by Vuzix** (URL redirects) | 30 pass (`UNVERIFIED`) | 26.4 pass (640 / 24.2°) | ≥ 5.8 (L > 1,200 vs 2,000: `CONFLICT`, E) | ≥ 1.15, pass at the boundary | not published | 35 (`CONFLICT` 35/36/38) → 143.4 | Android 12+ **with the Vuzix Connect app**, proprietary licence, no Linux [28]; cloud unknown |
| 5 | XREAL 1S, tethered (`g2path-fb-xreal-1s`) | $449; −$150 before an unpriced HDMI-to-USB-C adapter; shipping | 52 pass | 42.7 pass | 12.2 pass | 1.35 pass | **0.25 fail** (birdbath class, `ASSUMED`) | **82 → 190.4** | USB-C video display: any host renders text; no SDK, no cloud. The Pi 5's USB-C carries no video (`ASSUMED`) |
| 6 | Everysight Maverick Sport (`g2path-fb-everysight-maverick-sport`) | $399 (E); −$200; shipping (E) | 22 pass (E) | resolution not published; needs ≥ 550 px | ≥ 5.0 (">1000 nits to eye" vs 5,000: `CONFLICT`, E) | ≥ 1.125, fails unless T < 0.83 | sunglass lens, not published (likely fail) | 43 (E) → 151.4 | Android/iOS only, companion app, `sdk.key` locks an app to one pair (E) |
| excl. | Rokid Glasses (`g2path-fb-rokid-glasses`) | $699, over the cap; total $1,088.57 > $1,000 | 30 pass | 26.3 pass | ≥ 7.0 | ≥ 1.19 | not published | 49 → 157.4 | phone app required (FAQ) |

Also excluded:

- **INMO Go3:** $499-599, 30°, 640 × 480, 1,500 nits, 53-58 g (`CONFLICT`). No SDK was found.
- **NIMO:** about $363 (CNY 2,499); reachable only through MentraOS; US availability unclear.
- **Mentra:** sells no display glasses.
- **Meta Ray-Ban Display:** $799, over the cap.
- **Even G1:** discontinued (`data/cots-display-glasses.yaml#even-realities-g1`).

All of these come from scout 4's extracts and are `UNVERIFIED`.

**Ranking logic.** Kill fact (a) is about the text path, so vendor independence comes first: a Linux host and no app or cloud put Halo and Frame first. The display rows come second.

- **No fallback beats the G2 A** on the LoFi display rows it can be scored on, apart from R-DSP-2.
- **Frame** is the only open-API, Linux-hosted candidate that computes a pass on R-DSP-1 and R-DSP-2. It is monocular, its contrast and T are unmeasured, and it may be sold out.
- **Halo and ENGO 3** cannot meet R-DSP-1 and R-DSP-2 together at any FOV, because they are only 256 and 304 px wide.
- **XREAL 1S** has every input, but fails R-DSP-5 and adds 46 g.

None of the six publishes T, and only the excluded Rokid publishes vendor-read luminance. A lux-meter session (L at the eye, T through the lens) is the cheapest way to score any of them.

### F4. Message to Even (user action for B-53; send before ordering)

> To: enterprisesolutions@evenrealities.com
> Subject: Enterprise SDK alpha: enabling a retail G2 A for a research prototype
>
> We are building a research prototype that shows short procedure cues on Even G2 through the Enterprise SDK (native Android, 0.1.0-beta.15), with no consumer app in the loop. We have registered a developer account and applied for alpha access in the Even Hub Enterprise tab. Before we order a G2 A (non-prescription, 48-23) from evenrealities.com, could you answer these questions?
>
> 1. **Retail serial numbers.** Does a G2 A bought from your online store, on current consumer firmware, expose the enterprise service (GATT 00002760-08C2-11E1-9073-0E8AC72E8450)? If not, can one of our three free development licences be issued for its serial number once it is enabled?
> 2. **Enterprise firmware.** If a retail unit needs Enterprise-enabled firmware, how is the first image installed? The SDK's `startOta` needs a READY enterprise pair, so it cannot be the first step. Is it the Even app, a tool you send, or a return to Even? How long does it take, and does it change the warranty or the 14-day return?
> 3. **Licence terms beyond the three free development licences.** Price per device, expiry, transfer to a replacement serial, the number of app IDs per account, and the developer-portal and enterprise terms that apply (please send the text or a link we can read).
> 4. **Consumer features.** Does enterprise firmware remove or disable consumer features (Even app pairing, Even Hub plugins, Even AI, consumer OTA)? Can a unit go back to consumer firmware?
> 5. **Approval.** Do you accept alpha applications from a small research lab or an individual? What is the usual response time?
> 6. **Text latency.** Do you have a figure for `updateText` from the BLE write to light on the display?
> 7. **Cleaning.** Is any disinfectant (for example 70% ethanol on a wipe) permitted on the G2 frame or lenses? The FAQ forbids alcohol.
>
> Thank you.

### F5. Kill fact (a) verdict: **narrowed**

**What is settled:**

- The enterprise route needs three things: alpha approval, firmware that exposes service 8450, and a per-serial licence.
- On that route the vendor cloud is out of the runtime path (first-party [6]), and the cost is $0 for up to three units.
- A path that needs neither Even nor a phone exists in published code for stock firmware: Linux BlueZ [13], an HTTP gateway [14], and a 2.4.0.24 verification [15]. A failed M27 therefore no longer strands the build.

**What M27 must still show** (run inside the 14-day return window; order without prescription lenses):

1. **Day 0, before ordering:** register the developer account, apply for alpha access, and send the F4 questions.
2. **On arrival, before pairing with the Even app if setup allows:** record the firmware version, and list GATT services from the Pi 5 (`bluetoothctl` or bleak) or an Android scanner. Pass for rows 1-2: service …8450 is present.
3. **Community path on stock firmware from the Pi 5** (men-g2-ble-gateway or even-g2-rs):
   - text renders on both lenses;
   - the link holds for ≥ 1 h next to the Pi's Wi-Fi;
   - M1: photon latency ≤ 243 ms (photodiode or 240 fps video, 100 updates).
4. **Enterprise path, if Even enables the unit:** one free licence for its serial; `connectG2` → `G2AuthEvent.ready` → `updateText` renders; M1 ≤ 233 ms. Then re-run step 3 to see whether enterprise firmware still accepts the community protocol.
5. **Even Hub, only if steps 3 and 4 both fail:** sideload a Pi-served page (`evenhub qr --url http://<pi>:<port>`), push text over a LAN WebSocket, and repeat with the phone on LAN Wi-Fi and no internet. This settles the vendor-cloud question for option A-fallback.
6. **Decision by day 12:**
   - If step 3 or step 4 passes, keep the G2.
   - If only step 5 passes, keep it with kill fact (a) recorded as open.
   - If nothing passes, return it and fall back to F3 (Frame, if stock exists; otherwise re-rank after a lux-meter session).

## Implications

**LoFi (≤ $1k)**

- **Keep the G2 A.** It still scores best on the LoFi display rows. Order it non-prescription so the 14-day return covers M27. Send the F4 message and the alpha application before ordering, at no cost.
- **Fix design.md section 6 step 6 and the M27 row** (designer item, not this one). The first enterprise image cannot be flashed with the SDK's `startOta`; the route is Even's. Add the community Pi-hosted path as option A-fallback 0, ahead of Even Hub. It keeps kill fact (a) (no vendor app or cloud), drops `relay_to_phone` (−10 ms) and removes the phone from the display path.
- **B-11 (live runtime G2 adapter).** Write the display adapter against an interface with two backends:
  - an HTTP text endpoint on the Pi (men-g2-ble-gateway `POST /api/display`, MIT);
  - the Android enterprise-SDK relay.

  The community backend can be built and dry-run now; the enterprise backend waits for M27.
- **R-AI-1.** Every branch is under 600 ms on paper, but every display figure is an ack or a call time. The M1 pass line is ≤ 233 ms (phone paths) or ≤ 243 ms (Pi host).
- **R-DSP-2.** The G2 itself is at 23.3 ppd (credit 0.87). No fallback with an open Linux API fixes that except Frame, at the cost of a monocular display with unmeasured contrast.
- **Phone in R-BUD-1 (design open question 2).** On the community path the phone is needed only for internet (and only when there is no site Wi-Fi), which weakens the case for counting it.

**HiFi (≤ $10k)**

- No direct effect: HiFi does not use the G2.
- The community BLE stacks and the ActiveLook GATT API show that a Linux host can drive a glanceable text display with no vendor cloud. That is a cheap secondary "status HUD" option if HiFi ever wants one.

## Open questions (written as measurements or answers)

1. Does a retail G2 A advertise service …8450? Measure: GATT service list on arrival (F5 step 2).
2. How does Even install the first enterprise image on a retail unit, and how long does it take? Even's answer to F4 question 2.
3. Will Even approve a small-lab alpha application, and what does a production licence cost? Even's answers to F4 questions 3 and 5. Read the Enterprise tab text once hub.evenrealities.com is allowed.
4. Does enterprise firmware keep the consumer 5450 protocol, the Even app and Even Hub, and can it be reverted? Even's answer to F4 question 4, then F5 step 4.
5. Text-update latency to the photon, on each path (enterprise SDK, Pi BlueZ community path, Hub). M1.
6. Does the Pi 5's on-board Bluetooth hold both lens links for ≥ 1 h beside its Wi-Fi? And should the Pi bond with the G2? Sources conflict [12][14][16]. Measure both bonded and unbonded.
7. Does the first G2 setup require the Even app and an account, and does that step update the firmware automatically? Observe on arrival; record versions before and after.
8. Is the Even Hub path usable offline? F5 step 5 (phone on LAN Wi-Fi with no internet). Also read hub.evenrealities.com/docs/build/networking and support.evenrealities.com article 14601104557839 once allowed.
9. Fallback glasses: measure L at the eye and T through the lens (lux meter) for Frame and Halo, if one is bought. Verify the ENGO 3 lens category (us.engoeyewear.com) and Frame's new-unit stock (www.brilliant.xyz). Neither host is allowed.
10. Is the Even app's ban on reverse engineering (support.evenrealities.com, search extract only) relevant to driving owned glasses with published community code? This is a user and legal question; read the full terms once the host is allowed.
11. **Hosts to allow, and what each verifies:**
    - hub.evenrealities.com: Enterprise tab, enterprise docs, Hub networking and offline docs.
    - enterprise.evenrealities.com: portal sign-up and terms.
    - support.evenrealities.com: return policy, developer and app terms, offline FAQ.
    - us.engoeyewear.com: ENGO 3 lens, FOV and nits.
    - www.brilliant.xyz: Halo and Frame price and stock.
    - everysight.github.io: Maverick SDK licence and resolution.
12. **Side lane, report only; not edited here:**
    - `data/cots-display-glasses.yaml#even-realities-g2-enterprise-sdk` gives the version as "Android 0.1.0-beta.14 (beta.15 local Maven)". Maven Central now serves 0.1.0-beta.15 [9].
    - `#even-hub-sdk` grey levels (`UNVERIFIED`) can cite Even's template README: "576 x 288 px, 4-bit greyscale (16 shades of green)" [29].
    - `research/INDEX.md` needs a rebuild (`python3 research/make_index.py`) to list this note.

## Sources

1. https://raw.githubusercontent.com/even-realities/flutter_enterprise_sdk/HEAD/README.md (read 2026-12-04)
2. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/README.md and https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/release.json (read 2026-12-04)
3. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/docs/enterprise/enterprise-android-sdk.md (read 2026-12-04)
4. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/docs/enterprise/enterprise-ios-sdk.md (read 2026-12-04)
5. https://raw.githubusercontent.com/i-soxi/even-g2-protocol/HEAD/docs/ble-uuids.md (read 2026-12-04)
6. https://www.evenrealities.com/blogs/news/introducing-the-even-g2-enterprise-sdk (dateline 2026-11-10, read 2026-12-04)
7. https://raw.githubusercontent.com/even-realities/flutter_enterprise_sdk/HEAD/docs/VALIDATION.md (Chinese, read 2026-12-04)
8. https://raw.githubusercontent.com/even-realities/enterprise_sdk/HEAD/native/protocol/contract.json and .../native/protocol/README.md (read 2026-12-04)
9. https://repo.maven.apache.org/maven2/com/evenrealities/devices/even-devices-native-android/maven-metadata.xml (read 2026-12-04)
10. https://www.evenrealities.com/products/g2-a (Services and policy; order summary; read 2026-12-04)
11. https://www.evenrealities.com/holiday-season-2026 (read 2026-12-04; no return terms)
12. https://raw.githubusercontent.com/expectbugs/damage-wm/HEAD/CLAIMS.md, .../overview.md, .../README.md (read 2026-12-04)
13. https://raw.githubusercontent.com/kenh0u/even-g2-rs/HEAD/README.md and .../Cargo.toml (read 2026-12-04)
14. https://raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway/HEAD/README.md and .../LICENSE (read 2026-12-04)
15. https://raw.githubusercontent.com/mrahtz/even-g2-js/HEAD/README.md and .../LICENSE (read 2026-12-04)
16. https://raw.githubusercontent.com/ithinkthisiscool/open-g2-hub/HEAD/README.md, https://raw.githubusercontent.com/ithinkthisiscool/even-g2-protocol/HEAD/pyproject.toml, https://raw.githubusercontent.com/Commute773/g2-kit/HEAD/README.md and .../ble/docs/gotchas.md (read 2026-12-04)
17. https://registry.npmjs.org/@evenrealities/even_hub_sdk/-/even_hub_sdk-0.0.16.tgz (package/README.md, read 2026-12-04); https://raw.githubusercontent.com/even-realities/everything-evenhub/HEAD/plugins/everything-evenhub/skills/build-and-deploy/SKILL.md, .../device-features/SKILL.md, .../glasses-ui/SKILL.md, .../sdk-reference/SKILL.md (read 2026-12-04)
18. https://raw.githubusercontent.com/TakaakiIchijo/EvenG2_GameEngineDebugBridge/HEAD/README.md and .../frontend/app.manifest.template.json (read 2026-12-04)
19. https://www.evenrealities.com/ai-glasses (FAQPage, read by scout 2 on 2026-12-04) vs https://support.evenrealities.com/hc/en-us/articles/14601104557839 (search extract; host refused)
20. https://raw.githubusercontent.com/nickustinov/even-g2-notes/HEAD/docs/performance.md and .../docs/architecture.md (read 2026-12-04)
21. https://raw.githubusercontent.com/Mentra-Community/MentraOS/HEAD/README.md (via `data/cots-display-glasses.yaml#mentraos`)
22. https://raw.githubusercontent.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/HEAD/README.md (read 2026-12-04)
23. https://docs.mentraglass.com/bluetooth-sdk/api-reference.md (Mentra SDK Usage Analytics; read 2026-12-04)
24. https://raw.githubusercontent.com/brilliantlabsAR/docs/main/halo/hardware.md and .../halo/using-halo.md (read 2026-12-04)
25. https://docs.brilliant.xyz/llms-full.txt (read 2026-12-04); https://pypi.org/pypi/brilliant-ble/json, https://pypi.org/pypi/frame-ble/json, https://pypi.org/pypi/frame-msg/json (read 2026-12-04)
26. https://raw.githubusercontent.com/brilliantlabsAR/docs/main/frame/hardware.md (read 2026-12-04); `data/cots-display-glasses.yaml#brilliant-labs-frame`
27. https://raw.githubusercontent.com/ActiveLook/Activelook-API-Documentation/HEAD/ActiveLook_API.md and https://raw.githubusercontent.com/Pranen/activelook/HEAD/README.md (read 2026-12-04); ENGO 3 price, mass and nits: https://www.t3.com/active/engo3-smart-glasses-running-launch-0426 and https://us.engoeyewear.com/products/engo-3 (search extracts)
28. https://raw.githubusercontent.com/Vuzix/ultralite-sdk-android/HEAD/README.md (read 2026-12-04); https://www.vuzix.com/products/z100-smart-glasses (301 to /pages/smart-glasses, checked 2026-12-04); https://www.vuzix.com/pages/compare-smart-glasses (read 2026-12-04, LX1 and M400 only); https://unboundxr.eu/vuzix-z100-smart-glasses-developer-s-edition (search extract)
29. https://raw.githubusercontent.com/even-realities/evenhub-templates/HEAD/README.md (read 2026-12-04)
30. Everysight: https://www.everysight.com/maverick, https://www.everysight.com/pages/technology, https://www.everysight.com/pages/maverick-sport, https://everysight.github.io/maverick-ai-docs/getting-started/start-development/ (search extracts; hosts not allowed)
31. Current consumer firmware 2.4.0: https://9to5google.com/2026/10/26/even-realities-g2-gla (search extract)
