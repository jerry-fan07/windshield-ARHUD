"""Every dimension of the HiFi head-unit frame CAD, each with its provenance (critique c005 #15, backlog B-87).

The drawing is designs/hifi/design.md rev 2.1: section 4 (block diagram: everything listed under HEAD sits inside
the Uvex Stealth OTG goggle), section 7 (optics stack distances), section 8 (clearance list, FM-1 pass criteria) and
section 10 build step 2 (frame v1: engine pockets with IPD slots, two separate full-rim lens carriers, a brow bar for
the OAK-FFC 4P and its three camera modules, temple arms). Pure Python (stdlib + pyyaml): the tests check every
provenance string without build123d.

Provenance forms (one per constant, never a bare number):
  - `data/<file>.yaml#<id>.<spec_key>[i]`  a data record field; the value is read from the record here, so the CAD
                                            follows the record (a numeric index into a text spec picks the i-th
                                            number in the text);
  - `designs/hifi/design.md ...`            a design.md section;
  - `https://...`                           a page or drawing read with curl on 2026-12-05 (this worker);
  - `UNVERIFIED: ...<url>`                  a search extract, or a value scaled off a drawing (not a dimension);
  - `derived: ...`                          arithmetic on named inputs;
  - `ASSUMED: <what replaces it> (FM-n)`    a design assumption, replaced by the named first measurement of
                                            design.md section 11 (FM-n) or the named quote or decision (B-53).
CAD code is never a src, and nothing under build/ may be cited from params.yaml (CYCLE.md builder slot, rule 4).
No value here is a measurement.

The goggle's inner envelope is NOT here: it lives in goggle_envelope.yaml (ASSUMED values until the user runs
measure_goggle.md on a delivered goggle), so that the readings replace it without touching this file.

Head frame (every coordinate in hifi_frame.py, mm):
  origin = midpoint between the two corneal apices, eyes looking straight ahead at a distant target;
  X = wearer's right, Y = forward (toward the goggle lens), Z = up. The pupils sit at (+/- IPD/2, 0, 0).
  design.md section 7 gives every optics distance "from the eye"; this frame measures them from the corneal apex,
  which puts every part a little further forward than measuring from the eye's pupil would (conservative for the
  goggle fit, by the cornea-to-pupil depth).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent            # build/hifi/cad
ARGLASSES = HERE.parents[2]                        # build/hifi/cad -> build/hifi -> build -> arglasses

# What may replace an ASSUMED constant: a first measurement of design.md section 11, or a user decision / quote.
REPLACER_RE = re.compile(r"\b(FM-\d+|B-53)\b")
# The measurement src token (CYCLE.md P2(a)); spelt in two halves so this file never carries it.
_MEAS_TOKEN = "MEAS" + "URED"
SRC_PREFIXES = ("data/", "designs/hifi/design.md", "https://", "UNVERIFIED: ", "derived: ", "ASSUMED: ")

DESIGN = "designs/hifi/design.md"
OPT = "data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna"
OAK = "data/hifi-parts.yaml#luxonis-oak-ffc-4p"
IMX = "data/hifi-parts.yaml#luxonis-oak-ffc-imx378-af"
OV = "data/hifi-parts.yaml#luxonis-oak-ffc-ov9282"
FRAME_REC = "data/hifi-parts.yaml#hifi-frame-mjf-pa12"
SCREWS = "data/hifi-parts.yaml#seeed-grove-screw-nut-pack-114020101"

# Read with curl on 2026-12-05 by this worker (hosts not in cycle/refused_hosts.txt).
U_DMGTX_DS = "https://www.displaymodule.com/cdn/shop/files/DMGTX0068WUNA_Datasheet.pdf"
U_OAK_DWG = ("https://raw.githubusercontent.com/luxonis/oak-hardware/master/DD2090FFC_DepthAI_4-camera_FFC/Images/"
             "DD2090FFC_R1M1E1_BOTTOM_dimms.jpg")
U_ADTTR034 = "https://www.displaymodule.com/cdn/shop/files/DM-ADTTR-034_Datasheet.pdf"
U_ADTTR028 = "https://www.displaymodule.com/products/display-adapter-for-hdmi-to-lvds-1.js"
U_PA12_PMC = ("https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:"
              "10780423&metadataPrefix=pmc")
U_PA12_SPRINGER = "https://link.springer.com/article/10.1557/s43578-026-01892-9"
# How the drawing was scaled (UNVERIFIED values): PDF p.11 rendered at 300 dpi; front view 55.26 mm = 394.5 px
# (7.14 px/mm), side view 55.26 mm = 531.5 px (9.62 px/mm); pixel positions found by a dark-pixel scan.
SCALED = f"scaled off the {U_DMGTX_DS} PDF p.11 drawings (300 dpi render, read 2026-12-05), not a dimension"


@dataclass(frozen=True)
class Param:
    """One constant: its value, its provenance and its unit."""
    v: Any
    src: str
    unit: str = "mm"
    note: str = ""

    @property
    def assumed(self) -> bool:
        return self.src.lstrip().upper().startswith("ASSUMED")

    @property
    def replaced_by(self) -> tuple[str, ...]:
        found = REPLACER_RE.findall(self.src + " " + self.note)
        return tuple(dict.fromkeys(found))


# --------------------------------------------------------------------------------------------- data-record values

@lru_cache(maxsize=None)
def _records(fname: str) -> dict:
    doc = yaml.safe_load((ARGLASSES / "data" / fname).read_text(encoding="utf-8"))
    recs = doc["records"] if isinstance(doc, dict) and "records" in doc else doc
    return {r["id"]: r for r in recs}


def record_spec(ref: str):
    """The raw value of `data/<file>.yaml#<id>.<spec_key>` (no index). Raises KeyError if it does not resolve."""
    m = re.fullmatch(r"data/([\w.-]+\.yaml)#([\w-]+)\.(\w+)", ref.split(" ")[0])
    if not m:
        raise KeyError(f"not a data record field reference: {ref!r}")
    fname, rid, key = m.groups()
    spec = _records(fname)[rid]["specs"][key]
    return spec["v"] if isinstance(spec, dict) else spec


def record_value(ref: str):
    """Value of `data/<file>.yaml#<id>.<spec_key>[i]`. A list is indexed; a text value with an index gives its i-th
    number (e.g. '47 x 22 x 19 (L x H x T)'[1] = 22). Raises KeyError if it does not resolve or is null."""
    head = ref.split(" ")[0]
    m = re.fullmatch(r"(data/[\w.-]+\.yaml#[\w-]+\.\w+)(?:\[(\d+)\])?", head)
    if not m:
        raise KeyError(f"not a data record field reference: {ref!r}")
    base, idx = m.groups()
    v = record_spec(base)
    if v is None:
        raise KeyError(f"{ref}: value is null")
    if idx is None:
        return v
    if isinstance(v, str):
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", v)]
        return nums[int(idx)]
    return v[int(idx)]


def _rec(ref: str, unit: str = "mm", note: str = "") -> Param:
    return Param(record_value(ref), ref, unit, note)


# ------------------------------------------------------------------------------------------------------ constants

PARAMS: dict[str, Param] = {
    # ---- DMGTX0068WUNA binocular display (vendor record and datasheet drawing) ---------------------------------
    "ipd_nominal": _rec(f"{OPT}.ipd_recommended_mm", note="engine spacing at the slot centre; the vendor's "
                                                          "binocular drawing also shows 64 mm between pupil centres"),
    "user_ipd": _rec(f"{OPT}.ipd_recommended_mm", note="the lens carriers are made per user (design.md section 7 "
                                                       "centration; FM-19 measures the user); the slot centre is "
                                                       "the default user"),
    "eye_relief": _rec(f"{OPT}.eye_relief_mm", note="waveguide eye face this far in front of the corneal apex "
                                                    "(exit pupil distance; conservative, see the module docstring)"),
    "wg_t": _rec(f"{OPT}.waveguide_thickness_mm"),
    "engine_l": _rec(f"{OPT}.engine_dims_mm[0]", note="optical engine length, along X"),
    "engine_h": _rec(f"{OPT}.engine_dims_mm[1]", note="optical engine height, along Z; equals dm_height - "
                                                      "dm_wg_below_engine (55.26 - 33.22 = 22.04) on the drawing"),
    "engine_t": _rec(f"{OPT}.engine_dims_mm[2]", note="optical engine thickness; the engine is drawn tilted, so "
                                                      "its fore-aft envelope is larger (dm_eye_side + wg_t + "
                                                      "dm_world_side)"),
    "dm_module_w": Param(49.0, f"{U_DMGTX_DS} (PDF p.11 sec. 4.1 binocular drawing, front view: each module 49 mm "
                               "wide, engine housing included; read with curl 2026-12-05)"),
    "dm_pair_w": Param(113.0, f"{U_DMGTX_DS} (PDF p.11 sec. 4.1 front view: 113 mm overall at the 64 mm pupil "
                              "spacing, i.e. 2 x 49 mm modules and a 15 mm bridge; read with curl 2026-12-05)"),
    "dm_wg_w_top": Param(44.26, f"{U_DMGTX_DS} (PDF p.11 sec. 4.1 front view: waveguide 44.26 mm wide under the "
                                "engine; read with curl 2026-12-05)"),
    "dm_depth_top_view": Param(26.85, f"{U_DMGTX_DS} (PDF p.11 sec. 4.1 top view: 26.85 mm overall fore-aft "
                                      "depth; read with curl 2026-12-05)",
                               note="CONFLICT with the side view, which scales to about 30.1 mm (dm_eye_side + "
                                    "wg_t + dm_world_side); the CAD keeps the larger for the keep-out"),
    "dm_height": Param(55.26, f"{U_DMGTX_DS} (PDF p.11 sec. 4.2 side view: 55.26 mm from the waveguide bottom to "
                              "the engine top; read with curl 2026-12-05)"),
    "dm_wg_below_engine": Param(33.22, f"{U_DMGTX_DS} (PDF p.11 sec. 4.2 side view: 33.22 mm of waveguide below "
                                       "the engine's lowest point; read with curl 2026-12-05)"),
    "dm_pupil_above_wg_bottom": Param(12.3, f"UNVERIFIED: {SCALED}: pupil-centre circle 87.9 px above the "
                                            "waveguide bottom in the front view, at 7.14 px/mm; the cycle-5 scout "
                                            "scaled 12.6 mm", note="places the engine 20.9-43.0 mm above the "
                                                                  "pupil line"),
    "dm_wg_w_bottom": Param(37.0, f"UNVERIFIED: {SCALED}: waveguide bottom edge in the front view (the cycle-5 "
                                  "scout scaled about 37 mm)"),
    "dm_eye_side": Param(2.9, f"UNVERIFIED: {SCALED}: side view, engine housing 28 px beyond the waveguide's "
                              "left face at 9.62 px/mm"),
    "dm_world_side": Param(25.3, f"UNVERIFIED: {SCALED}: side view, the rigid engine and connector bracket reach "
                                 "243 px beyond the waveguide's right face at 9.62 px/mm; the flexible tail reaches "
                                 "about 46.8 mm and is folded by the frame (fpc_*)",
                           note="CONFLICT: the top view's dimensioned 26.85 mm depth would give 26.85 - 2.9 - 1.5 = "
                                "22.45 mm; the larger value is kept, the one less favourable to the fit"),
    "dm_engine_world_side": Param(True, "ASSUMED: the engine body and its FPC tail lean toward the world (+Y), as "
                                        "the drawing's eye side is not labelled and the eye side at 21-43 mm above "
                                        "the pupil is the wearer's brow; replace with DisplayModule's mechanical "
                                        "drawing requested with the driver-board quote (B-53) and the FM-1 try-on",
                                  unit="flag"),
    "engines_parallel": Param(True, f"{U_DMGTX_DS} (PDF p.11 sec. 4.1: the two modules are drawn side by side in "
                                    "one plane, no toe-in; read with curl 2026-12-05)", unit="flag",
                              note="build/hifi/registration assumes parallel engines (hifi_sbs_render.py); this "
                                   "frame holds them parallel"),
    "fpc_w": Param(12.4, f"{U_DMGTX_DS} (PDF p.10 sec. 3.7: FPC end 12.4 mm wide at the 61-pin, 0.2 mm pitch "
                         "connector; read with curl 2026-12-05)"),
    "fpc_keepout_y": Param(3.0, "ASSUMED: room in front of each engine sled for the FPC folded up to the driver "
                                "board (its length and bend radius are not published); replace with DisplayModule's "
                                "FPC drawing (B-53 quote) and the FM-1 fit"),
    "fpc_margin": Param(1.0, "ASSUMED: room each side of the FPC in its slot and keep-out; FM-1 fit with the "
                             "delivered modules"),
    "ipd_slot_half_travel": Param(3.0, f"{DESIGN} section 10 build step 2 ('engine pockets with ±6 mm IPD slots') "
                                       "and section 5 a5 ('±6 mm slotted engine mounts'), read as an engine spacing "
                                       "of 64 ± 6 mm, i.e. ±3 mm per engine",
                                  note="the other reading, ±6 mm per engine (spacing 52-76 mm), widens the pair by "
                                       "6 mm more; a question for the designer (FM-19 sets the range)"),
    # ---- near-focus lenses and their two full-rim carriers (design.md section 7, build steps 2-3) ---------------
    "lens_eye_w": Param(30.0, f"{DESIGN} section 7 element 1 (-2.00 D polycarbonate lens, 30 x 25 mm edged)"),
    "lens_eye_h": Param(25.0, f"{DESIGN} section 7 element 1 (30 x 25 mm edged)"),
    "lens_eye_y": Param(15.0, f"{DESIGN} section 7 element 1 (~15 mm from the eye)"),
    "lens_eye_ct": Param(2.0, f"{DESIGN} section 7 element 1 (CT >= 2.0 mm)"),
    "lens_world_w": Param(54.0, f"{DESIGN} section 7 element 3 (+2.00 D CR-39 lens, 54 x 45 mm edged)"),
    "lens_world_h": Param(45.0, f"{DESIGN} section 7 element 3 (54 x 45 mm edged)"),
    "lens_world_y": Param(27.0, f"{DESIGN} section 7 element 3 (~27 mm from the eye)"),
    "lens_seat_t": Param(3.0, "ASSUMED: lens edge thickness envelope held in the rim groove (the -2.00 D lens is "
                              "thicker at its edge than its 2.0 mm centre; edge thicknesses are not published); "
                              "replace with Lensabl's written frame requirements (B-53) and FM-2 calipers on the "
                              "edged lenses"),
    "rim_wall": Param(1.5, "ASSUMED: full-rim wall around each lens, MJF PA12; Lensabl's written yes to printed "
                           "carriers (B-53) and the FM-2 print check replace it"),
    "rim_depth": Param(4.0, "ASSUMED: rim depth along Y (lens edge plus a lip each side); Lensabl's frame "
                            "requirements (B-53) replace it"),
    "seat_lip": Param(0.8, "ASSUMED: how far each rim lip reaches over the lens edge; Lensabl's frame requirements "
                           "(B-53) replace it"),
    # ---- OAK-FFC 4P and its three FFC camera modules (brow bar, design.md build step 2) -------------------------
    "oak_w": Param(65.0, f"{U_OAK_DWG} (DD2090FFC R1M1E1 board drawing: 65 x 38 mm, '2x 2.7 dia. 2x M2' holes; "
                         "read with curl 2026-12-05)",
                   note=f"CONFLICT: {OAK}.size_mm gives 62 mm (docs); the larger is kept for the keep-out"),
    "oak_h": _rec(f"{OAK}.size_mm[1]", note="board width 38 mm (the drawing gives 38 too)"),
    "oak_t": _rec(f"{OAK}.size_mm[2]", note="height over the board's parts; whether it includes the heatsink is "
                                            "not stated"),
    "oak_cam_a_x": Param(22.95, f"{U_OAK_DWG} (CAMA-4L J6 centre 22.95 mm from the short edge; read with curl "
                                "2026-12-05)"),
    "oak_cam_d_x": Param(48.55, f"{U_OAK_DWG} (CAMD-4L J10 centre 48.55 mm from the short edge; read with curl "
                                "2026-12-05)"),
    "cam_w": _rec(f"{IMX}.size_mm[0]", note="FFC module 25 x 24 mm (the OV9282 record gives the same)"),
    "cam_h": _rec(f"{IMX}.size_mm[1]"),
    "cam_t": Param(12.0, "ASSUMED: FFC module depth with its lens and the IMX378 AF actuator (not published on "
                         "any page read; the STEP files are in luxonis/oak-hardware DM0260_OAK-FFC-CBA/3D_Models, "
                         "not reachable); replace with FM-2 calipers on the delivered modules"),
    "cam_baseline": Param(64.0, "ASSUMED: the OV9282 pair sits above the pupils, at the engine spacing; "
                                "design.md build step 2 says 'a fixed baseline' with no value; FM-3 checks the near "
                                "limit of stereo depth at the chosen baseline"),
    "ffc_len": Param(150.0, f"derived: {IMX}.ffc_cable_included and {OV}.ffc_cable_included ('flexible flat "
                            "cable, 15 cm, one per module') = 150 mm"),
    "ffc_fold_allow": Param(10.0, "ASSUMED: FFC length used up by each fold and the connector ends; FM-2 fit with "
                                  "the delivered cables"),
    # ---- binocular driver board (quote only) ------------------------------------------------------------------
    "drv_l": Param(95.0, f"ASSUMED: the quoted board's outline is not published; envelope = the larger length of "
                         f"two DisplayModule boards, DM-ADTTR-028 '95 × 19 mm' ({U_ADTTR028}, store JSON read "
                         "2026-12-05) and DM-ADTTR-034 83.16 x 38.53 mm; replace with the quoted board's drawing "
                         "(B-53)"),
    "drv_w": Param(38.53, f"ASSUMED: envelope width from DM-ADTTR-034 83.16 x 38.53 mm ({U_ADTTR034} PDF p.5 sec. "
                          "3.3, read with curl 2026-12-05); replace with the quoted board's drawing (B-53)"),
    "drv_t": Param(4.7, f"ASSUMED: envelope height from DM-ADTTR-034, 4.7 mm overall over a 1.2 mm board "
                        f"({U_ADTTR034} PDF p.5 sec. 3.3); replace with the quoted board's drawing (B-53)"),
    "drv_standoff": Param(3.0, "ASSUMED: standoff under the driver board for its back-side parts; replace with the "
                               "quoted board's drawing (B-53)"),
    "standoff_inset": Param(3.0, "ASSUMED: driver-board standoffs inset from the board outline; replace with the "
                                 "quoted board's mounting holes (B-53)"),
    "standoff_w": Param(3.0, "ASSUMED: square standoff post side; replace with the quoted board's mounting holes "
                             "(B-53)"),
    # ---- printed frame: MJF PA12 (data/hifi-parts.yaml#hifi-frame-mjf-pa12) ------------------------------------
    "pa12_density": Param(1.01, f"{U_PA12_PMC} (Table 2, HP Jet Fusion 4200 PA12: 'Density of parts [g/cm3]: "
                                "1.01'; read via the PMC OAI API 2026-12-05)", unit="g/cm3"),
    "pa12_density_high": Param(1.056, f"UNVERIFIED: search extract of {U_PA12_SPRINGER} (true density of MJF PA12 "
                                      "by gas pycnometer 1.056 g/cm3; Archimedes bulk density of parts 0.983-1.004; "
                                      "the page did not render to curl)", unit="g/cm3",
                               note="solid-material ceiling for the mass estimate"),
    "frame_mass_cap": _rec(f"{FRAME_REC}.mass_g_cap", unit="g",
                           note="design cap per printed frame iteration; params.yaml mass.head.frame_and_strap"),
    "wall": Param(1.5, "ASSUMED: sled, tray and post walls in MJF PA12; FM-2 weighs the print, FM-15 checks it "
                       "holds the parts through bend-over and head-shake"),
    "clr_fit": Param(0.3, "ASSUMED: per-side clearance of the engine pockets and part seats for MJF PA12; the "
                          "FM-2 first print with the delivered parts replaces it"),
    "rail_t": Param(2.5, "ASSUMED: top rail thickness under the driver board; FM-15 (no flex in the engine "
                         "spacing)"),
    "post_w": Param(4.0, "ASSUMED: side post thickness along X; FM-15"),
    "side_clr": Param(1.0, "ASSUMED: clearance between the posts and the widest engine sled or world-lens rim; "
                           "FM-2 first print"),
    "ledge_w": Param(3.0, "ASSUMED: end ledges under the engine housing's side lugs (the drawing's lowest engine "
                          "points sit at the module's X ends); replace with DisplayModule's mechanical drawing "
                          "(B-53)"),
    "m2_clear_d": Param(2.2, f"ASSUMED: 2.0 mm nylon screw ({SCREWS}.contents: 'PM2.0xH5.0mm nylon screw') plus "
                             "0.2 mm print clearance; FM-2 first print"),
    "tab_h": Param(6.0, "ASSUMED: lens-carrier tab and bridge height; FM-15"),
    "post_bottom_z": Param(-8.0, "ASSUMED: lowest point of the side posts, below the carrier tabs; FM-15"),
    "brow_gap": Param(2.0, "ASSUMED: air gap between the driver board and the brow bar floor (heat, FM-21)"),
    "brow_floor_t": Param(2.0, "ASSUMED: brow bar floor thickness; FM-15"),
    "pocket_wall_h": Param(3.0, "ASSUMED: low pocket walls locating the OAK board and camera modules on the brow "
                                "bar (their retention is not designed: the camera hole pattern is not published); "
                                "FM-2 first print"),
    "temple_half_spacing": Param(72.0, "ASSUMED: temple arms 144 mm apart, at the sides of the head; FM-15 try-on "
                                       "(the arms pass under the goggle's face seal, which FM-1 checks)"),
    "arm_len": Param(120.0, "ASSUMED: straight temple arm length behind the hinge block; FM-15 try-on"),
    "arm_t": Param(3.0, "ASSUMED: temple arm thickness along X; FM-15"),
    "arm_h": Param(8.0, "ASSUMED: temple arm height along Z; FM-15"),
    # ---- goggle fit margins (the envelope itself is goggle_envelope.yaml) -------------------------------------
    "gap_wall_min": Param(1.0, "ASSUMED: least gap from any head-unit part to the goggle body's inner walls, "
                               "room for the elastomer body to flex while donning; FM-1 try-on replaces it"),
    "gap_lens_min": Param(3.0, "ASSUMED: least static gap from any head-unit part to the goggle lens; design.md "
                               "section 11 FM-1 passes only a static gap larger than the measured lens deflection, "
                               "and no deflection figure is published; FM-1 replaces it"),
}


def p(name: str):
    """The value of a constant."""
    return PARAMS[name].v


def assumed() -> dict[str, Param]:
    return {k: v for k, v in PARAMS.items() if v.assumed}


def provenance_errors() -> list[str]:
    """Rule checks on every provenance string (pure Python): non-empty, an allowed form, an ASSUMED names what
    replaces it (FM-n or B-53), a derived names a data/ input, nothing under build/ is cited, no measurement token,
    and a data/ reference resolves to the value used. Returns the problems (empty if clean)."""
    errs = []
    for k, prm in PARAMS.items():
        s = prm.src.strip()
        if not s:
            errs.append(f"{k}: empty provenance")
            continue
        if not s.startswith(SRC_PREFIXES):
            errs.append(f"{k}: provenance must start with one of {SRC_PREFIXES}: {s[:60]!r}")
        if prm.assumed and not REPLACER_RE.search(s):
            errs.append(f"{k}: ASSUMED provenance names no FM-n or B-53")
        if s.startswith("derived:") and "data/" not in s and "https://" not in s:
            errs.append(f"{k}: derived provenance names no input")
        if "build/" in s:
            errs.append(f"{k}: cites a build/ path")
        if _MEAS_TOKEN in s or _MEAS_TOKEN in prm.note:
            errs.append(f"{k}: carries a measurement token")
        if s.startswith("data/"):
            try:
                rv = record_value(s)
            except KeyError as e:
                errs.append(f"{k}: {e}")
            else:
                if isinstance(rv, (int, float)) and isinstance(prm.v, (int, float)):
                    if abs(rv - prm.v) > 1e-9 * max(abs(rv), 1.0):
                        errs.append(f"{k}: value {prm.v} != record {rv}")
    return errs


def assumed_table_md() -> str:
    """Markdown table of every ASSUMED constant with what replaces it (the cad README carries a copy; a test keeps
    it in step)."""
    rows = ["| Constant | Value | Unit | Replaced by | What would replace it |", "|---|---|---|---|---|"]
    for k, prm in assumed().items():
        what = prm.src.split(":", 1)[1].strip().replace("|", "/")
        rows.append(f"| `{k}` | {prm.v} | {prm.unit} | {', '.join(prm.replaced_by)} | {what} |")
    return "\n".join(rows)


# ----------------------------------------------------------------------------------------------------- part list

# What each printed part attaches to. Builder rule (CYCLE.md builder slot 3): nothing attaches to a rated protector.
# The goggle is worn over the whole head unit; the temple arms pass under its face seal and band, which press on
# them but hold nothing (params.yaml safety.retained), so no part names the goggle, its lens, body, band or the S3959
# insert clip as an attachment.
ALLOWED_ATTACH = frozenset({"chassis", "wearer_ears", "wearer_nose"})
FORBIDDEN_ATTACH = frozenset({"goggle", "goggle_lens", "goggle_body", "goggle_band", "goggle_insert_clip",
                              "protector"})

PART_SPECS: dict[str, dict] = {
    "chassis": {
        "attach_to": "wearer_nose", "via": "lens_carrier_eye", "qty": 1, "head_worn": True, "inside_goggle": True,
        "group": "display",
        "what": "top rail over the two engine sleds (two M2 slots per side for the IPD travel), side posts that take "
                "both lens carriers and the temple arms (M2 holes along X), M2 holes for the brow bar legs",
        "print": "rail face down; MJF needs no supports",
    },
    "engine_sled_L": {
        "attach_to": "chassis", "via": None, "qty": 1, "head_worn": True, "inside_goggle": True, "group": "display",
        "what": "pocket round the left DMGTX engine envelope, open below for the waveguide, end ledges under the "
                "housing lugs, an FPC slot in the front wall, two M2 holes up into the rail slots",
        "print": "top face down",
    },
    "engine_sled_R": {
        "attach_to": "chassis", "via": None, "qty": 1, "head_worn": True, "inside_goggle": True, "group": "display",
        "what": "as engine_sled_L, right side",
        "print": "top face down",
    },
    "lens_carrier_eye": {
        "attach_to": "chassis", "via": None, "qty": 1, "head_worn": True, "inside_goggle": True, "group": "display",
        "what": "full-rim carrier 1: two grooved rims for the 30 x 25 mm -2.00 D lenses at 15 mm, a bridge and two "
                "tabs to the side posts (mailed to the optical lab as its own frame, build step 3)",
        "print": "flat, eye side down",
    },
    "lens_carrier_world": {
        "attach_to": "chassis", "via": None, "qty": 1, "head_worn": True, "inside_goggle": True, "group": "display",
        "what": "full-rim carrier 2: two grooved rims for the 54 x 45 mm +2.00 D lenses at 27 mm, a bridge and two "
                "tabs to the side posts (mailed to the optical lab as its own frame, build step 3)",
        "print": "flat, eye side down",
    },
    "brow_bar": {
        "attach_to": "chassis", "via": None, "qty": 1, "head_worn": True, "inside_goggle": True, "group": "brow",
        "what": "tray over the driver board on two legs at the rail ends: the OAK-FFC 4P board standing face "
                "forward, the IMX378 AF at the centre and the OV9282 pair at the baseline in front of it, low "
                "locating walls (design.md build step 2 'brow bar')",
        "print": "floor down",
    },
    "temple_arm_L": {
        "attach_to": "wearer_ears", "via": "chassis", "qty": 1, "head_worn": True, "inside_goggle": False,
        "group": "display",
        "what": "hinge block screwed to the left post and a straight arm back over the ear, under the goggle seal "
                "and band (FM-1 seal check, FM-15 retention)",
        "print": "on its side",
    },
    "temple_arm_R": {
        "attach_to": "wearer_ears", "via": "chassis", "qty": 1, "head_worn": True, "inside_goggle": False,
        "group": "display",
        "what": "as temple_arm_L, right side",
        "print": "on its side",
    },
}
