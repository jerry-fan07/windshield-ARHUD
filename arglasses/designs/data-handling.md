# Site data-handling sheet: LoFi rev 1.3 and HiFi rev 2.1

For a host site's IT, security or privacy review, and as the privacy plan an IRB reads under 45 CFR 46.111(a)(7).
Draft of 2026-12-05 (cycle 5, critique c005 #9 and #12). It describes the designs as written in
`designs/lofi/design.md` and `designs/hifi/design.md`, and changes neither. Facts and sources are in
`data/human-subjects.yaml` (`dh-*`, `hs-*`). Background and the IRB path are in `research/human-subjects-path.md`.
Code that enforces the rules below is marked **(to build)**: it does not exist yet.

## 1. What is captured, and where it goes

| Tier | Data | Rate or size | Processed | Leaves the site? To whom | Kept |
|---|---|---|---|---|---|
| LoFi | Head-camera frames (Camera Module 3 on the head strap) | 4608 x 2592 px at up to 14.35 fps (`params.yaml` camera.res_h_px, camera.fps; design.md section 2a) | In RAM on the belt Pi 5. OCR and 2D codes run on a 768 x 768 px crop taken on the cue (design.md section 1) | No | Not written to disk. Today's runtime writes JSONL logs and a frame index, no image (`build/lofi/runtime/lofi_runtime.py`, file list) |
| LoFi | **Cloud check image** for the step, zone, count and detail checks | One image per call every 5 s, so 720 calls per hour. The image is a crop of at most 1000 x 1000 px, or the full frame downscaled to 1000 x 563 px (design.md sections 1, 2a and 11) | Claude Haiku 5.5 (Anthropic API), reached over site Wi-Fi or a phone hotspot | **Yes, only while the egress switch is on (section 2). It goes to Anthropic**, which acts as processor under its Data Processing Addendum (DPA) | At Anthropic: 30 days by default. This is the conservative reading of conflicting pages (CONFLICT). Flagged content is kept up to 2 years under every arrangement. Zero data retention (ZDR) is by arrangement only (`dh-anthropic-api-retention`) |
| LoFi | Voice: the G2 microphones send LC3 audio over BLE to the Pi; Vosk recognises "next" and "confirm" in grammar mode | Continuous while the session runs (design.md section 2a) | On the Pi | No ("Voice never leaves the Pi", design.md section 2a) | Not stored. No code writes audio, and the live loop must not **(to build)** |
| LoFi | Cue text to the display | One text message per cue | The Pi posts it to the gateway on 127.0.0.1; the gateway sends it to the G2 over BLE. No phone, app or vendor cloud is in this path (design.md sections 1 and 3a) | No | `cues.jsonl` on the Pi |
| LoFi | Session logs: observations, alerts, guard events, frame index | Per session | Pi SD card | No | A site setting (section 4) |
| HiFi | World camera IMX378 (4056 x 3040 px) and two OV9282 tag cameras (1280 x 800 px), with the IMU | 15 fps each (`params.yaml` camera.res_h_px and camera.fps; design.md section 10 step 4 and FM-20) | On the Orin NX belt unit (J4012): detection, OCR and a Qwen3-VL-4B VLM, all offline (design.md header; `params.yaml` ai.offline_capable true) | No | Not stored by design. ASSUMED until the HiFi runtime exists |
| HiFi | Voice: Shokz OpenComm2 over Bluetooth HFP to the AX210 card; Whisper on the Orin | Continuous | Orin | No | Not stored (ASSUMED, as above) |
| HiFi | Connected tools: NorTronic torque values over BLE, Picus 2 volumes over SPP | Per tool event (design.md section 4) | Orin | No | Session log |
| Pilot only | Head-frame log, plus two capture nodes recording video and audio | JPEG 1152 x 648 px (ASSUMED) at every observation and 1 per second otherwise; 1080p30 with audio (`research/pilot-protocol.md` 5.1) | Encrypted SD card and SSDs | No | As the consent allows; never in the repo (protocol 5.1) |

## 2. The egress switch (P6), and what each kind of site allows

- **Default off (to build).** B-11 carries a default-deny egress wrapper. With `egress_enabled` false, no frame or
  audio payload reaches any host. With it true, only the allowlisted API host `api.anthropic.com` (ASSUMED: replaced by
  the host the B-11 client names) is reachable, and every request is logged with host and bytes
  (`cycles/c003/rule-review/P6.md`, Deferred).
- **What off costs (LoFi).** Turning the switch off removes the step, zone, count and detail checks. In the simulator,
  recall, before-commit and protected fall from 0.813 / 0.707 / 0.728 to 0.646 / 0.523 / 0.567, against targets of
  0.75 / 0.6 / 0.7. This is a simulation, not a measurement (design.md section 9; 100 runs, seed 7). OCR, 2D codes, the
  task graph and voice keep running. HiFi needs no egress at runtime.
- **Who turns it on.** All three are needed:
  1. the user's program decision (B-53(3));
  2. the site's written approval of this sheet;
  3. in the pilot only, an IRB-approved consent that names Anthropic.

| Site type | LoFi cloud images allowed? | Why |
|---|---|---|
| Maintenance (MRO) site holding ITAR technical data, covered defense information or CUI, or doing DoW-contract work | **No: switch off** | Anthropic's own API is "not FedRAMP authorized today" (`dh-anthropic-government-fedramp`). DFARS 252.204-7012 requires a cloud at the FedRAMP Moderate level (`data/aviation-mx-domain.yaml#dfars-252-204-7012`). ITAR technical data includes information for the maintenance of defense articles "in the form of ... photographs" (22 CFR 120.33(a)(1), https://www.ecfr.gov/current/title-22/chapter-I/subchapter-M/part-120/section-120.33, read 2026-12-05). The encryption carve-out covers storage and transit, not processing (`#itar-120-54-a5-cloud-encryption`). The DoW designation covers use of Claude in DoW contracts |
| Civil MRO (EAR99 or 9E991 data) | Only after classification of each data type, customer and OEM-licence clearance, and site approval | `data/aviation-mx-domain.yaml#ear-eccn-9e991-civil-aircraft-use-technology`; `research/aviation-mx-domain.md` F10 rule 7. EASA Part-145 sites must list the wearable and its cloud interface in the Part-IS risk assessment and report significant incidents within 72 hours (`dh-easa-part-is-incident`, UNVERIFIED) |
| Clinical laboratory that is a HIPAA covered entity | Only under Anthropic's Business Associate Agreement (BAA) with a HIPAA-enabled organization, with images sent inline | A frame of a labelled specimen can be PHI. A business associate needs a contract (`dh-hipaa-security-and-breach`). The BAA can be signed in the Console by eligible organizations (`dh-anthropic-api-retention.hipaa_baa_self_serve`) |
| GxP laboratory | Only if the site documents, per record, that cloud frames are not electronic records | A third-party API is an "open system". 21 CFR 11.30 would add encryption and digital signatures (`dh-21cfr11-open-system`) |
| Research or teaching laboratory (no PHI, not GxP) | With the site's written approval and the allowlist | This sheet |
| Any site, via a phone hotspot | Only if the site agrees in writing | The hotspot (design.md section 1) bypasses the site's network controls. ASSUMED: most sites will refuse it |

## 3. When LoFi egress is on: send less (to build, in the B-11 Haiku client)

- **How images are sent.** Inline base64 in `/v1/messages` only. Never by URL, never through the Files API (not
  ZDR-eligible; files persist until deleted) and never through the Batch API (29-day retention)
  (`dh-anthropic-api-retention`).
- **What goes with them.** Only the check question goes in the prompt: no name, badge, site or batch identifier.
- **Settings to request.** Ask Anthropic sales for ZDR. Ask whether Human Review can be turned off: it is "on by
  default" for workspaces on Anthropic-managed storage. Set `inference_geo: "us"`. At 1.1x
  (`dh-anthropic-api-retention.us_inference_price_multiplier`), that raises the bound of $0.133 per hour (design.md section 11) to $0.146 per hour (derived).
- **What the images show.** The full frame used for step and zone checks can show bystanders, screens and documents.
  Rev 1.3 runs no redaction on the Pi: its RAM and time budget covers only OCR, zxing and Vosk (design.md sections
  2a and 2d).
  Masking outside the work zone would be a design change, out of scope here.
- **Training.** Under the Commercial Terms, section B, "Anthropic may not train models on Customer Content".

## 4. Storage, access and deletion

- **Storage.**
  - Encrypt the LoFi SD card and the HiFi NVMe (to build; the method is ASSUMED, e.g. LUKS).
  - Bind the gateway to 127.0.0.1 or set its `api_key`. Its default is 0.0.0.0:8765 with no key (design.md section 7).
  - Keep the API key in a file readable only by its owner (mode 0600) on the Pi (to build, critique c005 #8).
- **Access.** Site-designated staff read the logs. Supervisors never see identifiable session data, and no log is used
  for discipline, performance review or certification (`research/aviation-mx-domain.md` F10 rule 9; expedited-review
  paragraph (C), `hs-expedited-review-categories-1998`).
- **Retention.**
  - Session logs follow the site's records rule. A repair station keeps maintenance records 2 years
    (`data/aviation-mx-domain.yaml#faa-14cfr-145-repair-station.record_retention_years`) if it uses the log as
    supporting evidence.
  - Pilot IRB records are kept at least 3 years after completion (`hs-45cfr46-irb-records-retention`).
  - P6's deferred, hash-chained records log would keep the crop behind every OCR'd value, with retention set by the
    site. It is not built, and until it is, no frame is kept.
- **Deletion.** The site deletes its logs at the end of the retention period. At Anthropic, see section 1. After the
  contract ends, Anthropic deletes customer data within 30 days, subject to legal exceptions (DPA H.1,
  `dh-anthropic-dpa-security`).

## 5. Incidents

| Event | Action | Clock |
|---|---|---|
| Belt unit lost or stolen | Revoke the API key and report to the site. The SD card holds logs, not images (section 1) | Site rule |
| Breach on Anthropic's side | Anthropic notifies the account holder | Within 48 h (DPA G.1) |
| Breach of PHI at a covered entity | The site notifies | Within 60 days (45 CFR 164.404(b)) |
| Significant information-security incident at an EASA Part-145 site | The site reports to its authority | Within 72 h (`dh-easa-part-is-incident`, UNVERIFIED) |
| A sign-off, RII closure or airworthiness statement reaches the display | Stop the study or session; fix and re-test the guard (safety, not data) | Immediately (protocol Gate 0 item 3) |

## 6. Never captured, never done

- **No eye tracking** in either tier (HiFi design.md section 1, "Eye-tracking decision: none"; LoFi has no eye
  camera).
- **No identification of people.** No face recognition and no emotion inference (`research/aviation-mx-domain.md` F10
  rule 9).
- **No assistant audio or video recording to disk.** Only the pilot's capture nodes and head-frame log record, and only
  under consent.
- **No HiFi image ever leaves the site.** No LoFi image leaves while the switch is off. No vendor cloud sits in the
  LoFi display path.
- **The assistant never signs off,** never closes an RII and never states airworthiness (CYCLE.md Rule 5).

## 7. Bystanders

The head camera sees whatever the wearer faces, including coworkers, screens and paperwork. Neither design names a
recording indicator. Measures:
- **Notice.** Post a notice at the station.
- **Pilot.** Keep unenrolled people out of camera and microphone range. All-party audio-consent states, about 9-12 of
  them, make this a legal question (`hs-recording-consent-states`, UNVERIFIED).
- **EU sites.** The EDPB's 2026 statement asks for obvious recording signals and on-device processing
  (`dh-edpb-smart-glasses-2026`, UNVERIFIED).

## 8. Open decisions

**User (B-53):**
1. Cloud egress at LoFi sites (P6, B-53(3)), and in the pilot.
2. Whether to ask Anthropic for ZDR and Human Review off. The price and eligibility of both are unpublished.
3. Whether to use `inference_geo` "us".
4. The IRB of record and the retention of pilot video (`research/human-subjects-path.md` section 7).

**Site:**
1. Written approval of this sheet.
2. Classification of its data: export-controlled, CUI or DoW work, PHI, or GxP.
3. Its network: Wi-Fi with an allowlist, or no hotspot.
4. Who may read the logs, and how long they are kept.
5. The bystander notice, and its state's audio-consent law.
6. Whether its EASA Part-IS or HIPAA risk assessment must list the device.
7. Whether its employees may take part, under the non-supervisor recruitment rule (`hs-employee-subjects-guidance`,
   UNVERIFIED).
