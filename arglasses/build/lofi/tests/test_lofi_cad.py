"""Route-C carrier, strap-clip and collar-clip CAD checks (build/lofi/cad/; item lofi-route-c-cad, backlog B-8).

Geometry tests need build123d and skip without it (pytest.importorskip). The pure-Python tests (provenance, part
list, output-path rules) run anywhere; test_without_build123d shows both halves in a subprocess that hides
build123d. Every geometry check measures the built solids (faces, is_inside probes, boolean overlaps), not the
parameters that made them.
"""
from __future__ import annotations

import inspect
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
CAD = LOFI / "cad"
for _p in (CAD, LOFI / "runtime"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_params as P  # noqa: E402
from lofi_params import p  # noqa: E402

SCRIPT = CAD / "lofi_carrier.py"
NO_CAD_ENV = "LOFI_CAD_TEST_NO_BUILD123D"
MEAS = "MEAS" + "URED"


def _record(fname: str, rid: str) -> dict:
    doc = yaml.safe_load((ARGLASSES / "data" / fname).read_text(encoding="utf-8"))
    recs = doc["records"] if isinstance(doc, dict) and "records" in doc else doc
    return {r["id"]: r for r in recs}[rid]


# ------------------------------------------------------------------------------------------------ pure Python

def test_every_constant_has_a_provenance():
    assert P.PARAMS, "no constants"
    for name, prm in P.PARAMS.items():
        assert isinstance(prm.src, str) and prm.src.strip(), f"{name}: empty provenance"
        assert prm.src.startswith(P.SRC_PREFIXES), f"{name}: {prm.src[:50]!r} is not an allowed provenance form"
    assert P.provenance_errors() == []


def test_every_assumed_constant_names_an_m_id():
    assumed = P.assumed()
    assert assumed, "the Tx outline, clearances and band thickness are ASSUMED; none found"
    for name, prm in assumed.items():
        ids = P.M_ID_RE.findall(prm.src)
        assert ids, f"{name}: ASSUMED provenance names no M-id"
        assert {"M" + i for i in ids} <= set(P.M_IDS), name


def test_provenance_cites_no_build_path_and_no_measurement():
    for name, prm in P.PARAMS.items():
        assert "build/" not in prm.src, name
        assert MEAS not in prm.src, name


def test_data_record_constants_follow_their_records():
    """The CM3 size and the band width come from their records (the designer keeps both)."""
    cam = _record("sensing-compute-power.yaml", "rpi-camera-module-3")["specs"]["size_mm"]["v"]
    assert (p("cm3_w"), p("cm3_h"), p("cm3_envelope_h")) == tuple(cam)
    strap = _record("lofi-parts.yaml", "telesin-gp-hms-t04-head-strap")["specs"]["strap_width_mm"]["v"]
    assert p("strap_width") == strap
    assert P.PARAMS["strap_width"].src == P.STRAP_WIDTH_REF


def test_part_list_attaches_only_off_ppe():
    """Route C (design.md section 1a): parts attach to the strap band, the 3-prong mount or the collar, never to the
    protector, the G2 or a goggle."""
    assert set(P.PART_SPECS) == {"carrier", "carrier_lid", "strap_clip_temple", "strap_clip_back", "collar_clip"}
    for name, spec in P.PART_SPECS.items():
        assert spec["attach_to"] in P.ALLOWED_ATTACH, name
        assert spec["attach_to"] not in P.FORBIDDEN_ATTACH, name
        assert spec.get("via", spec["attach_to"]) not in P.FORBIDDEN_ATTACH, name


def test_cad_readme_lists_every_assumed_constant():
    text = (CAD / "README.md").read_text(encoding="utf-8")
    block = text.split("<!-- ASSUMED-TABLE:BEGIN -->\n", 1)[1].split("<!-- ASSUMED-TABLE:END -->", 1)[0]
    assert block.strip() == P.assumed_table_md().strip(), "README ASSUMED table is stale: regenerate it"
    for word in ("255", "70", "0.95", "gyroid", "Orientation", "Post-processing", "M8 caliper", "M9"):
        assert word in text, word
    for name, prm in P.assumed().items():
        row = next((ln for ln in text.splitlines() if ln.startswith(f"| `{name}` |")), None)
        assert row, f"README ASSUMED table lacks {name}"
        for m in prm.m_ids:
            assert m in row, f"{name}: README row lacks {m}"


def test_ribbon_route_fits_the_8_cm_ribbon():
    """Pure layout check (no build123d): the C1 route as a polyline, from the CM3 connector behind the board's lower
    edge, out of the exit slot, round the U-turn in the guard, up the trough and across to the Tx tray's inner -X face,
    is shorter than the 80 mm kit ribbon (design.md section 4 C1). The rest reaches the Tx board's ribbon socket,
    whose position is an M8 check."""
    import lofi_carrier as C
    L = C.layout()
    yt = p("back_t") + p("ffc_channel_t") / 2
    pts = [C.board_point(L, 0.0, -p("cm3_h_drawing") / 2, -L.fpc_depth / 2),
           C.board_point(L, 0.0, -L.hv, -L.relief / 2),
           (0.0, (yt + L.y_exit) / 2, L.z_guard),
           (0.0, yt, L.z_exit),
           (0.0, yt, L.zc),
           (L.x0, yt, L.zc)]
    route = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    assert route <= p("ffc_len") - 20.0, route   # ASSUMED margin: 20 mm left for the Tx socket and slack (M8)


def test_cli_refuses_repository_and_measurements_paths(tmp_path):
    for bad in (ARGLASSES / "eval", tmp_path / "measurements" / "lofi"):
        r = subprocess.run([sys.executable, str(SCRIPT), "--out", str(bad)], capture_output=True, text=True,
                           cwd=ARGLASSES, timeout=120)
        assert r.returncode != 0, bad
        assert "refused" in r.stderr, r.stderr
    assert not (tmp_path / "measurements").exists()


def test_without_build123d(tmp_path):
    """With build123d hidden (a shim module on PYTHONPATH that raises ModuleNotFoundError, as an uninstalled
    build123d does), the geometry tests skip and the pure-Python tests pass. The skips must come from the failed
    import itself (importorskip's reason), one for every test that uses the `cad` fixture."""
    if os.environ.get(NO_CAD_ENV):
        pytest.skip("inner run")
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "build123d.py").write_text(
        "raise ModuleNotFoundError('build123d hidden for the no-CAD test', name='build123d')\n")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(shim), str(ARGLASSES)]), **{NO_CAD_ENV: "1"})
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rs", str(Path(__file__))],
                       capture_output=True, text=True, cwd=ARGLASSES, env=env, timeout=600)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "failed" not in out and " passed" in out and " skipped" in out, out
    n_geometry = sum(1 for name, fn in globals().items()
                     if name.startswith("test_") and callable(fn) and "cad" in inspect.signature(fn).parameters)
    skipped = sum(int(n) for n in re.findall(r"SKIPPED \[(\d+)\] [^\n]*could not import 'build123d'", out))
    assert n_geometry >= 13 and skipped == n_geometry, (n_geometry, skipped, out)


# ------------------------------------------------------------------------------------------------- geometry

@pytest.fixture(scope="module")
def cad():
    pytest.importorskip("build123d")
    import lofi_carrier as C
    L = C.layout()
    parts = C.build_parts()
    return {"C": C, "L": L, "parts": parts, "ref": C.reference_solids(L)}


def _vec(t):
    import build123d as bd
    return bd.Vector(*t)


def test_every_part_is_a_valid_closed_solid(cad):
    from OCP.BRep import BRep_Tool
    for name, part in cad["parts"].items():
        assert part.is_valid, name
        assert len(part.solids()) == 1, f"{name}: {len(part.solids())} solids"
        assert part.volume > 100.0, name
        for sh in part.solids()[0].shells():
            assert BRep_Tool.IsClosed_s(sh.wrapped), f"{name}: open shell"


def test_attach_to_of_built_parts(cad):
    assert set(cad["parts"]) == set(P.PART_SPECS)
    for name in cad["parts"]:
        assert P.PART_SPECS[name]["attach_to"] in {"strap_band", "three_prong_mount", "collar"}
        assert P.PART_SPECS[name]["attach_to"] not in {"protector", "g2", "goggle"}


def test_cm3_pocket_inner_size(cad):
    """Inner length and width at the board's mid-plane: at least the record's size_mm[0:2] plus the per-side
    clearance on both sides, and at most that size plus 1.0 mm."""
    C, L = cad["C"], cad["L"]
    solid = cad["parts"]["carrier"].solids()[0]
    u, v, w, _ = C.board_axes(L)
    size = _record("sensing-compute-power.yaml", "rpi-camera-module-3")["specs"]["size_mm"]["v"]
    mid = C.board_point(L, 0.0, 0.0, L.tb / 2)
    du = C.wall_distance(solid, mid, u, 20) + C.wall_distance(solid, mid, tuple(-x for x in u), 20)
    dv = C.wall_distance(solid, mid, v, 20) + C.wall_distance(solid, mid, tuple(-x for x in v), 20)
    clr = p("clr_fit")
    for got, want in ((du, size[0]), (dv, size[1])):
        assert want + 2 * clr - 0.01 <= got <= want + 1.0, (got, want)


def test_pins_at_hole_pattern(cad):
    """Four printed pins on the 21.0 x 12.5 mm pattern (+/- 0.05), axes along the optical axis."""
    C, L = cad["C"], cad["L"]
    r_pin = p("cm3_hole_d") / 2 - p("clr_pin")
    pins = C.round_pins(cad["parts"]["carrier"], r_pin)
    assert len(pins) == 4, len(pins)
    u, v, w, o = (_vec(t) for t in C.board_axes(L))
    uv = []
    for pt, d in pins:
        assert abs(abs(d.dot(w)) - 1.0) < 1e-6
        rel = pt - o
        uv.append((rel.dot(u), rel.dot(v)))
    us = sorted({round(a, 3) for a, _ in uv})
    vs = sorted({round(b, 3) for _, b in uv})
    assert len(us) == 2 and len(vs) == 2, uv
    assert abs((us[1] - us[0]) - 21.0) <= 0.05
    assert abs((vs[1] - vs[0]) - 12.5) <= 0.05
    assert r_pin * 2 < p("cm3_hole_d")


def test_seat_is_10_deg_to_the_datum_edge(cad):
    """The datum is the flat top face (normal +Z) with straight fore-aft edges; the CM3 seat faces (pad tops) are
    planar, and their normal (the optical axis) is 10.0 +/- 0.1 deg below the datum edge, inside the design's
    10 +/- 2 deg."""
    import build123d as bd
    C, L = cad["C"], cad["L"]
    body = cad["parts"]["carrier"]
    planes = [f for f in body.faces() if f.geom_type == bd.GeomType.PLANE]
    top = max((f for f in planes if f.normal_at(f.center()).Z > 0.99999), key=lambda f: f.center().Z)
    assert math.isclose(top.center().Z, body.bounding_box().max.Z, abs_tol=1e-6)
    fore_aft = [e for e in top.edges() if e.geom_type == bd.GeomType.LINE
                and abs(abs((e.end_point() - e.start_point()).normalized().Y) - 1) < 1e-9]
    assert fore_aft, "no straight fore-aft datum edge on the top face"
    datum = (fore_aft[0].end_point() - fore_aft[0].start_point()).normalized()
    if datum.Y < 0:
        datum = -datum
    assert max(e.length for e in fore_aft) >= 15.0
    _, _, w, o = (_vec(t) for t in C.board_axes(L))
    seats = [f for f in planes if f.normal_at(f.center()).dot(w) > 0.999 and abs((f.center() - o).dot(w)) < 1e-6]
    assert len(seats) == 4, len(seats)
    for f in seats:
        n = f.normal_at(f.center())
        ang = math.degrees(math.acos(max(-1.0, min(1.0, n.dot(datum)))))
        assert abs(ang - 10.0) <= 0.1, ang
        assert n.Z < 0, "the optical axis must point below the datum, not above"
        assert abs(ang - p("aim_pitch_deg")) <= p("aim_tol_deg")


def test_tab_interleaves_with_a_3_prong_mount(cad):
    """The 2-prong tab sits between the fingers of a modelled 3-prong mount (de-facto GoPro grid) with at least the
    clearance on each side, over a +/-30 deg swing; its tips stay inside the mount's slot floor radius."""
    C, L = cad["C"], cad["L"]
    body = cad["parts"]["carrier"]
    c = p("clr_pivot")
    for theta in (-30.0, 0.0, 30.0):
        assert C.inter_volume(body, C.three_prong_mount(L, theta)) < 1e-6, theta
    assert C.inter_volume(body, C.three_prong_mount(L, 0.0, grow=c - 0.01)) < 1e-6
    assert C.inter_volume(body, C.three_prong_mount(L, 0.0, grow=c + 0.05)) > 1.0, "tab looser than the clearance"
    assert p("gp_finger_r") < p("gp_slot_floor_r")


def test_tab_bore_matches_thumbscrew(cad):
    C, L = cad["C"], cad["L"]
    holes = [h for h in C.round_holes(cad["parts"]["carrier"]) if h["through"]]
    assert len(holes) == 1, holes
    h = holes[0]
    d = 2 * h["r"]
    assert math.isclose(d, p("gp_bore_d"), abs_tol=1e-6)
    assert 0.2 <= d - p("gp_screw_d") <= 0.6, d
    assert abs(abs(h["dir"].X) - 1.0) < 1e-9, "bore must run along the pivot axis (X)"
    rel = h["origin"] - _vec((L.x_tab, L.y_pivot, L.zc))
    assert math.hypot(rel.Y, rel.Z) < 1e-6, "bore off the pivot"
    assert h["faces"] == 2, "the bore runs through both tab fingers"


def test_exactly_one_through_bore_across_all_parts(cad):
    """No screw hole anywhere except the thumbscrew bore: blind pin-tip recesses and open C-clip bores do not
    count, closed through-holes do."""
    C = cad["C"]
    through = [(name, h) for name, part in cad["parts"].items() for h in C.round_holes(part) if h["through"]]
    assert len(through) == 1, [(n, round(h["r"], 3)) for n, h in through]
    assert through[0][0] == "carrier"
    assert math.isclose(2 * through[0][1]["r"], p("gp_bore_d"), abs_tol=1e-6)


def test_strap_clip_slot_fits_the_band(cad):
    C = cad["C"]
    strap = _record("lofi-parts.yaml", "telesin-gp-hms-t04-head-strap")["specs"]["strap_width_mm"]["v"]
    for name in ("strap_clip_temple", "strap_clip_back"):
        solid = cad["parts"][name].solids()[0]
        y = (p("band_t") + 2 * p("clr_fit")) / 2
        z = p("strap_clip_len") / 2
        width = C.wall_distance(solid, (0, y, z), (1, 0, 0), 40) + C.wall_distance(solid, (0, y, z), (-1, 0, 0), 40)
        thick = C.wall_distance(solid, (0, y, z), (0, 1, 0), 10) + C.wall_distance(solid, (0, y, z), (0, -1, 0), 10)
        assert width >= strap + 2 * p("clr_band") - 0.01, (name, width)
        assert thick >= p("band_t") + 2 * p("clr_fit") - 0.01, (name, thick)
        # a closed loop: the slot runs through the clip's length and is walled all round
        assert solid.is_inside((0, -p("wall_min") / 2, z)) and solid.is_inside((strap / 2 + 2.0, y, z))


def test_cable_bores_take_the_cat6(cad):
    """Every cable C-clip (saddle, two strap clips, collar clip) has a bore at least the Cat6 OD constant, open by
    the snap opening (friction only, so it releases under a snag: M10)."""
    C = cad["C"]
    for name in ("carrier", "strap_clip_temple", "strap_clip_back", "collar_clip"):
        part = cad["parts"][name]
        closed = C.round_holes(part, 2.0, 4.0)          # only the thumbscrew bore (carrier) may be closed
        assert all(math.isclose(2 * h["r"], p("gp_bore_d"), abs_tol=1e-6) for h in closed), (name, closed)
        bores = []
        for f in part.faces():
            info = C._cylinder(f)
            if info is None or not 2.0 < info[0] < 4.0:
                continue
            r, o, d = info
            q = f.position_at(0.5, 0.5)
            foot = o + d * (q - o).dot(d)
            if f.normal_at(q).dot(foot - q) <= 0:        # convex: an outer round, not a bore
                continue
            if any(abs(r - h["r"]) < 1e-6 and (o - h["origin"]).cross(h["dir"]).length < 1e-6 for h in closed):
                continue
            bores.append(r)
        assert bores, f"{name}: no open cable bore (a closed one has no snap opening)"
        assert min(bores) * 2 >= p("cat6_od") + 2 * p("clr_cable") - 1e-9, (name, bores)
    assert p("snap_ratio") * p("cat6_od") < p("cat6_od")


def test_boards_fit_and_nothing_blocks_the_view(cad):
    """The CM3 board (with its holes over the pins), its lens module and flex tail, its rear connector (to the
    largest projection the readings imply), the Tx board, its RJ45 jack, the plug-and-boot path, the camera's field of
    view (66 x 41 deg from the front element), the ribbon's U-turn under the housing and a thumbscrew knob on either
    side of the mount clear the carrier and the lid; the lid clears the carrier when snapped on."""
    C = cad["C"]
    body, lid = cad["parts"]["carrier"], cad["parts"]["carrier_lid"]
    for name, solid in cad["ref"].items():
        assert C.inter_volume(body, solid) < 1e-6, f"carrier hits {name}"
        assert C.inter_volume(lid, solid) < 1e-6, f"lid hits {name}"
    assert C.inter_volume(body, lid) < 1e-6
    # the board is held, not loose: moved 0.05 mm along the optical axis either way it hits the lid pads or the
    # carrier's seat pads
    import build123d as bd
    _, _, w, _ = C.board_axes(cad["L"])
    board = cad["ref"]["cm3_board"]
    assert C.inter_volume(lid, bd.Pos(*(x * 0.05 for x in w)) * board) > 0.0, "lid pads do not reach the board"
    assert C.inter_volume(body, bd.Pos(*(-x * 0.05 for x in w)) * board) > 0.0, "board does not sit on the seats"


def test_lens_axis_sits_on_the_pivot_line(cad):
    """The lens axis is cam_x_from_pivot (0: the strap's centre line) from the pivot across the head: the pocket's
    centre, measured from its walls, plus the drawing's lens offset, against the middle of the thumbscrew bore's run
    through the two tab fingers."""
    C, L = cad["C"], cad["L"]
    solid = cad["parts"]["carrier"].solids()[0]
    u, _, _, _ = C.board_axes(L)
    mid = C.board_point(L, 0.0, 0.0, L.tb / 2)
    d_pos = C.wall_distance(solid, mid, u, 20)
    d_neg = C.wall_distance(solid, mid, tuple(-x for x in u), 20)
    pocket_u = (d_pos - d_neg) / 2                     # pocket centre along u, relative to the board origin
    x_lens = mid[0] + u[0] * (pocket_u + L.lens_uv[0])
    xs = []                                            # X extent of the bore's faces through both tab fingers
    for f in cad["parts"]["carrier"].faces():
        info = C._cylinder(f)
        if info is not None and abs(info[0] - p("gp_bore_d") / 2) < 1e-6:
            xs += [f.position_at(a, b).X for a in (0.0, 0.5, 1.0) for b in (0.0, 0.5, 1.0)]
    assert xs, "no thumbscrew bore"
    x_pivot = (min(xs) + max(xs)) / 2
    assert abs((x_lens - x_pivot) - p("cam_x_from_pivot")) < 0.01, (x_lens, x_pivot)


def test_ribbon_u_turn_is_guarded(cad):
    """The ribbon leaves the housing's bottom wall and turns into the trough behind it. That U-turn has
    ffc_fold_gap of room and a printed floor under it, so the carrier's lowest point is the guard, not the ribbon;
    the guard is open at both sides for threading."""
    C, L = cad["C"], cad["L"]
    body = cad["parts"]["carrier"]
    solid = body.solids()[0]
    fold = cad["ref"]["ribbon_fold"]
    assert C.inter_volume(body, fold) < 1e-6
    fb = fold.bounding_box()
    assert fb.max.Z - fb.min.Z >= p("ffc_fold_gap") - 0.05
    assert fb.min.Z > body.bounding_box().min.Z + p("wall_min") - 0.05
    y_mid = (fb.min.Y + fb.max.Y) / 2
    assert solid.is_inside((0.0, y_mid, fb.min.Z - p("wall_min") / 2)), "no floor under the ribbon's U-turn"
    z_mid = (fb.min.Z + fb.max.Z) / 2
    side = p("ffc_w") / 2 + p("ffc_slot_margin") + p("wall_min") + 0.5
    assert not solid.is_inside((side, y_mid, z_mid)) and not solid.is_inside((-side, y_mid, z_mid))


def test_tx_pocket_holds_the_extract_envelope(cad):
    """The screwless Tx pocket is no smaller than the 25 x 38 mm extract envelope (ASSUMED until M8)."""
    C, L = cad["C"], cad["L"]
    solid = cad["parts"]["carrier"].solids()[0]
    y = L.y_b + p("tx_t") / 2
    xc = (L.x0 + L.x1) / 2
    z_probe = L.zc + p("ffc_w") / 2 + p("ffc_slot_margin") + 1.0      # above the ribbon slot in the -X end wall
    length = C.wall_distance(solid, (xc, y, z_probe), (1, 0, 0), 40) + \
        C.wall_distance(solid, (xc, y, z_probe), (-1, 0, 0), 40)
    width = C.wall_distance(solid, (xc, y, L.zc), (0, 0, 1), 20) + C.wall_distance(solid, (xc, y, L.zc), (0, 0, -1), 20)
    assert p("tx_l") + 2 * p("clr_fit") - 0.01 <= length <= p("tx_l") + 1.0, length
    assert p("tx_w") + 2 * p("clr_fit") - 0.01 <= width <= p("tx_w") + 1.0, width
    assert p("tx_l") >= 38.0 and p("tx_w") >= 25.0


def test_stl_export_and_dryrun_manifest(cad, tmp_path):
    C = cad["C"]
    man = C.export_all(tmp_path, cad["parts"], step=True)
    for name in ("carrier", "carrier_lid", "strap_clip_temple", "strap_clip_back", "collar_clip"):
        stl = tmp_path / f"lofi_{name}.stl"
        assert stl.exists() and stl.stat().st_size > 1000, name
        data = stl.read_bytes()
        assert data.startswith(b"DRYRUN"), name                       # binary STL header is free text
        n_tri = int.from_bytes(data[80:84], "little")
        assert n_tri > 0 and len(data) == 84 + 50 * n_tri, name       # still a valid binary STL
        step = (tmp_path / f"lofi_{name}.step").read_text(encoding="utf-8").splitlines()
        assert step[0] == "DRYRUN" and step[1].startswith("ISO-10303-21"), name
    text = (tmp_path / "manifest.json").read_text(encoding="utf-8")
    assert text.splitlines()[0] == "DRYRUN"
    doc = json.loads(text.split("\n", 1)[1])
    assert doc["DRYRUN"] is True
    assert {r["part"] for r in doc["parts"]} == set(P.PART_SPECS)
    for r in doc["parts"]:
        assert r["volume_mm3"] > 0 and r["mass_g_estimate"] > 0
        assert r["attach_to"] in P.ALLOWED_ATTACH
    rho, k = p("petg_density"), p("infill_factor")
    carrier = next(r for r in doc["parts"] if r["part"] == "carrier")
    assert math.isclose(carrier["mass_g_estimate"], round(carrier["volume_mm3"] / 1000 * rho * k, 2), abs_tol=0.02)
    assert "ASSUMED" in doc["mass_basis"]["infill_factor"]["src"]
    assert MEAS not in text
    assert man["totals"]["head_worn_parts"] == ["carrier", "carrier_lid", "strap_clip_temple", "strap_clip_back"]
