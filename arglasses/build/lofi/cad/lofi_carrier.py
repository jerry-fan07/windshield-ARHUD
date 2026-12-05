#!/usr/bin/env python3
"""LoFi route-C printed parts in build123d: the camera carrier (with its snap lid), two strap cable clips and one
collar cable clip (designs/lofi/design.md rev 1.2, drawing values unchanged in rev 1.3; sections 1a, 3b option A, 4
and 6 step 5; backlog B-8).

    python3 build/lofi/cad/lofi_carrier.py --out DIR [--step]   # STL (+ STEP) per part and manifest.json

Output goes to --out or $ARGLASSES_OUT and never into the repository or a measurements/ folder. Every file begins with
DRYRUN: the binary STL's free-text header, and the first line of the manifest and of any STEP file. The manifest's
masses are ESTIMATES (volume x PETG density x an ASSUMED infill factor) for the report and the cycle-5 designer, never a
src. mass.head.carrier stays ASSUMED until M9 weighs the printed parts.

Route C: every part attaches to the TELESIN strap's 3-prong mount, its band or the wearer's collar; nothing attaches to
the OG110AF protector, the G2 or a goggle. The only through-bore in any part is the thumbscrew bore of the 2-prong tab;
the CM3 and Tx boards sit in screwless pockets, and the cable clips hold by friction only (breakaway, M10).

Every dimension comes from lofi_params.py (each with its provenance). build123d is imported only when parts are
built, so the output-path rules and the pure-Python checks run without it.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent                  # build/lofi/cad
for _p in (HERE, HERE.parent / "runtime"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_params as P  # noqa: E402
from lofi_params import p  # noqa: E402
from lofi_dryrun_io import DRYRUN, LineWriter, OutDirError, resolve_out  # noqa: E402


# ---------------------------------------------------------------------------------------------------- layout (pure)

@dataclass(frozen=True)
class Layout:
    """Derived positions (mm, carrier frame unless named u/v/w), computed from the params only."""
    s: float; c: float                       # sin, cos of the aim pitch
    pu: float; pv: float                     # CM3 pocket inner size (u, v)
    hu: float; hv: float                     # camera housing outer half sizes
    tb: float                                # CM3 board thickness
    relief: float                            # room behind the CM3 board
    fpc_depth: float                         # largest rear-connector projection behind the board the readings imply
    w_back: float; w_rim: float; w_bead: float
    y0: float                                # board-frame origin Y (X 0, Z 0)
    holes_uv: tuple                          # pin centres (u, v)
    lens_uv: tuple
    module_uv: tuple                         # (u0, v0, u1, v1)
    tail_uv: tuple
    fpc_uv: tuple
    zc: float                                # Tx tray and tab centre height
    x_wall0: float; x0: float; x1: float     # Tx tray: -X end wall outer face, inner -X face, inner +X face
    y_b: float; y_f: float; y_lip: float     # Tx board back face, front face, lip top
    tz: float                                # Tx tray inner half height
    x_tab: float; y_pivot: float
    ft: float; fgap: float                   # tab finger thickness, gap between the fingers
    y_cab: float; x_sad: float; l_sad: float # saddle cable axis (Y), saddle centre X and length
    r_bore_cable: float; r_clip: float; opening: float
    y_roof_front: float; z_roof_bot: float; z_top: float
    z_trough_top: float
    w_tip: float
    y_exit: float; z_exit: float             # front-bottom edge of the ribbon exit slot (carrier frame)
    z_guard: float                           # top of the ribbon guard floor


def _uv_from_drawing(xd: float, yd: float) -> tuple[float, float]:
    """Drawing frame (FPC edge up, seen from the lens side) -> board frame (FPC edge down): a 180 deg turn."""
    return (-(xd - p("cm3_w") / 2), -(yd - p("cm3_h_drawing") / 2))


def layout() -> Layout:
    a = math.radians(p("aim_pitch_deg"))
    s, c = math.sin(a), math.cos(a)
    clr, wall, wmin = p("clr_fit"), p("wall"), p("wall_min")
    pu, pv = p("cm3_w") + 2 * clr, p("cm3_h") + 2 * clr
    hu, hv = pu / 2 + wall, pv / 2 + wall
    tb = p("cm3_board_t")
    # rear connector: the larger of arbi's 2.75 mm and what the overall height implies with the thinner board
    # (max(11.3 drawing, 11.5 record) - 6.98 lens - 0.757 STEP board = 3.76 mm); conservative until M8
    fpc_depth = max(p("cm3_fpc_back"),
                    max(p("cm3_overall_t"), p("cm3_envelope_h")) - p("cm3_lens_h") - p("cm3_board_t_min"))
    relief = fpc_depth + p("cm3_relief_margin")
    w_back = -(relief + wmin)
    w_rim = tb + p("lid_gap")
    w_bead = w_rim - p("flap_reach")
    # housing back-bottom corner sits ffc trough + min wall in front of the back plate
    y0 = p("back_t") + p("ffc_channel_t") + wmin + hv * s - w_back * c
    hx = p("cm3_hole_pitch_u") / 2
    yd0 = p("cm3_hole_y_d")
    holes = tuple(_uv_from_drawing(p("cm3_w") / 2 + sx * hx, yd)
                  for yd in (yd0, yd0 + p("cm3_hole_pitch_v")) for sx in (-1, 1))
    lens = _uv_from_drawing(*p("cm3_lens_xy_d"))
    mx0, my0, mx1, my1 = p("cm3_module_box_d")
    mu = sorted((_uv_from_drawing(mx0, my0)[0], _uv_from_drawing(mx1, my1)[0]))
    mv = sorted((_uv_from_drawing(mx0, my0)[1], _uv_from_drawing(mx1, my1)[1]))
    tail_v = sorted((_uv_from_drawing(0, p("cm3_tail_y_d"))[1], mv[1]))
    fx0, fy0, fx1, fy1 = p("cm3_fpc_box_d")
    fu = sorted((_uv_from_drawing(fx0, fy0)[0], _uv_from_drawing(fx1, fy1)[0]))
    fv = sorted((_uv_from_drawing(fx0, fy0)[1], _uv_from_drawing(fx1, fy1)[1]))
    # Tx tray to the wearer's right of the camera housing
    x_wall0 = hu + p("carrier_gap")
    x0 = x_wall0 + wall
    x1 = x0 + p("tx_l") + 2 * clr
    y_b = p("back_t") + p("tx_back_relief")
    y_f = y_b + p("tx_t")
    y_lip = y_f + clr + wmin
    tz = p("tx_w") / 2 + clr
    # 2-prong tab: the lens axis sits cam_x_from_pivot from the pivot (0: on the strap's centre line; the design's
    # coverage math takes only a vertical camera offset); the Tx tray and the saddle then hang to the wearer's right
    x_lens = -lens[0]                        # board u = carrier -X; the board origin is at X 0
    x_tab = x_lens - p("cam_x_from_pivot")
    ft = p("gp_slot_w") - 2 * p("clr_pivot")
    fgap = p("gp_finger_t") + 2 * p("clr_pivot")
    # cable saddle past the RJ45 jack, plug and boot
    l_sad = p("strap_clip_len")
    x_sad = x1 + p("jack_overhang") + p("rj45_plug_len") + p("rj45_boot_len") + l_sad / 2
    y_cab = y_f + p("jack_h") / 2
    r_bore = p("cat6_od") / 2 + p("clr_cable")
    # datum roof: from the back plate's back face to just behind the lid's top edge
    top_front_y = y0 + hv * s + w_rim * c
    top_front_z = hv * c - w_rim * s
    top_back_z = hv * c - w_back * s
    # ribbon exit: the slot through the housing's bottom wall, behind the board (w -relief..0); its front-bottom edge
    y_exit, z_exit = y0 - hv * s, -hv * c
    return Layout(
        s=s, c=c, pu=pu, pv=pv, hu=hu, hv=hv, tb=tb, relief=relief, fpc_depth=fpc_depth, w_back=w_back, w_rim=w_rim,
        w_bead=w_bead,
        y0=y0, holes_uv=holes, lens_uv=lens, module_uv=(mu[0], mv[0], mu[1], mv[1]),
        tail_uv=(-p("cm3_tail_w") / 2, tail_v[0], p("cm3_tail_w") / 2, tail_v[1]),
        fpc_uv=(fu[0], fv[0], fu[1], fv[1]), zc=0.0,
        x_wall0=x_wall0, x0=x0, x1=x1, y_b=y_b, y_f=y_f, y_lip=y_lip, tz=tz,
        x_tab=x_tab, y_pivot=-p("gp_root"), ft=ft, fgap=fgap,
        y_cab=y_cab, x_sad=x_sad, l_sad=l_sad, r_bore_cable=r_bore, r_clip=r_bore + p("clip_wall"),
        opening=p("snap_ratio") * p("cat6_od"),
        y_roof_front=top_front_y - p("roof_lid_gap"), z_roof_bot=top_front_z - p("roof_lid_gap"),
        z_top=top_back_z + p("roof_t"), z_trough_top=p("ffc_w") / 2 + p("ffc_slot_margin"),
        w_tip=tb + p("cm3_lens_h"),
        y_exit=y_exit, z_exit=z_exit, z_guard=z_exit - p("ffc_fold_gap"),
    )


def board_axes(L: Layout):
    """Board frame axes in the carrier frame: u, v, w unit vectors and the origin."""
    u = (-1.0, 0.0, 0.0)
    v = (0.0, L.s, L.c)
    w = (0.0, L.c, -L.s)
    return u, v, w, (0.0, L.y0, 0.0)


def board_point(L: Layout, uu: float, vv: float, ww: float) -> tuple[float, float, float]:
    u, v, w, o = board_axes(L)
    return tuple(o[i] + uu * u[i] + vv * v[i] + ww * w[i] for i in range(3))


# ---------------------------------------------------------------------------------------------- geometry (build123d)

def _bd():
    import build123d as bd  # noqa: PLC0415 (lazy: the CLI's path rules and the pure tests run without it)
    return bd


def _box(bd, x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from its bounds."""
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def _cyl_x(bd, r, x0, x1, y, z):
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, x1 - x0)


def _cyl_z(bd, r, z0, z1, x=0.0, y=0.0):
    return bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(r, z1 - z0)


def board_location(bd, L: Layout):
    u, v, w, o = board_axes(L)
    return bd.Location(bd.Plane(origin=o, x_dir=u, z_dir=w))


def _c_clip(bd, r_bore, r_out, opening, length, axis="z", open_dir="+Y"):
    """A friction C-clip along +Z (or X): a tube of r_out with an r_bore bore and a snap opening facing open_dir."""
    if open_dir not in ("+Y", "-Y"):
        raise ValueError(f"C-clip opening {open_dir!r}: only +Y or -Y is drawn")
    y0, y1 = (0.0, r_out + 1) if open_dir == "+Y" else (-r_out - 1, 0.0)
    tube = _cyl_z(bd, r_out, -length / 2, length / 2) - _cyl_z(bd, r_bore, -length / 2 - 1, length / 2 + 1)
    tube = tube - _box(bd, -opening / 2, opening / 2, y0, y1, -length / 2 - 1, length / 2 + 1)
    if axis == "x":
        tube = bd.Rot(0, 90, 0) * tube         # +Z -> +X; the opening stays toward +Y
    return tube


def build_carrier_and_lid(L: Layout | None = None):
    """The carrier body and its snap lid, both in the carrier frame (assembled)."""
    bd = _bd()
    L = L or layout()
    clr, wall, wmin = p("clr_fit"), p("wall"), p("wall_min")
    loc = board_location(bd, L)
    back_t = p("back_t")

    # --- camera housing (board frame), tilted by the board location
    housing = _box(bd, -L.hu, L.hu, -L.hv, L.hv, L.w_back, L.w_rim)
    bead_len = 2 * (L.hv - p("bead_inset"))
    for sx in (-1, 1):
        u_in, u_out = sorted((sx * L.hu * 0.999, sx * (L.hu + p("bead_h"))))
        housing = housing + _box(bd, u_in, u_out, -bead_len / 2, bead_len / 2, L.w_bead, L.w_bead + p("lip_overlap"))
    housing = loc * housing

    # --- wedge filler: from the back plate to the tilted housing back, only behind the housing's back plane
    zb = (-L.hv * L.c - L.w_back * L.s, L.hv * L.c - L.w_back * L.s)
    y_back_top = L.y0 + L.hv * L.s + L.w_back * L.c
    wedge = _box(bd, -L.hu, L.hu, back_t - 0.2, y_back_top, zb[0], zb[1])
    behind = loc * _box(bd, -100, 100, -100, 100, L.w_back - 200, L.w_back + 0.05)
    wedge = wedge & behind

    # --- back plate, roof (datum face), Tx tray, tab, saddle arm
    z_lo = min(zb[0], L.zc - L.tz - wall, -L.hv * L.c - L.w_rim * L.s)
    z_hi = max(zb[1], L.zc + L.tz + wall)
    x_end = L.x1 + wall
    back = _box(bd, -L.hu, x_end, 0.0, back_t, z_lo, z_hi)
    roof = _box(bd, -L.hu, L.hu, 0.0, L.y_roof_front, L.z_roof_bot, L.z_top)
    tray = _box(bd, L.x_wall0, x_end, back_t - 0.2, L.y_lip, L.zc - L.tz - wall, L.zc + L.tz + wall)
    tab = None
    for sx in (-1, 1):
        xc = L.x_tab + sx * (L.fgap / 2 + L.ft / 2)
        finger = _cyl_x(bd, p("gp_finger_r"), xc - L.ft / 2, xc + L.ft / 2, L.y_pivot, L.zc)
        finger = finger + _box(bd, xc - L.ft / 2, xc + L.ft / 2, L.y_pivot, 0.2,
                               L.zc - p("gp_finger_r"), L.zc + p("gp_finger_r"))
        tab = finger if tab is None else tab + finger
    arm_t, arm_h = p("saddle_arm")
    web = p("saddle_web_t")
    arm = _box(bd, x_end - 0.2, L.x_sad + L.l_sad / 2, 0.0, arm_t, L.zc - arm_h / 2, L.zc + arm_h / 2)
    post = _box(bd, L.x_sad - L.l_sad / 2, L.x_sad + L.l_sad / 2, 0.0, L.y_cab, L.zc - web / 2, L.zc + web / 2)
    if p("saddle_opening_dir") != "+Y":
        raise ValueError("the saddle's web is on its -Y side, so only a +Y opening is drawn")
    saddle = bd.Pos(L.x_sad, L.y_cab, L.zc) * _c_clip(bd, L.r_bore_cable, L.r_clip, L.opening, L.l_sad, axis="x",
                                                      open_dir=p("saddle_opening_dir"))
    post = post - _cyl_x(bd, L.r_bore_cable, L.x_sad - L.l_sad, L.x_sad + L.l_sad, L.y_cab, L.zc)

    # --- ribbon guard: a floor under the ribbon's U-turn from the housing's exit slot into the trough, joined to the
    #     back plate and, by a front wall, to the housing bottom; open at both sides (+/-X) for threading the ribbon
    rib = p("ffc_w") / 2 + p("ffc_slot_margin")
    gx = rib + wmin
    z_gb = L.z_guard - wmin
    guard = _box(bd, -gx, gx, 0.0, L.y_exit + wmin, z_gb, L.z_guard)                     # floor
    guard = guard + _box(bd, -gx, gx, 0.0, back_t, z_gb, z_lo + 0.1)                       # back plate, extended
    guard = guard + _box(bd, -gx, gx, L.y_exit, L.y_exit + wmin, z_gb, L.z_exit + 0.5)     # front wall

    body = back + housing + wedge + roof + tray + tab + arm + post + saddle + guard

    # --- cavities: CM3 pocket, back relief, ribbon exit (board frame)
    cam_cut = _box(bd, -L.pu / 2, L.pu / 2, -L.pv / 2, L.pv / 2, -L.relief, L.w_rim + 1.0)
    cam_cut = cam_cut + _box(bd, -rib, rib, -L.hv - 1.0, -L.pv / 2 + 0.01, -L.relief, 0.0)
    body = body - loc * cam_cut

    # --- ribbon trough behind the housing, open at the bottom: at least ffc_channel_t deep, and it hollows the
    #     wedge up to wall_min behind the housing's back face (the wedge keeps its left rib and its top)
    trough = _box(bd, -rib, L.hu + 0.01, back_t, back_t + p("ffc_channel_t"), z_lo - 1.0, L.zc + L.z_trough_top)
    hollow = _box(bd, -rib, L.hu + 0.01, back_t, L.y0 + L.hv * L.s, z_lo - 1.0, L.zc + L.z_trough_top)
    hollow = hollow & (loc * _box(bd, -100, 100, -100, 100, L.w_back - 200, L.w_back - wmin))
    body = body - (trough + hollow)
    body = body - _box(bd, L.x_wall0 - 0.5, L.x0 + 0.1, back_t, L.y_f + 2.0, L.zc - rib, L.zc + rib)

    # --- Tx tray cavities: board, back relief between ledges, front opening between the lips, open +X end above
    body = body - _box(bd, L.x0, L.x1, L.y_b, L.y_f + clr, L.zc - L.tz, L.zc + L.tz)
    body = body - _box(bd, L.x0, L.x1, back_t, L.y_b + 0.01, L.zc - L.tz + p("tx_ledge"), L.zc + L.tz - p("tx_ledge"))
    body = body - _box(bd, L.x0, x_end + 1.0, L.y_f + clr - 0.01, L.y_lip + 1.0,
                       L.zc - L.tz + p("lip_overlap"), L.zc + L.tz - p("lip_overlap"))
    body = body - _box(bd, L.x1 - 0.01, x_end + 1.0, L.y_f, L.y_lip + 1.0, L.zc - L.tz - wall - 1, L.zc + L.tz + wall + 1)

    # --- thumbscrew bore: the one through-bore
    span = L.fgap / 2 + L.ft + 1.0
    body = body - _cyl_x(bd, p("gp_bore_d") / 2, L.x_tab - span, L.x_tab + span, L.y_pivot, L.zc)

    # --- seat pads on the CM3 lands and the printed locating pins (board frame)
    r_pad = p("cm3_land_d") / 2 - clr
    r_pin = p("cm3_hole_d") / 2 - p("clr_pin")
    pin_top = L.tb + p("cm3_pin_proud")
    studs = None
    for (hu_, hv_) in L.holes_uv:
        s_ = _cyl_z(bd, r_pad, -L.relief - 0.01, 0.0, hu_, hv_) + _cyl_z(bd, r_pin, -0.01, pin_top, hu_, hv_)
        studs = s_ if studs is None else studs + s_
    body = body + loc * studs

    # --- lid (board frame): plate, two snap flaps with lips, four pads with blind tip recesses, lens aperture
    lid_t = wall
    u_fin = L.hu + p("bead_h") + clr
    u_fout = u_fin + p("flap_t")
    flap_w0 = L.w_bead - p("snap_gap") - p("lip_overlap")
    lid = _box(bd, -u_fout, u_fout, -L.hv, L.hv, L.w_rim, L.w_rim + lid_t)
    for sx in (-1, 1):
        a0, a1 = sorted((sx * u_fin, sx * u_fout))
        lid = lid + _box(bd, a0, a1, -bead_len / 2, bead_len / 2, flap_w0, L.w_rim + 0.01)
        b0, b1 = sorted((sx * (L.hu + p("snap_gap")), sx * (u_fin + 0.01)))
        lid = lid + _box(bd, b0, b1, -bead_len / 2, bead_len / 2, flap_w0, L.w_bead - p("snap_gap"))
    for (hu_, hv_) in L.holes_uv:
        lid = lid + _cyl_z(bd, r_pad, L.tb, L.w_rim + 0.01, hu_, hv_)
        lid = lid - _cyl_z(bd, r_pin + p("pin_tip_relief"), L.tb - 0.01, pin_top + p("pin_tip_relief"), hu_, hv_)
    k = p("lens_keepout")
    u0, v0, u1, v1 = L.module_uv
    au = max(abs(u0), abs(u1)) + k
    av0, av1 = v0 - k, L.tail_uv[3] + k
    ap = bd.extrude(bd.RectangleRounded(2 * au, av1 - av0, k), amount=lid_t + 0.4)
    lid = lid - bd.Pos(0, (av0 + av1) / 2, L.w_rim - 0.2) * ap
    lid = loc * lid
    return body, lid


def build_strap_clip():
    """Closed loop for the band (slot along Z: band width along X, thickness along Y) with a friction C-clip for the
    Cat6 cable on its outer face (+Y, away from the head), cable axis along the band."""
    bd = _bd()
    clr, wall, wmin = p("clr_fit"), p("wall"), p("wall_min")
    sw = p("strap_width") + 2 * p("clr_band")
    st = p("band_t") + 2 * clr
    ln = p("strap_clip_len")
    loop = _box(bd, -sw / 2 - wall, sw / 2 + wall, -wmin, st + wall, 0.0, ln)
    r_b = p("cat6_od") / 2 + p("clr_cable")
    r_o = r_b + p("clip_wall")
    yc = st + wall + r_b                       # the bore sits on the outer wall: one wall between band and cable
    clip = bd.Pos(0, yc, ln / 2) * _c_clip(bd, r_b, r_o, p("snap_ratio") * p("cat6_od"), ln)
    web = _box(bd, -r_o, r_o, st + wall - 0.2, yc, 0.0, ln) - _cyl_z(bd, r_b, -1, ln + 1, 0, yc)
    # the band slot is cut last, so the C-clip's outer round cannot intrude into it
    return (loop + clip + web) - _box(bd, -sw / 2, sw / 2, 0.0, st, -1.0, ln + 1.0)


def build_collar_clip():
    """Friction-only U-clip over a shirt collar (legs along Z, gap along Y) with a friction C-clip for the Cat6 on the
    outer leg, cable axis along Z (down the back)."""
    bd = _bd()
    wall = p("wall")
    g = p("collar_gap")
    ll = p("collar_leg_len")
    wd = 2 * (p("cat6_od") / 2 + p("clr_cable") + p("clip_wall"))   # leg width = the C-clip's outer diameter
    legs = _box(bd, -wd / 2, wd / 2, -g / 2 - wall, -g / 2, 0.0, ll)
    legs = legs + _box(bd, -wd / 2, wd / 2, g / 2, g / 2 + wall, 0.0, ll)
    legs = legs + _box(bd, -wd / 2, wd / 2, -g / 2 - wall, g / 2 + wall, ll, ll + wall)
    r_b = p("cat6_od") / 2 + p("clr_cable")
    r_o = r_b + p("clip_wall")
    yc = g / 2 + wall + r_b
    ln = p("strap_clip_len")
    clip = bd.Pos(0, yc, ll + wall - ln / 2) * _c_clip(bd, r_b, r_o, p("snap_ratio") * p("cat6_od"), ln)
    web = _box(bd, -r_o, r_o, g / 2 + wall - 0.2, yc, ll + wall - ln, ll + wall)
    web = web - _cyl_z(bd, r_b, ll + wall - ln - 1, ll + wall + 1, 0, yc)
    # the collar gap is cut last, so the C-clip's outer round cannot intrude into it
    return (legs + clip + web) - _box(bd, -wd / 2 - 1.0, wd / 2 + 1.0, -g / 2, g / 2, -1.0, ll)


def build_parts() -> dict:
    """All printed parts: name -> build123d Part. The carrier and its lid are in the carrier frame (assembled)."""
    L = layout()
    body, lid = build_carrier_and_lid(L)
    return {
        "carrier": body,
        "carrier_lid": lid,
        "strap_clip_temple": build_strap_clip(),
        "strap_clip_back": build_strap_clip(),
        "collar_clip": build_collar_clip(),
    }


# ----------------------------------------------------------------------------------- reference solids for the checks

def reference_solids(L: Layout | None = None) -> dict:
    """Bodies the parts must clear or hold (carrier frame): the CM3 board with its holes, its lens module and tail,
    its rear connector, the Tx board, the RJ45 jack and the plug-and-boot path, the camera's field of view, the
    ribbon's U-turn under the housing and the thumbscrew knob on either side of the 3-prong mount."""
    bd = _bd()
    L = L or layout()
    loc = board_location(bd, L)
    hw, hh = p("cm3_w") / 2, p("cm3_h_drawing") / 2
    board = _box(bd, -hw, hw, -hh, hh, 0.001, L.tb)
    for (hu_, hv_) in L.holes_uv:
        board = board - _cyl_z(bd, p("cm3_hole_d") / 2, -1, L.tb + 1, hu_, hv_)
    mod_h = max(p("cm3_lens_h"), p("cm3_envelope_h") - p("cm3_fpc_back") - L.tb)
    u0, v0, u1, v1 = L.module_uv
    module = _box(bd, u0, u1, v0, v1, L.tb, L.tb + mod_h)
    t0, tv0, t1, tv1 = L.tail_uv
    module = module + _box(bd, t0, t1, tv0, tv1, L.tb, L.tb + mod_h)
    f0, fv0, f1, fv1 = L.fpc_uv
    fpc = _box(bd, f0, f1, fv0, fv1, -L.fpc_depth, -0.001)
    # field of view from the front element (lens-tip plane), 150 mm deep
    a0 = p("cm3_lens_tip_d") / 2
    depth = 150.0
    ha = a0 + depth * math.tan(math.radians(p("cm3_hfov_deg") / 2))
    hb = a0 + depth * math.tan(math.radians(p("cm3_vfov_deg") / 2))
    lu, lv = L.lens_uv
    f_near = bd.Plane(origin=(lu, lv, L.w_tip + 0.01), z_dir=(0, 0, 1)) * bd.Rectangle(2 * a0, 2 * a0)
    f_far = bd.Plane(origin=(lu, lv, L.w_tip + depth), z_dir=(0, 0, 1)) * bd.Rectangle(2 * ha, 2 * hb)
    fov = bd.loft([f_near, f_far])
    clr = p("clr_fit")
    tx = _box(bd, L.x0 + clr, L.x1 - clr, L.y_b + 0.001, L.y_f, L.zc - p("tx_w") / 2, L.zc + p("tx_w") / 2)
    jack = _box(bd, L.x1 - p("jack_on_board"), L.x1 + p("jack_overhang"), L.y_f + 0.001, L.y_f + p("jack_h"),
                L.zc - p("jack_w") / 2, L.zc + p("jack_w") / 2)
    plug = _box(bd, L.x1 + p("jack_overhang"), L.x_sad - L.l_sad / 2, L.y_cab - p("rj45_plug_h") / 2,
                L.y_cab + p("rj45_plug_h") / 2, L.zc - p("rj45_plug_w") / 2, L.zc + p("rj45_plug_w") / 2)
    rib = p("ffc_w") / 2
    fold = _box(bd, -rib, rib, p("back_t") + 0.01, L.y_exit - 0.01, L.z_guard + 0.01, L.z_exit - 0.01)
    knobs = {}
    for side, sx in (("left", -1), ("right", 1)):
        x_in = L.x_tab + sx * p("gp_stack_w") / 2
        x_out = x_in + sx * p("gp_knob_len")
        knobs[f"thumbscrew_knob_{side}"] = _cyl_x(bd, p("gp_knob_r"), min(x_in, x_out), max(x_in, x_out),
                                                   L.y_pivot, L.zc)
    return {
        "cm3_board": loc * board, "cm3_module": loc * module, "cm3_fpc": loc * fpc, "fov": loc * fov,
        "tx_board": tx, "tx_jack": jack, "rj45_plug_path": plug, "ribbon_fold": fold, **knobs,
    }


def three_prong_mount(L: Layout | None = None, theta_deg: float = 0.0, grow: float = 0.0):
    """A modelled 3-prong mount on the de-facto GoPro grid (fingers gp_finger_t, slots gp_slot_w, R gp_finger_r,
    slot floor at gp_slot_floor_r), its fingers widened by `grow` per side, turned theta about the pivot axis."""
    bd = _bd()
    L = L or layout()
    t, g, r = p("gp_finger_t"), p("gp_slot_w"), p("gp_finger_r")
    floor = p("gp_slot_floor_r")
    mount = _box(bd, L.x_tab - p("gp_stack_w") / 2, L.x_tab + p("gp_stack_w") / 2,
                 L.y_pivot - floor - 6.0, L.y_pivot - floor, L.zc - r, L.zc + r)
    for k in (-1, 0, 1):
        xc = L.x_tab + k * (t + g)
        x0, x1 = xc - t / 2 - grow, xc + t / 2 + grow
        mount = mount + _cyl_x(bd, r, x0, x1, L.y_pivot, L.zc)
        mount = mount + _box(bd, x0, x1, L.y_pivot - floor - 0.1, L.y_pivot, L.zc - r, L.zc + r)
    axis = bd.Axis((L.x_tab, L.y_pivot, L.zc), (1, 0, 0))
    return mount.rotate(axis, theta_deg) if theta_deg else mount


# ------------------------------------------------------------------------------------------------ geometry queries

def _cylinder(face):
    """(radius, axis point, unit axis direction) of a cylindrical face, trimmed or not; None otherwise."""
    bd = _bd()
    from OCP.BRepAdaptor import BRepAdaptor_Surface  # noqa: PLC0415
    from OCP.GeomAbs import GeomAbs_Cylinder  # noqa: PLC0415
    ad = BRepAdaptor_Surface(face.wrapped)
    if ad.GetType() != GeomAbs_Cylinder:
        return None
    cyl = ad.Cylinder()
    ax = cyl.Axis()
    loc, dr = ax.Location(), ax.Direction()
    return cyl.Radius(), bd.Vector(loc.X(), loc.Y(), loc.Z()), bd.Vector(dr.X(), dr.Y(), dr.Z()).normalized()


def round_holes(part, min_r: float = 0.3, max_r: float = 20.0) -> list[dict]:
    """Closed round holes in a part (a concave cylindrical face with material all round it), each with its axis,
    radius, and whether it runs through (both ends open) or is blind. Holes split into several faces (one bore through
    two tab fingers) are merged by axis and radius."""
    bd = _bd()
    solid = part.solids()[0] if hasattr(part, "solids") else part
    found = []
    for f in part.faces():
        info = _cylinder(f)
        if info is None:
            continue
        r, o, d = info
        if not (min_r <= r <= max_r):
            continue
        q = f.position_at(0.5, 0.5)
        n = f.normal_at(q)
        foot = o + d * (q - o).dot(d)
        if n.dot(foot - q) <= 0:          # normal points away from the axis: a pin or boss, not a hole
            continue
        ts = [(f.position_at(uu, vv) - o).dot(d) for uu in (0.0, 0.25, 0.5, 0.75, 1.0) for vv in (0.0, 0.5, 1.0)]
        t0, t1 = min(ts), max(ts)
        mid = o + d * ((t0 + t1) / 2)
        e1 = (q - foot).normalized()
        e2 = d.cross(e1).normalized()
        ring = [mid + (e1 * math.cos(a) + e2 * math.sin(a)) * (r + 0.15) for a in
                [i * math.pi / 6 for i in range(12)]]
        if not all(solid.is_inside(pt) for pt in ring) or solid.is_inside(mid):
            continue
        through = (not solid.is_inside(o + d * (t0 - 0.3))) and (not solid.is_inside(o + d * (t1 + 0.3)))
        found.append({"r": r, "origin": o, "dir": d, "t0": t0, "t1": t1, "through": through})
    merged: list[dict] = []
    for h in found:
        for m in merged:
            same_dir = abs(abs(h["dir"].dot(m["dir"])) - 1.0) < 1e-6
            off = h["origin"] - m["origin"]
            perp = off - m["dir"] * off.dot(m["dir"])
            if same_dir and abs(h["r"] - m["r"]) < 1e-3 and perp.length < 1e-3:
                m["through"] = m["through"] and h["through"]
                m["faces"] += 1
                break
        else:
            merged.append({**h, "faces": 1})
    return merged


def round_pins(part, r_expected: float, tol: float = 0.01) -> list:
    """Axis points of convex cylindrical faces (pins) of the given radius."""
    bd = _bd()
    pts = []
    for f in part.faces():
        info = _cylinder(f)
        if info is None or abs(info[0] - r_expected) > tol:
            continue
        _, o, d = info
        q = f.position_at(0.5, 0.5)
        foot = o + d * (q - o).dot(d)
        if f.normal_at(q).dot(foot - q) < 0:
            pts.append((o, d))
    return pts


def wall_distance(solid, start, direction, max_dist: float, step: float = 0.2, tol: float = 1e-4) -> float:
    """Distance from an empty start point along a direction to the first material: walk in `step`, then bisect on
    is_inside. Raises ValueError if the start is inside material or nothing is hit within max_dist."""
    bd = _bd()
    s = bd.Vector(*start)
    d = bd.Vector(*direction).normalized()
    if solid.is_inside(s):
        raise ValueError("start point is inside material")
    t = step
    while t <= max_dist:
        if solid.is_inside(s + d * t):
            lo, hi = t - step, t
            while hi - lo > tol:
                mid = (lo + hi) / 2
                if solid.is_inside(s + d * mid):
                    hi = mid
                else:
                    lo = mid
            return (lo + hi) / 2
        t += step
    raise ValueError("no material within max_dist")


def inter_volume(a, b) -> float:
    """Volume of the overlap of two solids (0 if they do not overlap)."""
    x = a & b
    return float(getattr(x, "volume", 0.0) or 0.0)


# ----------------------------------------------------------------------------------------------- export and manifest

def _bbox(part) -> dict:
    bb = part.bounding_box()
    return {"min": [round(bb.min.X, 3), round(bb.min.Y, 3), round(bb.min.Z, 3)],
            "max": [round(bb.max.X, 3), round(bb.max.Y, 3), round(bb.max.Z, 3)],
            "size": [round(bb.size.X, 3), round(bb.size.Y, 3), round(bb.size.Z, 3)]}


def mass_estimate_g(volume_mm3: float, density: float | None = None) -> float:
    """ESTIMATE: volume x PETG density x the ASSUMED infill factor (report only; never a src)."""
    rho = p("petg_density") if density is None else density
    return volume_mm3 / 1000.0 * rho * p("infill_factor")


def manifest(parts: dict, files: dict | None = None) -> dict:
    L = layout()
    rows = []
    for name, part in parts.items():
        spec = P.PART_SPECS[name]
        vol = float(part.volume)
        rows.append({
            "part": name, "attach_to": spec["attach_to"], "via": spec["via"], "qty": spec["qty"],
            "head_worn": spec["head_worn"], "what": spec["what"], "print": spec["print"],
            "bbox_mm": _bbox(part), "volume_mm3": round(vol, 1),
            "mass_g_estimate": round(mass_estimate_g(vol) * spec["qty"], 2),
            "mass_g_estimate_high": round(mass_estimate_g(vol, p("petg_density_high")) * spec["qty"], 2),
            "files": (files or {}).get(name, []),
        })
    head = [r for r in rows if r["head_worn"]]
    rho_max = max(p("petg_density"), p("petg_density_high"), p("petg_density_lit"))
    head_vol = sum(r["volume_mm3"] * P.PART_SPECS[r["part"]]["qty"] for r in head)
    cog = parts["carrier"].center(_bd().CenterOf.MASS)
    return {
        "DRYRUN": True,
        "what": "LoFi route-C printed parts (design.md rev 1.2 section 6 step 5, drawing values unchanged in rev "
                "1.3); CAD export, not a measurement",
        "mass_basis": {
            "formula": "volume x petg_density x infill_factor (ESTIMATE; mass.head.carrier stays ASSUMED until M9)",
            "petg_density_g_cm3": {"v": p("petg_density"), "src": P.PARAMS["petg_density"].src},
            "petg_density_high_g_cm3": {"v": p("petg_density_high"), "src": P.PARAMS["petg_density_high"].src},
            "infill_factor": {"v": p("infill_factor"), "src": P.PARAMS["infill_factor"].src},
            "petg_density_lit_g_cm3": {"v": p("petg_density_lit"), "src": P.PARAMS["petg_density_lit"].src},
            "note": "infill_factor 1.0 bounds printed/solid mass, not the mass: the density is not bounded, so the "
                    "solid-mass ceiling uses the highest density read",
        },
        "parts": rows,
        "totals": {
            "head_worn_mass_g_estimate": round(sum(r["mass_g_estimate"] for r in head), 2),
            "head_worn_mass_g_estimate_high": round(sum(r["mass_g_estimate_high"] for r in head), 2),
            "head_worn_mass_g_estimate_ceiling": round(mass_estimate_g(head_vol, rho_max), 2),
            "head_worn_parts": [r["part"] for r in head],
            "design_md_mass_head_carrier_g": {"v": 8, "src": "designs/lofi/design.md section 4 'Head mass (R-WER-1)' "
                                              "row `carrier` (PETG carrier and 2 strap clips, ASSUMED: M9); for "
                                              "comparison only"},
            "all_parts_mass_g_estimate": round(sum(r["mass_g_estimate"] for r in rows), 2),
        },
        "geometry": {
            "aim_pitch_deg": p("aim_pitch_deg"),
            "pivot_to_lens_axis_mm": [round(v, 2) for v in _sub(board_point(L, *L.lens_uv, L.w_tip),
                                                              (L.x_tab, L.y_pivot, L.zc))],
            "carrier_below_pivot_mm": round(L.zc - _bbox(parts["carrier"])["min"][2], 2),
            "carrier_width_mm": _bbox(parts["carrier"])["size"][0],
            "carrier_centroid_from_pivot_mm": [round(v, 2) for v in _sub((cog.X, cog.Y, cog.Z),
                                                                         (L.x_tab, L.y_pivot, L.zc))],
            "pivot_ahead_of_mount_slot_floor_mm": p("gp_slot_floor_r"),
            "knob_to_back_plate_mm": round(-L.y_pivot - p("gp_knob_r"), 2),
            "note": "carrier_below_pivot_mm is for M29 (the carrier's lower edge, the ribbon guard included, must "
                    "sit wholly above a D3 goggle's top frame); pivot_to_lens_axis_mm (X, Y, Z) is for M20 parallax "
                    "and the crop coverage of design.md section 6 step 4 (which takes the optical centre about "
                    "20 mm ahead of the eyes and only a vertical offset); the pivot itself sits at least "
                    "pivot_ahead_of_mount_slot_floor_mm ahead of the mount's slot floor; "
                    "carrier_centroid_from_pivot_mm is the printed carrier alone (no boards or cable), for the M29 "
                    "roll check",
        },
        "layout": {k: (list(v) if isinstance(v, tuple) else round(v, 4)) for k, v in asdict(L).items()},
    }


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _stamp_stl(path: Path, name: str) -> None:
    """Make a binary STL begin with DRYRUN: its 80-byte header is free text, so the file stays a valid STL."""
    data = bytearray(path.read_bytes())
    if data[:5].lower() == b"solid":
        raise ValueError(f"{path}: expected a binary STL")
    head = f"{DRYRUN} LoFi route-C {name}: CAD export, not a measurement".encode("ascii")[:80]
    data[:80] = head.ljust(80, b" ")
    path.write_bytes(bytes(data))


def _write_step(bd, part, path: Path) -> None:
    """STEP with DRYRUN as its first line (as the dry-run YAML and JSON: strip line 1 before opening it in CAD)."""
    tmp = path.with_suffix(".step.tmp")
    bd.export_step(part, str(tmp))
    text = tmp.read_text(encoding="utf-8", errors="replace")
    tmp.unlink()
    with LineWriter(path, dryrun=True) as w:
        for ln in text.splitlines():
            w.line(ln)


def export_all(out_dir: Path, parts: dict | None = None, step: bool = False) -> dict:
    """Write a binary STL per part (header starting DRYRUN), STEP files if asked (first line DRYRUN) and the DRYRUN
    manifest into out_dir (already checked by resolve_out). Returns the manifest."""
    bd = _bd()
    parts = parts or build_parts()
    files = {}
    for name, part in parts.items():
        names = []
        stl = out_dir / f"lofi_{name}.stl"
        bd.export_stl(part, str(stl))
        _stamp_stl(stl, name)
        names.append(stl.name)
        if step:
            stp = out_dir / f"lofi_{name}.step"
            _write_step(bd, part, stp)
            names.append(stp.name)
        files[name] = names
    man = manifest(parts, files)
    with LineWriter(out_dir / "manifest.json", dryrun=True) as w:
        for ln in json.dumps(man, indent=1, default=str).splitlines():
            w.line(ln)
    return man


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never inside the repository")
    ap.add_argument("--step", action="store_true",
                    help="also write STEP files (first line DRYRUN: strip it with tail -n +2 before opening)")
    args = ap.parse_args(argv)
    try:
        out = resolve_out(args.out)
    except OutDirError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    man = export_all(out, step=args.step)
    for r in man["parts"]:
        print(f"{r['part']:18s} {r['volume_mm3']:9.1f} mm3  est {r['mass_g_estimate']:5.2f} g  "
              f"bbox {r['bbox_mm']['size']}  -> {', '.join(r['files'])}")
    t = man["totals"]
    print(f"head-worn printed parts: est {t['head_worn_mass_g_estimate']} g (high {t['head_worn_mass_g_estimate_high']} g, "
          f"ceiling {t['head_worn_mass_g_estimate_ceiling']} g); design.md ASSUMED 8 g (M9 weighs the parts)")
    print(f"wrote {out}/manifest.json (DRYRUN)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
