"""Output rules for every file the LoFi runtime and bring-up tools write.

CYCLE.md "Dry runs are not measurements": every file that a dry run, a mock or a replay writes begins with the line
DRYRUN. Such a file can never be cited as a measurement source (cycles/c003/rule-review/P1.md, slot item 4). The
helpers here write that first line, and they refuse an output directory inside the repository checkout or under any
`measurements/` directory (the B-25 log root, cycles/c003/rule-review/P2.md (a)). Output goes only to `--out` or to
the ARGLASSES_OUT environment variable, as the simulator's private runs do (cycle/BRIEF.md "Commands").

Standard library plus pyyaml only.
"""
from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path

import yaml

DRYRUN = "DRYRUN"
ENV_OUT = "ARGLASSES_OUT"

HERE = Path(__file__).resolve().parent          # build/lofi/runtime
LOFI = HERE.parent                               # build/lofi
ARGLASSES = LOFI.parent.parent                   # build/lofi -> build -> arglasses


def _repo_root() -> Path | None:
    """The checkout this file sits in: the git top (arglasses' parent) if present, else arglasses itself. None if
    build/lofi was copied out of the repository (then only the measurements/ rule applies)."""
    if not (ARGLASSES / "CYCLE.md").exists():
        return None
    top = ARGLASSES.parent
    return top if (top / ".git").exists() else ARGLASSES


class OutDirError(ValueError):
    """The output directory is missing or not allowed."""


def forbidden_reason(path: Path) -> str | None:
    """Why `path` may not receive runtime or bring-up output, or None if it may."""
    p = Path(path).expanduser().resolve()
    if "measurements" in p.parts:
        return f"{p} is under a measurements/ directory (B-25 log root: only reviewed records go there, by hand)"
    root = _repo_root()
    if root is not None:
        try:
            p.relative_to(root)
            return f"{p} is inside the repository checkout {root}; write to a private directory instead"
        except ValueError:
            pass
    return None


def resolve_out(out: str | os.PathLike | None, env: dict | None = None) -> Path:
    """The output directory from --out, else ARGLASSES_OUT. Created if missing. Raises OutDirError."""
    env = os.environ if env is None else env
    raw = out if out else env.get(ENV_OUT)
    if not raw:
        raise OutDirError(f"give --out DIR or set {ENV_OUT}")
    p = Path(raw).expanduser().resolve()
    why = forbidden_reason(p)
    if why:
        raise OutDirError(why)
    p.mkdir(parents=True, exist_ok=True)
    return p


class LineWriter:
    """A text file whose first line is DRYRUN (when dryrun), flushed per line so a crash keeps what was logged."""

    def __init__(self, path: str | os.PathLike, dryrun: bool = True):
        self.path = Path(path)
        why = forbidden_reason(self.path.parent)
        if why:
            raise OutDirError(why)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._f = self.path.open("w", encoding="utf-8", newline="")
        if dryrun:
            self._f.write(DRYRUN + "\n")
        self._f.flush()

    def line(self, text: str) -> None:
        self._f.write(text.rstrip("\n") + "\n")
        self._f.flush()

    def json(self, obj) -> None:
        self.line(json.dumps(obj, ensure_ascii=False, default=_json_default))

    def close(self) -> None:
        if not self._f.closed:
            self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _json_default(o):
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    if isinstance(o, Path):
        return str(o)
    return str(o)


def write_jsonl(path, records, dryrun: bool = True) -> Path:
    with LineWriter(path, dryrun) as w:
        for r in records:
            w.json(r)
    return Path(path)


def write_csv(path, header: list[str], rows, dryrun: bool = True) -> Path:
    buf = io.StringIO()
    cw = csv.writer(buf, lineterminator="\n")
    cw.writerow(header)
    for r in rows:
        cw.writerow(r)
    with LineWriter(path, dryrun) as w:
        for ln in buf.getvalue().splitlines():
            w.line(ln)
    return Path(path)


def write_record_yaml(path, rec_id: str, record: dict, dryrun: bool, comment: str = "") -> Path:
    """One record in the P2(a) field form under the key `rec_id`. With dryrun the first line is DRYRUN, so the file is
    not even valid YAML until that line is removed: it cannot load as a measurement by accident."""
    body = yaml.safe_dump({rec_id: record}, sort_keys=False, allow_unicode=True, width=110)
    with LineWriter(path, dryrun) as w:
        for c in comment.splitlines():
            w.line("# " + c if c else "#")
        for ln in body.splitlines():
            w.line(ln)
    return Path(path)


def first_line(path) -> str:
    with Path(path).open(encoding="utf-8") as f:
        return f.readline().rstrip("\n")


def strip_dryrun(path) -> str:
    """The file's text without its DRYRUN first line (raises if the first line is not DRYRUN)."""
    text = Path(path).read_text(encoding="utf-8")
    head, _, rest = text.partition("\n")
    if head != DRYRUN:
        raise ValueError(f"{path}: first line is {head!r}, not {DRYRUN}")
    return rest


def read_jsonl(path) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    if lines and lines[0] == DRYRUN:
        lines = lines[1:]
    return [json.loads(ln) for ln in lines if ln.strip()]


def read_csv(path) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    if text.startswith(DRYRUN + "\n"):
        text = text[len(DRYRUN) + 1:]
    return list(csv.DictReader(io.StringIO(text)))


def read_record_yaml(path) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    if text.startswith(DRYRUN + "\n"):
        text = text[len(DRYRUN) + 1:]
    return yaml.safe_load(text)
