"""Command line: validate, enroll-labels, draft (see assistant/authoring/__init__.py and sites/README.md).

Exit codes: 0 no errors (warnings allowed), 1 errors found, 2 bad arguments or unreadable input.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import labels as L
from .draft import draft
from .llm import load_config
from .validate import check


def _validate(a) -> int:
    if not __debug__:
        print("note: python -O strips procedure.validate's asserts; this checker re-states them, so it still reports "
              "them", file=sys.stderr)
    bad = 0
    for f in a.files:
        rep = check(f, strict=a.strict)
        for line in rep.lines():
            print(line)
        n_e, n_w = len(rep.errors), len(rep.warnings)
        print(f"{f}: {'FAIL' if n_e else 'OK'} ({n_e} error{'s' * (n_e != 1)}, {n_w} warning{'s' * (n_w != 1)})")
        bad += bool(n_e)
    return 1 if bad else 0


def _enroll(a) -> int:
    src = Path(a.source)
    if not src.exists():
        print(f"{src}: no such file or directory", file=sys.stderr)
        return 2
    try:
        labels = L.read_any(src)
    except (ValueError, KeyError) as e:
        print(f"{src}: {e}", file=sys.stderr)
        return 2
    labels = L.enroll(labels, auto=a.auto_lookalikes or src.is_dir())
    rc = 0
    for x, y, why in L.collisions(labels):
        if why == "exact":
            print(f"error: '{x}' and '{y}' are the same label to the exact matcher (whitespace removed)")
            rc = 1
        else:
            print(f"warning: '{x}' and '{y}' are the same label to the normalising matchers; keep matcher exact")
    if a.csv:
        Path(a.csv).write_text(L.to_csv(labels), encoding="utf-8")
        print(f"wrote {a.csv} ({len(labels)} labels)")
    out = L.to_yaml(labels, site=a.site, origin=str(src))
    if a.output:
        Path(a.output).write_text(out, encoding="utf-8")
        print(f"wrote {a.output} ({len(labels)} labels)")
    elif not a.csv:
        sys.stdout.write(out)
    return rc


def _draft(a) -> int:
    sop = Path(a.sop)
    if not sop.is_file():
        print(f"{sop}: no such file", file=sys.stderr)
        return 2
    enrolled = L.read_any(a.labels) if a.labels else []
    config = load_config(a.config)
    log = a.request_log or (f"{a.output}.llm.jsonl" if a.output and a.llm else None)
    res = draft(sop, enrolled=enrolled, use_llm=a.llm, config=config, log=log,
                overrides={"doc": a.doc, "revision": a.revision, "date": a.date, "setting": a.setting, "id": a.id,
                           "title": a.title})
    for n in res.notes:
        print(f"note: {n}", file=sys.stderr)
    if not a.output:
        sys.stdout.write(res.text)
        return 0
    Path(a.output).write_text(res.text, encoding="utf-8")
    rep = check(a.output)
    for line in rep.lines():
        print(line)
    print(f"wrote {a.output} ({res.method}; {len(res.data['steps'])} steps, "
          f"{sum('value' in s for s in res.data['steps'])} value steps); validate: "
          f"{'FAIL' if rep.errors else 'OK'} ({len(rep.errors)} errors, {len(rep.warnings)} warnings)")
    return 1 if rep.errors else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m assistant.authoring", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check procedure YAML files; print errors with line numbers")
    v.add_argument("files", nargs="+")
    v.add_argument("--strict", action="store_true",
                   help="site rules are errors: every value has a source block and a unit, nothing needs review")
    v.set_defaults(fn=_validate)
    e = sub.add_parser("enroll-labels", help="build a site label list from a CSV, a labels.yaml or a dir of OCR text")
    e.add_argument("source")
    e.add_argument("-o", "--output", help="write the YAML label list here")
    e.add_argument("--csv", help="also write the list as CSV here")
    e.add_argument("--site", default="", help="site name recorded in the list")
    e.add_argument("--auto-lookalikes", action="store_true",
                   help="merge look-alikes computed within the list (always on for a directory)")
    e.set_defaults(fn=_enroll)
    d = sub.add_parser("draft", help="draft a procedure YAML from SOP text (every value marked needs review)")
    d.add_argument("sop")
    d.add_argument("-o", "--output")
    d.add_argument("--labels", help="site label list (YAML or CSV) to attach object checks")
    for k in ("doc", "revision", "date", "setting", "id", "title"):
        d.add_argument(f"--{k}", default="", help=f"{k} (overrides the SOP header)")
    d.add_argument("--llm", action="store_true", help="segment with Claude if the config allows egress")
    d.add_argument("--config", help="authoring config YAML (assistant/authoring/config.example.yaml)")
    d.add_argument("--request-log", help="request log path (default <output>.llm.jsonl)")
    d.set_defaults(fn=_draft)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
