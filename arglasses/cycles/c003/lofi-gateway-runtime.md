# Cycle 3 item lofi-gateway-runtime: LoFi builder slot: Pi-hosted G2 gateway runtime (B-11 gateway half) and a dry-run bring-up check with the M28 RAM logger (B-8 bring-up)

Fixer report, 2026-12-05. Backlog B-11 (gateway half) and B-8 (bring-up part). Targets: STATE.md Build status "Not
ready: runtime (B-11)" and "bring-up script (B-8)", the CYCLE.md LoFi builder slot, critique #1 and #3, R-AI-1 (M1
tooling) and the M28 RAM risk. Everything here runs without hardware and every file it writes begins with DRYRUN. No
design value, data file, params file or src was changed, and no number below may back a MEASURED src.

## Summary

The worker built `build/lofi/` (runtime, bring-up, tests, README). Three red-team lenses confirmed most source claims,
and found real defects, which I reproduced and fixed inside the owned paths.

The main defect: a held ASK could leave the screen at once, with no record.
- Same-gate ASKs pushed each other off the 10-line screen. The AM-4 RII ASK also lost its guard exemption whenever a
  CUE sat below it, because the guard anchors "Please check." to the end of the string.
- Sweep of 8 procedures x (no error + each of 48 errors) x seeds 0-14 (5,944 screens): **127** ALERT/ASK blocks were
  replaced by the next POST of the same engine instant, all of them silently. This is the engineering lens's count,
  reproduced exactly.
- The renderer now does four things:
  - merges ASKs of one gate into one block;
  - places an end-anchored ASK last on the screen;
  - adds each held block only if the composed text passes the guard;
  - shortens a new CUE to no fewer than 2 lines to make room for a held ALERT or ASK.
- Every drop that remains is returned in `Rendered.dropped` and logged as a `held_block_dropped` event.
- Same sweep after the fix: **19** replaced, **19 of 19 reported**, 472 Alerts merged, 0 guard events.

Other fixes:
- A long identifier was split by an inserted space. It is now shown byte-identical.
- The HTTP client no longer follows `http_proxy`. Before the fix, a site proxy took every loopback POST.
- An ALERT now skips POST spacing. Retries log the time of the final send.
- The run header names the code by sha256, and frame times are labelled nominal.
- The bring-up record no longer claims to be M3.
- M28 now:
  - counts `swpin_zero`;
  - keeps a run that does not follow the protocol as DRYRUN;
  - names its verdict `pass_ram_criteria` and lists the dma-buf/CMA condition it cannot check.
- The README is corrected: the M1 row, the M28 stack (which now includes the gateway), the scope of B-8, the
  Wizard-of-Oz section, the wear caveat and the Pi OS Lite steps.

The `.gitignore` problem that all three lenses raised has been resolved outside this item. The orchestrator added
`!arglasses/build/` in commit e935fd4, and `git ls-files arglasses/build/lofi` now lists all 18 files. `*.pyc` keeps
`__pycache__` out.

**STATE.md Not-ready entries this item retires (scoped):**
- **runtime (B-11):** gateway path, dry-run ready (`build/lofi/runtime`). The Android enterprise-SDK relay backend
  remains.
- **bring-up script (B-8):** gateway path, dry-run ready (`build/lofi/bringup`), covering camera -> Pi 5 -> gateway
  -> G2.
  - The phone leg remains with the Android relay: Pi 5 -> phone socket -> Android app -> G2. backlog.md B-8 names
    camera -> Pi 5 -> phone -> G2.
  - The rest of B-8 remains: mount and clip CAD, STL instructions and the wiring diagram.
  - Note: the uncommitted design.md rev 1.2, edited concurrently by the designer, makes the gateway path primary and
    the enterprise-SDK phone path co-primary. The gateway check therefore covers the design's primary chain. B-8's
    text still names the phone.

**Remainders (named, not built):**
- the Android relay backend, and with it the phone-leg bring-up;
- the real ASR (design rev 1.2 names Vosk through the gateway mic and liblc3);
- G2 touch -> step_start through the gateway's `/ws` `glasses.touch` events;
- the live camera/OCR Source (waits for assistant/live, P4b) and a live input loop;
- carrier/mount CAD, STL instructions and the wiring diagram (wait for B-57 route C, item lofi-rev1-2);
- the M1 probe and the M1-M4 analysis harnesses;
- pretext-table line counting (after M14);
- the two stretch pieces: the Wizard-of-Oz endpoint (pilot-protocol 5.4) and the default-deny egress wrapper.

## Files

All under `arglasses/build/lofi/`. Nothing outside the four owned paths was touched. `build/lofi/safety/` does not
exist, and there is no `__init__.py` in `build/` or `build/lofi/`.

| File | Changed in this fixer pass |
|---|---|
| `runtime/lofi_cue_render.py` | fit_block keeps tokens intact. Same-gate ASK merge. End-anchored ASK goes last (`needs_last`). Guard check on every composed trial (`compose` events). CUE shrink (`MIN_CUE_LINES = 2`, ASSUMED). `Rendered.dropped` / `merged`. Docstring citations: `mentraos/g2/constants.py` L36; community notes with URLs and line numbers; vendor design guidelines attributed as a search extract. |
| `runtime/lofi_g2_gateway.py` | Opener with `ProxyHandler({})`. ALERT not spaced. `t_send_final_unix`, `attempt_log`, `dropped`, `merged` on CueRecord. `held_block_dropped` event. Docstring sections on latency accounting and proxies. |
| `runtime/lofi_runtime.py` | Header gains `runtime_tracked` and `runtime_sha256`; `runtime_commit` reads 'HEAD <sha> (runtime untracked)' when the file is not in git. frames.csv column renamed `t_cap_unix_nominal`. Summary gains `held_block_drops` and `replaced_same_instant`. |
| `runtime/lofi_mock_gateway.py` | Citation corrected to `mentraos/g2/constants.py` L36. |
| `runtime/lofi_cue_inputs.py`, `runtime/lofi_dryrun_io.py` | unchanged |
| `bringup/lofi_bringup.py` | check method `CHECK_METHOD = "none (bring-up check; the camera list is a precondition of M3, not an M3 result)"`, plus `scope`. M28: `swpin_zero`, `m28_off_protocol`, `pass_ram_criteria` and `not_checked`. `tool_sha256` on both records. "since boot" removed. Full cmio-camera.adoc path. |
| `bringup/bringup.sh`, `bringup/fixtures/*` | unchanged |
| `tests/test_lofi_render.py` | +5 tests: long identifier, RII ASK + same-instant CUE, same-gate merge, dropped report, a 2-seed procedure x error sweep. One assertion updated (event order). |
| `tests/test_lofi_gateway.py` | +4 tests: proxy ignored, ALERT not spaced, retry timing, drop event. |
| `tests/test_lofi_replay.py` | header provenance and frames column assertions |
| `tests/test_lofi_bringup.py` | method, `scope`, `tool_sha256`, `pass_ram_criteria`, `swpin_zero`, off-protocol test. The MEASURED tag is built with `chr(58)` so it is not constant-folded. |
| `README.md` | see "Fixes made" |

## Claims

Verdict columns: S = sources lens, E = engineering lens, I = integrity lens (c = confirmed, r = refuted, u = unverifiable).

| Claim | Source | S | E | I | Fix |
|---|---|---|---|---|---|
| POST /api/display {"text"} returns {"accepted": true, "mode": "fast_text", "queued": true}; default http://127.0.0.1:8765; clear/layout return queued false | men-g2-ble-gateway@ea00f2b API.md L9-13, section 3.2; mentraos/g2/client.py L235-254 | c | c | c | none |
| Gateway listens on 0.0.0.0 with the key off; README says `--host 127.0.0.1` | ea00f2b gateway_config.py L10, L59-60, L191; gateway_server.py L833-835, L852 | c ("only" too strong: `--api-key` overrides the key) | c | c | README: "or set `server.host` in the config file. The key is a separate setting (`--api-key`)" |
| `ble.text_queue_interval_ms` = 100; newest text wins; /api/status does not report it | ea00f2b gateway_config.py L109, README L136, client.py `_text_queue_loop` L982-1000, gateway_server.py L542-562 | c | c | c | none |
| Text over 1000 UTF-8 bytes -> HTTP 400; renderer caps the JSON body at 999 bytes | **mentraos/g2/constants.py L36** (`INITIAL_TEXT_MAX_BYTES = 1000`; a top-level constants.py does not exist at ea00f2b); client.py `_validate_text_size`; even-realities/enterprise_sdk enterprise-android-sdk.md L331 (0-999), L311 (updateText 0-1,999) | c | c (path wrong) | c (path wrong) | citation path fixed in lofi_cue_render.py (docstring and constant) and lofi_mock_gateway.py |
| Canvas 576 x 288, line height 27 px, worst ASCII advance 17 px, MAX_LINES 10, CHARS_PER_LINE 31 ASSUMED; µ, backtick, check/cross missing | @evenrealities/pretext 0.1.4 tarball (README, dist/font_measure.js); data/cots-display-glasses.yaml#even-realities-g2 | c | c (31 is about half a real line, which caused the drops) | c | kept as a bound (see Rejected review points); drops fixed by merge, CUE shrink and logging |
| A newline or cut inside an ASK voids the guard exemption, so the guard runs on the final string | assistant/guard.py L182-186 `_UNCERTAIN_QUOTE` | c (a newline AFTER the ASK also voids it) | c | c | needs_last ordering; trial guard checks; test `test_an_rii_ask_is_not_wiped_by_the_cue_of_the_same_instant` |
| WL-1/omit_probe/seed 3 replay through the mock: 9 alerts, 9 POSTs, 9 accepted | this item's run | c | c (ASK 5 gone from screens 6 and 7) | c (ASK 5 dropped silently) | after the fix the same run shows screens [5], [5, 6] (5 merged), [5, 6, 7] (5 and 6 merged); 0 held-block drops |
| HID reader '@llHHi' (24 B), EV_SYN 0, EV_KEY 1, EV_MSC 4, SYN_REPORT 0, SYN_DROPPED 3, EVIOCGRAB 0x40044590; KEY_B ASSUMED | Linux include/uapi/linux/input.h, input-event-codes.h | c | c (no pedal on the BOM) | c | README: "No pedal is on designs/lofi/bom.csv"; G2 touch listed as a remainder |
| Camera fixture is the Raspberry Pi docs example, verbatim | raspberrypi/documentation@dca9d9c **documentation/asciidoc/computers/compute-module/cmio-camera.adoc** L188-201 (the worker's report path computers/camera/... returns 404; the fixture header was right) | c (path) | c | c (path) | full path now in the `CAMERA_MODEL` comment; correct path cited here |
| vcgencmd get_throttled: bits 0-3 current (FAIL); bits 16-19 "has occurred" (WARN) | raspberrypi/documentation@dca9d9c graphics-utilities.adoc L44-84; raspberrypi/utils@5c4dd65 vcgencmd.1 L66 | c ("since boot" not in the source) | c | c | "since boot" removed from the comment and the WARN text; the FAIL/WARN split is labelled the tool's own choice |
| M28: min MemAvailable >= 30% of MemTotal, no swap-in, 30 min at 10 s; swap-in = pswpin + zswpin delta | designs/lofi/design.md M28 row; Linux mm/vmstat.c L1332, L1466; mm/page_io.c | c (CMA/dma-buf half not checked) | c (`swpin_zero` missed) | c (protocol not enforced) | `swpin_zero` added (mm/page_io.c `swap_read_folio_zeromap` counts SWPIN_ZERO, vmstat.c L1456); `pass_ram_criteria` and `not_checked`; an off-protocol run stays DRYRUN |
| The M28 fixture is synthetic | fixtures/m28_sequence_synthetic.txt L1 | c | - | c | none |
| STATE.md lists B-8 and B-11 as Not ready; this item retires both | STATE.md L77-78; backlog.md B-8 row | c | **r** | **r** | retirement scoped: B-8 covers the gateway path only; the phone leg and the CAD remain (Summary, README intro and Remainders) |
| Route 4a is the recommended fallback; queue adds 0-100 ms (583 mean / 633 worst) | research/g2-display-path.md L63; data/g2-display-path.yaml#g2path-lofi-fast-latency-by-branch | c (README advice diverged from F5) | c (runtime spacing not included) | c (runtime spacing not included) | README step 3: run M1 at 100 and at the lowest stable interval; spacing latency documented; ALERT not spaced |
| .gitignore L79 `build/` ignores arglasses/build/ | `git check-ignore -v` at the time of review | c | c | c | resolved outside the item: e935fd4 adds `!arglasses/build/`; 18 files tracked |
| Full pytest failures are all in files this item does not own | pytest | c | c | c | this pass: 784 passed, 1 failed (eval/test_sources.py, not owned) |
| calc/sources.py does not reference build/, so no score change | calc/ | c | **r** (calc/sources.py L111-112 mentions build/ in a comment; calc/metrics.py reads build/<tier>/safety/) | c | corrected: calc reads only build/<tier>/safety/ (calc/metrics.py L472-533, calc/weargate.py), which this item does not create, so there is no score change |
| Firmware wraps at container width and skips glyphs outside its font (vendor guidelines); `\n` handling UNVERIFIED | hub.evenrealities.com design-guidelines (search extract, host not fetchable); nickustinov/even-g2-notes docs/display.md L85, L88, L89, L91, L114, L116 | u | c (pretext also treats `\n` as a break) | - | attribution fixed: "silently skipped" is community, from the simulator; the vendor page is a search extract; the newline note cites L89 and is kept UNVERIFIED for the stock fast_text path |
| (new) Same-instant ALERT/ASK replacement, sweep of 8 procedures x 49 x 15 seeds | this pass: an uncommitted scratch sweep script (15 seeds); the committed test `test_no_alert_or_ask_leaves_a_screen_silently` runs the same loop on 2 seeds | - | - | - | 127 silent -> 19, all reported (16 same-gate merges over 10 lines, 3 ASKs pushed out by a CUE even at 2 lines) |
| (new) urllib's default opener sends loopback POSTs to `http_proxy` | reproduced: `http_proxy=http://127.0.0.1:9`, no no_proxy -> URLError, mock saw 0 requests | - | - | - | `ProxyHandler({})`; test `test_the_client_ignores_http_proxy_settings` |

## Rule changes

none

## Fixes made

1. **Same-instant drops of held ALERT/ASK blocks** (E major 1, I major 2). Every Alert's seq is now either on the
   screen (in `Rendered.shown`) or reported (in `Rendered.dropped`).
   - ASKs of one gate (`evidence['gate']`, same t) merge into "Before '<gate>': I could not confirm A; B. Please
     check." The merge is used only if the text fits 10 lines uncut, fits the byte cap and passes the guard.
   - When the step check is present, a second form is tried: "... A; B. I could not confirm '<step>' was done.
     Please check."
   - A new CUE is shortened to no fewer than `MIN_CUE_LINES = 2` (ASSUMED) to keep a held ALERT or ASK.
   - Every drop that remains goes into `Rendered.dropped`, becomes an `events.jsonl` event `held_block_dropped`,
     appears on CueRecord `dropped`, and is counted in the replay summary (`held_block_drops`,
     `replaced_same_instant`).
   - Sweep result: 127 silent -> 19 reported.
2. **RII ASK and composition** (S major 1, E minor 10). A block that passes the guard alone but fails with any text
   after it (`needs_last`) is placed last.
   - At most one such block is on a screen; a second is dropped with reason `guard_order`.
   - Each held block is added only if the composed text passes guard.check. A skip is logged as a `compose` guard
     event.
   - The final posted string is still checked as a backstop.
   - The guard's own text is unchanged; guard.py is not this item's file.
3. **Long identifiers** (E major 3). `fit_block` collapses whitespace and returns the normalized text. textwrap is
   used only to count lines and find the cut offset, so no space is ever inserted inside a word. A test shows a
   38-character lot label byte-identical.
4. **Proxy** (E major 2). `GatewayClient` uses `build_opener(ProxyHandler({}))`. A test runs with `http_proxy` set
   and `no_proxy` unset.
5. **POST spacing and latency** (E minor 9, I major 3).
   - An ALERT is never spaced. The renderer keeps held ALERT/ASK blocks on later screens, so overwriting a pending
     screen loses no ALERT or ASK.
   - The docstring and README say that spacing adds up to 2 x interval to a non-ALERT cue, that it is in no
     latency.fast leaf or the 583/633 ms figures, and that R-AI-1 is timed from `t_render_unix`.
6. **Retry timing** (E minor 12). CueRecord now carries `t_send_final_unix` and `attempt_log`.
7. **Provenance** (S, E, I minor). The header gains `runtime_tracked` and `runtime_sha256`, and `runtime_commit`
   reads 'HEAD <sha> (runtime untracked)' when untracked. Both bring-up records gain `tool_sha256`. Since e935fd4 the
   runtime is tracked; the hash still identifies a dirty working copy.
8. **frames.csv** (E, I minor). The column is now `t_cap_unix_nominal`, and the docstring says it is started_unix +
   t, not a capture clock.
9. **Bring-up method** (S, E, I minor). The method is now `none (bring-up check; the camera list is a precondition of
   M3, not an M3 result)`. It cannot match calc/sources.py `METHOD_ID` (`^M\d+...`). A `scope` field says "gateway
   path only".
10. **M28** (S minor, E minor, I minor).
    - `swpin_zero` is counted, and the CSV gains a column for it.
    - `pass` is renamed `pass_ram_criteria`, and a `not_checked` field names the dma-buf/CMA condition.
    - A run shorter than 1800 s, sampled less often than every 10 s, or with a pass line below 0.30 stays DRYRUN,
      and the reason is recorded in `off_protocol`.
11. **Citations.** mentraos/g2/constants.py L36. The full cmio-camera.adoc path. "has occurred" with no "since
    boot". Community notes cited with URL and line numbers. The vendor design-guidelines statements are attributed
    as a search extract.
12. **README.**
    - Intro and Remainders scope B-8: the phone leg and the CAD remain.
    - Step 1: `apt install python3-numpy python3-yaml` (PEP 668).
    - Step 2: Pi OS Lite pairing agent (UNVERIFIED).
    - Step 3: run M1 at 100 and at the lowest stable interval (design.md M1 sweep, F5 step 3). Also the `--api-key`
      wording.
    - Step 4: wear caveat (F5 step 3, UNVERIFIED), and the record is not an M3 result.
    - Step 5: time from `t_render_unix`; timer CUEs can be late at `--speed 1`.
    - Step 6: the M28 stack now includes the gateway (both temples, mic streaming), Vosk and the runtime, per the
      current design.md M28 row; plus `pass_ram_criteria`, `not_checked` and off-protocol.
    - First-on-delivery table:
      - M27 step 1 is covered in part by `check`.
      - M1 is a rehearsal only; the M1 probe is listed as not built.
      - M3 is a precondition only.
      - M28 covers the RAM and swap criteria only.
    - Assumed constants: newline evidence; MIN_CUE_LINES; spacing latency; no pedal on the BOM.
    - Remainders: phone leg; G2 touch via `/ws`; Vosk; Wizard-of-Oz cited at 5.4 (not 7.3); pretext line counting.
13. **Acceptance 7** (E minor 8). The test builds the tag with `"".join(["MEASURED", chr(58)])`, so it is not
    constant-folded. `grep -rn 'MEASURED:' build/lofi` now finds nothing, even with `__pycache__` present. I deleted
    `__pycache__` after the last run.

## Rejected review points

- **E problem 1, option (b): count lines with the pretext width table and lower MAX_LINES to 9.** Not adopted now.
  - pretext targets Even Hub, and the stock BLE fast_text font is unconfirmed.
  - Community notes say overflow "will be clipped" in a container without `isEventCapture` (even-g2-notes
    docs/display.md L88). An optimistic line count could therefore hide text on the lens. A conservative count only
    loses room.
  - Option (a) (merge), the CUE shrink and drop logging fix the silent loss without that risk.
  - Listed as an issue for after the M14 photographs.
- **E problem 10, "order the screen ALERT > CUE > ASK" in general.** Not adopted as stated. Only a block that needs
  the end-anchored exemption moves last. Ordinary ASKs stay above CUEs, which keeps the priority order on screen.
  Same safety effect.
- **E problem 10, "the fallback also differs from the spec, which says to replace a violating string with
  neutral_text".** Partly rejected.
  - The Alert's own block is still replaced by `PREFIX + guard.neutral_text(...)` when it violates.
  - A composed screen that violates only because two passing blocks are joined is now never built: the offending
    held block is skipped and logged. Replacing the whole screen with neutral text would wipe a passing ALERT.
  - No violating string reaches the backend in either case.
- **E refutation "design.md L135 names option A (Android relay) as the chosen path".** Out of date: the concurrent
  design.md rev 1.2 (uncommitted) makes the Pi-hosted gateway primary (design.md L24, section 2a, section 3a row A).
  I still accepted the B-8 scoping fix, because backlog.md B-8 names the phone and the enterprise branch is
  co-primary.
- **E problem "design.md section 2d has no gateway line; B-57 adds it".** Out of date. The current section 2d names
  the gateway's Python runtime under "Not published, so not in the sum", and the M28 row now includes "the gateway
  streaming the mic". The README states that M28 is what measures it. No separate remainder line was added.
- **E problem M1 row: "M1 (design.md L514) is also 100 updates of < 100 B".** The current design.md M1 row reads
  "1,000 cue-size updates ... (sweep 100/50/20/8 ms)". The README uses the current wording. The substance of the
  point (a replay is not M1) is accepted.
- **I problem 1, "do not use `git add -f`".** Moot: the orchestrator added `!arglasses/build/` (e935fd4) and `*.pyc`
  excludes bytecode.

## Checks

- `cd arglasses && python3 -m pytest -q build/lofi`: **58 passed** (was 48).
  - render 17, gateway 14, replay 5, inputs 10, bring-up 12.
  - Run twice; `__pycache__` was deleted after the last run.
- `python3 -m pytest -q` (full): **784 passed, 1 failed**, 142.8 s. The failure is
  `eval/test_sources.py::test_url_and_placeholders` (`check("UNVERIFIED: forum post")` returns 0.0, expected 0.5).
  That file is not owned by this item; calc/sources.py has concurrent changes from another item.
- `python3 -m calc.sources`: **0 source errors, 1 warning** (assistant/sim/model.yaml inject_p, not owned); 707 data
  records.
- YAML: this item commits no YAML. The record YAMLs are written only to `--out` and are parsed by the tests through
  `read_record_yaml`.
- Private sim/score check: **not run**. This item changed no design, params or sim model, and calc reads only
  build/<tier>/safety/ (calc/metrics.py L472-533, calc/weargate.py), which this item does not create. Expected score
  change: none.
- Sweep (scratch script, same procedure as the new test with 15 seeds): 8 procedures x (none + each error) x seeds
  0-14, 5,944 Alerts (1,218 ASK, 721 ALERT).
  - Before: 127 same-instant replacements, 127 absent from every later screen inside the hold window, 0 reported.
  - After: 19 and 19, with 19 of 19 reported (47 per-screen drop reports, all reason `lines`). 472 seqs merged; 0
    guard events.
  - Remaining 19: 16 same-gate merges that exceed 10 lines at 31 characters, and 3 ASKs pushed out by a CUE that is
    already at 2 lines.
- Smoke: WL-1 export (lofi, omit_probe, seed 3), then `lofi_runtime.py --backend mock --dry-run`.
  - rc 0: 150 observations, 9 alerts, 9 posts (9 accepted), 0 guard events, 0 held-block drops.
  - Screens 5-7: [5], [5, 6], [5, 6, 7].
  - All 5 files begin with DRYRUN.
  - Header `runtime_sha256` 18d00411... (64 hex), `runtime_tracked` true.
  - These are software timings, not G2 latency.
- `bash build/lofi/bringup/bringup.sh --dry-run --out <scratch>`: rc 0. 6 of 6 scored checks pass. M28 minimum
  share 0.550, swap-in 0. Both records' first line is DRYRUN.
- Proxy reproduction: `http_proxy=http://127.0.0.1:9` with no `no_proxy`. The default urllib opener raises URLError
  and the mock sees 0 requests; the fixed client is accepted.
- `grep -rn 'MEASURED:' build/lofi`: no match (rc 1).
- `build/lofi/safety` does not exist. No `__init__.py` in `build/` or `build/lofi/`.
- `git status --short -- build/lofi`: clean against HEAD. The orchestrator's WIP snapshots (3c87e9d and earlier)
  already contain this pass's edits, and no file outside the owned paths and this report was touched.

## Issues left

1. **Line counting from the font, not 31 characters.** After the M14 photographs show whether the stock fast_text
   font matches the @evenrealities/pretext 0.1.4 tables, count lines with the printable-ASCII advance table
   (px = (adv + 8) >> 4, plus 1 px per glyph for kerning) against 568 px, with a one-line clipping margin.
   Acceptance: the 15-seed sweep shows 0 same-instant replacements, and a photographed full screen of the longest
   ASK block is not clipped.
2. **Residual same-gate overflow (16 of 1,218 ASKs).** When a merged gate block exceeds 10 lines, merge as many items
   as fit and keep the rest as a second merged block. Or show a compact form ("... and N more; say 'repeat'"),
   checked by the guard. Acceptance: the 15-seed sweep reports at most 3 drops, every drop still in
   `Rendered.dropped`.
3. **M1 probe.** `lofi_bringup.py m1` (or `lofi_m1_probe.py`): 1,000 cue-size POSTs at queue intervals 100/50/20/8 ms,
   one row per POST with host send and reply times. Non-DRYRUN only with `--unit-id` on a Pi 5. Acceptance: a dry run
   against the mock writes a DRYRUN record in P2(a) form with n = 1,000 per interval, and the test asserts no reordered
   or dropped POST.
4. **M1/M3/M4 analysis harnesses.** Join `cues.jsonl` (`t_render_unix`, `t_send_final_unix`) to photodiode or
   240 fps photon times. Acceptance: a synthetic fixture with known offsets gives the expected median and p95 from
   both time bases.
5. **G2 touch input.** Map gateway `/ws` `glasses.touch` single_tap to `step_start` for engine.cur+1, with channel
   'touch'. Acceptance: a test feeds a recorded WebSocket frame sequence (or a mock `/ws` endpoint) and gets exactly
   one step_start; an unknown gesture gives none.
6. **Android relay backend and the phone-leg bring-up** (B-11 remainder, B-8 phone leg). Acceptance: a backend with
   the same `Backend.send` interface, and a replay through a fake relay that shows one send per Alert, in order.
   `lofi_bringup.py check --path phone` passes on fixtures.
7. **M27 step 1 remainder.** `check` adds a `glasses.mic_audio` frame count (liblc3 decode optional) and a
   `glasses.touch` event wait. Acceptance: the dry run against a mock `/ws` shows PASS, and FAIL when no frame arrives.

## Follow-ups

- **STATE.md (orchestrator).** Replace "Not ready: ... bring-up script (B-8), runtime (B-11)" with "runtime (B-11):
  gateway path dry-run ready (build/lofi/runtime); Android relay backend remains. bring-up script (B-8): gateway path
  dry-run ready (build/lofi/bringup); phone leg and mount/clip CAD remain". Check: STATE.md Build status names B-11
  only for the relay, and B-8 only for the phone leg and CAD.
- **designer-lofi (design.md section 6a).** It says "No work item writes under build/". CYCLE.md Rule 5 reserves only
  `build/<track>/safety/`, and CYCLE.md L106 lets builder items own `build/<track>/`. Suggest "under
  build/lofi/safety/". Check: section 6a names safety/ only.
- **guard owner (B-35).** Consider a per-line, or per-block, reading of the ASK exemption, so that composed screens do
  not need ordering rules. Check: guard.check("ASK: <RII ASK>\nCUE: x") == [] while "...'X'. RII closed." is still
  blocked.
- Real ASR (Vosk through the gateway mic and liblc3, design rev 1.2) behind the `Recognizer` interface. Check: a
  recorded "next" WAV maps to 'next'.
- Live camera/OCR Source after assistant/live (P4b). Check: `lofi_runtime.py --live` with a fake Source writes the
  same cues.jsonl schema, one POST per Alert.
- Live input loop polling the switch reader, the recognizer and touch. Check: a pipe-fed press during a live run
  advances engine.cur by exactly 1.
- Carrier, mount and clip CAD, STL instructions and the wiring diagram after B-57 route C (item lofi-rev1-2).
- Stretch pieces not built:
  - Wizard-of-Oz endpoint (research/pilot-protocol.md 5.4; sidecar-only logging, guard on operator text). Check:
    forbidden text never reaches the mock, and the sidecar holds it.
  - Default-deny egress wrapper (P6, R-DAT-1). Check: a non-allow-listed host is refused.

## Open questions

- Does the stock G2 fast_text path draw "\n" as a line break? Community notes say yes for Even Hub text containers
  (even-g2-notes docs/display.md L89). The stock BLE path the gateway uses is UNVERIFIED; check on the M14
  photographs.
- Does the gateway's fast-text container set `isEventCapture`, and so does overflow scroll or clip on stock firmware?
  This decides how aggressive the line count may be (Issue 1).
- What is the lowest `ble.text_queue_interval_ms` that stays stable over BLE? M1 sweeps 100/50/20/8 ms.
- Is SPACING_FACTOR 2 x interval needed at all? It is ASSUMED. M1 logs of dropped or overwritten screens should set
  it.
- Do the @evenrealities/pretext 0.1.4 width tables match the stock fast_text font? CHARS_PER_LINE = 31 is ASSUMED
  until M14/M1.
- ALERT and ASK hold times (10 s) and MIN_CUE_LINES (2) are ASSUMED; they need pilot glance data (M25).
- Pi OS Lite pairing: is a BlueZ agent needed for the first connection (`agent on`, `default-agent`)? UNVERIFIED.
- Real Pi 5 output: the dry run uses the docs' Compute Module example `rpicam-hello --list-cameras` (two cameras,
  i2c0mux paths) and an unverified `throttled=0x0`. Confirm both on the delivered board.
- When do the `get_throttled` "has occurred" bits (16-19) reset? The docs do not say.
