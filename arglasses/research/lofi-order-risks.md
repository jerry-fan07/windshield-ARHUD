# LoFi rev 1.2 order-week kill-fact check: G2 onboarding and firmware, the shared Pi 5 radio, U6248 autofocus and supply, and a priced Z87.1 §9.10 route

- **Topic:** the LoFi kill facts still open before the user decides to order (backlog B-53(1); the G2 A offer carries
  `priceValidUntil` 2026-12-31): (a) the display path on the delivered G2's firmware, (d) BLE and Wi-Fi on the Pi 5's one
  radio, (b)/(c) the U6248 camera extender, and the remaining Z87.1 §9.10 wear-gate route (B-67).
- **Date researched:** 2026-12-05
- **Role:** researcher (cycle-4 side item `lofi-order-killfacts`; backlog B-53, B-67)
- **Cycle:** 4
- **Records:** `data/lofi-order-risks.yaml` (18 records, 147 specs, ids `lofirisk-*`).
- **Method.** Four scouts researched the questions first. The worker re-read every decisive fact it could from the
  primary file on an allowed host (raw.githubusercontent.com, docs.arducam.com, law.resource.org, www.evenrealities.com,
  and one GitHub issue through WebFetch) and used 4 web searches. Marks:
  - **R** = re-read by the worker on 2026-12-05 from the cited file.
  - **S** = read by a scout on 2026-12-05 from the cited page, not re-read.
  - **E** = search-engine extract only (host refused or not allowed): `UNVERIFIED`.
  - **F** = re-read or newly read by the cycle-4 fixer on 2026-12-05, after the three red-team reviews.
  - `arithmetic` = a calculation here on values read from the cited page; `inference` = a reading the text does not
    state (`UNVERIFIED`); `ASSUMED` = unknown, with the test or answer that replaces it.
- **Fixer pass (2026-12-05).** The fixer checked every red-team point against the primary files (the gateway's
  client.py, dev_settings.py and README, the i-soxi map, the ithinkthisiscool README, g2flash, the dw9807-vcm driver,
  the imx708 overlay README, the Camera Module 3 page in raspberrypi/documentation, Arducam's kit and ToF pages, ISEA's
  WordPress API) and used 3 web searches. What changed and what was rejected: `cycles/c004/lofi-order-killfacts.md`.
- **Baseline:** LoFi rev 1.2 as in `designs/lofi/design.md` on 2026-12-05: 14 lines, $952.44, worst case $984.27, worst
  case headroom $15.73, order-price headroom $47.56 (section 5a/5b); M-tests in section 8. A concurrent item is revising
  design.md to rev 1.3; on the fixer's re-read (2026-12-05) these totals were unchanged.
- **Scope rule kept:** no design, other data file, other research note or `research/INDEX.md` was edited. Proposed edits
  to design.md are written below for the designer.

## Summary

Nothing found kills the order. **(a) Display path: unknown, settled by M27 step 1.** Even's update API was seen
offering G2 firmware 2.5.0.14 on 2026-12-04, and offers follow the Even app version (third-party record). No
community host states support beyond 2.4.0.24 or reports a unit that never met the Even app. Run step 1 before the
Even app sees the unit. **(d) Shared radio: go.** Bleak names Wi-Fi interference on Pi radios.
The fixes cost $0 (5 GHz, BlueZ tuning); a USB dongle ($12.99-30.99, extracts) would take the worst case over $1,000.
Extend M1 to three radio conditions, worn, with the camera streaming. **(b)/(c) U6248: unknown, not a hold for the
other 13 lines.** Arducam lists CM3 on U6248, but its IMX708 page recommends U6279: confirm the SKU in writing before
ordering line 6. Autofocus is untested (M3, M17). **Wear gate:** no dated price; it blocks use, not purchase.

## Findings

### A. Display path (kill fact a; design.md section 2a, M27)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Newest G2 firmware offered | **2.5.0.14** (embedded `s200_v2.5.0.14`, 4,591,169 B), seen offered on **2026-12-04** by Even's authenticated `check_latest_firmware` to signed app version 2.5.0 (the day the third party queried the API, not a release date) | [9] | 2026-12-05 | R; a third-party record of a vendor API response, so `UNVERIFIED` as a vendor fact |
| Previous offers | 2.4.1.4 seen offered on 2026-11-19 to app 2.4.1 (release record created 2026-11-16; notes: Even AI fixes, a phone-audio interference fix); the 2.4.0 app header got 2.4.0.24 | [9] | 2026-12-05 | R, `UNVERIFIED` |
| Offer depends on the app version | yes: "Firmware offers depend on the signed app version"; the update record has a `minAppVer` field | [9] | 2026-12-05 | R, `UNVERIFIED` |
| Newest publicly reported release | 2.4.0 (2026-10-26). No press or Even release notes for 2.4.1 or 2.5.0 found (2 worker + 9 scout searches) | [14] | 2026-12-05 | E |
| Even app 2.5.0 in the stores | not found (app stores not allowed) | — | 2026-12-05 | `ASSUMED` |
| Even's first-run order | install the Even app, register an account, sign in, then Devices > Add device > Even G2 | [11] | 2026-12-05 | E (scout 1) |
| Shipping mode | new units ship in shipping mode; wake: both arms in the charging case, close it, then open it (red-team extract); scout 1's extract says the case on USB power; no app step named | [11] | 2026-12-05 | E |
| App pairing, first-time add | a troubleshooting article ("G2 cannot be found during setup") for a first-time add (an account not yet linked to any G2): the app finds the G2 but pairing hangs and fails; the fixes are re-pair steps (forget the "EVEN G2" Bluetooth record, restart, retry). It does not say a pre-linked account is a precondition | [12] | 2026-12-05 | E (scout 1, red team, F) |
| Firmware check | "The app checks for firmware right after pairing. Take the update before doing anything else - most early connection failures trace back to stale firmware" (the clause after the dash from the sources red team's extract) | [11] | 2026-12-05 | E |
| Update conditions | glasses charging in the case, battery above 50%, app in the foreground to 100%; manual path My Devices > Glasses Info > Firmware Version > Update | [12] | 2026-12-05 | E |
| Can the firmware update be declined? | **not found** on any readable page or extract | — | 2026-12-05 | `ASSUMED` |
| Forced prompt article | an "Unskippable Forced Upgrade Prompt" made the app and device unusable; fix: app V2.2.5 or later, after which the prompt can be skipped (an app prompt) | [12] | 2026-12-05 | E |
| App 2.3.2 (2026-10-02) | "requires updating the App and the firmware on both Even G2 and Even R1 to the latest versions" | [13] | 2026-12-05 | E |
| Even's own pages | /products/g2-a and /ai-glasses carry no setup, account or firmware-update text | [15] | 2026-12-05 | R |
| men-g2-ble-gateway @ea00f2b: firmware | "No custom firmware required. works on official firmware(v2.2.20)." No CHANGELOG (404). **No version gate** in the code: the parsed left/right versions are only stored | [1][3][4] | 2026-12-05 | R |
| Gateway: onboarding | on every (re)connect: auth left, auth right, pipe-role change, time sync, **onboarding skip** (a CONFIG message to service 0x10; the docstring is Japanese, "onboarding 完了扱いの CONFIG message", translated "treating onboarding as completed"), "Hey Even" off, then universe settings, calendar config, dashboard display settings, launch menu, startup page and a device-info request: every connect writes state to the unit | [3][4] | 2026-12-05 | R, F |
| Gateway: authentication | the AUTHENTICATION command carries a per-message random and an inner bool true and int 4: **no account- or key-derived field** (OS-level BLE pairing, `pair=True`, still applies) | [4] | 2026-12-05 | F |
| Gateway: firmware readout | `GET /api/status` returns `left_firmware_version`, `right_firmware_version`, `firmware_version`; a `glasses.firmware` event. The fields fill only when the glasses answer the device-info request: the last init step, sent to the right temple only, repeated every 10th heartbeat | [2][3] | 2026-12-05 | R, F |
| Gateway: phone | "power off the smartphone, turn Bluetooth fully off, and force-close Even app / MentraOS"; "You do **not** need to remove the smartphone-side pairing"; accept any pairing dialog | [1] | 2026-12-05 | R, F |
| MentraOS G2.kt (dev) | sends "onboarding skip (FINISH)" on connect; no firmware gate; stores both temples' versions | [5] | 2026-12-05 | R |
| even-g2-js | "Verified on firmware 2.4.0.24 from Chrome on macOS"; browsers: "Chrome and Edge on macOS, Windows, Linux and Android"; Web Bluetooth with the browser's device picker ("Pick the one with `_R_`") | [6] | 2026-12-05 | R, F |
| ithinkthisiscool/even-g2-protocol | a bleak + dbus-fast Python library ("Enables the high-performance BlueZ connection fast-path on Linux"), dashboard text, LC3 audio ("the 205-byte microphone data bursts"), IMU; no firmware or Linux run stated (missed by the worker, found by the sources red team in awesome-even-realities-g2) | [63] | 2026-12-05 | F |
| even-g2-rs | no firmware or hardware result stated. Its BlueZ transport looks for the 5401 write characteristic **only inside service 6E400001** (Nordic UART) | [7] | 2026-12-05 | R |
| Where others put 5401 | gateway: service `00002760-…-0000`; i-soxi map: 0000 "Main Service" with 5401; OpenEvenSdk lists 6E400001 as "Service (filter)" and says "discover **all** services/characteristics … pick the write target by UUID suffix" | [4][8] | 2026-12-05 | R, **`CONFLICT`** with even-g2-rs (code level; hardware decides) |
| open-g2-companion | stock 2.2.6.10 (iOS); "Keep the official Even app installed as a recovery option" | [16] | 2026-12-05 | S |
| Phone-less hosts | mentra_g2_helloworld (PC), men-g2-atoms3-hello (ESP32, "without depending on the Even app … or smartphone"), OpenEvenSdk; none says whether the unit had met the Even app | [16] | 2026-12-05 | S |
| Linux / Pi text run on stock firmware | **none published.** The Pi projects found run the Pi as a server behind Even Hub on the phone; damage-wm's BlueZ host authenticated against stock 2.2.2.20 but displayed only on custom firmware | [17][18] | 2026-12-05 | S |
| Reflash back to stock | g2flash "reimplement[s] the official app's BLE flash protocol"; "You can also go back to stock firmware by installing an unmodified firmware image"; every run demands "my warranty is void"; "can brick the glasses". The official app "will offer to install an update" when it has firmware newer than a custom image's base (said of CFW units) | [10] | 2026-12-05 | R, F |

**New since `research/g2-display-path.md` (read 2026-12-04):**

1. The newest offered firmware is 2.5.0.14 (seen 2026-12-04), then 2.4.1.4 (seen 2026-11-19). The record
   `data/g2-display-path.yaml#g2path-community-ble-path.current_consumer_firmware` ("2.4.0") is out of date (not edited
   here). Offers follow the app version, so a current Even app will very likely move the unit to the newest firmware.
2. The gateway and MentraOS mark onboarding complete themselves on every connect, and the gateway reports both temples'
   firmware with no Even app. The factory firmware can therefore be recorded before any app contact.
3. Even's documented first run is app + account sign-in, then Add device (extracts); no extract says pairing needs a
   pre-linked account. No source says whether a BLE host can drive a never-onboarded unit. The gateway's
   authentication command has no account-derived field (inference: a never-onboarded unit may authenticate).
4. The update needs the glasses in the case, charging, above 50% (extract); whether the prompt can be declined is not
   published.
5. even-g2-rs's BlueZ service filter may miss the write characteristic (code-level `CONFLICT`).
6. A community route back to a chosen stock image exists (g2flash), at the cost of a void-warranty acknowledgement.

**Reading.** The order risk is not the account as such. It is that the first Even-app pairing very likely installs a
firmware (2.4.1.4 or 2.5.0.14) that no community host has stated. The host code (no version gate, onboarding skip, an
authentication command with no account-derived field, firmware readout) gives a plausible, untested route on the
factory firmware. Against it, Even attributes most early connection failures to stale firmware (extract), so a
factory-firmware failure in (1d) is a named, expected cause, and (1f) then applies. Step 1 must therefore run before
the Even app is installed.

**Proposed edits for the designer (not applied here).**

*design.md section 8, M27 "Step 1 (gateway)": replace the cell text with:*

> **Step 1 (gateway, on factory firmware).** Until step 1 is done, do not install, open or sign in to the Even app on
> any phone near the unit, and keep every phone's Bluetooth off.
> (1a) Wake the unit: put both arms in the charging case, close the lid, then open it; if it does not wake, repeat with
> the case on USB power (shipping mode, UNVERIFIED). Note anything the lens shows.
> (1b) On the Pi, start `btmon` logging, then scan, connect and list each arm's GATT services and characteristics with
> `bluetoothctl`. Record which service holds 5401 / 5402 / 6402, and whether services 6E400001 and …8450 exist (this is
> also step 2's listing). If a Device Information service (0x180A) is listed, read its Firmware Revision String
> (0x2A26).
> (1c) Start the gateway headless and bound to 127.0.0.1. Record `left_firmware_version` and `right_firmware_version`
> from `GET /api/status`: this is the factory-firmware record. If the init fails before the version arrives (the
> readout answers the last init step, sent to the right temple only), note that no factory version was read. Note any
> onboarding screen on the lens.
> (1d) Pass: on that firmware, with no Even app or account ever used, a POSTed text renders; `glasses.mic_audio` frames
> decode with liblc3 (count decoded 10 ms frames per second against 100; the gateway drops a notification identical to
> the previous one, so count audio notifications in `btmon` as well); `glasses.touch` events arrive.
> (1e) If (1d) fails: even-g2-js in Chrome on a laptop (its README lists Chrome on macOS, Windows and Linux; Raspberry
> Pi OS Lite has no browser, and Web Bluetooth needs the browser's device picker), then even-g2-rs `--ble` on the Pi.
> If (1b) shows 5401 outside service 6E400001, even-g2-rs needs its `SVC_UUID` changed first.
> (1f) Only if all three hosts fail: install the Even app, create the account and pair. Before accepting any update,
> record the installed version shown at My Devices > Glasses Info > Firmware Version (the factory record if (1c) gave
> none). Record the app version, the firmware offered and the prompt's options; decline the update if allowed.
> Otherwise record the version after the update and repeat (1c)-(1e). Record the version again after any onboarding.
> (1g) Do not reflash a bought unit (g2flash or any tool) before the keep-or-return decision.

*Section 2a, "One BLE host at a time" paragraph:* replace "The current G2 firmware is 2.4.0 (research/g2-display-path.md,
UNVERIFIED)" with "Even's update API was seen offering 2.5.0.14 on 2026-12-04 and 2.4.1.4 on 2026-11-19, and the offer follows
the app version (`data/lofi-order-risks.yaml#lofirisk-g2-stock-firmware-offers`, UNVERIFIED)". Replace "before any
Even-app pairing if setup allows" in section 2a, section 6 step 6 and the M27 row with "before the Even app is installed".

*Section 5d order-day checklist, item 1:* add "Do not install the Even app before M27 step 1. A rented unit may already
be onboarded or updated: record its firmware on arrival the same way."

**Order line (A): unknown, not a hold.** Order (or rent) the G2 A if M27 can run on a rental or inside the 14-day window
and the Even app is kept away until step 1. A bought unit opened for M27 may be refunded less, and shipping is lost
(research/g2-display-path.md, "G2 A returns" row); a rental avoids that but may arrive already onboarded or updated.
Sources: [1]-[12], `lofirisk-g2-stock-firmware-offers`,
`lofirisk-g2-first-setup`, `lofirisk-gateway-ea00f2b`. **Settled by M27 step 1** ((1c) factory version, (1d) pass).

### B. Shared radio (kill fact d; design.md M1 "full load")

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Radio | Infineon CYW43455, "the chip itself is unchanged" from Pi 4, on its own switched power rail, SDIO DDR50 | [19] | 2026-12-05 | S |
| Transports | BT on HCI UART `uarta` (`brcm,bcm43438-bt`, 3,000,000 baud, RTS/CTS); WLAN on `sdio2` | [20] | 2026-12-05 | R |
| Coexistence on | NVRAM `btc_mode=1` and "Improved Bluetooth coexistence parameters from Cypress" (`btc_params8=0x4e20`, `btc_params1=0x7530`, `btc_params50=0x972c`); the Pi 5 file points to it | [21] | 2026-12-05 | R |
| Cost of those parameters | Raspberry Pi engineer, on a CYW43436 (Zero 2 W): less BT stutter "at the cost of a large reduction in throughput while there is Bluetooth traffic"; "worse for some channels than others" | [22] | 2026-12-05 | S, analogy (other chip) |
| Bleak (the gateway's BLE library) | on Pi built-in radios, "Not connected" errors (HCI 0x3e, "Software caused connection abort") and missed advertisements "may be due to wifi interference on the chip level"; test with `rfkill block wlan`; work around with "a USB Bluetooth adapter" | [25] | 2026-12-05 | R |
| Field reports | Pi 3: a BLE connection attempt gave > 99% Wi-Fi packet loss (#1444, open); Pi 3: A2DP underruns, `btc_mode=0` "also parks BT TX" (#1402); Pi 4: BLE aborts with Wi-Fi on, near 100% success with it off (connectedhomeip #16178) | [23][24] | 2026-12-05 | S, `UNVERIFIED` |
| Pi 5 measurement | none found (BLE loss, latency or Wi-Fi throughput under combined load) | [22] | 2026-12-05 | S (absence), `ASSUMED` until M1 |
| 5 GHz | a common community fix; no Raspberry Pi text says 5 GHz removes the penalty. Counter-report: Pi 3B+ audio choppy with Wi-Fi on 5 GHz and wlan0 down, fixed by lowering the BT UART baud | [36] | 2026-12-05 | E / S, **`CONFLICT`** |
| Antenna | one dual-band antenna shared by BT and WLAN; whether BT runs concurrently with 5 GHz WLAN is in datasheet §5.9, not readable | [35] | 2026-12-05 | E |
| LE PHY | 1M only (no 2M or Coded) | [35] | 2026-12-05 | E |
| Gateway load | two BLE links (one per temple), each subscribed to control notify 5402 and audio notify 6402; audio notifications cut to ≤ 200 B, dropped below 40 B or when identical to the last | [3] | 2026-12-05 | R |
| LC3 stream | 16 kHz, 10 ms, 40 B per frame → **100 frames/s, 32 kbit/s** per streaming temple (arithmetic); **20-100 notifications/s** depending on 1-5 frames per notification (inference). Another host's README describes "the 205-byte microphone data bursts", which fits 5 frames per notification, about 20/s (inference) | [4][3][63] | 2026-12-05 | R / F / `UNVERIFIED` |
| Linux LE defaults | discovery scan window = interval = 11.25 ms and connect scan 60/60 ms (100% duty while scanning or connecting); connection interval 30-50 ms; supervision timeout 420 ms; all settable in BlueZ `main.conf` [LE] | [26][27] | 2026-12-05 | R |
| G2's requested parameters | community map: interval 7.5-30 ms (typical), latency 0, supervision timeout 2000 ms, MTU 512; setup not stated. At 7.5 ms each temple needs a connection event 4-6.7 times as often as at the kernel's 30-50 ms (arithmetic) | [8] | 2026-12-05 | F, `UNVERIFIED` (btmon in M1 confirms) |
| Camera link as a radio source | Camera Module 3 "might emit radio-frequency interference (RFI) at a harmonic of the Camera Serial Interface (CSI) clock rate … in a range to interfere with GPS L1 frequencies (1575 MHz)"; whether a harmonic reaches 2.4 GHz is not stated. The imx708 overlay offers `link-frequency` 447, 450 (default) or 453 MHz | [64][65] | 2026-12-05 | F |

**Risk.** The 32 kbit/s mic stream is small. The documented failure on these combo chips is arbitration, not
bandwidth: missed connection events, connection aborts and missed advertisements on the BLE side, and Wi-Fi loss on
the other. Inference, not measured: every scan or reconnect holds the 2.4 GHz front end for its whole window, and a
stall longer than the supervision timeout drops a temple (420 ms at the kernel default; 2000 ms if the G2's
community-mapped value applies). If BlueZ accepts the G2's 7.5 ms interval on both temples, each link needs a slot
4-6.7 times as often as at the default (arithmetic), leaving the arbiter less time for Wi-Fi. Body shadowing on the path
from the belt pouch (design.md section 4, cable C2 "down the back to the pouch") to the temples is unmeasured
(`ASSUMED`, `lofirisk-g2-ble-load-on-pi.worn_link_margin`); it would cause the same failures on the on-board radio and a
dongle. For the build that means LC3 gaps (Vosk misses "next"), cue latency spikes (M1 p95), dropped temples and slower
2.4 GHz crop uploads (M2).

**Mitigations.**

| Mitigation | Cost | Effect | Evidence | Catch |
|---|---|---|---|---|
| Wi-Fi off (`rfkill block wlan`) | $0 | removes the coexistence penalty | Bleak's own test [25] | no internet, so the Haiku checks stop; a diagnostic, not a mode |
| Site Wi-Fi or hotspot on **5 GHz** | $0 | Wi-Fi leaves the 2.4 GHz band | community reports [36] (E) | the shared antenna's 5 GHz arbitration is unread; one counter-report; a deployment rule, not a part |
| BlueZ `main.conf` [LE] tuning | $0 | shorter scan windows, longer supervision timeout | [26][27] | effect unmeasured; a longer timeout slows detection of a real loss |
| **USB BLE dongle** (RTL8761BU, e.g. TP-Link UB500) | **$12.99** B&H to **$30.99** Staples (E) | a second radio; Bleak's and the Matter project's workaround | [25][24][33] | see the budget and current rows below; body shadowing applies to it as well |

USB dongle details:

- **Driver.** The Pi kernel (rpi-6.12.y) lists the RTL8761BU IDs 2357:0604, 2357:0607, 0b05:190e and 0bda:8771 [30]; the
  ID-to-product mapping (UB500, ASUS USB-BT500) is an extract [33].
- **Pi 5 firmware bug.** "RTL: download fw command failed (-110)" came from RP1 DMA corruption. It was fixed by an RP1
  firmware update in the Pi 5 bootloader; the issue was closed 2024-11-10 and the dongle was reported working on
  2024-11-12 [31] (R). Update the bootloader EEPROM first.
- **Adapter choice.** Bleak uses "the first powered Bluetooth adapter" [25] and the gateway passes no adapter [3]. Set
  `dtoverlay=disable-bt` and run `systemctl disable hciuart` [29].
- **USB current limit.** On the FC41's 5 V 3 A the Pi 5 gives downstream USB 600 mA [28], shared with the fan connector
  (design.md kill fact d); the case fan's typical draw is 60 mA [28]. A USB 2.0 bus-powered device is capped at 500 mA
  (Linux device-side code [32], an indirect source). So a compliant USB 2.0 dongle plus the fan at its typical draw is
  about 560 mA, below 600 mA (inference; the official case fan's typical 60 mA is a proxy for the Active Cooler, whose
  maximum and inrush are not published, so this is not an upper bound). No retail dongle's draw is published [37];
  meter it with the M16 USB-C meter. Use a
  black USB 2.0 port (USB 3.0 raises 2.4 GHz noise, Intel, E [34]). Leave `usb_max_current_enable` unset: nothing needs
  more than 600 mA.
- **Budget.** Section 5b puts each line at the highest US price seen for the same SKU from the maker, an authorised
  reseller or a first-party US retailer. For the dongle that is $22.22 (Barcodes Inc) to $30.99 (Staples US) in
  extracts, so fitted it takes the worst case to **$1,006.49-1,015.26, over $1,000** (arithmetic: $984.27 + $22.22 and
  $984.27 + $30.99). At order prices (B&H $12.99) the order total is $965.43 and $34.57 of the $47.56 order-price headroom is left.
  It also competes with the section 5e confirm switch and the $3.59 MCR cord 222 contingency (section 1a) for the
  $15.73 worst-case headroom. **Do not put it on the order sheet;** buy it only if M1 fails on both bands, and then
  apply a named cut.

**Proposed M1 edit (designer):** after "Run under full load …", add: "Repeat under three radio conditions: Wi-Fi blocked
(`rfkill block wlan`), Wi-Fi on 2.4 GHz and Wi-Fi on 5 GHz, each with the camera streaming 4608 x 2592 through U6248.
Run each condition worn, with the Pi in the belt pouch (section 4, cable C2), for 30 min of bench motions including
head turns and bending, and again with the pouch moved to the front hip. Log with `btmon` each temple's connection
interval, peripheral latency, supervision timeout, PHY and data length. Count temple disconnects over 30 min and decoded
LC3 frames per second (M27 (1d)), and time the M2 crop upload on each band. Pass on each condition: M1's p95 line, 0
temple disconnects in 30 min, and decoded LC3 frames ≥ 99 per second in every minute (ASSUMED thresholds; the designer
replaces them with the frame-loss rate at which Vosk still recognises the command words). If BLE drops only while the
camera streams, retry with `dtoverlay=imx708,link-frequency=447000000`. If 2.4 GHz fails and 5 GHz passes, 5 GHz site
Wi-Fi or a 5 GHz hotspot becomes a deployment rule. If both fail, fit an RTL8761BU USB dongle in a USB 2.0 port (EEPROM
updated, on-board BT disabled), meter it with the M16 meter, apply a named cut (the worst case goes over $1,000) and
re-run."

**Order line (B): go.** The risk is real on Pi combo radios ([21][25], `lofirisk-pi5-cyw43455-coexistence`,
`lofirisk-pi-ble-wifi-degradation-reports`) but has $0 mitigations and a $12.99-30.99 fallback that stays off the order
sheet and would need a named cut if fitted (`lofirisk-usb-ble-dongle-rtl8761bu`). **Settled by M1** under the three
radio conditions, worn and with the camera streaming, with the M27 (1d) frame count and M2.

### C. Camera link (kill facts b and c; M3, M10, M17)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Compatibility | U6248 "works out of the box with … Raspberry Pi Official camera module V1/V2/HQ/V3"; "No extra software/configuration is needed"; platforms include Raspberry Pi 5; up to 15 m | [38] | 2026-12-05 | R |
| Vendor note | "Now you can use Arducam IMX708 Camera module with Ethernet cable extension kit on Pi" (What's New, May 25th, 2023). It may announce U6279 rather than V3 on U6248: U6279's images sit under `wp-content/uploads/2023/05` and its slug names Camera Module 3; U6248's sit under `2022/03` with file names listing V1/V2/HQ (inference). Not counted as U6248 evidence | [41][38] | 2026-12-05 | R, F, `UNVERIFIED` |
| V3 features | "To make the most enthralling features (HDR/PDAF/etc.) of the V3 camera more versatile, we have … adapters that extend them to 5/15 meters" (a claim, not a test) | [39] | 2026-12-05 | R |
| Autofocus through U6248 tested | **no published test or user report either way** | [38][39] | 2026-12-05 | R (absence), `ASSUMED` |
| Lens motor path | VCM `dongwoon,dw9817-vcm` at I2C **0x0c** on the same camera I2C bus as the sensor (0x1a); both on `cam1_reg`; linked by `lens-focus` | [42] | 2026-12-05 | R |
| VCM driver | the dw9817 compatible is served by the **dw9807** driver (i2c driver name `dw9807`). Probe does no I2C transfer and logs nothing on success, so a bound driver only shows the overlay loaded. When the camera regulator switches on, it writes the VCM control register and logs "I2C write CTL fail" if that fails | [66] | 2026-12-05 | F |
| What a kit must carry | 2 data lanes + clock, CAM_IO0 ("Typically … an active-high power enable"), CAM_IO1, SCL, SDA, 3V3 | [46] | 2026-12-05 | R |
| Link rate | 2 lanes at 450 MHz (900 Mbit/s per lane) in every mode | [42][43] | 2026-12-05 | R |
| Frame rates | 4608 x 2592: 595.2 MHz / (0x3d20 x (2592 + 58)) = **14.35 fps**, RAW10 payload **1.714 Gbit/s** (95% of 1.8); 2304 x 1296: **56.02 fps** (56.023; `rpicam-hello --list-cameras` reports 56.03, rounding, `data/sensing-compute-power.yaml#rpi-camera-module-3`), 1.673 Gbit/s (arithmetic) | [43] | 2026-12-05 | R |
| Vendor fps through U6248 | not published (Arducam's IMX708 table: 2304x1296 @ 56/30 fps, 1536x864 @ 120 fps HDR) | [39] | 2026-12-05 | R |
| Tx/Rx power | **not published.** Rx board "fastened to the processor via GPIO pins" (E). Analogous THine THSER101 kit: 250 mA at 5 V from GPIO pins 2 and 4 with a V2 camera (E) | [47][48] | 2026-12-05 | E |
| Pi power docs | 600 mA is stated for "downstream USB devices"; Camera Module typical 250 mA; the PMIC ADC cannot see "USB current or anything else connected directly to 5V" | [28] | 2026-12-05 | R |
| Hot unplug | **not published.** Arducam's "ToF Camera & CSI-to-LAN Kit" getting-started guide (the U6248 kit page states no connect procedure): "Turn off your Raspberry Pi and disconnect the power supply before connecting"; Raspberry Pi: "Shut down your Raspberry Pi and disconnect it from power" | [40][46] | 2026-12-05 | R, F |
| Detection | libcamera logs "Camera frontend has timed out!", stops streaming "To allow the application to attempt a recovery"; `camera_timeout_value_ms` | [44] | 2026-12-05 | R |
| Re-init | imx708 rewrites its common registers only after a power-off; autosuspend 5000 ms. So wait > 5 s between stop and restart after a re-plug (inference) | [43] | 2026-12-05 | R / `UNVERIFIED` |
| US supply | RobotShop US $58.74; a restock notice ("Reabastecimiento pronto", "notify me") in two of three extracts; RobotShop JP "Only 1 unit left". Arducam store $49.99 on a page titled "Cable Extension Kit for RPi Camera Modules V1/V2/HQ, and 16MP/64MP/ToF Camera Module" (U6248's product name), stock not shown. Newegg $88.99 is an up-to-10 m kit (another SKU). No Amazon US, DigiKey, PiShop, UCTronics or SparkFun listing seen. Stock unread | [47] | 2026-12-05 | E |
| Non-US | The Pi Hut: GBP 48 "only 4 left" in one extract, GBP 60 incl. VAT "Only 6 units left" in another (`CONFLICT`; the record's GBP 60 stays until read); Core Electronics AUD 82.65 in stock | [47][49] | 2026-12-05 | E |
| SKU conflict | the docs call U6279 "specially designed for NVIDIA Jetson Orin Series" (no V3 listed), but its link slug is "…cable-extension-kit-for-raspberry-pi-camera-module-3-up-to-10-meter…", and the IMX708 page recommends "Ethernet Extension Kit SKU: U6279". The U6248 retail titles (RobotShop slug "…rpi-serie-v1-v2-hq…", Arducam store title) name V1/V2/HQ only, while the docs' U6248 section lists V3 and IMX708; the 2023-05-25 vendor note may refer to U6279 | [38][39][47] | 2026-12-05 | R, F, **`CONFLICT`** |
| If the CM3 needs the up-to-10 m kit | worst case $984.27 + ($88.99 Newegg extract − $58.74) = **$1,014.52, over $1,000**; design.md section 5b's "every listing of any variant" row already counts this +$30.25. Whether that kit is the CM3 kit is unconfirmed | [62][47] | 2026-12-05 | arithmetic, `UNVERIFIED` |
| Equivalents | **B0091** CSI-to-HDMI: lists "Rasberry Pi V3/Arducam IMX708 Camera" and Pi 5, "up to 3~5 meters", 27.63 x 25.00 mm; **B0439** 20 cm sensor cable (too short); **V3Link** lists IMX708 but "only release[d] … for Arducam IMX219"; GMSL2 kits IMX219/IMX477 only | [41] | 2026-12-05 | R (GMSL2: S) |

**Reading.**

1. **Autofocus.** Untested. The VCM sits on the sensor's own I2C bus and regulator, so a kit that lets the sensor
   probe also reaches the VCM unless its I2C bridge filters addresses (not published). Against that, Arducam's own
   IMX708 page points CM3 users to U6279, not U6248. M3 settles it; Arducam's written SKU answer settles which kit to
   buy.
2. **Full-resolution rate.** No extra link demand: both modes run the same 1.8 Gbit/s link, so any imx708 stream through
   the kit already exercises the full lane rate. What remains is bit errors and dropped frames over 2.13 m of Cat6 (M3).
3. **Power.** Unpublished. If the Rx board takes 5 V from the header, it sits outside the stated 600 mA USB limit but
   inside the 15 W source, and the PMIC ADC cannot see it. M17 must therefore meter at the bank with the inline USB-C
   meter, not with `vcgencmd pmic_read_adc`. The design's 1.0 W extender stays `ASSUMED`.
4. **Hot unplug.** The design's live RJ45 breakaway (section 4) is outside both vendors' power-off instructions. Software
   detection exists (libcamera). Recovery needs a stop, a wait over 5 s and a restart.
5. **Supply.** A risk, not a kill: two US-priced first-party or authorised listings (Arducam $49.99, RobotShop $58.74)
   were seen, stock unread. A camera-kit delay does not hold up M27 step 1 or most of M1 (inference: those use the
   display and BLE path, not the camera; M1's camera-streaming condition waits for the kit).

**Proposed edits (designer).**

- *Section 6 step 3 / M3, after `--list-cameras`:*
  - `ls /sys/bus/i2c/drivers/dw9807/` must list the VCM device (address `000c`). The dw9817 compatible binds to the
    driver named `dw9807`, which logs nothing on success and does not touch the bus at probe [66], so this shows only
    that the overlay loaded. After the autofocus run, `dmesg | grep -i dw9807` must show no "I2C write CTL fail" or
    "I2C failure" line.
  - `rpicam-still --autofocus-mode auto --metadata -` aimed at a label at 150 mm, then at 400 mm (not at the 10 cm
    minimum focus, where autofocus may sit at its end stop). `LensPosition` is in dioptres [44], so expect about 6.7,
    then about 2.5.
  - `--lens-position 0` against `--lens-position 10` must give a visible focus change ([45] lists all three options).
  - Run 10 min at 4608 x 2592: count frames against 14.35 fps and grep the log for "frontend has timed out".
  - If auto-detect fails on CAM/DISP 0: `camera_auto_detect=0` and `dtoverlay=imx708,cam0` [39].
- *M17, add:* "After each of the 10 live unplugs, the app recovers with no reboot: stop the camera, wait > 5 s, restart,
  get a full-resolution frame. Meter at the bank with the inline USB-C meter, with and without the kit (a header-fed Rx
  board is invisible to `vcgencmd pmic_read_adc`)."
- *Section 5d, item 4, line 6:* "Before ordering line 6, ask Arducam in writing which SKU is the Raspberry Pi Camera
  Module 3 kit. Read RobotShop's U6248 page and the Arducam store link
  (https://www.arducam.com/product/15-meter-cable-extension-kit-2/, the U6248 link in [38]) for stock. Do not substitute
  U6279 until Arducam confirms it; if it is the CM3 kit at Newegg's $88.99 (extract), the worst case is $1,014.52 and a
  named cut is needed. If no US seller ships U6248, order the other lines and raise a designer item: B0091 (HDMI,
  3-5 m) changes cable C2, the length budget and the RJ45 breakaway."

**Order line (C): unknown (which SKU, autofocus, supply); not a hold for the other 13 lines.** Arducam's kit page
lists CM3 and Pi 5 support on U6248 with no configuration [38], but its IMX708 page recommends U6279, a "Camera Module 3
up to 10 meter" kit [39], and the U6248 retail titles name V1/V2/HQ only [47]. Order the other 13 lines; order line 6
once Arducam names the CM3 kit in writing (or the order-day page read settles it). If the CM3 needs the 10 m kit at
Newegg's $88.99 (extract), the worst case is $1,014.52 (> $1,000), so a named cut is needed (B-53(1) rule).
Autofocus, drops, power and hot-unplug recovery are **settled by M3, M17 and M10**. Supply: read the two seller pages on
order day (`lofirisk-u6248-us-supply`). If neither ships, line 6 alone holds.

### D. Wear-gate route (B-67 remainder; design.md M12-HF and section 6a)

| Fact | Value | Source | Seen | Mark |
|---|---|---|---|---|
| Cadex EN 168 headform | small and medium; **quote only**; also an unpriced "Modified EN 168 Headform for Photometry" | [54][61] | 2026-12-05 | E |
| Humanetics | no eyeglass-headform price; FOCUS-50M and FOCUS-5F are instrumented and unpriced | [55] | 2026-12-05 | E |
| Marketplaces | no priced EN 168 or ISO 18526-4 headform found (Alibaba, Made-in-China) | [55] | 2026-12-05 | E (absence), `ASSUMED` until a dated quote |
| ISO 18526-4 | the document costs USD 106 (PECB), USD 127.06, GBP 232 (BSI); not a headform | [56] | 2026-12-05 | E |
| EN 168 status | DIN EN 168:2002-04 listed as withdrawn, replaced by EN ISO 18526-3/-4; Z87.1-2020 Annex B still cites EN 168:2001 §17 | [57][61] | 2026-12-05 | E |
| Lab per-test price | **none published** (ICS, Colts, Intertek, QIMA, SGS quote on request) | [59][61] | 2026-12-05 | E |
| Nearest published lab fee | SEI/NOCSAE schedules effective 2025-01-01. ND045-17 (lacrosse face protectors): $360 near the ICS Laboratories heading, but the table prices per size (e.g. projectile tests $150 for 5 face protectors per size) and the lab mapping is unclear; per-size totals $325-415 in a red-team extract. ND035-11 (hockey face protectors): $455 with ICS, unit not confirmed. Scout 4's extract read both as ICS "per model" (**`CONFLICT`**). SEI adds 10%: **$357.50-500.50** (arithmetic). Sports face protectors, **not** a §9.10 price | [58] | 2026-12-05 | E, F |
| Z87.1-2020 §2.3.3-2.3.4 | "Compliance with this standard cannot always be assured when components are replaced or accessories are added"; "Non-compliant components shall not be used with ANSI/ISEA Z87.1-compliant components"; a component is "A functional part … addressed by the performance requirements … (e.g. lens, frame, crown)" | [50] | 2026-12-05 | R |
| §2.4 | interpretations "in writing … to the secretariat (isea@safetyequipment.org)" | [50] | 2026-12-05 | R |
| ISEA interpretations | four, all for the 2010 edition (Rx lens mounting ×2, marking sequence, high-mass secondary impacts); none on electronic eyewear or OTG | [51] | 2026-12-05 | S |
| ISEA selection guide (2016) | corrective-lens wearers "should either wear eye protection that incorporates the prescription … or wear additional eye protection over their prescription lenses"; nothing on electronics | [52] | 2026-12-05 | S |
| SEI guidance | none found (bulletins 14, 16, 20 and 29 on www.seinet.org unreadable) | — | 2026-12-05 | `ASSUMED` until the bulletins or ISEA's §2.4 answer (B-71) are read |
| Makers' route | certify the smart eyewear itself (Lucyd Armor claim; Epson Moverio BT-350 "ANSI Z87.1 Edition", discontinued) | [60] | 2026-12-05 | E |
| Z87.1-2025 | published 2026-01-08 (ISEA release post: "Updated performance language for impact testing, lens performance, and minimum coverage"); ISEA's standard page (modified 2026-11-13): "Updated testing language for impact resistance, lens haze, and minimum coverage requirements to support consistent testing"; text $65 from ISEA, not on an allowed host | [53][61] | 2026-12-05 | F (both read via the WordPress API) |
| Wear gate and purchase | "No bench or aircraft use until the user's wear-gate records are complete" (section 6 step 9) | [62] | 2026-12-05 | R |

**Routes, cheapest first** (the cycle-3 analysis in `research/lofi-first-article-kit.md` F1 stands; this adds the prices
looked for):

1. **Site safety officer accepts a mannequin measured against Figure B1** (B-53(4)): a retail mannequin head (unpriced:
   `ASSUMED`, a dated retail price replaces it) plus the probe and calipers already priced; a site acceptance record,
   not a §9.10 result.
2. **A lab runs the one-device §9.10 test** on its own EN 168 headform: no published price. The nearest published SEI
   sports face-protector fees ($357.50-500.50 with SEI's surcharge, per size, lab mapping unclear) are an order of
   magnitude only.
3. **Buy a Cadex EN 168 medium headform:** quote only.

**Cheapest next steps (user, B-53 / B-71):**

- Buy and read the Z87.1-2025 text ($65) before buying any headform, because ISEA says 2025 updated the testing
  language for minimum coverage (standard page) and the "performance language for … minimum coverage" (release post).
- Send written quote requests: Cadex (EN 168 medium, SB078 or its current part, with lead time), and ICS, Colts and
  Intertek (one-device §9.10 test on G2 + OG110AF as worn).
- The §2.4 interpretation request is already in B-71.

**Order line (D): go for the order.** The wear gate blocks bench and aircraft use, not purchase [62]. **Route cost:
unknown** (`lofirisk-z87-headform-price`, `lofirisk-z87-lab-route`: both `ASSUMED` until a dated quote). **Settled by
M12-HF**, with M26, M12, NO-ATTACH and the 1910.132(d)(2) site acceptance, in the user's wear-gate records.

### E. Kill-fact table for the order decision

| Kill fact | Finding | Source | Effect on ordering | Settling M-test |
|---|---|---|---|---|
| (a) Text path on the delivered firmware | Newest offered firmware 2.5.0.14 (seen 2026-12-04), offers follow the app version; no host states support past 2.4.0.24; no report of a never-onboarded unit; the gateway marks onboarding done, authenticates with no account-derived field and reads the firmware with no app (if its init completes); Even blames most early connection failures on stale firmware (E) | [1]-[12]; `lofirisk-g2-stock-firmware-offers`, `lofirisk-g2-first-setup`, `lofirisk-gateway-ea00f2b`, `lofirisk-community-hosts-firmware` | **unknown** (not a hold): go on a rental or inside the 14-day window, with the Even app kept away until step 1 | **M27 step 1** (1c)-(1d); then M1 |
| (d) Shared radio (BLE + Wi-Fi on one CYW43455) | Coexistence on; Bleak documents Wi-Fi interference on Pi radios; no Pi 5 measurement; G2 may request a 7.5 ms interval (community map); body shadowing from the belt pouch unmeasured; $0 mitigations; a dongle ($12.99-30.99, E) would take the worst case over $1,000 ($1,006.49-1,015.26); about 560 mA with the fan at typical draw (inference) | [8][20]-[33][64]; `lofirisk-pi5-cyw43455-coexistence`, `lofirisk-pi-ble-wifi-degradation-reports`, `lofirisk-g2-ble-load-on-pi`, `lofirisk-usb-ble-dongle-rtl8761bu` | **go** (dongle not on the order sheet; a named cut if fitted) | **M1** under three radio conditions, worn, camera streaming; M27 (1d) frame count; M2; M16 if a dongle is fitted |
| (b) Camera: autofocus and full-res fps through the extender | CM3 listed compatible on U6248, but Arducam's IMX708 page recommends U6279; autofocus through the kit untested (VCM on the sensor's I2C bus); full-res 14.35 fps needs no more link rate than binned | [38]-[45][66]; `lofirisk-u6248-cm3-autofocus`, `lofirisk-u6248-link-rate` | **unknown, not a hold** for the other 13 lines; line 6 waits for Arducam's written SKU answer | **M3** with the autofocus steps |
| (c) Extender: power, hot unplug, supply | Power and hot-unplug tolerance unpublished, vendors say connect with power off; two US-priced listings (Arducam $49.99, RobotShop $58.74), stock unread, a restock notice in two of three RobotShop extracts; U6279 SKU conflict; the 10 m kit would put the worst case at $1,014.52 | [40][44][46][47]; `lofirisk-u6248-power-and-hot-unplug`, `lofirisk-u6248-us-supply`, `lofirisk-camera-extension-equivalents` | **unknown** (SKU and supply): read the two seller pages on order day; if none ships, line 6 alone holds | **M17** (with recovery), **M10** |
| Wear-gate route (M12-HF, B-67) | No dated headform or lab price; nearest analog SEI sports face-protector fees $357.50-500.50 (per size, lab mapping unclear, E); no ISEA or SEI text found on electronics under OTG; ISEA says Z87.1-2025 updated minimum-coverage testing language | [50]-[61]; `lofirisk-z87-headform-price`, `lofirisk-z87-lab-route`, `lofirisk-z87-electronic-otg-guidance` | **go** (blocks use, not purchase); route cost **unknown** | **M12-HF** (with M26, M12, NO-ATTACH, site acceptance) |

## Implications

**LoFi (≤ $1k)**

- **B-53(1): no kill fact found blocks the order this month.** Rent, or buy inside the 14-day window. Keep the Even app
  off every phone until M27 step 1 has recorded the factory firmware and tried the gateway.
- **Designer item (next cycle):** apply the M27 step-1, M1, M3, M17 and section 5d edits above. Update the section 2a
  firmware sentence.
- **Budget:** the USB dongle is a contingency, not a line. If M1 forces it, the worst case goes from $984.27 to
  $1,006.49-1,015.26 (a named cut needed); it also competes with the section 5e confirm switch and the cord 222
  contingency for the same headroom. If Arducam names the up-to-10 m kit as the CM3 kit, the worst case is $1,014.52
  (a named cut needed).
- **Data owners (report only):** `data/g2-display-path.yaml#g2path-community-ble-path.current_consumer_firmware` is
  stale (2.4.0 vs 2.5.0.14 seen offered). For `data/lofi-parts.yaml#arducam-lan-extension-kit-u6248`, two Pi Hut
  extracts disagree (GBP 48 / 60): keep GBP 60 until read. Its price_src already records the restock notice.

**HiFi (≤ $10k)**

- No G2, Pi 5 or U6248 in HiFi, so A-C do not apply.
- D applies to the HiFi goggle route as well: no ISEA or SEI text covers electronics under an OTG protector or goggle,
  Z87.1 §2.3.3 warns about added accessories, and the Z87.1-2025 coverage text is unread. The §2.4 interpretation
  request (B-71) serves both tracks.

## Open questions (each with what settles it)

1. Can a G2 A that never met the Even app be driven by men-g2-ble-gateway after its onboarding skip? M27 step 1 (1d).
2. Which firmware does a new unit ship with? `GET /api/status` in M27 (1c). For a rental, the same read on arrival.
3. Can the post-pairing firmware update be declined, and does onboarding with the glasses out of the case avoid a flash?
   Observe in M27 (1f). Read support article 13499311356943 and hub quickstart/hardware once support.evenrealities.com and
   hub.evenrealities.com are allowed.
4. Is Even app 2.5.0 in the stores, so that a store app now pushes 2.5.0.14? Read the store listing on order day.
5. Does any host run on 2.4.1.4 or 2.5.0.14? Watch the gateway and even-g2-js repositories; M27 settles it for the
   delivered unit.
6. Is 5401 inside service 6E400001 on hardware (even-g2-rs)? The GATT list in M27 (1b).
7. Does BT on the CYW43455 still time-share with WLAN on 5 GHz? Datasheet §5.9 (www.infineon.com), or M1 on 5 GHz
   against Wi-Fi off.
8. Confirm with `btmon` in M1 / M27 the connection parameters, PHY and data length the G2 requests from BlueZ (the
   community map says 7.5-30 ms, latency 0, 2000 ms timeout, MTU 512).
9. How much does body shadowing between the belt pouch and the temples cost the BLE links? M1 run worn (pouch at the
   back, then at the front hip).
10. What does a TP-Link UB500 draw at 5 V, and does the V2 (BT 5.3) keep ID 2357:0604? M16 meter; read the device ID with
    `lsusb`. Is `firmware-realtek` in Raspberry Pi OS Lite by default? Check on the Pi.
11. Does CM3 autofocus move through U6248? M3 autofocus steps.
12. U6248 Tx/Rx draw and feed; hot-unplug tolerance and recovery. M17.
13. Which SKU is the Raspberry Pi CM3 Ethernet kit: U6248 or U6279? Does the 2023-05-25 "IMX708 with Ethernet cable
    extension kit" note refer to U6279? Ask Arducam support in writing, or read www.arducam.com once allowed.
14. A second US seller with a read, dated U6248 price. Hosts: www.arducam.com, www.robotshop.com (both B-53).
15. Does Z87.1-2025 change the §9.10 method or the Annex B headform? Read the $65 text (user purchase).
16. Does a retail mannequin head have a dated price, and will the site safety officer accept it (route 1)? A dated
    retail price; the officer's written answer (B-53(4)).
17. Dated quotes: Cadex (EN 168 medium headform, lead time); ICS, Colts, Intertek (one-device §9.10 on G2 + OG110AF).
18. Hosts that would verify more, each with what it verifies: hub.evenrealities.com and support.evenrealities.com (setup,
    firmware-update and account-link articles); mixed-news.com (app 2.3.2 note, the web-flasher article);
    www.infineon.com (CYW43455 §5.9); argenox.com (Pi 5 BLE feature list); www.arducam.com, www.robotshop.com,
    www.uctronics.com (U6248 / U6279 SKU, price, stock, power); www.staples.com and www.barcodesinc.com (UB500 worst
    price); thinesolutions.com (THine draw); www.cadexinc.com
    (headform price); assets.contentstack.io and www.seinet.org (SEI fee schedules, bulletins); www.dinmedia.de
    (EN 168 withdrawal).

## Hosts tried, and their answers

**Worker (2026-12-05).** No host that backlog B-53 lists was fetched by the worker.

| Host | Answer |
|---|---|
| raw.githubusercontent.com | 200 for every file cited as R in [1]-[10], [20], [21], [25]-[30], [32], [42]-[46]. 404 for men-g2-ble-gateway `CHANGELOG.md` at ea00f2b, and for five guessed `raspberrypi/documentation` camera-option paths (the options were then read in rpicam-apps [45]) |
| www.evenrealities.com | 200 for /products/g2-a and /ai-glasses with curl's default user agent; 403 when a browser user-agent string was sent. No setup, account or firmware text |
| docs.arducam.com | 200: Ethernet-Extension-Kit, 12MP-IMX708, CSI-to-LAN-Kit, search/search_index.json |
| law.resource.org | 200: Z87.1-2020 PDF (1,786,075 B) |
| github.com (WebFetch) | raspberrypi/linux issue 6141: read |
| WebSearch | 4 searches (G2 firmware 2.5.0; U6248 US stock; U6248 power; G2 update prompt) |

**Fixer (2026-12-05).** No B-53 refused host was fetched.

| Host | Answer |
|---|---|
| raw.githubusercontent.com | 200: men-g2-ble-gateway @ea00f2b client.py, dev_settings.py, onboarding.py, README.md; i-soxi ble-uuids.md; ithinkthisiscool/even-g2-protocol README; g2flash README; even-g2-js README; rpi-6.12.y dw9807-vcm.c and overlays/README; raspberrypi/documentation camera-module-3.adoc. 404 for seven guessed raspberrypi/documentation camera paths |
| github.com (git, sparse clone of raspberrypi/documentation) | OK; used to find camera-module-3.adoc, then read on raw.githubusercontent.com |
| docs.arducam.com | 200: Ethernet-Extension-Kit, Tof-camera/CSI-to-LAN-Kit |
| safetyequipment.org | 200 (WordPress API: posts search "Z87.1"; page slug eye-face-protection-standard). The BRIEF and the item's scout question call it allowed; B-53 names it among hosts to allow, not as refused |
| WebSearch | 3 searches (TP-Link UB500 Staples price; SEI ND045-17 fee schedule; Even support "App And G2 Connection Failure") |

**Not tried by the worker, because B-53 lists them:** www.arducam.com, www.robotshop.com, www.newegg.com,
www.bhphotovideo.com, support.evenrealities.com, hub.evenrealities.com, enterprise.evenrealities.com, pip.raspberrypi.com
(and datasheets.raspberrypi.com, which redirects there), safetyequipment.org. The BRIEF allows safetyequipment.org and it
answered 200 to scout 4 and in cycle 2, but B-53's hosts-to-allow line names it, so the worker did not fetch it.
www.cadexinc.com was refused on 2026-12-05 (kit record) and not retried.

**Scouts (2026-12-05), as each reported:**

- **Scout 1.**
  - raw.githubusercontent.com: 200 (four MentraOS HEAD guesses 404, then found on the dev branch).
  - www.evenrealities.com: 200 for /products/g2-a, /ai-glasses and /blogs/news; 404 for /faq and /pages/faq.
  - docs.mentraglass.com: 200. docs.mentra.glass: 301.
  - **hub.evenrealities.com and support.evenrealities.com (both B-53 hosts): tried and refused** (curl 000, WebFetch
    ENOTFOUND). mixed-news.com: refused.
- **Scout 2.**
  - raw.githubusercontent.com: 200 (some guessed paths 404). github.com issues and gist.github.com via WebFetch: read.
    curl to github.com and `gh api`: 403.
  - www.raspberrypi.com via WebFetch: read. git clone of raspberrypi/documentation: OK.
  - **datasheets.raspberrypi.com: a 301 to pip.raspberrypi.com (a B-53 host), which failed (000); not retried.**
  - www.infineon.com, community.infineon.com, forum.core-electronics.com.au, argenox.com: ENOTFOUND.
  - mm.digikey.com, iarduino.ru: CONNECT refused.
- **Scout 3.**
  - docs.arducam.com: 200. raw.githubusercontent.com: 200 (develop-branch documentation paths 404).
  - api.github.com by curl: 403.
  - thepihut.com, www.welectron.com: ENOTFOUND.
  - www.uctronics.com, thinesolutions.com, cdn.shopify.com, core-electronics.com.au, www.mybotshop.de: proxy CONNECT 403.
  - Not tried (B-53): www.arducam.com, robotshop.com, newegg.com.
- **Scout 4.**
  - law.resource.org: 200. safetyequipment.org: 200 (WordPress API and the 2016 guide PDF).
  - ENOTFOUND: pronto-core-cdn.prontomarketing.com, assets.contentstack.io, www.seinet.org, blog.ansi.org,
    www.dinmedia.de, safetyware.com.
  - www.cadexinc.com: not retried.

## Sources

1. men-g2-ble-gateway README at commit ea00f2b (Bluetooth preparation, lines 95-102): https://raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway/ea00f2b56754368946d7cb53ff4f8c43b17745c8/README.md (read 2026-12-05)
2. Same commit, API.md (GET /api/status; glasses.firmware; glasses.mic_audio): https://raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway/ea00f2b56754368946d7cb53ff4f8c43b17745c8/API.md (read 2026-12-05)
3. Same commit, client.py (lines 160-174, 290-297, 455-482, 515-582, 870-906, 952, 1946-1959, 1965-1982): https://raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway/ea00f2b56754368946d7cb53ff4f8c43b17745c8/mentraos/g2/client.py (read 2026-12-05)
4. Same commit: mentraos/g2/protocol/onboarding.py, mentraos/g2/protocol/dev_settings.py (auth_cmd, lines 10-22; fixer), mentraos/g2/constants.py, example_pcm_record.py; CHANGELOG.md answers 404 (read 2026-12-05), under https://raw.githubusercontent.com/gpsnmeajp/men-g2-ble-gateway/ea00f2b56754368946d7cb53ff4f8c43b17745c8/
5. MentraOS G2.kt (dev): https://raw.githubusercontent.com/Mentra-Community/MentraOS/dev/mobile/modules/bluetooth-sdk/android/src/main/java/com/mentra/bluetoothsdk/sgcs/G2.kt (read 2026-12-05)
6. even-g2-js README: https://raw.githubusercontent.com/mrahtz/even-g2-js/HEAD/README.md (read 2026-12-05)
7. even-g2-rs: https://raw.githubusercontent.com/kenh0u/even-g2-rs/HEAD/crates/g2-cli/src/bluez.rs and .../README.md (read 2026-12-05)
8. OpenEvenSdk PROTOCOL.md section 2: https://raw.githubusercontent.com/Thepizzapie/OpenEvenSdk/HEAD/PROTOCOL.md; i-soxi UUID map: https://raw.githubusercontent.com/i-soxi/even-g2-protocol/HEAD/docs/ble-uuids.md (read 2026-12-05; its "Connection Parameters", lines 43-50, re-read by the fixer)
9. even-g2-thai firmware records: https://raw.githubusercontent.com/rayriffy/even-g2-thai/HEAD/docs/rebases/2.5.0.14.md, .../2.5.0.14.json, .../2.4.1.4.md and https://raw.githubusercontent.com/rayriffy/even-g2-thai/HEAD/docs/firmware-rebase.md (read 2026-12-05; third-party records of vendor API responses)
10. g2flash README: https://raw.githubusercontent.com/jimrandomh/g2flash/HEAD/README.md (read 2026-12-05; lines 100-102 re-read by the fixer)
11. Even Hub quickstart, hardware: https://hub.evenrealities.com/docs/get-started/quickstart/hardware (search extracts, scout 1 and worker, 2026-12-05; host refused)
12. Even support articles: https://support.evenrealities.com/hc/en-us/articles/13499311356943-Version-Update, https://support.evenrealities.com/hc/en-us/articles/17131695265295-Even-Realities-App-Displays-an-Unskippable-Forced-Upgrade-Prompt-Rendering-the-App-and-Device-Unusable, https://support.evenrealities.com/hc/en-us/articles/14834079818127-App-And-G2-Connection-Failure (search extracts 2026-12-05 by scout 1, the red team and the fixer; host refused)
13. https://mixed-news.com/en/even-realities-app-2-3-2-firmware-g2-glasses-r1-ring/ and https://mixed-news.com/en/even-realities-webflasher-official-g2-r1-firmware-no-custom-builds/ (search extracts 2026-12-05; host refused)
14. https://9to5google.com/2026/10/26/even-realities-g2-glasses-update-adds-knowledge-based/ (search extract 2026-12-05)
15. https://www.evenrealities.com/products/g2-a and https://www.evenrealities.com/ai-glasses (read 2026-12-05)
16. https://raw.githubusercontent.com/mmirman/open-g2-companion/HEAD/README.md, https://raw.githubusercontent.com/gpsnmeajp/mentra_g2_helloworld/HEAD/README.md, https://raw.githubusercontent.com/gpsnmeajp/men-g2-atoms3-hello/HEAD/README.md, https://raw.githubusercontent.com/Thepizzapie/OpenEvenSdk/HEAD/README.md (scout 1 read 2026-12-05)
17. https://raw.githubusercontent.com/NishBuilds/bambu-g2/HEAD/README.md, https://raw.githubusercontent.com/logicalpeyote777/matrix-g2/HEAD/README.md, https://raw.githubusercontent.com/pangoleen/awesome-even-realities-g2/HEAD/README.md (scout 1 read 2026-12-05)
18. research/g2-display-path.md and data/g2-display-path.yaml (repo, read 2026-12-05)
19. https://www.raspberrypi.com/news/introducing-raspberry-pi-5/ (scout 2 read via WebFetch 2026-12-05)
20. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/arch/arm64/boot/dts/broadcom/bcm2712-rpi-5-b.dts (read 2026-12-05)
21. https://raw.githubusercontent.com/RPi-Distro/firmware-nonfree/bookworm/debian/config/brcm80211/brcm/brcmfmac43455-sdio.txt and .../brcmfmac43455-sdio.raspberrypi,5-model-b.txt (read 2026-12-05)
22. https://github.com/RPi-Distro/firmware-nonfree/issues/33 (scout 2 read via WebFetch 2026-12-05); absence of a Pi 5 measurement: scout 2's four searches
23. https://github.com/raspberrypi/linux/issues/1444 and https://github.com/raspberrypi/linux/issues/1402 (scout 2 read via WebFetch 2026-12-05)
24. https://github.com/project-chip/connectedhomeip/issues/16178 (scout 2 read via WebFetch 2026-12-05)
25. Bleak: https://raw.githubusercontent.com/hbldh/bleak/develop/docs/troubleshooting.rst and https://raw.githubusercontent.com/hbldh/bleak/develop/bleak/backends/bluezdbus/manager.py (read 2026-12-05)
26. https://raw.githubusercontent.com/torvalds/linux/master/include/net/bluetooth/hci_core.h (lines 2484-2493) and https://raw.githubusercontent.com/torvalds/linux/master/net/bluetooth/hci_core.c (lines 2533-2547) (read 2026-12-05)
27. https://raw.githubusercontent.com/bluez/bluez/master/src/main.conf ([LE], lines 192-241; read 2026-12-05)
28. https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc (lines 76-116, typical-draw table, line 229; read 2026-12-05)
29. https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/computers/configuration/interfaces.adoc (disable-bt, lines 457-477; read 2026-12-05)
30. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/drivers/bluetooth/btusb.c (lines 796-807; read 2026-12-05)
31. https://github.com/raspberrypi/linux/issues/6141 (read via WebFetch 2026-12-05)
32. https://raw.githubusercontent.com/torvalds/linux/master/drivers/usb/gadget/composite.c (encode_bMaxPower, lines 529-548; read 2026-12-05)
33. TP-Link UB500 prices: https://www.bhphotovideo.com/c/product/1669797-REG/tp_link_ub500_bluetooth_5_0_nano_usb.html/specs ($12.99), https://www.newegg.com/tp-link-ub500/p/1GK-004M-00031 ($20.49), https://www.ebay.com/p/6061530447 ($19.99), https://www.barcodesinc.com/tp-link/part-ub500.htm ($22.22), https://www.staples.com/product_24556075 ($30.99; red-team and fixer extracts); ID mapping: wiki.gentoo.org/wiki/UB500, Launchpad bug 1976613 (scout 2 search extracts 2026-12-05)
34. https://www.intel.com/content/www/us/en/content-details/841692/usb-3-0-radio-frequency-interference-impact-on-2-4-ghz-wireless-devices-white-paper.html (search extract 2026-12-05)
35. https://www.infineon.com/cms/de/product/wireless-connectivity/airoc-wi-fi-plus-bluetooth-combos/cyw43455/ and https://argenox.com/library/bluetooth-low-energy/using-raspberry-pi-ble (search extracts 2026-12-05; hosts ENOTFOUND)
36. https://github.com/nicokaiser/rpi-audio-receiver/issues/38 (scout 2 read via WebFetch 2026-12-05); https://forum.core-electronics.com.au/t/pi-4-bluetooth-drops-out-when-wifi-connected/11552 and community.home-assistant.io threads (search extracts)
37. https://www.lb-link.com/M8761BU2-1T1R-B5-0-Module-pd589416668.html (search extract 2026-12-05)
38. https://docs.arducam.com/Camera-Extension-Solution/Ethernet-Extension-Kit/ (read 2026-12-05)
39. https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/12MP-IMX708/ (read 2026-12-05)
40. https://docs.arducam.com/Raspberry-Pi-Camera/Tof-camera/CSI-to-LAN-Kit/ (read 2026-12-05)
41. https://docs.arducam.com/search/search_index.json (What's New 2023-05-25; HDMI-Extension-Kit; Sensor-Extension-Cable; V3Link; read 2026-12-05; GMSL2 section read by scout 3)
42. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/arch/arm/boot/dts/overlays/imx708.dtsi and .../imx708-overlay.dts (read 2026-12-05)
43. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/drivers/media/i2c/imx708.c (mode table lines 672-715; lines 1493-1524, 1679, 2043; read 2026-12-05)
44. https://raw.githubusercontent.com/raspberrypi/libcamera/main/src/libcamera/pipeline/rpi/common/pipeline_base.cpp (lines 1167, 1388-1396) and https://raw.githubusercontent.com/raspberrypi/libcamera/main/src/libcamera/control_ids_core.yaml (LensPosition, lines 1027-1050) (read 2026-12-05)
45. https://raw.githubusercontent.com/raspberrypi/rpicam-apps/main/core/options.cpp (list-cameras, autofocus-mode, lens-position, metadata; read 2026-12-05)
46. https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/accessories/camera/install.adoc (line 29) and .../pinouts.adoc (read 2026-12-05)
47. U6248 supply extracts (2026-12-05): https://www.robotshop.com/es/products/kit-de-extension-de-cable-arducam-para-modulos-de-camara-rpi-serie-v1-v2-hq-arducam, https://www.arducam.com/?p=95847, https://www.arducam.com/?p=81345, https://www.newegg.com/p/3C6-02VD-009A9, https://thepihut.com/products/arducam-lan-cable-extension-kit-for-raspberry-pi-camera, https://core-electronics.com.au/cable-extension-kit-for-rpi-camera-modules-v1v2hqarducam-series.html
48. https://thinesolutions.com/thser101-faq and https://cdn.shopify.com/s/files/1/0176/3274/files/THSER101.pdf (scout 3 search extracts 2026-12-05; hosts refused)
49. data/lofi-parts.yaml#arducam-lan-extension-kit-u6248 (repo)
50. ANSI/ISEA Z87.1-2020: https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf#page=8 (sections 2.3.3-2.4 and definitions; read 2026-12-05)
51. https://safetyequipment.org/ansi-isea-z87-accredited-standards-committee/ (scout 4 read via https://safetyequipment.org/wp-json/wp/v2/pages, 2026-12-05)
52. https://safetyequipment.org/wp-content/uploads/2022/10/ISEA-EF-2016-Selection-and-Use-1-1.pdf (scout 4 read 2026-12-05)
53. https://safetyequipment.org/isea-releases-updated-ansi-isea-z87-1-standard-for-eye-and-face-protection/ (2026-01-08; read via the WordPress API in cycle 2, by scout 4 and by the fixer on 2026-12-05) and https://safetyequipment.org/eye-face-protection-standard/ (modified 2026-11-13; fixer read via the WordPress API 2026-12-05); data/eye-protection-integration.yaml#eyepro-z87-1-editions
54. https://www.cadexinc.com/equipment/headforms/en168-headform/ and https://www.cadexinc.com/equipment/headforms/photometry-test-headform/ (search extracts 2026-12-05)
55. https://www.humaneticsgroup.com/products/anthropomorphic-test-devices/aerospace-military/focus-headform/focus-50m-headform and .../specialty/headforms/focus-5f-headform/focus-5f-headform; https://m.made-in-china.com//product/Helmet-Drop-Izod-Impact-Testing-Machine-2013968285.html (search extracts 2026-12-05)
56. https://store.pecb.com/products/standard-iso-18526-4, https://www.en-standard.eu/iso-18526-4-2020-eye-and-face-protection-test-methods-part-4-headforms/, https://shop-checkout.bsigroup.com/products/eye-and-face-protection-test-methods-headforms (search extracts 2026-12-05)
57. https://www.dinmedia.de/en/norm/din-en-168/43574016 (search extract 2026-12-05)
58. SEI/NOCSAE fee schedules: https://assets.contentstack.io/v3/assets/bltd03f75990e2d722f/bltf54fd1150d06f696/698d79f690f7eb1e6a7633bf/ND045-17_Lacrosse_Face_Protectors.pdf and https://assets.contentstack.io/v3/assets/bltd03f75990e2d722f/blt3e8297c8503cb5fa/698d79f390f7eb613f7633bb/ND035-11_Hockey_Face_Protectors.pdf (search extracts 2026-12-05 by scout 4, two red-team lenses and the fixer; per-size tables, lab mapping unclear; host ENOTFOUND)
59. https://www.qima.com/testing/eyewear/ansi-standard-for-safety-glasses and https://intertek.com/textiles-apparel/protective-apparel/ppe-eyewear-testing (search extracts 2026-12-05)
60. https://lucyd.co/blogs/news-media/ansi-z87-1-explained-what-makes-safety-glasses-actually-safe and https://epson.com/For-Work/Wearables/Smart-Glasses/Moverio-BT-350-Smart-Glasses-ANSI-Z87-1-Edition/p/V11H837120 (search extracts 2026-12-05)
61. data/lofi-first-article-kit.yaml#kit-cadex-en168-headform-medium, data/eye-protection-integration.yaml#eyepro-z87-test-labs and research/lofi-first-article-kit.md F1 (repo, read 2026-12-05)
62. designs/lofi/design.md (sections 1a, 2, 2a, 4, 5a-5e, 6 step 9, 6a, 8; repo, read 2026-12-05)
63. https://raw.githubusercontent.com/ithinkthisiscool/even-g2-protocol/HEAD/README.md (lines 3-18; fixer read 2026-12-05)
64. https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/accessories/camera/camera-module-3.adoc (line 27, RFI note; fixer read 2026-12-05)
65. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/arch/arm/boot/dts/overlays/README (imx708 Params, link-frequency; fixer read 2026-12-05)
66. https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/drivers/media/i2c/dw9807-vcm.c (lines 176, 204-226, 313-317, 319-385, 446; fixer read 2026-12-05)
