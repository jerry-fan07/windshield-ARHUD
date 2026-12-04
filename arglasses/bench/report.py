"""Print the bench's results tables as Markdown (the tables in bench/README.md are pasted from this output).

    python3 -m bench.report [results_dir]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = "adapt-format"


def ci(d, nd=2, pct=False):
    """'v [lo, hi]' for a {v, ci95} dict; 'n/r' marks a bound that is not reached in the resamples."""
    if not d or d.get("v") is None:
        lo_hi = (d or {}).get("ci95") or [None, None]
        if lo_hi[0] is not None:
            return f"not reached (CI from {fmt(lo_hi[0], nd, pct)})"
        return "not reached"
    lo, hi = d.get("ci95") or [None, None]
    return f"{fmt(d['v'], nd, pct)} [{fmt(lo, nd, pct)}, {fmt(hi, nd, pct)}]"


def fmt(v, nd=2, pct=False):
    if v is None:
        return "n/r"
    return f"{100 * v:.{nd}f} %" if pct else f"{v:.{nd}f}"


def rate_ci(rate, ci95, nd=1):
    return f"{100 * rate:.{nd}f} % [{100 * ci95[0]:.{nd}f}, {100 * ci95[1]:.{nd}f}]"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def ocr_tables(res, title, styles, groups):
    rows = []
    for f in res["fits"]:
        if f["style"] not in styles or f["classes"] not in groups:
            continue
        l2, l3, m = f["logistic2"], f["logistic3"], f["misread_well_resolved"]
        rows.append([f["style"], f["classes"], f["config"], ci(l2["x50"]), ci(l2["w"]), ci(l3["x50"]),
                     ci(l3["pmax"], 3), ci(l3["x0.9"], 1), ci(l3["x0.99"], 1),
                     rate_ci(m["misread_fmt_rate"], m["misread_fmt_ci95"], 2),
                     rate_ci(m["misread_rate"], m["misread_ci95"], 2), f"{m['x_min']:g}+ ({m['n']})",
                     f"{l2['gof_p']:.2g} / {l3['gof_p']:.2g}" if l2["gof_p"] is not None else ""])
    head = ["font", "strings", "config", "h50 (L2) px", "w (L2) px", "h50 (L3) px", "ceiling pmax (L3)",
            "h90 (L3) px", "h99 (L3) px", "format-valid misread, well resolved", "any misread, well resolved",
            "well resolved = h >= (n)", "GOF p L2 / L3"]
    return f"### {title}\n\n" + table(head, rows)


def codes_table(res, orient):
    rows = []
    for f in res["fits"]:
        if f["orient"] != orient:
            continue
        l2, l3, m = f["logistic2"], f["logistic3"], f["misread_all_points"]
        rows.append([f["symb"], f["decoder"], f["pipeline"], ci(l2["x50"]), ci(l2["w"]), ci(l2["x0.99"]),
                     ci(l3["pmax"], 3), ci(l3["x0.99"]), f"{m['misread']} / {m['n']}",
                     f"{l2['gof_p']:.2g} / {l3['gof_p']:.2g}"])
    head = ["symbology", "decoder", "pipeline", "ppm50 (L2)", "w (L2)", "ppm99 (L2)", "ceiling (L3)", "ppm99 (L3)",
            "misreads / decodes", "GOF p L2 / L3"]
    return table(head, rows)


def bracket(hp):
    """The two tested levels the crossing lies between (a CI narrower than this gap is set by the grid)."""
    b = hp.get("bracket_levels")
    return "" if not b else f"{b[0]:g} - {b[1]:g}"


def degrade_table(res, size_key, series):
    rows = []
    for c in res["curves"]:
        lab = " / ".join(str(c[k]) for k in series)
        hp, n9 = c["half_point"], c["ninety_point"]
        l3 = c.get("logistic3_decreasing")
        rows.append([lab, f"{c[size_key]:g}", c["sweep"], f"{100 * c['baseline_read_rate']:.0f} %",
                     ci({"v": hp["level"], "ci95": hp["level_ci95"]}), bracket(hp),
                     ci({"v": n9["level"], "ci95": n9["level_ci95"]}), bracket(n9),
                     ci(l3["x50"]) if l3 else ""])
    head = ["series", size_key, "sweep", "rate at mildest level", "level at 50 % of it [CI]", "between levels",
            "level at 90 % of it [CI]", "between levels", "logistic x50 [CI]"]
    return table(head, rows)


def suggested_table(sm):
    """Current simulator values next to the bench's suggestion (summary.json 'suggested')."""
    g, sg = sm.get("current_values", {}), sm["suggested"]
    cur = {k.split(" ")[0]: v for k, v in g.items()}
    rows = []
    for key, d in sg.items():
        v = d.get("v")
        if isinstance(v, dict):
            val = ci(v, 4 if key == "misread_base" else 3)
        elif isinstance(v, float):
            val = f"{v:.3f}"
        else:
            val = "(a function, see text)"
        now = {"ocr_x50_px": "ocr_min_px", "defocus_equiv_scale_px": "defocus_px_factor"}.get(key, key)
        rows.append([f"`{key}`", f"{cur[now]} (`{now}`)" if now != key and now in cur else cur.get(key, "-"), val,
                     d.get("curve", d.get("definition", d.get("model", ""))), d["src"].split(" ")[1]])
    return "### Suggested simulator values (from summary.json)\n\n" + table(
        ["constant", "current", "bench [95 % CI]", "curve", "file"], rows)


def main(argv=None):
    d = Path((argv or sys.argv[1:] or [HERE / "results"])[0])
    load = lambda n: json.loads((d / f"{n}.json").read_text()) if (d / f"{n}.json").exists() else None  # noqa
    out = []
    m = load("ocr_main")
    if m:
        out.append(ocr_tables(m, "OCR, main sweep (cap height 4-30 px)", ["sans", "mono"],
                              ["lot", "pn", "conf", "lot+pn"]))
        for f in m["fits"]:
            if f["config"] == HEAD and f["classes"] in ("lot", "pn", "conf"):
                c = f["confusions_h16plus"]
                fo, wr = f.get("lookalikes_folded_well_resolved"), f["misread_well_resolved"]
                folded = "" if not fo else (
                    f"; well resolved (h >= {wr['x_min']:g}) read {fmt(wr['read_rate'], 1, True)}, with O=0 and I=l=1 "
                    f"folded {rate_ci(fo['folded_read_rate'], fo['folded_read_ci95'])} (n {fo['n']})")
                out.append(f"- confusions at h >= 16 px, {f['style']} / {f['classes']}: {c['misreads']} misreads, "
                           f"{c['length_changed']} with a changed length; substitutions "
                           + ", ".join(f"{a} x{n}" for a, n in c["substitutions"][:8]) + folded)
        f = next(f for f in m["fits"] if f["style"] == "sans" and f["classes"] == "lot+pn"
                 and f["config"] == HEAD)
        out.append(f"\nConfidence gate (sans, lot+pn, {HEAD}, well resolved):\n")
        out.append(table(["min word conf", "read kept", "format-valid misread"],
                         [[g["min_word_conf"], fmt(g["read_kept_rate"], 1, True),
                           rate_ci(g["misread_fmt_rate"], g["misread_fmt_ci95"], 2)]
                          for g in f["confidence_gate_well_resolved"]]))
    dg = load("ocr_digits")
    if dg:
        out.append(ocr_tables(dg, "Instrument digits (seven-segment LCD vs DejaVu Sans digits)", ["lcd7", "sans"],
                              ["digits"]))
    rp = load("ocr_repeat")
    if rp:
        rows = [[r["cls"], f"{r['h']:g}", r["config"], fmt(r["frame_read_rate"], 1, True),
                 fmt(r["frame_misread_fmt_rate"], 1, True),
                 rate_ci(r["two_of_three_read"], r["two_of_three_read_ci95"]),
                 fmt(r["two_of_three_read_if_independent"], 1, True),
                 rate_ci(r["two_of_three_same_misread_fmt"], r["two_of_three_same_misread_fmt_ci95"]),
                 "" if r["p_frame2_repeats_frame1_misread"] is None else
                 f"{100 * r['p_frame2_repeats_frame1_misread']:.0f} % of {r['frame1_misreads']}"]
                for r in rp["rows"]]
        out.append("### Repeatability: 3 independent frames of each string (DejaVu Sans)\n\n" + table(
            ["strings", "h px", "config", "per-frame read", "per-frame format-valid misread", "2 of 3 read [CI]",
             "2 of 3 read if frames were independent", "2 of 3 SAME format-valid misread [CI]",
             "frame 2 repeats frame 1's misread"], rows))
    dd = load("ocr_degrade")
    if dd:
        out.append(f"### OCR degradations (DejaVu Sans lot + part numbers, {HEAD})\n\n"
                   "motion levels are smear length / cap height; contrast in DN; JPEG as quality\n\n"
                   + degrade_table(dd, "h", ["config"]))
        for e in dd.get("equivalent_size", []):
            a, r = e["absolute_model"], e["relative_model"]
            out.append(f"- equivalent-size model, {e['sweep']} ({e['config']}): absolute s0 = {ci(a['scale'], 3)} px "
                       f"(NLL {a['nll']:.1f}, GOF p {a['gof_p']:.2g}); relative c = {ci(r['scale'], 3)} x h "
                       f"(NLL {r['nll']:.1f}, GOF p {r['gof_p']:.2g}); preferred: {e['preferred']}")
    cm = load("codes_main")
    if cm:
        out.append("### Codes vs pixels per module, rotated (2D: 0-90 deg, Code 128: +-5 deg)\n\n"
                   + codes_table(cm, "rotated"))
        out.append("### Codes vs pixels per module, module grid aligned with the pixels (best case)\n\n"
                   + codes_table(cm, "aligned"))
    cd = load("codes_degrade")
    if cd:
        out.append("### Code degradations (rotated, raw frames)\n\n"
                   "motion levels are smear length / module; defocus in px\n\n"
                   + degrade_table(cd, "ppm", ["symb", "decoder"]))
    sm = load("summary")
    if sm and sm.get("suggested"):
        out.insert(0, suggested_table(sm))
    print("\n\n".join(out))


if __name__ == "__main__":
    main()
