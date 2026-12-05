"""Bring-up check and the M28 RAM logger on recorded fixtures (build/lofi/bringup/; item lofi-gateway-runtime
acceptance 6 and 7). Nothing here needs a Pi, a camera or a network beyond loopback."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
for _p in (LOFI / "runtime", LOFI / "bringup"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lofi_bringup as B  # noqa: E402
from lofi_dryrun_io import DRYRUN, first_line, read_csv, read_record_yaml  # noqa: E402

P2_FIELDS = ("value", "unit", "stat", "readings", "n", "method", "instrument", "unit_id", "date", "by")
SCRIPT = LOFI / "bringup" / "lofi_bringup.py"


def rows(stdout: str) -> dict:
    out = {}
    for ln in stdout.splitlines():
        m = re.match(r"^(\w+)\s+(PASS|FAIL|WARN|INFO)\s", ln)
        if m:
            out[m[1]] = m[2]
    return out


def the_record(path: Path) -> dict:
    assert first_line(path) == DRYRUN
    doc = read_record_yaml(path)
    assert len(doc) == 1
    rec = next(iter(doc.values()))
    for k in P2_FIELDS:
        assert k in rec, k
    assert rec["n"] == len(rec["readings"]) and rec["instrument"] == "none (dry run)"
    assert len(rec["tool_sha256"]) == 64  # build/ is git-ignored, so the code is named by its hash
    return rec


def test_check_dry_run_cli_passes_camera_gateway_and_hello(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), "check", "--dry-run", "--out", str(tmp_path)],
                       capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    got = rows(r.stdout)
    for k in ("camera", "gateway_health", "hello_render", "glasses_ready", "host_pi5", "throttled", "overall"):
        assert got[k] == "PASS", (k, r.stdout)
    rec = the_record(tmp_path / "bringup_check.yaml")
    # not an M-id: the record can never validate as an M3 result (calc/sources.py METHOD_ID needs ^M<digits>)
    assert rec["method"] == B.CHECK_METHOD and rec["method"].startswith("none (bring-up check")
    assert not re.match(r"^M\d+", rec["method"]) and "gateway path only" in rec["scope"]
    assert rec["value"] == 1.0 and rec["pass"] is True
    hello = [c for c in rec["checks"] if c["check"] == "hello_render"][0]
    assert "'HELLO'" in hello["detail"] and "not proof of a draw" in hello["detail"]


def test_check_fails_without_imx708(tmp_path, capsys):
    fx = tmp_path / "no_imx708.txt"
    text = B.FX_CAMERAS.read_text()
    fx.write_text("\n".join(ln for ln in text.splitlines() if "imx708" not in ln and "4608x2592" not in ln))
    assert B.main(["check", "--dry-run", "--out", str(tmp_path / "o"), "--camera-fixture", str(fx)]) == 1
    got = rows(capsys.readouterr().out)
    assert got["camera"] == "FAIL" and got["overall"] == "FAIL"
    rec = the_record(tmp_path / "o" / "bringup_check.yaml")
    assert rec["pass"] is False and rec["value"] < 1.0


def test_camera_parser_accepts_both_bracket_forms():
    new_form = ("Available cameras\n-----------------\n0 : imx708 [4608x2592 10-bit RGGB] (/base/axi/x/imx708@1a)\n"
                "    Modes: 'SRGGB10_CSI2P' : 4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]\n")
    ok, detail = B.camera_ok(B.parse_list_cameras(new_form))
    assert ok and "14.35" in detail
    assert B.camera_ok(B.parse_list_cameras("No cameras available!"))[0] is False
    only_binned = new_form.replace("4608x2592 [14.35", "2304x1296 [56.03")
    assert B.camera_ok(B.parse_list_cameras(only_binned))[0] is False


def test_throttle_bits():
    assert B.throttle_result(B.parse_throttled("throttled=0x0"))[0] == "PASS"
    assert B.throttle_result(B.parse_throttled("throttled=0x50000"))[0] == "WARN"
    assert "since boot" not in B.throttle_result(0x50000)[1]  # the docs say only "has occurred"
    assert B.throttle_result(B.parse_throttled("throttled=0x50005"))[0] == "FAIL"
    assert B.throttle_result(B.parse_throttled("0x4"))[0] == "FAIL"
    assert B.throttle_result(B.parse_throttled("error"))[0] == "FAIL"


def write_seq(path: Path, avail_kb: list[int], pswpin: list[int], zswpin: list[int] | None = None,
              swpin_zero: list[int] | None = None):
    blocks = []
    for k, (a, p) in enumerate(zip(avail_kb, pswpin)):
        z = f"zswpin {zswpin[k]}\n" if zswpin else ""
        z += f"swpin_zero {swpin_zero[k]}\n" if swpin_zero else ""
        blocks.append(f"@t={10 * k}\nMemTotal:        2000000 kB\nMemAvailable:    {a:>7} kB\n"
                      f"pswpin {p}\npswpout 0\n{z}")
    path.write_text("# synthetic test data\n" + "".join(blocks))
    return path


def test_m28_dry_run_reports_min_share_and_swap_delta(tmp_path, capsys):
    assert B.main(["m28", "--dry-run", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "minimum MemAvailable share 0.550" in out and "swap-in delta 0 pages" in out and "PASS" in out
    rec = the_record(tmp_path / "m28_record.yaml")
    assert rec["method"] == "M28" and rec["stat"] == "min" and rec["value"] == 0.55
    assert rec["pass_ram_criteria"] is True and "pass" not in rec  # the CMA/dma-buf half of M28 is not seen here
    assert "dma-buf" in rec["not_checked"]
    assert rec["value"] == min(rec["readings"]) and rec["swap_in_pages"] == 0
    assert first_line(tmp_path / "m28_samples.csv") == DRYRUN
    assert len(read_csv(tmp_path / "m28_samples.csv")) == rec["n"]


def test_m28_fails_on_a_dip_below_30_percent(tmp_path, capsys):
    fx = write_seq(tmp_path / "dip.txt", [1600000, 590000, 1500000], [0, 0, 0])
    assert B.main(["m28", "--dry-run", "--out", str(tmp_path / "o"), "--fixture", str(fx)]) == 1
    assert "FAIL" in capsys.readouterr().out
    rec = the_record(tmp_path / "o" / "m28_record.yaml")
    assert rec["value"] == 0.295 and rec["pass_ram_criteria"] is False


def test_m28_fails_on_swap_in(tmp_path, capsys):
    fx = write_seq(tmp_path / "swap.txt", [1600000, 1500000, 1500000], [10, 10, 14])
    assert B.main(["m28", "--dry-run", "--out", str(tmp_path / "o"), "--fixture", str(fx)]) == 1
    assert "swap-in of 4 pages" in capsys.readouterr().out
    rec = the_record(tmp_path / "o" / "m28_record.yaml")
    assert rec["swap_deltas_pages"]["pswpin"] == 4 and rec["pass_ram_criteria"] is False
    fz = write_seq(tmp_path / "zswap.txt", [1600000, 1500000], [0, 0], [0, 3])  # zswap loads skip pswpin
    assert B.main(["m28", "--dry-run", "--out", str(tmp_path / "z"), "--fixture", str(fz)]) == 1
    # a zero-filled swap-in counts only as swpin_zero (Linux mm/page_io.c swap_read_folio_zeromap)
    f0 = write_seq(tmp_path / "zero.txt", [1600000, 1500000], [0, 0], [0, 0], [5, 7])
    assert B.main(["m28", "--dry-run", "--out", str(tmp_path / "zero"), "--fixture", str(f0)]) == 1
    rec0 = the_record(tmp_path / "zero" / "m28_record.yaml")
    assert rec0["swap_deltas_pages"]["swpin_zero"] == 2 and rec0["swap_in_pages"] == 2
    assert [r["swpin_zero"] for r in read_csv(tmp_path / "zero" / "m28_samples.csv")] == ["5", "7"]


def test_only_a_unit_on_a_pi5_without_dry_run_escapes_the_dryrun_header():
    assert B.is_dryrun(True, "SN1", True)
    assert B.is_dryrun(False, None, True)
    assert B.is_dryrun(False, "SN1", False)
    assert not B.is_dryrun(False, "SN1", True)


def test_non_pi_host_without_dry_run_still_writes_dryrun(tmp_path):
    if B.host_is_pi5():
        pytest.skip("this host is a Raspberry Pi 5")
    assert B.main(["m28", "--out", str(tmp_path), "--duration-s", "0", "--unit-id", "SN1"]) in (0, 1)
    rec = the_record(tmp_path / "m28_record.yaml")
    assert rec["unit_id"] == "none (dry run)"


def test_m28_off_protocol_run_on_a_pi5_stays_dryrun(tmp_path, monkeypatch, capsys):
    """A non-dry run on a Pi 5 with a unit id is still DRYRUN when it is shorter, sparser or looser than M28."""
    monkeypatch.setattr(B, "host_is_pi5", lambda: True)
    assert B.m28_off_protocol(B.M28_DURATION_S, B.M28_INTERVAL_S, B.M28_MIN_SHARE) == ""
    assert B.main(["m28", "--duration-s", "0", "--unit-id", "SN1", "--out", str(tmp_path)]) in (0, 1)
    assert "not the M28 protocol" in capsys.readouterr().out
    rec = the_record(tmp_path / "m28_record.yaml")
    assert rec["unit_id"] == "none (dry run)" and "duration 0 s" in rec["off_protocol"]
    assert "interval 600 s" in B.m28_off_protocol(1800, 600, 0.3)
    assert "pass line 0.1" in B.m28_off_protocol(1800, 10, 0.1)


def test_bringup_sh_dry_run_exits_0(tmp_path):
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("bash is missing")
    r = subprocess.run([bash, str(LOFI / "bringup" / "bringup.sh"), "--dry-run", "--out", str(tmp_path)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    for f in ("bringup_check.yaml", "m28_record.yaml", "m28_samples.csv"):
        assert first_line(tmp_path / f) == DRYRUN


def test_no_measured_src_in_this_items_files():
    """Acceptance 7: nothing under the item's paths writes a MEASURED src (the rule is stated without the colon)."""
    tag = "".join(["MEASURED", chr(58)])  # not constant-folded, so no compiled .pyc holds the literal
    for sub in ("runtime", "bringup", "tests"):
        for p in (LOFI / sub).rglob("*"):
            if p.is_file() and p.suffix in (".py", ".sh", ".txt", ".md", ".yaml"):
                assert tag not in p.read_text(encoding="utf-8"), p
    assert tag not in (LOFI / "README.md").read_text(encoding="utf-8")
