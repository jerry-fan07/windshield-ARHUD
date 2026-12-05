"""Every dimension of the LoFi route-C printed parts, each with its provenance (backlog B-8, cycle 4).

The drawing is designs/lofi/design.md rev 1.2 (drawing values unchanged in rev 1.3): section 1a (route C), section 3b option A (TELESIN strap + printed PETG
carrier), section 4 (cable list, strain relief, breakaway), section 6 step 5 (drawing values) and section 8 (M8, M9,
M10, M20, M29). Pure Python (stdlib + pyyaml): the tests check the provenance strings without build123d.

Provenance forms (one per constant, never a bare number):
  - `data/<file>.yaml#<id>.<spec_key>[i]`  a data record field; the value is read from the record here, so the CAD
                                            follows the record;
  - `designs/lofi/design.md ...`            a design.md section;
  - `https://...` or `UNVERIFIED: ...<url>` a source read by a cycle-4 scout or this worker (URL first if read; a
                                            search extract or a third-party reading is UNVERIFIED);
  - `ASSUMED: <what replaces it> (M<n>)`    a design assumption, replaced by the named first measurement.
CAD code is never a src, and nothing under build/ may be cited from params.yaml (CYCLE.md builder slot, rule 4).
No value here is a measurement. mass.head.carrier stays ASSUMED until M9.

Frames used by lofi_carrier.py:
  - carrier frame: X = wearer's right, Y = forward (away from the forehead), Z = up. The back plate's back face is
    Y = 0 and the 3-prong pivot axis is parallel to X.
  - board frame (u, v, w): the CM3 board seen from its lens side, w = optical axis (forward), v = board "up" with the
    FPC edge DOWN, u = v x w. The origin is the board centre on the seat plane (the board's back face).
  - drawing frame (x_d, y_d): Raspberry Pi's CM3 drawing as machine-read by fpgas-online, origin at the lower-left
    corner seen from the lens side, FPC edge at the top (y_d = 23.862). Board frame = drawing frame turned 180 deg in
    plane: u = -(x_d - 12.5), v = -(y_d - 23.862 / 2).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent            # build/lofi/cad
ARGLASSES = HERE.parents[2]                        # build/lofi/cad -> build/lofi -> build -> arglasses

# First measurements this item may name (design.md section 8).
M_IDS = ("M8", "M9", "M10", "M20", "M29")
M_ID_RE = re.compile(r"\bM(8|9|10|20|29)\b")
# The measurement src token (CYCLE.md P2(a)); spelt in two halves so this file never carries it.
_MEAS_TOKEN = "MEAS" + "URED"
SRC_PREFIXES = ("data/", "designs/lofi/design.md", "https://", "UNVERIFIED: ", "ASSUMED: ")

# URLs read on 2026-12-05 (curl via raw.githubusercontent.com) by this worker, after the cycle-4 scouts found them.
U_WEYGOLDT = "https://raw.githubusercontent.com/weygoldt/3dprints/HEAD/gopro_parts/README.md"
U_RIDERCZ = "https://raw.githubusercontent.com/ridercz/GoProScad/HEAD/GoPro.scad"
U_FPGAS = ("https://raw.githubusercontent.com/fpgas-online/fpgas.online-mechanical/"
           "2273d7d40043b781003859c7cd4e67626b48c019/raspberry_pi_camera/boards.py")
U_ARBI = ("https://raw.githubusercontent.com/gredice/arbi/71c07f9546267691c8bb0f2c6be05727be9f9f94/hardware/"
          "assemblies/camera-pod/raspberry-pi-camera-module-3/README.md")
U_ORCA_PET = ("https://raw.githubusercontent.com/SoftFever/OrcaSlicer/main/resources/profiles/OrcaFilamentLibrary/"
              "filament/base/fdm_filament_pet.json")
U_ORCA_POLYLITE = ("https://raw.githubusercontent.com/SoftFever/OrcaSlicer/main/resources/profiles/"
                   "OrcaFilamentLibrary/filament/Polymaker/PolyLite%20PETG%20%40base.json")
U_PIPECLIP = "https://raw.githubusercontent.com/Aldenback-3DP/radiator-pipe-clips/main/README.md"
U_BOSL2 = "https://raw.githubusercontent.com/BelfrySCAD/BOSL2/master/constants.scad"
U_NOPSCAD = "https://raw.githubusercontent.com/nophead/NopSCADlib/master/global_defs.scad"
U_SNAPFIT = "https://raw.githubusercontent.com/CameronBrooks11/snapfit-scad/main/README.md"
U_POROSITY = ("https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:"
              "13667183&metadataPrefix=pmc")
U_MONOPRICE_SHEET = "https://downloads.monoprice.com/files/specsheets/CAT6_24AWG_UTP_Specsheet_190402.pdf"
U_MONOPRICE_2375 = "https://downloads.monoprice.com/files/diagrams/2375-2388_Diagram_260204.pdf"
U_MONOPRICE_LINECARD = ("https://downloads.monoprice.com/files/manuals/"
                        "44641-44658_ComponentLevelPatchCable_LineCard_260729.pdf")
U_POLYMAKER_SHOP = "https://shop.polymaker.com/products/petg?variant=39574344695865"
U_POLYMAKER_WIKI = "https://wiki.polymaker.com/polymaker-products/polymaker-filaments/prime-materials/petg/polymaker-tm-petg-new"

DESIGN = "designs/lofi/design.md"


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
    def m_ids(self) -> tuple[str, ...]:
        return tuple(sorted({"M" + m for m in M_ID_RE.findall(self.src + " " + self.note)}, key=lambda s: int(s[1:])))


# --------------------------------------------------------------------------------------------- data-record values

@lru_cache(maxsize=None)
def _records(fname: str) -> dict:
    doc = yaml.safe_load((ARGLASSES / "data" / fname).read_text(encoding="utf-8"))
    recs = doc["records"] if isinstance(doc, dict) and "records" in doc else doc
    return {r["id"]: r for r in recs}


def record_value(ref: str):
    """Value of `data/<file>.yaml#<id>.<spec_key>[i]` (index optional). Raises KeyError if it does not resolve."""
    m = re.fullmatch(r"data/([\w.-]+\.yaml)#([\w-]+)\.(\w+)(?:\[(\d+)\])?", ref.split(" ")[0])
    if not m:
        raise KeyError(f"not a data record field reference: {ref!r}")
    fname, rid, key, idx = m.groups()
    rec = _records(fname)[rid]
    spec = rec["specs"][key]
    v = spec["v"] if isinstance(spec, dict) else spec
    if v is None:
        raise KeyError(f"{ref}: value is null")
    return v[int(idx)] if idx is not None else v


def _rec(ref: str, unit: str = "mm", note: str = "") -> Param:
    return Param(record_value(ref), ref, unit, note)


CM3_SIZE_REF = "data/sensing-compute-power.yaml#rpi-camera-module-3.size_mm"
STRAP_WIDTH_REF = "data/lofi-parts.yaml#telesin-gp-hms-t04-head-strap.strap_width_mm"

# ------------------------------------------------------------------------------------------------------ constants

PARAMS: dict[str, Param] = {
    # ---- Camera Module 3 (pocket, pins, aperture) ------------------------------------------------------------
    "cm3_w": _rec(CM3_SIZE_REF + "[0]", note="25 mm board edge (along u); the pocket is sized from the record"),
    "cm3_h": _rec(CM3_SIZE_REF + "[1]", note="the record's rounded 24 mm (the drawing gives 23.862); the pocket "
                                             "uses the larger value, the pins locate the board"),
    "cm3_envelope_h": _rec(CM3_SIZE_REF + "[2]", note="overall height with lens, about 11.5 mm"),
    "cm3_h_drawing": Param(23.862, f"{DESIGN} section 6 step 5 (25 x 23.862 mm board; NopSCADlib CM2 PCB, "
                                   "UNVERIFIED; the CM3 drawing reading in " + U_FPGAS + " gives the same)"),
    "cm3_hole_pitch_u": Param(21.0, f"{DESIGN} section 6 step 5 (holes 21.0 mm apart along the 25 mm edge)"),
    "cm3_hole_pitch_v": Param(12.5, f"{DESIGN} section 6 step 5 (holes 12.5 mm apart across)"),
    "cm3_hole_d": Param(2.2, f"{DESIGN} section 6 step 5 (four 2.2 mm holes)"),
    "cm3_hole_y_d": Param(2.004, f"UNVERIFIED: {U_FPGAS} (BOARDS['cm3'] lower hole pair at y 2.004 from the edge "
                                 "away from the FPC, a third-party machine reading of RP-008153-DS-1; read "
                                 "2026-12-05); M8 calipers check", note="drawing frame"),
    "cm3_land_d": Param(4.75, f"UNVERIFIED: {U_FPGAS} (keepout_dia 4.75 copper land round each hole; read "
                              "2026-12-05)"),
    "cm3_board_t": Param(1.12, f"UNVERIFIED: {U_FPGAS} (Outline thickness 1.12 from the PDF; read 2026-12-05). "
                               f"CONFLICT: {U_ARBI} reads the same PDF as 1.12 but the STEP carrier (RP-008154-DS-1) "
                               "as 0.75692 ('these are not interchangeable tolerances'); M8 calipers decide"),
    "cm3_board_t_min": Param(0.757, f"UNVERIFIED: {U_ARBI} (STEP carrier thickness 0.75692, the thinner of the two "
                                    "readings; read 2026-12-05); M8 calipers",
                             note="used only for the conservative room behind the board"),
    "cm3_overall_t": Param(11.3, f"UNVERIFIED: {U_FPGAS} (notes: 'Overall thickness printed 11.3 standard, 12 wide, "
                                 "lens tip to connector back'; read 2026-12-05); M8",
                           note="with cm3_lens_h it sets how far the rear connector reaches behind the board"),
    "cm3_lens_xy_d": Param((12.50, 14.40), f"UNVERIFIED: {U_FPGAS} (optical axis at X 12.50, Y 14.40, the centre "
                                           "of feature 1; read 2026-12-05); M8 sets it from calipers",
                           note="drawing frame; lens axis 9.462 mm from the FPC edge"),
    "cm3_module_box_d": Param((7.102, 9.004, 17.902, 19.804),
                              f"UNVERIFIED: {U_FPGAS} (feature 1 'Lens and sensor module' x0 7.102 y0 9.004 x1 "
                              "17.902 y1 19.804, 10.8 mm square; read 2026-12-05); M8",
                              note="drawing frame"),
    "cm3_tail_w": Param(8.9, f"UNVERIFIED: {U_FPGAS} (notes: 'Feature 1's lower body, 8.9 across'; read "
                             "2026-12-05); M8"),
    "cm3_tail_y_d": Param(1.70, f"UNVERIFIED: {U_FPGAS} (notes: the lower body 'reaches to 1.70 from the lower "
                                "edge'; read 2026-12-05); M8", note="drawing frame"),
    "cm3_lens_h": Param(6.98, f"UNVERIFIED: {U_FPGAS} (notes: 'lens assembly 6.98 and 8.3 above the board', "
                              "standard and wide drawings; read 2026-12-05). The lowest lens-tip height of the "
                              "readings, so the field-of-view check is the strictest; M8"),
    "cm3_lens_tip_d": Param(5.75, f"UNVERIFIED: {U_FPGAS} (notes: 'Clear aperture printed o5.75 standard'; read "
                                  "2026-12-05)"),
    "cm3_fpc_back": Param(2.75, f"UNVERIFIED: {U_ARBI} (rear CSI connector with a 2.75 rear projection; read "
                                "2026-12-05); M8"),
    "cm3_fpc_box_d": Param((12.5 - 22.92 / 2, 20.222 - 6.54 / 2, 12.5 + 22.92 / 2, 20.222 + 6.54 / 2),
                           f"UNVERIFIED: {U_ARBI} (STEP footprint 22.92 x 6.54 centred at X 12.5, Y 20.222, the "
                           "larger of the two readings; read 2026-12-05); M8",
                           note="drawing frame (x0, y0, x1, y1), back side"),
    "cm3_hfov_deg": _rec("data/sensing-compute-power.yaml#rpi-camera-module-3.camera_hfov_deg", "deg"),
    "cm3_vfov_deg": _rec("data/sensing-compute-power.yaml#rpi-camera-module-3.camera_vfov_deg", "deg"),
    "cm3_long_axis_u": Param(True, "ASSUMED: the sensor's long (4608 px, 66 deg) axis runs along the 25 mm board "
                                   "edge, so the board's 25 mm edge is horizontal; M20 photographs a level edge "
                                   "to confirm", unit="flag"),
    "cm3_fpc_edge_down": Param(True, "ASSUMED: the FPC edge faces down so the ribbon leaves under the camera and "
                                     "the datum face stays on top; the image is turned 180 deg in software; M20",
                               unit="flag"),
    "cm3_relief_margin": Param(0.5, "ASSUMED: room behind the board beyond the largest rear-connector projection "
                                    "the readings imply (3.76 mm: the 11.5 mm record envelope less the 6.98 mm lens "
                                    "and the 0.757 mm STEP board; arbi's own 2.75 mm is smaller); replace from M8 "
                                    "calipers on the delivered board's back"),
    "cm3_pin_proud": Param(0.4, "ASSUMED: locating-pin height above the board's front face, so the pin still "
                                "engages a 0.757 mm board (which would then rattle 0.36 mm between the seat and the "
                                "lid pads until M8 sets cm3_board_t); the lid pads have blind recesses for the tips; M8"),
    "lid_gap": Param(2.0, "ASSUMED: lid inner face this far in front of the board's front face (front parts "
                          "other than the lens module are not dimensioned on any drawing read); M8"),
    "lens_keepout": Param(1.0, "ASSUMED: margin round the lens module and its flex tail in the lid aperture, "
                               f"generous until M8 sets the lens position (design.md section 6 step 5)"),

    # ---- print clearances and walls ----------------------------------------------------------------------------
    "clr_fit": Param(0.25, "ASSUMED: per-side clearance of pockets, slots and the lid for this printer; replace "
                           "from the M8 caliper check of a fit print (basis: " + U_PIPECLIP + " PETG locating-peg "
                           "tolerance 0.25 mm, read 2026-12-05; BOSL2's slop coupon spans 0.00-0.25 mm)"),
    "clr_pin": Param(0.15, "ASSUMED: radial clearance of the printed pins in the 2.2 mm holes (small features "
                           "print off-size); M8 checks the pins in the delivered board (basis: " + U_BOSL2 +
                     " example '$slop = 0.15', read 2026-12-05)"),
    "clr_pivot": Param(0.10, "ASSUMED: per-side clearance of the 2-prong tab in the 3-prong mount; M8 gauge print "
                             "of the tab in the delivered TELESIN mount (basis: weygoldt uses 0.05 per side, 2.90 "
                             "fingers in 3.00 slots, and warns that too much clearance stops the thumbscrew clamping: "
                             "'0.10 is deliberately tight because the failure being fixed was too much clearance', "
                             + U_WEYGOLDT + "; ridercz uses 0.25, a 3.5 slit for a 3.0 leg, " + U_RIDERCZ +
                             "; both read 2026-12-05)"),
    "clr_band": Param(1.0, "ASSUMED: per-side clearance of the band in the strap clips; the 38 mm is a 1.5 in "
                           "conversion and the band edge tolerance is not published; M29"),
    "wall_min": Param(1.2, "ASSUMED: thinnest structural wall, 3 x 0.4 mm nozzle; M9 weighs and M8 checks the "
                           "print (basis: " + U_NOPSCAD + " 'Minimum wall is about two filaments wide', 0.85 mm "
                           "with its defaults, read 2026-12-05)"),
    "wall": Param(1.6, "ASSUMED: housing and tray walls, 4 perimeters of a 0.4 mm nozzle; M9 weighs the print, "
                       "M8 checks stiffness"),
    "back_t": Param(2.0, "ASSUMED: back plate that carries the tab load; M9 (weigh) and M20 (no flex in the aim)"),
    "roof_t": Param(1.6, "ASSUMED: datum roof thickness; M20 checks the datum stays flat"),
    "lip_overlap": Param(0.8, "ASSUMED: snap lip overlap on the Tx board and lid bead; M8 checks no component "
                              "sits under the lips"),
    "bead_h": Param(0.5, "ASSUMED: snap bead height on the camera housing sides; M8 fit print"),
    "flap_t": Param(1.2, "ASSUMED: lid snap flap thickness; M8 fit print"),
    "flap_reach": Param(3.0, "ASSUMED: how far the lid flaps reach behind the housing rim to the snap bead; M8 "
                             "fit print"),
    "bead_inset": Param(1.0, "ASSUMED: the bead and flaps stop this far short of the housing's top and bottom; "
                             "M8 fit print"),
    "snap_gap": Param(0.1, "ASSUMED: gap between the lid lip and the bead and housing wall when snapped; M8 fit "
                           "print"),
    "pin_tip_relief": Param(0.3, "ASSUMED: extra radius and depth of the lid-pad recesses round the pin tips; M8"),
    "roof_lid_gap": Param(0.3, "ASSUMED: gap between the datum roof's front edge and the lid; M8 fit print"),
    "clip_wall": Param(2.6, "ASSUMED: C-clip wall of the Cat6 clips (saddle, strap and collar clips); M10 pull and "
                            "breakaway test (basis: " + U_PIPECLIP + " clip_wall 2.6 mm 'tuned for PETG' on 15-22 mm "
                            "copper-pipe clips, only the 18 mm clip fit-checked; read 2026-12-05)"),
    "snap_ratio": Param(0.87, "ASSUMED: C-clip opening / Cat6 OD; M10 pull and breakaway test (basis: " + U_PIPECLIP +
                              " snap_ratio 0.87 on 15-22 mm copper-pipe clips with 0.3 mm radial clearance, only the "
                              "18 mm clip fit-checked; read 2026-12-05)", unit="ratio"),
    "clr_cable": Param(0.0, "ASSUMED: radial play of the Cat6 in the C-clips (0: the bore equals cat6_od, so the clip "
                            "locates the cable with no radial preload); M10 pull and breakaway test sets it (basis: "
                            + U_PIPECLIP + " uses 0.3 mm radial play round a pipe; read 2026-12-05)"),
    "saddle_opening_dir": Param("+Y", "ASSUMED: the saddle C-clip opens forward (+Y, away from the head); a pull "
                                      "toward the temple then seats the cable in the closed side, so the plug leaves "
                                      "the jack only by axial slip; M10 pull test", unit="dir"),

    # ---- GoPro-style 2-prong / 3-prong interface (cycle-4 scout 1) ------------------------------------------
    "gp_finger_t": Param(3.0, U_WEYGOLDT + " ('GoPro nominal' 3-prong fingers 3.00; read 2026-12-05). "
                              "The TELESIN mount itself is not dimensioned: M8"),
    "gp_slot_w": Param(3.0, U_WEYGOLDT + " ('GoPro nominal' slots 3.00; read 2026-12-05); M8"),
    "gp_stack_w": Param(15.0, U_WEYGOLDT + " ('GoPro nominal' stack width 15.00; read 2026-12-05); M8"),
    "gp_finger_r": Param(7.5, U_WEYGOLDT + " ('knuckle radius 7.5', 'Tips stay at R7.5 -- that is the standard'; "
                              "read 2026-12-05); also " + U_RIDERCZ + " outer diameter 15"),
    "gp_slot_floor_r": Param(7.75, U_WEYGOLDT + " ('our 2-prong fingers have to enter a real GoPro's R7.75 "
                                   "pocket'; read 2026-12-05); M8"),
    "gp_screw_d": Param(5.0, U_RIDERCZ + " ('__gopro_hole_diameter = 5; // M5'; read 2026-12-05). The TELESIN "
                             "thumbscrew's thread is not published: M8. The mount ships 'with Screw' (UNVERIFIED: "
                             "search extract of the B&H 1652536-REG specs page, seen 2026-12-05; bhphotovideo.com is "
                             "refused)"),
    "gp_bore_d": Param(5.5, U_RIDERCZ + " (hole 5 + 0.5 print tolerance; read 2026-12-05; MoonCactus uses 5.5 on "
                            "its 3-prong part, cycle-4 scout 1 report, not re-read)"),
    "gp_root": Param(12.5, "ASSUMED: tab root this far from the pivot, so the carrier's back plate clears the mount "
                           "over the pitch range; M8 fit print in the delivered TELESIN mount (basis: " + U_RIDERCZ +
                           " gopro_mount_m default leg_height 17 + base_height 3 - 15/2 = 12.5, a library default, "
                           "not a standard; read 2026-12-05)"),
    "gp_knob_r": Param(8.75, "ASSUMED: thumbscrew knob radius, not TELESIN's; M8 on the delivered thumbscrew (basis: "
                             + U_RIDERCZ + " gopro_screw_handle: head 9.5 / 2 + wall 3 + knurl offset -1 + knurl "
                             "radius 2 = 8.75; read 2026-12-05)"),
    "gp_knob_len": Param(10.5, "ASSUMED: thumbscrew knob length beyond the outer finger; M8 (basis: " + U_RIDERCZ +
                               " gopro_screw_handle handle_length = 3 x head height 3.5 = 10.5 with its defaults; "
                               "read 2026-12-05)"),
    "cam_x_from_pivot": Param(0.0, "ASSUMED: lens axis on the pivot, i.e. on the strap's centre line (the 3-prong "
                                   "mount at the forehead midline, M29); design.md section 6 step 4 coverage and kill "
                                   "fact f take only a vertical camera offset, so no lateral one is drawn; M20 records "
                                   "where labels fall in the frame, M29 the roll of the carrier on the strap"),
    "gp_axis_lateral": Param(True, "ASSUMED: the TELESIN 3-prong pivot axis runs left-right across the forehead, "
                                   "so the joint sets pitch; M29 try-on", unit="flag"),

    # ---- strap band (TELESIN GP-HMS-T04) ---------------------------------------------------------------------
    "strap_width": _rec(STRAP_WIDTH_REF, note="band width, taken from the record (the designer keeps 38 mm)"),
    "band_t": Param(2.5, "ASSUMED: elastic band thickness, not published; M29 calipers on the delivered band"),
    "strap_clip_len": Param(10.0, "ASSUMED: strap clip length along the band; M10 (clip holds, breakaway)"),

    # ---- LAN cable (Monoprice 2306) and RJ45 ---------------------------------------------------------------------
    "cat6_od": Param(5.8, f"UNVERIFIED: search extract of {U_MONOPRICE_SHEET} (jacket OD 5.8 +/- 0.3 mm in one "
                          "extract, an unlabelled 5.8 in another; seen 2026-12-05). CONFLICT: search extracts of "
                          f"{U_MONOPRICE_2375} (Monoprice 24 AWG Cat6 patch family 2375-2388: OD 6.0 +/- 0.3 mm, PVC "
                          f"jacket) and {U_MONOPRICE_LINECARD} ('Cable Diameter 6.00mm', other SKUs) give 6.0 mm, and "
                          "Monoprice's cable-diameter guide says 6.0-7.0 mm for standard Cat6 UTP (extracts seen "
                          "2026-12-05; downloads.monoprice.com does not answer here). The clip bore equals this, so "
                          "the clip locates the cable with no radial preload; axial grip, strain relief and the "
                          "breakaway order are M10 checks on the delivered cable"),
    "cat6_od_max": Param(6.3, f"UNVERIFIED: search extract of {U_MONOPRICE_2375} (6.0 + 0.3 mm upper tolerance of a "
                              "sibling 24 AWG Cat6 family, not product 2306; seen 2026-12-05); M10"),
    "rj45_plug_len": Param(22.5, "UNVERIFIED: search extracts of https://media.distrelec.com/Web/Downloads/_t/ds/"
                                 "7918504_eng_tds.pdf and https://uk.rs-online.com/web/p/ethernet-connectors/"
                                 "2662640 (generic 8P8C Cat6 plug 22.5 mm long; seen 2026-12-05); M10"),
    "rj45_plug_w": Param(11.7, "UNVERIFIED: search extract of https://media.distrelec.com/Web/Downloads/_t/ds/"
                               "7918504_eng_tds.pdf (width 11.68 mm; seen 2026-12-05); M10"),
    "rj45_plug_h": Param(8.5, "UNVERIFIED: search extract of https://assets.cef.co.uk/downloads/pdg/"
                              "emitex_em06-015_datasheet/emitex_em06-015_datasheet.pdf (height 8.5 mm; seen "
                              "2026-12-05); M10"),
    "rj45_boot_len": Param(10.0, "ASSUMED: room behind the plug for the moulded boot of product 2306, whose length "
                                 "is not published (2306 is listed as 'Snagless RJ45': UNVERIFIED search extract of "
                                 "https://www.monoprice.com/product?p_id=2306 seen by the cycle-4 integrity reviewer; "
                                 "www.monoprice.com is refused); M10"),

    # ---- Arducam U6248 Tx board --------------------------------------------------------------------------------
    "tx_w": Param(25.0, f"ASSUMED: Tx board width, from RobotShop's 'Board: 25 x 38 mm' ({DESIGN} section 6 step "
                        "5; which board is not stated); M8 calipers"),
    "tx_l": Param(38.0, f"ASSUMED: Tx board length, from RobotShop's 'Board: 25 x 38 mm' ({DESIGN} section 6 step "
                        "5); the pocket is no smaller; M8 calipers"),
    "tx_t": Param(1.6, "ASSUMED: Tx board thickness, not published; M8 calipers"),
    "tx_back_relief": Param(2.0, "ASSUMED: room behind the Tx board for through-hole leads; M8"),
    "tx_ledge": Param(1.5, "ASSUMED: width of the Tx tray ledges the board's back edges rest on; M8"),
    "jack_overhang": Param(10.0, "ASSUMED: RJ45 jack overhang past the 38 mm envelope, with the jack at one short "
                                 "end; no Tx board drawing is published (https://docs.arducam.com/Camera-Extension-"
                                 "Solution/Ethernet-Extension-Kit/ shows product photos only, read 2026-12-05; "
                                 "data/lofi-parts.yaml#arducam-lan-extension-kit-u6248 notes: 'no board outline is "
                                 "published'); M8"),
    "jack_h": Param(14.0, "ASSUMED: RJ45 jack height above the Tx board's front face; M8"),
    "jack_w": Param(16.0, "ASSUMED: RJ45 jack width across the Tx board, centred on it; M8"),
    "jack_on_board": Param(16.0, "ASSUMED: RJ45 jack length on the Tx board, from its +X end; M8"),
    "ffc_w": Param(16.0, "ASSUMED: width of the 15-way ribbon; M8 calipers on the kit ribbon"),
    "ffc_slot_margin": Param(1.0, "ASSUMED: room each side of the ribbon in its exit slot, trough and tray slot; M8"),
    "saddle_arm": Param((4.0, 8.0), "ASSUMED: saddle arm section, thickness (Y) x height (Z); M10 pull test",
                        note="mm x mm"),
    "saddle_web_t": Param(4.0, "ASSUMED: web under the saddle's C-clip; M10 pull test"),
    "ffc_len": Param(80.0, f"{DESIGN} section 4 cable list C1 (8 cm ribbon, kit)"),
    "ffc_channel_t": Param(3.0, "ASSUMED: ribbon trough depth, room for the 45 deg fold; M8"),
    "ffc_fold_gap": Param(2.0, "ASSUMED: room under the housing's ribbon exit, inside the printed ribbon guard, for "
                               "the ribbon's U-turn into the trough (a flattened fold); M8 fit print with the kit "
                               "ribbon"),
    "carrier_gap": Param(3.0, "ASSUMED: gap between the camera housing and the Tx tray for the lid flaps; M8"),

    # ---- collar clip --------------------------------------------------------------------------------------------
    "collar_gap": Param(1.2, "ASSUMED: U-clip gap that pinches a shirt collar by friction; M10"),
    "collar_leg_len": Param(18.0, "ASSUMED: collar clip leg length; M10"),

    # ---- aim (design.md kill fact f, section 6 step 5) -----------------------------------------------------------
    "aim_pitch_deg": Param(10.0, f"{DESIGN} section 6 step 5 (optical axis 10 deg below the carrier's datum edge) "
                                 "and section 2 kill fact f", unit="deg"),
    "aim_tol_deg": Param(2.0, f"{DESIGN} section 6 step 5 (10 deg +/- 2 deg)", unit="deg"),

    # ---- mass estimate inputs (report only; never a src for mass.head.carrier) -------------------------------------
    "petg_density": Param(1.27, U_ORCA_PET + " (filament_density 1.27; the PolyLite PETG @base profile inherits "
                                "it; read 2026-12-05)", unit="g/cm3"),
    "petg_density_high": Param(1.30, f"UNVERIFIED: search extract of {U_POLYMAKER_SHOP} (1.3 g/cm3, ISO 1183, "
                                     "CONFLICT with PolyLite PETG 1.25; seen 2026-12-05)", unit="g/cm3"),
    "petg_density_lit": Param(1.334, U_POROSITY + " (PETG filament grade CPT-3912 measured 1.334 +/- 0.012 g/cm3; "
                                     "not the BOM's Polymaker PETG; read 2026-12-05)", unit="g/cm3",
                              note="the highest density read: the report's solid-mass ceiling"),
    "infill_factor": Param(1.0, "ASSUMED: printed mass / solid mass; 1.0 is an upper bound on that ratio (PETG "
                                "printed at 100% infill showed 6.37% porosity, " + U_POROSITY + "), not on the mass, "
                                "since the density is not bounded; M9 weighs the parts", unit="ratio"),

    # ---- print settings (README) ----------------------------------------------------------------------------------
    "print_nozzle_c": Param(255, U_ORCA_PET + " (nozzle_temperature 255, range 220-260; read 2026-12-05); inside "
                                 f"the 240-260 C of the Polymaker PETG wiki (UNVERIFIED: search extract of "
                                 f"{U_POLYMAKER_WIKI}, seen 2026-12-05)", unit="C"),
    "print_bed_c": Param(70, U_ORCA_POLYLITE + " (hot_plate_temp 70; read 2026-12-05). PolyLite PETG (PB01003) is "
                             "not the BOM's Polymaker PETG (PB05003, data/lofi-parts.yaml#polymaker-petg-1kg notes); "
                             "70 C is the top of the 60-70 C in the Polymaker PETG wiki (UNVERIFIED: search extract of "
                             + U_POLYMAKER_WIKI + ", seen 2026-12-05); the M8 fit print confirms", unit="C"),
    "print_flow": Param(0.95, U_ORCA_POLYLITE + " (filament_flow_ratio 0.95; read 2026-12-05); a starting value from "
                              "the PolyLite PETG profile, not the BOM's Polymaker PETG; the M8 fit print confirms",
                        unit="ratio"),
    "print_fan_pct": Param((20, 60), f"UNVERIFIED: search extract of {U_POLYMAKER_WIKI} (Polymaker PETG [new], the "
                                     "BOM's filament: cooling fan 20-60 %; seen 2026-12-05; the wiki does not answer "
                                     f"here). CONFLICT: {U_ORCA_POLYLITE} (PolyLite PETG, a different SKU) has "
                                     "fan_min_speed 40, fan_max_speed 90 (read 2026-12-05)", unit="%"),
    "print_max_vol": Param(10, U_ORCA_PET + " (filament_max_volumetric_speed 10; read 2026-12-05)",
                           unit="mm3/s"),
    "print_layer_h": Param(0.2, "ASSUMED: layer height for a 0.4 mm nozzle (snapfit-scad printed its PLA snap at "
                                "0.05 mm, " + U_SNAPFIT + ", read 2026-12-05); drop to 0.1 mm if the M8 fit print "
                                "shows rough pins or snaps"),
    "print_perimeters": Param(4, U_PIPECLIP + " ('Material: PETG ...', 'Perimeters: 4 walls for strong clip arms'; "
                                 "read 2026-12-05); the 1.6 mm walls then print solid in 0.4 mm lines (snapfit-scad "
                                 "used 3 in PLA, " + U_SNAPFIT + ")", unit="count"),
    "print_brim": Param(5.0, "ASSUMED: brim on the strap and collar clips, which print standing on end; M8 fit print "
                             "(basis: " + U_SNAPFIT + " 5 mm brim on its PLA snap part; read 2026-12-05)"),
    "print_infill_pct": Param(25, "ASSUMED: 25 % gyroid as snapfit-scad's PLA snap part (" + U_SNAPFIT + ", read "
                                  "2026-12-05), not tested in PETG; the thin parts print near-solid anyway; M9",
                              unit="%"),
    "dry_c_h": Param((60, 6), f"UNVERIFIED: search extract of {U_POLYMAKER_WIKI} ('very hygroscopic'; dry 60 C for "
                              "6 h if it has absorbed moisture; seen 2026-12-05)", unit="C, h"),
}


def p(name: str):
    """The value of a constant."""
    return PARAMS[name].v


def assumed() -> dict[str, Param]:
    return {k: v for k, v in PARAMS.items() if v.assumed}


def provenance_errors() -> list[str]:
    """Rule checks on every provenance string (pure Python): non-empty, an allowed form, ASSUMED names an M-id,
    nothing under build/ is cited and no measurement token appears. Returns a list of problems (empty if clean)."""
    errs = []
    for k, prm in PARAMS.items():
        s = prm.src.strip()
        if not s:
            errs.append(f"{k}: empty provenance")
            continue
        if not s.startswith(SRC_PREFIXES):
            errs.append(f"{k}: provenance must start with one of {SRC_PREFIXES}: {s[:60]!r}")
        if prm.assumed and not M_ID_RE.search(s):
            errs.append(f"{k}: ASSUMED provenance names no M-id of {M_IDS}")
        if "build/" in s:
            errs.append(f"{k}: cites a build/ path")
        if _MEAS_TOKEN in s:
            errs.append(f"{k}: carries a measurement token")
        if s.startswith("data/"):
            try:
                rv = record_value(s)
            except KeyError as e:
                errs.append(f"{k}: {e}")
            else:
                if isinstance(rv, (int, float)) and isinstance(prm.v, (int, float)):
                    if abs(rv - prm.v) > 0.02 * max(abs(rv), 1e-9):
                        errs.append(f"{k}: value {prm.v} != record {rv}")
    return errs


def assumed_table_md() -> str:
    """Markdown table of every ASSUMED constant with its M-id (the cad README carries a copy; a test keeps it in
    step)."""
    rows = ["| Constant | Value | Unit | Replaced by | What would replace it |", "|---|---|---|---|---|"]
    for k, prm in assumed().items():
        what = prm.src.split(":", 1)[1].strip().split(" (basis:")[0].replace("|", "/")
        rows.append(f"| `{k}` | {prm.v} | {prm.unit} | {', '.join(prm.m_ids)} | {what} |")
    return "\n".join(rows)


# ----------------------------------------------------------------------------------------------------- part list

# What each printed part attaches to on the wearer. Route C (design.md section 1a): nothing on the OG110AF protector,
# the G2 or any goggle. `via` names the printed part in between, if any.
ALLOWED_ATTACH = frozenset({"strap_band", "three_prong_mount", "collar"})
FORBIDDEN_ATTACH = frozenset({"protector", "g2", "goggle"})

PART_SPECS: dict[str, dict] = {
    "carrier": {
        "attach_to": "three_prong_mount", "via": None, "qty": 1, "head_worn": True,
        "what": "camera plate with datum roof, 10 deg wedge, screwless CM3 pocket with printed pins, screwless Tx "
                "tray, ribbon trough, cable saddle and the 2-prong tab (the only through-bore: the thumbscrew's)",
        "print": "upside down, datum roof face on the bed (the flattest face, and the one that sets the aim); the "
                 "tab fingers then stand on edge with the thumbscrew bore horizontal, as GoPro-style prongs are "
                 "usually printed; tree supports from the bed under the tab, the back plate's +X part, the Tx tray "
                 "and the saddle arm; none inside the CM3 pocket",
    },
    "carrier_lid": {
        "attach_to": "three_prong_mount", "via": "carrier", "qty": 1, "head_worn": True,
        "what": "snap lid over the CM3 pocket: four pads on the hole lands, the lens aperture with its keep-out, "
                "two snap flaps",
        "print": "front face on the bed, flaps up; no supports",
    },
    "strap_clip_temple": {
        "attach_to": "strap_band", "via": None, "qty": 1, "head_worn": True,
        "what": "closed loop threaded on the band at the right temple (it cannot fall off) with a friction C-clip "
                "for the Cat6 cable",
        "print": "band slot vertical (loop standing on its end); no supports",
    },
    "strap_clip_back": {
        "attach_to": "strap_band", "via": None, "qty": 1, "head_worn": True,
        "what": "as the temple clip, at the back of the head",
        "print": "band slot vertical (loop standing on its end); no supports",
    },
    "collar_clip": {
        "attach_to": "collar", "via": None, "qty": 1, "head_worn": False,
        "what": "friction-only U-clip on the collar at the nape with a friction C-clip for the Cat6 cable",
        "print": "standing on its bridge (top) face, legs and C-clip pointing up, C-clip bore vertical; no "
                 "supports",
    },
}
