#!/usr/bin/env python3
"""LoFi connection list and wiring diagram (designs/lofi/design.md rev 1.2 section 4 cable list C1-C5, unchanged in
rev 1.3, the G2-Pi BLE link and the G2's Chums cord; backlog B-8).

    python3 build/lofi/wiring/lofi_wiring.py --out DIR    # lofi_wiring.txt, .dot and .json, each starting DRYRUN

Machine-readable: CONNECTIONS holds one entry per link, with both endpoints and their connector types, the cable, its
length, where it is worn, the bom.csv lines (ref_id and item text, never a line number) and a source. Lengths that a
data record gives are read from that record, so the list follows the record. Nothing here is a measurement.

Output goes to --out or $ARGLASSES_OUT, never into the repository or a measurements/ folder. Every file begins with
DRYRUN; strip the first line before running Graphviz: `tail -n +2 lofi_wiring.dot | dot -Tsvg > wiring.svg`.
Standard library plus pyyaml only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent                    # build/lofi/wiring
ARGLASSES = HERE.parents[2]
BOM = ARGLASSES / "designs" / "lofi" / "bom.csv"
DESIGN = "designs/lofi/design.md"
sys.path.insert(0, str(HERE.parent / "runtime"))
from lofi_dryrun_io import DRYRUN, LineWriter, OutDirError, resolve_out  # noqa: E402

CAT6_LENGTH_REF = "data/lofi-parts.yaml#monoprice-cat6-patch-7ft-2306.length_m"
CSI_CABLE_LENGTH_REF = "data/lofi-parts.yaml#rpi-5-camera-cable-200mm.length_mm"


@lru_cache(maxsize=None)
def _records(fname: str) -> dict:
    doc = yaml.safe_load((ARGLASSES / "data" / fname).read_text(encoding="utf-8"))
    recs = doc["records"] if isinstance(doc, dict) and "records" in doc else doc
    return {r["id"]: r for r in recs}


def record_value(ref: str):
    """Value of `data/<file>.yaml#<id>.<spec_key>`."""
    m = re.fullmatch(r"data/([\w.-]+\.yaml)#([\w-]+)\.(\w+)", ref)
    if not m:
        raise KeyError(ref)
    spec = _records(m.group(1))[m.group(2)]["specs"][m.group(3)]
    return spec["v"] if isinstance(spec, dict) else spec


# BOM lines by ref_id and item text (bom.csv columns `ref_id` and `item`); a test checks both against bom.csv.
G2 = ("cots-display-glasses.yaml#even-realities-g2", "Even Realities G2 A smart glasses (48-23, plano lenses)")
PI5 = ("lofi-parts.yaml#rpi-5-2gb", "Raspberry Pi 5 2 GB")
COOLER = ("lofi-parts.yaml#rpi-active-cooler", "Raspberry Pi Active Cooler (SC1148)")
CM3 = ("sensing-compute-power.yaml#rpi-camera-module-3", "Raspberry Pi Camera Module 3 (standard lens)")
KIT = ("lofi-parts.yaml#arducam-lan-extension-kit-u6248",
       "Arducam LAN-cable CSI extension kit U6248 (Tx board, Rx board, 1 m LAN cable, 2 ribbon flex cables)")
CSI_CABLE = ("lofi-parts.yaml#rpi-5-camera-cable-200mm",
             "Raspberry Pi 5 camera cable, 22-pin mini to 15-pin (Adafruit 5818)")
BANK = ("lofi-parts.yaml#baseus-enerfill-fc41-20k",
        "Baseus EnerFill FC41 power bank 20,000 mAh 100 W, two built-in USB-C cables, pass-through")
CHUMS = ("lofi-parts.yaml#chums-universal-fit-3mm",
         "Chums Universal Fit 3 mm rope eyewear retainer, adult (on the Even G2 A temples)")
CAT6 = ("lofi-parts.yaml#monoprice-cat6-patch-7ft-2306",
        "Monoprice Cat6 patch cable, 7 ft, 24 AWG (product 2306), camera link Tx to Rx")


@dataclass(frozen=True)
class End:
    device: str
    connector: str
    worn: str                 # "head", "belt" (the pouch) or "pocket"


@dataclass(frozen=True)
class Connection:
    id: str
    kind: str                 # csi-ffc, lan, power, fan, ble, retention
    a: End
    b: End
    cable: str
    length_mm: float | None
    length_src: str
    worn: str                 # "head", "belt", "head-to-belt" or "pocket-to-belt"
    signal: bool              # carries data or power (False: the retention cord)
    bom: tuple                # ((ref_id, item), ...): the cable's own line first, then the endpoint devices
    src: str
    route: str = ""
    notes: str = ""


C1_SRC = f"{DESIGN} section 4 cable list C1 (Camera Module 3 -> Tx board, 15-pin ribbon (kit), 8 cm)"

CONNECTIONS: tuple[Connection, ...] = (
    Connection(
        "C1", "csi-ffc",
        End("Camera Module 3", "15-pin FFC socket", "head"),
        End("Arducam U6248 Tx board", "15-pin FFC socket", "head"),
        "15-pin ribbon flex (kit)", 80.0, C1_SRC, "head", True, (KIT, CM3), C1_SRC,
        route="in the carrier: out under the camera housing, along the trough behind it, into the Tx tray's -X end "
              "(build/lofi/cad)",
        notes="no tension may reach it (design.md section 4 strain relief; M10)"),
    Connection(
        "C2", "lan",
        End("Arducam U6248 Tx board", "RJ45 jack (8P8C); plug latch tab cut off for breakaway", "head"),
        End("Arducam U6248 Rx board", "RJ45 jack (8P8C)", "belt"),
        "Monoprice Cat6 patch cable, 24 AWG (product 2306)", record_value(CAT6_LENGTH_REF) * 1000.0, CAT6_LENGTH_REF,
        "head-to-belt", True, (CAT6, KIT),
        f"{DESIGN} section 4 cable list C2, length budget and breakaway",
        route="carrier saddle -> strap clip (temple) -> strap clip (back of the head) -> nape -> collar clip -> down "
              "the back -> belt pouch; spare length coils loose in the pouch (no ties)",
        notes="the kit's own 1 m LAN cable is a spare (design.md section 4); M10 checks reach, slack and breakaway"),
    Connection(
        "C3", "csi-ffc",
        End("Arducam U6248 Rx board", "15-pin FFC socket", "belt"),
        End("Raspberry Pi 5 2 GB", "CAM/DISP 0, 22-pin mini FFC socket", "belt"),
        "22-pin mini to 15-pin FFC (Adafruit 5818)", float(record_value(CSI_CABLE_LENGTH_REF)), CSI_CABLE_LENGTH_REF,
        "belt", True, (CSI_CABLE, KIT, PI5), f"{DESIGN} section 4 cable list C3 and power tree"),
    Connection(
        "C4", "power",
        End("Baseus EnerFill FC41", "built-in USB-C cable", "pocket"),
        End("Raspberry Pi 5 2 GB", "USB-C power input", "belt"),
        "built-in USB-C cable of the bank, 5 V 3 A", None,
        f"{DESIGN} section 4 cable list C4 (length not stated; if it does not reach the pouch, a 5 A cable is an "
        "order-day addition, M10)",
        "pocket-to-belt", True, (BANK, PI5), f"{DESIGN} section 4 cable list C4 and power tree"),
    Connection(
        "C5", "fan",
        End("Raspberry Pi Active Cooler", "fan lead (built in)", "belt"),
        End("Raspberry Pi 5 2 GB", "FAN header", "belt"),
        "fan lead", None, f"{DESIGN} section 4 cable list C5 (built in)",
        "belt", True, (COOLER, PI5), f"{DESIGN} section 4 cable list C5 and power tree"),
    Connection(
        "BLE", "ble",
        End("Even G2 A", "BLE radio", "head"),
        End("Raspberry Pi 5 2 GB", "on-board BLE radio (gateway host)", "belt"),
        "BLE link", None, f"{DESIGN} section 4 cable list, row 'G2 <-> Pi': 'BLE, no cable'",
        "head-to-belt", True, (G2, PI5),
        f"{DESIGN} section 1 (the Pi itself is the G2's BLE host) and section 4 ('The gateway uses the Pi's own BLE "
        "radio')",
        notes="one BLE host at a time: the phone's Bluetooth off (design.md section 1)"),
    Connection(
        "CORD", "retention",
        End("Even G2 A", "temple tips", "head"),
        End("Chums Universal Fit 3 mm cord", "moulded rope ends", "head"),
        "Chums 3 mm rope retainer, behind the neck", None,
        "not published (data/lofi-parts.yaml#chums-universal-fit-3mm has no length field)",
        "head", False, (CHUMS, G2),
        f"{DESIGN} section 3c and section 4 retention (the G2 is retained by its own Chums cord)",
        notes="retention only, no signal; the grip on the G2 temple tip is M12, M23"),
)

# Head-worn BOM lines that carry no signal or power, by what the item text says they are. The concurrent designer may
# replace the protector or add a retainer line (Q4), so eyewear, protector and cord words count as passive too;
# "safety glasses" does not match the G2's "smart glasses".
PASSIVE_RE = re.compile(r"\b(retainer|strap|filament|spectacles|goggles?|pouch|cord|protector|safety glasses|eyewear)\b",
                        re.I)


def bom_rows() -> list[dict]:
    with BOM.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def head_worn_signal_lines() -> list[tuple[str, str]]:
    """(ref_id, item) of every bom.csv line marked head_worn that is not passive by its item text."""
    out = []
    for r in bom_rows():
        if str(r.get("head_worn", "")).strip().lower() == "true" and not PASSIVE_RE.search(r["item"]):
            out.append((r["ref_id"], r["item"]))
    return out


def _fmt_len(c: Connection) -> str:
    if c.length_mm is not None:
        return f"{c.length_mm:.0f} mm"
    return {"fan": "built in", "ble": "wireless"}.get(c.kind, "not stated")


def by_id() -> dict[str, Connection]:
    return {c.id: c for c in CONNECTIONS}


def render_text() -> str:
    """ASCII diagram (head on the left, belt pouch and pocket on the right) and the connection table."""
    c = by_id()
    w = 50
    left = [
        "[Camera Module 3]",
        f"   | C1 {c['C1'].cable.split(' (')[0]}, {_fmt_len(c['C1'])}",
        "[Arducam U6248 Tx board]  (both on the carrier)",
        f"   | C2 Cat6 RJ45-RJ45, {_fmt_len(c['C2'])}:",
        "   |    saddle, 2 strap clips, nape,",
        "   |    collar clip, down the back",
        "   +",
        "",
        "[Even G2 A] ~~~ BLE, no cable ~~~~",
        "   : Chums 3 mm cord (retention only,",
        "   :   no signal), behind the neck",
    ]
    right = [
        "",
        "",
        "",
        "",
        "",
        "",
        "--> [Arducam U6248 Rx board]",
        f"       | C3 22-pin mini to 15-pin FFC, {_fmt_len(c['C3'])}",
        "~~> [Raspberry Pi 5 2 GB] <== C4 built-in USB-C,",
        f"       ^ C5 fan lead, {_fmt_len(c['C5']):11s} length {_fmt_len(c['C4'])}",
        "    [Active Cooler]          [Baseus FC41] (pocket)",
    ]
    lines = [f"{'HEAD-WORN (TELESIN strap, carrier, G2)':<{w}}| BELT POUCH (and pocket)", f"{'':<{w}}|"]
    for lt, rt in zip(left, right):
        sep = "+" if rt.startswith(("-->", "~~>")) else "|"
        pad = "-" if rt.startswith("-->") else ("~" if rt.startswith("~~>") else " ")
        lines.append(f"{lt:{pad}<{w}}{sep}{rt}".rstrip())
    lines.append("")
    for k in CONNECTIONS:
        lines.append(f"{k.id:5} {k.worn:15} {k.a.device} [{k.a.connector.split(';')[0]}] -- "
                     f"{k.b.device} [{k.b.connector}]")
        lines.append(f"{'':21} {k.cable} | {_fmt_len(k)} | bom {', '.join(r for r, _ in k.bom)}")
    return "\n".join(lines) + "\n"


def render_dot() -> str:
    """Graphviz DOT (without the DRYRUN line that the written file starts with)."""
    def nid(name: str) -> str:
        return re.sub(r"\W+", "_", name).strip("_").lower()

    devices: dict[str, str] = {}
    for k in CONNECTIONS:
        for e in (k.a, k.b):
            devices.setdefault(e.device, e.worn)
    out = ["graph lofi_wiring {", '  rankdir=LR; node [shape=box, fontname="Helvetica"]; '
           'edge [fontname="Helvetica", fontsize=10];']
    for worn, label in (("head", "head-worn"), ("belt", "belt pouch"), ("pocket", "pocket")):
        out.append(f'  subgraph cluster_{worn} {{ label="{label}";')
        for d, wv in devices.items():
            if wv == worn:
                out.append(f'    {nid(d)} [label="{d}"];')
        out.append("  }")
    style = {"ble": "dashed", "retention": "dotted"}
    for k in CONNECTIONS:
        lab = f"{k.id}: {k.cable.split(' (')[0]}\\n{_fmt_len(k)}"
        out.append(f'  {nid(k.a.device)} -- {nid(k.b.device)} [label="{lab}", taillabel="{k.a.connector.split(";")[0]}", '
                   f'headlabel="{k.b.connector}", style={style.get(k.kind, "solid")}];')
    out.append("}")
    return "\n".join(out) + "\n"


def as_records() -> list[dict]:
    rows = []
    for k in CONNECTIONS:
        d = asdict(k)
        d["bom"] = [{"ref_id": r, "item": i} for r, i in k.bom]
        rows.append(d)
    return rows


def write_all(out_dir: Path) -> list[Path]:
    paths = []
    for name, text in (("lofi_wiring.txt", render_text()), ("lofi_wiring.dot", render_dot()),
                       ("lofi_wiring.json", json.dumps({"DRYRUN": True, "connections": as_records()}, indent=1))):
        with LineWriter(out_dir / name, dryrun=True) as w:
            for ln in text.splitlines():
                w.line(ln)
        paths.append(out_dir / name)
    return paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", help="output directory (default: $ARGLASSES_OUT); never inside the repository")
    args = ap.parse_args(argv)
    try:
        out = resolve_out(args.out)
    except OutDirError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    for pth in write_all(out):
        print(f"wrote {pth} ({DRYRUN})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
