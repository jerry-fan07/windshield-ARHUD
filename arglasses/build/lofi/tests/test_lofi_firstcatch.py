"""First-catch kit checks (build/lofi/firstcatch/; critique c005 #3, builder half). Hardware-free and offline.

- labels.py: every LoFi procedure's object label and lookalike is on the sheet, and each label's cap height,
  measured on the 1-bit page at the sheet's dpi, equals its char_mm within 2 %; the PDF page is the paper at 1:1;
  both rulers are 100 mm; the generator runs with the network refused.
- seeds.py: the run sheet loads, every seeded run names an error the WL-2 procedure defines, the committed sheet is
  what the generator writes, the pass rule counts as rig.md states, and the DRYRUN rehearsal runs through the LoFi
  runtime's mock gateway (loopback only).

The cap-height check measures each label's own ink on the page, divided by that string's ink-to-cap ratio, which this
file computes from the font itself (Pillow at 1000 px/em), not from labels.py or bench/render.py.
"""
from __future__ import annotations

import importlib.util
import re
import socket
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
FC = LOFI / "firstcatch"
for _p in (str(ARGLASSES), str(LOFI / "runtime")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _load(name: str, path: Path):
    """Import a firstcatch module under a unique name (labels / seeds are common module names)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("lofi_firstcatch_seeds", FC / "seeds.py")
TOL = 0.02


def _wl2():
    from assistant.procedure import load_all
    return next(p for p in load_all() if p.id == "WL-2")


def _refuse_network(mp):
    def refuse(*a, **k):
        raise OSError("network refused in this test")
    mp.setattr(socket, "create_connection", refuse)
    mp.setattr(socket.socket, "connect", refuse)
    mp.setattr(socket.socket, "connect_ex", refuse)


# =============================================================================================== run sheet
def test_runsheet_loads_and_every_seeded_run_names_a_wl2_error():
    sheet = yaml.safe_load((FC / "runsheet_wl2.yaml").read_text(encoding="utf-8"))
    proc = _wl2()
    errs = {e.id: e for e in proc.errors}
    runs = sheet["runs"]
    assert [r["run"] for r in runs] == list(range(1, 21))
    assert len({r["seed"] for r in runs}) == 20 and all(isinstance(r["seed"], int) and r["seed"] > 0 for r in runs)
    seeded = [r for r in runs if r["kind"] == "seeded"]
    clean = [r for r in runs if r["kind"] == "clean"]
    assert len(seeded) == 10 and len(clean) == 10
    assert sorted(r["error"] for r in seeded) == ["vol_t1"] * 5 + ["wrong_stock"] * 5
    for r in runs:
        assert r["procedure"] == "WL-2" == proc.id
        assert 15 <= r["pace_t1_s"] <= 25                  # WL-2 t1 dur_s
        if r["kind"] == "seeded":
            e = errs[r["error"]]                            # KeyError if WL-2 does not define it
            assert r["error_type"] == e.type
            exp = r["expected"]
            assert exp["level"] == "ALERT" and exp["type"] == e.type and exp["step"] == e.step
            assert exp["before"] == e.commit == sheet["subset"]["commit_step"]
            assert exp["names_any"]
            assert f"--inject {r['error']} --seed {r['seed']}" in r["rehearsal_session"]
        else:
            assert r["error"] is None and str(r["expected"]).startswith("none")
            assert "--inject" not in r["rehearsal_session"]
    steps = [s.id for s in proc.steps]
    sub = sheet["subset"]["steps"]
    assert sub == steps[:len(sub)] and sub[-1] == sheet["subset"]["commit_step"]
    assert sheet["water_only"] is True
    assert sheet["pass_rule"]["min_caught"]["v"] == 9
    assert sheet["pass_rule"]["min_caught"]["basis"].startswith("ASSUMED")
    labels = {d["text"] for d in sheet["fixtures"]["labels"]["needed"]}
    t1 = proc.step("t1").object
    assert {t1["label"], t1["lookalike"], "S1"} == labels


def test_committed_runsheet_is_what_the_generator_writes():
    assert (FC / "runsheet_wl2.yaml").read_text(encoding="utf-8") == S.sheet_text()
    sheet = S.load_sheet()
    assert sheet["procedure"]["fingerprint_sha256"] == S.fingerprint(_wl2())


def _results(sheet, caught_runs, late=(), stopped=(), clean_alerts=None, drop=(), sha=None):
    out = []
    for r in sheet["runs"]:
        if r["run"] in drop:
            continue
        if r["kind"] == "seeded":
            if r["run"] in stopped:
                out.append({"run": r["run"], "alert_on_lens_s": 10.0, "mix1_start_s": None, "alerts_on_lens": 1})
            elif r["run"] in late:
                out.append({"run": r["run"], "alert_on_lens_s": 21.0, "mix1_start_s": 20.0, "alerts_on_lens": 1})
            elif r["run"] in caught_runs:
                out.append({"run": r["run"], "alert_on_lens_s": 12.0, "mix1_start_s": 20.0, "alerts_on_lens": 1})
            else:
                out.append({"run": r["run"], "alert_on_lens_s": None, "mix1_start_s": 20.0, "alerts_on_lens": 0})
        else:
            out.append({"run": r["run"], "alert_on_lens_s": None, "mix1_start_s": 20.0,
                        "alerts_on_lens": (clean_alerts or {}).get(r["run"], 0)})
    return {"runsheet_sha256": sha or S.sheet_sha256(), "stage": "test", "runs": out}


def test_pass_rule_counts_as_stated():
    sheet = S.load_sheet()
    sha = S.sheet_sha256()
    seeded = [r["run"] for r in sheet["runs"] if r["kind"] == "seeded"]
    clean = [r["run"] for r in sheet["runs"] if r["kind"] == "clean"]
    # 9 of 10 before mix1 passes; the clean runs' ALERTs are stated, not thresholded
    rep = S.score(sheet, _results(sheet, seeded[:9], clean_alerts={clean[0]: 2, clean[3]: 1}), sha)
    assert rep["complete"] and rep["pass"] and rep["seeded"]["caught"] == 9
    assert rep["clean"]["false_alerts"] == 3 and rep["clean"]["runs_with_false_alert"] == 2
    lo, hi = rep["seeded"]["wilson95"]
    assert lo < 0.9 < hi
    # 8 of 10 fails
    assert not S.score(sheet, _results(sheet, seeded[:8]), sha)["pass"]
    # an ALERT after the first mix stroke is not a catch
    rep = S.score(sheet, _results(sheet, seeded[:8], late=[seeded[8]]), sha)
    assert rep["seeded"]["caught"] == 8 and not rep["pass"]
    # stage B: the wearer stopped at the ALERT and never mixed -> caught
    rep = S.score(sheet, _results(sheet, seeded[:8], stopped=[seeded[8]]), sha)
    assert rep["seeded"]["caught"] == 9 and rep["pass"]
    # no exclusions: a missing seeded run is a miss and the result is incomplete
    rep = S.score(sheet, _results(sheet, seeded, drop=[seeded[0]]), sha)
    assert not rep["complete"] and not rep["pass"] and rep["missing_runs"] == [seeded[0]]
    assert rep["seeded"]["caught"] == 9
    # results bound to another run sheet are not scored as complete
    rep = S.score(sheet, _results(sheet, seeded, sha="0" * 64), sha)
    assert rep["problems"] and not rep["pass"]


def test_rehearsal_is_dryrun_and_uses_the_runtime_mock(tmp_path):
    sheet = S.load_sheet()
    first_seeded = next(r for r in sheet["runs"] if r["error"] == "wrong_stock")["run"]
    first_clean = next(r for r in sheet["runs"] if r["kind"] == "clean")["run"]
    path = S.rehearse(tmp_path / "reh", runs=[first_seeded, first_clean])
    assert path.read_text(encoding="utf-8").splitlines()[0] == "DRYRUN"
    results, dry = S.read_results(path)
    assert dry and results["runsheet_sha256"] == S.sheet_sha256()
    assert [r["run"] for r in results["runs"]] == [first_seeded, first_clean]
    exp = next(r for r in sheet["runs"] if r["run"] == first_seeded)["expected"]
    for r in results["runs"]:
        d = tmp_path / "reh" / f"run{r['run']:02d}"
        for f in [d / "session_in.jsonl", *sorted((d / "runtime").iterdir())]:
            assert f.read_text(encoding="utf-8").splitlines()[0] == "DRYRUN", f
        assert r["mix1_start_s"] > 0 and r["alerts_on_lens"] >= 0
        # the rehearsal's verdict agrees with the cue log the mock gateway was sent
        from lofi_dryrun_io import read_jsonl
        cues = [c for c in read_jsonl(d / "runtime" / "cues.jsonl") if c.get("record") == "cue"]
        hits = [c["t"] for c in cues if c.get("level") == "ALERT" and c.get("type") == exp["type"]
                and c.get("step") == exp["step"] and any(n in c["text"] for n in exp["names_any"])]
        if r["run"] == first_seeded:
            assert (r["alert_on_lens_s"] is None) == (not hits)
            assert all(c["text"].startswith("ALERT: ") or "ALERT: " in c["text"]
                       for c in cues if c.get("level") == "ALERT")
        else:
            assert r["alert_on_lens_s"] is None
    rep = S.score(sheet, results, S.sheet_sha256(), dry)
    assert rep["dryrun"] and not rep["complete"] and not rep["pass"] and len(rep["missing_runs"]) == 18


def test_rehearsal_refuses_repository_output():
    from lofi_dryrun_io import OutDirError
    target = ARGLASSES / "firstcatch_should_not_exist"
    with pytest.raises(OutDirError):
        S.rehearse(target, runs=[1])
    assert not target.exists()


# =============================================================================================== label sheet
@pytest.fixture(scope="module")
def L():
    pytest.importorskip("cv2")
    pytest.importorskip("PIL")
    return _load("lofi_firstcatch_labels", FC / "labels.py")


@pytest.fixture(scope="module")
def sheet(L, tmp_path_factory):
    out = tmp_path_factory.mktemp("labels")
    with pytest.MonkeyPatch.context() as mp:
        _refuse_network(mp)                                   # the generator runs without network
        rc = L.main(["--out", str(out)])
    assert rc == 0
    return out, L.read_manifest(out / f"{L.OUT_STEM}.yaml")


def _ink_to_cap(text: str, style: str) -> float:
    """Independent of labels.py: ink height of `text` over the ink height of 'H', DejaVu at 1000 px/em."""
    from PIL import Image, ImageDraw, ImageFont

    from bench.render import font_path
    f = ImageFont.truetype(font_path(style), 1000)

    def rows(s):
        im = Image.new("L", (int(f.getlength(s)) + 1000, 2400), 0)
        ImageDraw.Draw(im).text((500, 1600), s, font=f, fill=255, anchor="ls")
        r = np.where(np.asarray(im).max(axis=1) > 127)[0]
        return r[-1] - r[0] + 1

    return rows(text) / rows("H")


def _pages(out: Path):
    from PIL import Image
    pngs = sorted(out.glob("firstcatch_labels_p*.png"), key=lambda p: int(re.search(r"_p(\d+)", p.name).group(1)))
    return [Image.open(p) for p in pngs]


def _ink(page) -> np.ndarray:
    return ~np.asarray(page.convert("1"), dtype=bool)          # True = ink


def test_manifest_is_dryrun_and_every_label_and_lookalike_is_on_the_sheet(sheet):
    out, man = sheet
    assert (out / "firstcatch_labels.yaml").read_text(encoding="utf-8").splitlines()[0] == "DRYRUN"
    from assistant.procedure import load_all
    ref = yaml.safe_load((ARGLASSES / "requirements" / "requirements.yaml").read_text())["reference"]
    have = {(d["proc"], d["text"], d["char_mm"]): d for d in man["labels"]}
    n = 0
    for p in load_all():
        for st in p.steps:
            o = st.object or {}
            for role in ("label", "lookalike"):
                if o.get(role):
                    n += 1
                    d = have[(p.id, o[role], float(o.get("char_mm", ref["label_char_mm"])))]
                    assert {"step": st.id, "role": role,
                            "dist_mm": float(o.get("dist_mm", ref["label_distance_mm"]))} in d["uses"]
    assert n >= 30 and len(have) == len(man["labels"])


def test_each_label_cap_height_equals_char_mm_within_2pct(sheet):
    out, man = sheet
    dpi = man["dpi"]
    k = dpi / 25.4
    pages = _pages(out)
    assert len(pages) == max(d["page"] for d in man["labels"])
    for pg in pages:
        assert [round(v) for v in pg.info["dpi"]] == [dpi, dpi]
    inks = [_ink(p) for p in pages]
    for d in man["labels"]:
        x, y, w, h = d["box_px"]
        crop = inks[d["page"] - 1][y:y + h, x:x + w]
        r = np.where(crop.any(axis=1))[0]
        cap_mm = (r[-1] - r[0] + 1) / _ink_to_cap(d["text"], man["style"]) / k
        assert abs(cap_mm / d["char_mm"] - 1) <= TOL, (d["text"], d["char_mm"], cap_mm)
        # nothing but the label inside the cut line: its white padding is clear
        pad = int(0.5 * 2.0 * k)
        assert not crop[:pad].any() and not crop[-pad:].any() and not crop[:, :pad].any() and not crop[:, -pad:].any()
    for d in man["reference_H"]:                              # the flat capital, measured directly
        x, y, w, h = d["box_px"]
        r = np.where(inks[d["page"] - 1][y:y + h, x:x + w].any(axis=1))[0]
        assert abs((r[-1] - r[0] + 1) / k / d["char_mm"] - 1) <= TOL, d


def test_pdf_is_the_paper_at_1to1(L, sheet):
    out, man = sheet
    boxes = L.pdf_media_boxes(out / "firstcatch_labels.pdf")
    assert len(boxes) == len(_pages(out))
    w_mm, h_mm = L.PAPERS[man["paper"]]
    for b in boxes:
        assert b[0] == 0 and b[1] == 0
        assert abs(b[2] - w_mm / 25.4 * 72) < 0.1 and abs(b[3] - h_mm / 25.4 * 72) < 0.1, b


def test_both_rulers_are_100_mm_with_1_mm_ticks(sheet):
    out, man = sheet
    k = man["dpi"] / 25.4
    ink = _ink(_pages(out)[0])
    rul = man["rulers"][0]
    for axis in ("h", "v"):
        ox, oy = rul[axis]["origin_px"]
        if axis == "h":
            line = ink[oy + int(round(0.7 * k)), :]               # 0.7 mm below the bar: crosses every tick
            lo, hi = ox - int(2 * k), ox + int(102 * k)
        else:
            line = ink[:, ox + int(round(0.7 * k))]
            lo, hi = oy - int(2 * k), oy + int(102 * k)
        seg = line[lo:hi].astype(np.int8)
        starts = np.where(np.diff(seg) == 1)[0] + 1
        ends = np.where(np.diff(seg) == -1)[0] + 1
        centres = (starts + ends - 1) / 2.0
        assert len(centres) == 101, axis
        assert abs((centres[-1] - centres[0]) - 100 * k) <= 1.0, axis
        assert np.all(np.abs(np.diff(centres) - k) <= 1.0), axis


def test_cells_stay_inside_the_content_box_and_do_not_overlap(L, sheet):
    out, man = sheet
    k = man["dpi"] / 25.4
    pw, ph = man["page_px"]
    cw, ch = man["content_mm"]
    x0, y0 = (pw / k - cw) / 2 * k, (ph / k - ch) / 2 * k
    by_page: dict[int, list] = {}
    for d in man["labels"]:
        x, y, w, h = d["box_px"]
        assert x0 - 1 <= x and x + w <= x0 + cw * k + 1 and y0 - 1 <= y and y + h <= y0 + ch * k + 1, d["text"]
        by_page.setdefault(d["page"], []).append((x, y, x + w, y + h))
    for boxes in by_page.values():
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b)


def test_wl2_page_other_options_and_1200_dpi(L):
    with pytest.MonkeyPatch.context() as mp:
        _refuse_network(mp)
        pages, man = L.build(["WL-2"], paper="a4", dpi=600, style="mono")
        assert {d["text"] for d in man["labels"]} == {"Stock 1 mg/mL", "Stock 10 mg/mL", "S1", "S2", "S3"}
        assert all(abs(d["error_pct"]) <= 100 * TOL for d in man["labels"])
        assert pages[0].w == round(210 / 25.4 * 600) and pages[0].h == round(297 / 25.4 * 600)
        pages, man = L.build(["WL-2"], paper="letter", dpi=1200)
    k = 1200 / 25.4
    for d in man["labels"]:
        x, y, w, h = d["box_px"]
        r = np.where(pages[0].ink[y:y + h, x:x + w].any(axis=1))[0]
        cap_mm = (r[-1] - r[0] + 1) / _ink_to_cap(d["text"], "sans") / k
        assert abs(cap_mm / d["char_mm"] - 1) <= TOL, d["text"]
    with pytest.raises(ValueError):
        L.build(["WL-2"], dpi=300)


def test_label_cli_refuses_repository_output(L):
    target = ARGLASSES / "firstcatch_labels_should_not_exist"
    assert L.main(["--out", str(target), "--procedure", "WL-2"]) == 2
    assert not target.exists()
