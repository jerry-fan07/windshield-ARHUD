"""HiFi head-unit frame CAD and goggle fit check (build/hifi/cad/; item hifi-goggle-fit-cad, critique c005 #15, B-87).

The pure-Python tests (provenance, envelope and readings, the per-axis fit check, the part list, the output-path
rules, the CLI's fit-only mode) run anywhere. The geometry tests need build123d and skip without it
(pytest.importorskip); they measure the built solids (bounding boxes, is_inside probes, boolean overlaps). No test
needs hardware or network.
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from pathlib import Path

import pytest
import yaml

HIFI = Path(__file__).resolve().parents[1]
ARGLASSES = HIFI.parents[1]
CAD = HIFI / "cad"
if str(CAD) not in sys.path:
    sys.path.insert(0, str(CAD))

import hifi_cad_params as P  # noqa: E402
import hifi_frame as F  # noqa: E402
from hifi_cad_params import p  # noqa: E402

MEAS = "MEAS" + "URED"
MODEL_ID = re.compile("claude" + r"-(opus|sonnet|haiku|instant)|" + "claude" + r"-\d", re.IGNORECASE)
PROCEDURE = CAD / "measure_goggle.md"
OWNED = [CAD / "hifi_cad_params.py", CAD / "hifi_frame.py", CAD / "goggle_envelope.yaml",
         CAD / "goggle_readings_template.yaml", CAD / "measure_goggle.md", CAD / "README.md", HIFI / "README.md",
         Path(__file__)]


def _env(width=150.0, top=32.0, bottom=-32.0, pupil=40.0, temporal=30.0, top_depth=40.0, tol=0.0) -> dict:
    """A fixture envelope of goggle_envelope.yaml form (test data, not a goggle)."""
    doc = copy.deepcopy(F.load_envelope())
    for k, v in (("inner_width_hinge", width), ("inner_top_z", top), ("inner_bottom_z", bottom),
                 ("lens_to_eye_pupil", pupil), ("lens_to_eye_temporal", temporal), ("lens_to_eye_top", top_depth)):
        doc["params"][k]["v"] = v
        doc["params"][k]["tol"] = tol
    return doc


def _filled_readings(**over) -> dict:
    doc = yaml.safe_load(F.READINGS_TEMPLATE.read_text(encoding="utf-8"))
    doc.update(goggle_model="S3970HSF", goggle_lot_or_serial="fixture", date="2026-12-20", operator="fixture",
               helper="fixture", instruments="fixture calliper")
    vals = {"G1_pupil_mark_separation": 63.0, "G2_inner_width_hinge": 160.0, "G3_pupil_mark_to_inner_top": 40.0,
            "G4_pupil_mark_to_inner_bottom": 35.0, "G5_seal_line_to_lens_at_pupil": 30.0,
            "G6_seal_line_to_lens_temporal": 24.0, "G7_seal_line_to_lens_top": 28.0,
            "G8_cornea_behind_seal_line": 12.0}
    vals.update(over)
    for k, v in vals.items():
        doc["readings"][k]["v"] = v
    return doc


# ------------------------------------------------------------------------------------------------ provenance

def test_every_constant_has_a_clean_provenance():
    assert P.PARAMS
    for name, prm in P.PARAMS.items():
        assert prm.src.startswith(P.SRC_PREFIXES), f"{name}: {prm.src[:50]!r}"
    assert P.provenance_errors() == []


def test_record_backed_constants_follow_their_records():
    n = 0
    for name, prm in P.PARAMS.items():
        if prm.src.startswith("data/"):
            assert prm.v == P.record_value(prm.src), name
            n += 1
    assert n >= 10, "the module and camera sizes should come from data records"
    assert p("eye_relief") == P.record_value("data/optics-components-diy.yaml#displaymodule-dmgtx0068wuna"
                                             ".eye_relief_mm")


def test_assumed_constants_name_a_real_first_measurement():
    design = (ARGLASSES / "designs" / "hifi" / "design.md").read_text(encoding="utf-8")
    assumed = P.assumed()
    assert assumed
    for name, prm in assumed.items():
        ids = P.REPLACER_RE.findall(prm.src)
        assert ids, name
        for i in ids:
            if i.startswith("FM-"):
                assert re.search(rf"\b{i}\b", design), f"{name}: {i} is not in design.md"


def test_readme_assumed_table_is_in_step():
    text = (CAD / "README.md").read_text(encoding="utf-8")
    block = text.split("<!-- ASSUMED-TABLE:BEGIN -->\n", 1)[1].split("<!-- ASSUMED-TABLE:END -->", 1)[0]
    assert block.strip() == P.assumed_table_md().strip(), "README ASSUMED table is stale: regenerate it"


def test_no_measurement_token_build_src_or_model_id_in_owned_files():
    for f in OWNED:
        text = f.read_text(encoding="utf-8")
        if f.name != "test_hifi_cad.py":
            assert MEAS not in text, f"{f.name} carries a measurement token"
        assert not MODEL_ID.search(text), f"{f.name} carries a Claude model id"


# ------------------------------------------------------------------------------------------- envelope and procedure

def test_envelope_file_is_assumed_and_names_fm1_and_its_reading():
    raw = yaml.safe_load(F.ENVELOPE_PATH.read_text(encoding="utf-8"))
    assert F.envelope_errors(raw) == []
    assert raw["status"] == "ASSUMED"
    proc = PROCEDURE.read_text(encoding="utf-8")
    for k in F.ENVELOPE_KEYS:
        e = raw["params"][k]
        assert e["src"].startswith("ASSUMED:") and "FM-1" in e["src"], k
        assert e["tol"] > 0, k
        for g in re.findall(r"G\d", e["reading"]):
            assert f"### {g}" in proc or f"and {g}:" in proc or f", {g}" in proc, f"{k}: {g} not in the procedure"


def test_procedure_covers_every_reading_and_eye_safety():
    proc = PROCEDURE.read_text(encoding="utf-8")
    for key in F.READING_KEYS + (F.H_CHECK_KEY,):
        assert f"`{key}`" in proc, f"{key} not named in measure_goggle.md"
    for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"):
        assert g in proc
    assert "Never point a probe, calliper, rule or pen toward a wearer's eye" in proc
    assert "off the face" in proc and "outside" in proc
    assert "build/hifi/safety/wear-gate.yaml" in proc and "GOGGLE-MARK" in proc
    assert "outside the repository" in proc


def test_template_matches_the_reader_and_is_unfilled():
    doc = yaml.safe_load(F.READINGS_TEMPLATE.read_text(encoding="utf-8"))
    assert set(F.READING_KEYS) | {F.H_CHECK_KEY} == set(doc["readings"])
    errs = F.readings_errors(doc)
    assert any("fill in a number" in e for e in errs)
    with pytest.raises(ValueError):
        F.readings_to_envelope(doc)


def test_readings_convert_to_an_envelope():
    env = F.readings_to_envelope(_filled_readings())
    assert F.envelope_errors(env) == []
    assert env["status"] == "readings"
    prm = env["params"]
    assert prm["inner_width_hinge"]["v"] == 160.0
    assert prm["inner_top_z"]["v"] == 40.0 and prm["inner_bottom_z"]["v"] == -35.0
    assert prm["lens_to_eye_pupil"]["v"] == pytest.approx(30.0 + 12.0 - 2.0)
    assert prm["lens_to_eye_temporal"]["v"] == pytest.approx(24.0 + 12.0 - 2.0)
    assert prm["lens_to_eye_pupil"]["tol"] == pytest.approx(math.sqrt(0.5 ** 2 + 2.0 ** 2 + 2.0 ** 2), abs=1e-3)
    assert env["stations"]["pupil_half_separation"]["v"] == 31.5
    assert F.fit_check(env)["envelope_status"] == "readings"


def test_readings_rejections():
    with pytest.raises(ValueError, match="G3 \\+ G4"):
        F.readings_to_envelope(_filled_readings(H_inner_height_at_pupil=70.0))      # 40 + 35 = 75
    assert F.readings_to_envelope(_filled_readings(H_inner_height_at_pupil=74.0))
    with pytest.raises(ValueError):
        F.readings_to_envelope(_filled_readings(G2_inner_width_hinge=-1.0))
    bad = _filled_readings()
    bad["notes"] = MEAS
    with pytest.raises(ValueError, match="measurement token"):
        F.readings_to_envelope(bad)
    bad = _filled_readings()
    bad["date"] = None
    with pytest.raises(ValueError, match="date"):
        F.readings_to_envelope(bad)


def test_envelope_schema_rejections():
    doc = _env()
    doc["params"]["inner_top_z"]["v"] = -1.0
    assert F.envelope_errors(doc)
    doc = _env()
    doc["params"]["lens_to_eye_pupil"]["src"] = "a guess"
    assert any("FM-1" in e for e in F.envelope_errors(doc))
    assert F.envelope_errors({"schema": "something else"})


# ---------------------------------------------------------------------------------------------- fit check (pure)

def test_fit_check_reports_per_axis_clearance():
    rep = F.fit_check()
    assert rep["DRYRUN"] is True and rep["envelope_status"] == "ASSUMED"
    assert tuple(rep["axes"]) == F.AXES
    for ax, a in rep["axes"].items():
        assert set(a) == {"clearance_mm", "required_mm", "binding_part", "verdict"}, ax
        assert isinstance(a["clearance_mm"], float)
        assert a["binding_part"] in rep["parts"]
        assert a["verdict"] in ("OK", "TIGHT", "INTERFERENCE")
    for name, cl in rep["parts"].items():
        assert set(cl) == set(F.AXES), name
    assert rep["verdict"] in ("GO", "NO-GO") and rep["go"] == (rep["verdict"] == "GO")


def test_fit_check_fails_on_a_too_small_envelope():
    rep = F.fit_check(_env(width=100.0, top=15.0, bottom=-15.0, pupil=20.0, temporal=15.0, top_depth=20.0))
    assert rep["go"] is False and rep["verdict"] == "NO-GO"
    for ax in F.AXES:
        assert rep["axes"][ax]["verdict"] == "INTERFERENCE", ax
        assert rep["axes"][ax]["clearance_mm"] < 0
        assert any(r.startswith(f"{ax}: INTERFERENCE") for r in rep["reasons"])


def test_fit_check_go_on_a_roomy_envelope_only_with_the_world_lens_cut():
    roomy = _env(width=200.0, top=120.0, bottom=-60.0, pupil=100.0, temporal=100.0, top_depth=100.0)
    full = F.fit_check(roomy)
    assert all(a["verdict"] == "OK" for a in full["axes"].values())
    assert full["go"] is False, "the full 54 x 45 mm world lens overlaps the engines: an INTERNAL interference"
    assert all(r.startswith("INTERNAL lens_carrier_world") for r in full["reasons"])
    cut = F.layout(world_lens_top_z=F.world_lens_top_cut_needed())
    rep = F.fit_check(roomy, cut)
    assert rep["go"] is True and rep["verdict"] == "GO" and rep["reasons"] == []


def test_fit_arithmetic_follows_the_envelope():
    base = F.fit_check(_env())["axes"]
    narrow = F.fit_check(_env(width=140.0))["axes"]
    assert narrow["X"]["clearance_mm"] == pytest.approx(base["X"]["clearance_mm"] - 5.0)
    deeper = F.fit_check(_env(pupil=45.0, temporal=35.0, top_depth=45.0))["axes"]
    assert deeper["Y"]["clearance_mm"] == pytest.approx(base["Y"]["clearance_mm"] + 5.0)
    loose = F.fit_check(_env(tol=1.0))["axes"]
    assert loose["X"]["clearance_mm"] == pytest.approx(base["X"]["clearance_mm"] - 0.5)
    assert loose["Z+"]["clearance_mm"] == pytest.approx(base["Z+"]["clearance_mm"] - 1.0)
    assert loose["Z-"]["clearance_mm"] == pytest.approx(base["Z-"]["clearance_mm"] - 1.0)
    assert loose["Y"]["clearance_mm"] == pytest.approx(base["Y"]["clearance_mm"] - 1.0)
    tight = F.fit_check(_env(width=2 * (68.5 + 0.5)))["axes"]["X"]
    assert tight["verdict"] == "TIGHT" and tight["clearance_mm"] == pytest.approx(0.5)


def test_minimum_interior_is_exactly_what_the_fit_needs():
    L = F.layout(world_lens_top_z=F.world_lens_top_cut_needed())
    for groups in (("display",), ("display", "driver"), F.GROUPS):
        mi = F.minimum_interior(L, groups)
        d = mi["lens_to_eye_flat_lens_mm"] + 0.01
        fits = _env(width=mi["inner_width_hinge_mm"] + 0.02, top=mi["inner_top_z_mm"] + 0.01,
                    bottom=mi["inner_bottom_z_mm"] - 0.01, pupil=d, temporal=d, top_depth=d)
        rep = F.fit_check(fits, L, groups)
        assert rep["go"] is True, (groups, rep["reasons"])
        small = _env(width=mi["inner_width_hinge_mm"] - 4.0, top=mi["inner_top_z_mm"] - 1.0,
                     bottom=mi["inner_bottom_z_mm"] + 1.0, pupil=d - 4.0, temporal=d - 4.0, top_depth=d - 4.0)
        bad = F.fit_check(small, L, groups)
        assert {a["verdict"] for a in bad["axes"].values()} <= {"TIGHT", "INTERFERENCE"}, groups
    a = F.minimum_interior(L, ("display",))
    b = F.minimum_interior(L, F.GROUPS)
    assert b["inner_top_z_mm"] > a["inner_top_z_mm"]


def test_layout_follows_the_display_drawing():
    L = F.layout()
    e, wg = L.boxes["dmgtx_engine_R"], L.boxes["dmgtx_waveguide_R"]
    assert wg.y0 == p("eye_relief") and e.z0 == wg.z1, "the engine sits on top of the waveguide (top-down design)"
    assert wg.z0 == pytest.approx(-p("dm_pupil_above_wg_bottom"))
    assert e.z1 - wg.z0 == pytest.approx(p("dm_height"))
    assert e.x1 - e.x0 == pytest.approx(p("dm_module_w"))
    assert (e.x0 + e.x1) / 2 == pytest.approx(p("ipd_nominal") / 2)
    assert F.world_lens_top_cut_needed() == pytest.approx(e.z0 - p("clr_fit") - p("rim_wall"))


def test_slot_range_and_sled_clearances_at_its_ends():
    lo, hi = F._ipd_range()
    assert (lo, hi) == (p("ipd_nominal") - 2 * p("ipd_slot_half_travel"),
                        p("ipd_nominal") + 2 * p("ipd_slot_half_travel"))
    with pytest.raises(ValueError):
        F.layout(ipd_set=lo - 1.0)
    with pytest.raises(ValueError):
        F.layout(ipd_set=hi + 1.0)
    for s in (lo, hi):
        L = F.layout(ipd_set=s, world_lens_top_z=F.world_lens_top_cut_needed())
        bad = [i for i in F.internal_checks(L) if i["verdict"] != "OK"]
        assert bad == [], (s, bad)


def test_nothing_attaches_to_the_goggle():
    assert set(P.PART_SPECS) == {"chassis", "engine_sled_L", "engine_sled_R", "lens_carrier_eye",
                                 "lens_carrier_world", "brow_bar", "temple_arm_L", "temple_arm_R"}
    for name, spec in P.PART_SPECS.items():
        assert spec["attach_to"] in P.ALLOWED_ATTACH, name
        assert spec["attach_to"] not in P.FORBIDDEN_ATTACH, name
        assert spec["via"] is None or spec["via"] in P.PART_SPECS, name
        assert "goggle" not in str(spec["attach_to"]) + str(spec["via"]), name
        assert spec["group"] in F.GROUPS


def test_ffc_reach_and_camera_to_eye():
    reach = F.ffc_reach()
    assert {r["camera"] for r in reach} == {"cam_imx378", "cam_ov9282_L", "cam_ov9282_R"}
    assert all(r["reaches"] and r["route_mm"] < r["ffc_mm"] for r in reach)
    c = F.camera_to_eye()
    assert c["eye_below_camera_mm"] > 0 and c["eye_behind_camera_front_mm"] > 0
    assert c["baseline_mm"] == p("cam_baseline")


# --------------------------------------------------------------------------------------------- output path and CLI

def test_out_dir_rules(tmp_path):
    assert F.forbidden_reason(CAD) is not None
    assert F.forbidden_reason(tmp_path / "measurements" / "hifi") is not None
    assert F.forbidden_reason(tmp_path) is None
    with pytest.raises(F.OutDirError):
        F.resolve_out(None, env={})
    with pytest.raises(F.OutDirError):
        F.resolve_out(str(CAD / "out"), env={})
    assert F.resolve_out(None, env={F.ENV_OUT: str(tmp_path / "o")}) == (tmp_path / "o").resolve()
    with pytest.raises(F.OutDirError):
        F.write_dryrun_text(CAD / "x.json", "{}")


def test_cli_refuses_repo_and_measurements_dirs(tmp_path, capsys):
    assert F.main(["--fit-only", "--out", str(CAD / "out")]) == 2
    assert F.main(["--fit-only", "--out", str(tmp_path / "measurements")]) == 2
    assert not (CAD / "out").exists()
    assert "refused" in capsys.readouterr().err


def test_cli_fit_only_writes_a_dryrun_report(tmp_path, capsys):
    rc = F.main(["--fit-only", "--out", str(tmp_path)])
    rep_text = (tmp_path / "fit_report.json").read_text(encoding="utf-8")
    assert rep_text.startswith("DRYRUN\n")
    rep = json.loads(rep_text.split("\n", 1)[1])
    assert rc == (0 if rep["go"] else 1)
    assert set(rep["axes"]) == set(F.AXES)
    assert set(rep["minimum_interior"]) == {"display", "display+driver", "all (design.md build step 2)"}
    out = capsys.readouterr().out
    for ax in F.AXES:
        assert re.search(rf"^\s+{re.escape(ax)}\s+clearance", out, re.M), ax
    assert "verdict:" in out


def test_cli_readings_round_trip(tmp_path):
    sheet = tmp_path / "sheet.yaml"
    sheet.write_text(yaml.safe_dump(_filled_readings()), encoding="utf-8")
    out = tmp_path / "o"
    F.main(["--readings", str(sheet), "--fit-only", "--out", str(out)])
    conv = out / "goggle_envelope_from_readings.json"
    assert conv.read_text(encoding="utf-8").startswith("DRYRUN\n")
    assert F.load_envelope(conv)["status"] == "readings"
    out2 = tmp_path / "o2"
    F.main(["--envelope", str(conv), "--fit-only", "--out", str(out2)])
    a = json.loads((out / "fit_report.json").read_text(encoding="utf-8").split("\n", 1)[1])
    b = json.loads((out2 / "fit_report.json").read_text(encoding="utf-8").split("\n", 1)[1])
    assert a["axes"] == b["axes"]
    blank = tmp_path / "blank.yaml"
    blank.write_text(F.READINGS_TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    assert F.main(["--readings", str(blank), "--fit-only", "--out", str(tmp_path / "o3")]) == 2


# -------------------------------------------------------------------------------------------- geometry (build123d)

@pytest.fixture(scope="module")
def nominal():
    pytest.importorskip("build123d")
    L = F.layout()
    return L, F.build_parts(L), F.reference_solids(L)


@pytest.fixture(scope="module")
def export(tmp_path_factory):
    pytest.importorskip("build123d")
    out = tmp_path_factory.mktemp("hifi_cad_export")
    return out, F.export_all(out)


def _within(bb, box, tol=1e-3):
    return (bb.min.X >= box.x0 - tol and bb.max.X <= box.x1 + tol and bb.min.Y >= box.y0 - tol
            and bb.max.Y <= box.y1 + tol and bb.min.Z >= box.z0 - tol and bb.max.Z <= box.z1 + tol)


def test_every_part_builds_inside_its_layout_box(nominal):
    L, parts, _ = nominal
    assert set(parts) == set(P.PART_SPECS)
    chassis_box = L.boxes["chassis.upper"]
    for k in ("chassis.post_lower_L", "chassis.post_lower_R", "chassis.standoffs"):
        chassis_box = chassis_box.union(L.boxes[k])
    boxes = {"chassis": chassis_box, "brow_bar": L.boxes["brow_bar"]}
    for k in ("engine_sled_L", "engine_sled_R", "lens_carrier_eye", "lens_carrier_world", "temple_arm_L",
              "temple_arm_R"):
        boxes[k] = L.boxes[k]
    for name, part in parts.items():
        assert part.is_valid, name
        assert part.volume > 100.0, name
        bb = part.bounding_box()
        assert _within(bb, boxes[name]), (name, F._bbox(part), boxes[name].as_list())
    sled = parts["engine_sled_R"].bounding_box()
    assert sled.size.X == pytest.approx(L.boxes["engine_sled_R"].x1 - L.boxes["engine_sled_R"].x0, abs=1e-3)


def test_engine_pocket_and_slots_are_open(nominal):
    import build123d as bd
    L, parts, _ = nominal
    e = L.boxes["dmgtx_engine_R"]
    centre = bd.Vector((e.x0 + e.x1) / 2, (e.y0 + e.y1) / 2, (e.z0 + e.z1) / 2)
    assert not parts["engine_sled_R"].is_inside(centre), "the engine pocket is not empty"
    d = L.d
    z_rail = (d["sled_z1"] + d["rail_z1"]) / 2
    r = p("m2_clear_d") / 2
    for side in ("L", "R"):
        x0, x1 = F.slot_xs(side)
        for x in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
            assert not parts["chassis"].is_inside(bd.Vector(x, d["y_mid"], z_rail)), (side, x)
        assert parts["chassis"].is_inside(bd.Vector(x1 + r + 1.0, d["y_mid"], z_rail)), side
        lo, hi = F._ipd_range()
        for s in (lo, hi):
            for hx in F.sled_hole_xs(F.layout(ipd_set=s), side):
                assert not parts["chassis"].is_inside(bd.Vector(hx, d["y_mid"], z_rail)), (side, s, hx)


def test_lenses_seat_and_interferences_are_as_designed(nominal):
    _, parts, refs = nominal
    pairs = {i["pair"] for i in F.solid_interferences(parts, refs)}
    assert pairs == {"lens_carrier_world / dmgtx_engine_L", "lens_carrier_world / dmgtx_engine_R",
                     "dmgtx_engine_L / lens_world_L", "dmgtx_engine_R / lens_world_R"}
    for side in ("L", "R"):
        assert F.inter_volume(parts["lens_carrier_eye"], refs[f"lens_eye_{side}"]) < 1e-3
        assert F.inter_volume(parts["lens_carrier_world"], refs[f"lens_world_{side}"]) < 1e-3


def test_world_lens_cut_clears_every_solid_overlap():
    pytest.importorskip("build123d")
    L = F.layout(world_lens_top_z=F.world_lens_top_cut_needed())
    assert F.solid_interferences(F.build_parts(L), F.reference_solids(L)) == []


def test_export_writes_dryrun_stl_and_mass_manifest(export):
    out, man = export
    text = (out / "manifest.json").read_text(encoding="utf-8")
    assert text.startswith("DRYRUN\n")
    j = json.loads(text.split("\n", 1)[1])
    assert j["DRYRUN"] is True
    assert {r["part"] for r in j["parts"]} == set(P.PART_SPECS)
    for r in j["parts"]:
        assert r["mass_g_estimate"] > 0 and r["mass_g_estimate_high"] > r["mass_g_estimate"], r["part"]
        assert r["mass_g_estimate"] == pytest.approx(r["volume_mm3"] * p("pa12_density") / 1000.0, abs=0.01)
        stl = out / r["files"][0]
        head = stl.read_bytes()[:80]
        assert head.startswith(b"DRYRUN"), stl.name
        n = int.from_bytes(stl.read_bytes()[80:84], "little")
        assert stl.stat().st_size == 84 + 50 * n, f"{stl.name} is not a valid binary STL"
    t = j["totals"]
    assert t["printed_mass_g_estimate"] == pytest.approx(sum(r["mass_g_estimate"] for r in j["parts"]), abs=0.02)
    assert t["frame_mass_cap_g"]["src"] == "data/hifi-parts.yaml#hifi-frame-mjf-pa12.mass_g_cap"
    assert set(j["minimum_interior"]) == {"display", "display+driver", "all (design.md build step 2)"}
    assert set(j["fit"]["axes"]) == set(F.AXES)
    assert MEAS not in text
