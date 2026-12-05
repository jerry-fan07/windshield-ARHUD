# HiFi build (designs/hifi)

The HiFi build is code and procedures for the HiFi head unit (designs/hifi, rev 2.1 today), written before any part is delivered. Nothing
here is a measurement, and nothing under `build/` may be cited as a src (CYCLE.md builder slot rule 4). Every file a
dry run writes begins with `DRYRUN`. Output goes to a private folder (`--out` or `$ARGLASSES_OUT`), never into the
repository or a `measurements/` folder.

| Folder | What | Item |
|---|---|---|
| `registration/` | Registration software, written for rev 1.1 and checked with synthetic data before any hardware exists: AprilTag pose (FM-3), SPAAM calibration (FM-4), the FM-5 motion-to-photon analysis and the side-by-side render. `hifi_dryrun.py` writes the DRYRUN report. Its tests are in `registration/tests/`. | B-49, critique #12 |
| `cad/` | The head-unit frame in build123d (MJF PA12: chassis, engine sleds, lens carriers, brow bar, temple arms). It includes a fit check against the goggle's inner envelope, `measure_goggle.md` (the calliper procedure for the delivered goggle) and a DRYRUN mass manifest. See `cad/README.md`. | B-87, critique c005 #15 |
| `tests/` | `test_hifi_cad.py`, the checks for `cad/`. The build123d tests skip if build123d is missing. | |
| `safety/` | Reserved for the user's wear-gate record (`wear-gate.yaml`: FM-1, GOGGLE-MARK). No work item writes it (CYCLE.md Rule 5). | |

From `arglasses/`, with every test running without hardware or network:

```
python3 -m pytest -q build/hifi
python3 build/hifi/cad/hifi_frame.py --fit-only --out $(mktemp -d)   # the goggle fit check alone
```

The two folders meet at one place. `registration/hifi_common.py` holds ASSUMED eye offsets from the tracking
cameras: 30 mm below and 20 mm behind. They wait for the frame CAD. The CAD's `camera_to_eye` output gives the
offsets for its current, ASSUMED brow-bar layout, recorded in the manifest. Its value changes only when a designer
settles where the cameras go.
