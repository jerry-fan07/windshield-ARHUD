#!/usr/bin/env python3
"""Procedure picker for the headless belt Pi (build/lofi/provision; item lofi-provision, critique c005 #8).

    python3 build/lofi/provision/lofi_procpick.py list                      # the procedures the runtime can load
    python3 build/lofi/provision/lofi_procpick.py show [--config P]         # the procedure the config names
    sudo python3 build/lofi/provision/lofi_procpick.py set WL-2 [--config P]
    python3 build/lofi/provision/lofi_procpick.py menu [--events FILE]      # simulate the G2 menu from JSONL
    python3 build/lofi/provision/lofi_procpick.py request WL-2 [--request P]   # as the arglasses user
    python3 build/lofi/provision/lofi_procpick.py apply-request              # root side (arglasses-procedure.service)

install.sh puts a wrapper at /usr/local/bin/arglasses-pick, so over SSH: `sudo arglasses-pick set WL-2`.

What it writes. One top-level key, PROCEDURE_KEY ("procedure"), in the runtime config (default
/etc/arglasses/live.yaml), as a double-quoted YAML string. The edit is a line edit, so comments and every other
key stay as they are; the result is parsed back with yaml.safe_load and must name the id, or nothing is written.
The write is atomic (temp file in the same directory, then os.replace) and keeps the file's mode and owner.
The config's other keys belong to the lofi-live-loop lane (build/lofi/live/config.example.yaml); this module
reads and writes only PROCEDURE_KEY. An id is accepted only if it is one of the procedures listed by `list`:
assistant.procedure.load_all() (assistant/procedures/*.yaml) plus assistant/procedures/real/*.yaml.

The G2 menu (ProcedureMenu). It follows the gateway's own menu convention at ea00f2b: "swipe_up / swipe_down to
move the cursor, single_tap to select, and double_tap to cancel" (API.md, ask_menu_on_glasses). Voice uses the
design's two-word grammar (design.md section 2a: "next", "confirm"): "next" moves down, "confirm" picks. Gestures
with source "http" (POST /api/touch) are ignored. Every screen fits the renderer's limits (MAX_LINES lines of
CHARS_PER_LINE characters, build/lofi/runtime/lofi_cue_render.py) and passes assistant.guard.check.

Privilege split. The runtime runs as the unprivileged user arglasses and cannot write /etc. A pick on the G2 is
handed over with write_request() into /run/arglasses; the root path unit arglasses-procedure.path starts
arglasses-procedure.service, which runs `apply-request` (reads the request with O_NOFOLLOW, deletes it, checks the
id, writes the config) and then restarts the runtime. The live loop owns the gateway WebSocket reader and the screen
and calls ProcedureMenu; this module opens no socket and imports no network library (P34(a)(4)).

ASSUMED: MENU_TIMEOUT_S 30 s (the menu closes without a pick); replace from the first bench sessions.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent              # build/lofi/provision
ARGLASSES = HERE.parents[2]
RUNTIME = HERE.parent / "runtime"
for _p in (str(ARGLASSES), str(RUNTIME)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import yaml  # noqa: E402

CONFIG_PATH = Path("/etc/arglasses/live.yaml")      # --config of arglasses-runtime.service
REQUEST_PATH = Path("/run/arglasses/procedure-request")  # PathExists= in arglasses-procedure.path
PROCEDURE_KEY = "procedure"
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
MAX_REQUEST_BYTES = 128
MENU_TIMEOUT_S = 30.0                                 # ASSUMED
REAL_DIR = ARGLASSES / "assistant" / "procedures" / "real"


class PickError(ValueError):
    pass


@dataclass(frozen=True)
class ProcedureEntry:
    id: str
    title: str
    setting: str
    file: str


def procedures() -> list[ProcedureEntry]:
    """The procedure set: load_all() and the real SOPs, in that order, without duplicate ids."""
    from assistant.procedure import load, load_all
    out: list[ProcedureEntry] = []
    seen: set[str] = set()
    procs = [(p, "assistant/procedures/") for p in load_all()]
    for f in sorted(REAL_DIR.glob("*.yaml")):
        procs.append((load(f), f"assistant/procedures/real/{f.name}"))
    for p, src in procs:
        if p.id in seen:
            continue
        seen.add(p.id)
        out.append(ProcedureEntry(p.id, p.title, p.setting, src))
    return out


def check_id(pid: str, known: list[str] | None = None) -> str:
    pid = (pid or "").strip()
    if not ID_RE.fullmatch(pid):
        raise PickError(f"not a procedure id: {pid!r}")
    known = [p.id for p in procedures()] if known is None else known
    if pid not in known:
        raise PickError(f"unknown procedure {pid!r}; have {', '.join(known)}")
    return pid


_KEY_LINE = re.compile(rf"^{re.escape(PROCEDURE_KEY)}\s*:(.*)$")


def edit_text(text: str, pid: str) -> str:
    """The config text with PROCEDURE_KEY set to pid. Other lines are kept byte for byte."""
    lines = text.splitlines(keepends=True)
    hits = [i for i, ln in enumerate(lines) if _KEY_LINE.match(ln.rstrip("\r\n"))]
    new_line = f'{PROCEDURE_KEY}: "{pid}"'
    if len(hits) > 1:
        raise PickError(f"{PROCEDURE_KEY!r} appears {len(hits)} times at the top level; fix the config by hand")
    if hits:
        i = hits[0]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        rest = _KEY_LINE.match(lines[i].rstrip("\r\n")).group(1).split("#", 1)[0].strip()
        if not rest and nxt[:1] in (" ", "\t", "-"):
            raise PickError(f"{PROCEDURE_KEY!r} holds a block, not a scalar; fix the config by hand")
        comment = re.search(r"\s+#.*$", lines[i].rstrip("\r\n"))   # keep an inline comment on the key's line
        lines[i] = new_line + (comment.group(0) if comment else "") + "\n"
    else:
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        lines.append(new_line + "\n")
    out = "".join(lines)
    doc = yaml.safe_load(out)
    if not isinstance(doc, dict) or doc.get(PROCEDURE_KEY) != pid:
        raise PickError("the edited config does not parse to the picked id; nothing written")
    return out


def read_procedure(config: Path = CONFIG_PATH) -> str | None:
    doc = yaml.safe_load(Path(config).read_text(encoding="utf-8"))
    return doc.get(PROCEDURE_KEY) if isinstance(doc, dict) else None


def set_procedure(config: Path, pid: str, known: list[str] | None = None) -> Path:
    """Write pid into the config atomically, keeping its mode and (as root) its owner."""
    config = Path(config)
    pid = check_id(pid, known)
    old = config.read_text(encoding="utf-8")
    new = edit_text(old, pid)
    st = config.stat()
    tmp = config.with_name(f".{config.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, stat.S_IMODE(st.st_mode))
    try:
        os.write(fd, new.encode("utf-8"))
        os.fsync(fd)
        os.fchmod(fd, stat.S_IMODE(st.st_mode))
        if os.geteuid() == 0:
            os.fchown(fd, st.st_uid, st.st_gid)
    except BaseException:
        os.close(fd)
        os.unlink(tmp)
        raise
    os.close(fd)
    os.replace(tmp, config)
    return config


def write_request(pid: str, path: Path = REQUEST_PATH, known: list[str] | None = None) -> Path:
    """Runtime side (user arglasses): hand a picked id to the root unit. Atomic; the directory must exist."""
    pid = check_id(pid, known)
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(fd, (pid + "\n").encode("ascii"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    return path


def apply_request(request: Path = REQUEST_PATH, config: Path = CONFIG_PATH, known: list[str] | None = None) -> str:
    """Root side: read the request without following a symlink, delete it, check the id and write the config.
    Raises PickError (and writes nothing) for a missing, non-regular, oversized or unknown request."""
    request = Path(request)
    try:
        fd = os.open(request, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        raise PickError("no request") from None
    except OSError as e:
        _unlink(request)
        raise PickError(f"request refused: {e.strerror}") from None
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise PickError("request is not a regular file")
        body = os.read(fd, MAX_REQUEST_BYTES + 1)
    finally:
        os.close(fd)
        _unlink(request)
    if len(body) > MAX_REQUEST_BYTES:
        raise PickError("request too long")
    pid = body.decode("ascii", "replace").strip()
    set_procedure(config, pid, known)
    return pid


def _unlink(path: Path) -> None:
    """Remove the request so the root path unit does not fire again; a directory planted there goes too if empty.
    Anything that cannot be removed stays, and systemd's path-unit trigger limit then stops the unit."""
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass
    except OSError:
        try:
            os.rmdir(path)
        except OSError:
            pass


def _limits() -> tuple[int, int]:
    from lofi_cue_render import CHARS_PER_LINE, MAX_LINES
    return MAX_LINES, CHARS_PER_LINE


@dataclass
class MenuResult:
    screen: str | None = None
    picked: str | None = None
    cancelled: bool = False
    ignored: str | None = None


class ProcedureMenu:
    """G2 menu: swipe_up / swipe_down move, single_tap picks, double_tap cancels; voice 'next' moves down and
    'confirm' picks. It returns the picked id; the caller hands it to write_request()."""

    FOOTER = ("SWIPE MOVE  TAP PICK  2TAP EXIT", "OR SAY NEXT / CONFIRM")

    def __init__(self, entries: list[ProcedureEntry], clock=time.monotonic, current: str | None = None):
        if not entries:
            raise PickError("no procedures to pick from")
        self.entries = list(entries)
        self.clock = clock
        ids = [e.id for e in self.entries]
        self.cursor = ids.index(current) if current in ids else 0
        self.active = True
        self._last = clock()
        self.max_lines, self.width = _limits()

    def _clip(self, s: str) -> str:
        return s if len(s) <= self.width else s[: self.width - 3].rstrip() + "..."

    def screen(self) -> str:
        rows = self.max_lines - 1 - len(self.FOOTER)
        n = len(self.entries)
        top = min(max(0, self.cursor - rows // 2), max(0, n - rows))
        lines = [self._clip(f"PICK PROCEDURE {self.cursor + 1}/{n}")]
        for i in range(top, min(n, top + rows)):
            e = self.entries[i]
            lines.append(self._clip(f"{'>' if i == self.cursor else ' '} {e.id} {e.title}"))
        lines += [self._clip(f) for f in self.FOOTER]
        return "\n".join(lines)

    def _move(self, step: int) -> MenuResult:
        self.cursor = (self.cursor + step) % len(self.entries)
        return MenuResult(screen=self.screen())

    def _pick(self) -> MenuResult:
        self.active = False
        e = self.entries[self.cursor]
        return MenuResult(screen=self._clip(f"PICKED {e.id}") + "\nRESTARTING THE RUNTIME", picked=e.id)

    def _cancel(self) -> MenuResult:
        self.active = False
        return MenuResult(screen="PROCEDURE NOT CHANGED", cancelled=True)

    def tick(self) -> MenuResult:
        if self.active and self.clock() - self._last > MENU_TIMEOUT_S:
            return self._cancel()
        return MenuResult()

    def on_touch(self, event: dict) -> MenuResult:
        data = event.get("data", event) if isinstance(event, dict) else {}
        gesture, source = str(data.get("gesture", "")), data.get("source")
        if not self.active:
            return MenuResult(ignored="menu closed")
        if source == "http":
            return MenuResult(ignored="injected through POST /api/touch (source http)")
        timed = self.tick()
        if timed.cancelled:
            return timed
        self._last = self.clock()
        if gesture == "swipe_down":
            return self._move(1)
        if gesture == "swipe_up":
            return self._move(-1)
        if gesture == "single_tap":
            return self._pick()
        if gesture == "double_tap":
            return self._cancel()
        return MenuResult(ignored=f"not a menu gesture: {gesture!r}")

    def on_voice(self, word: str) -> MenuResult:
        if not self.active:
            return MenuResult(ignored="menu closed")
        timed = self.tick()
        if timed.cancelled:
            return timed
        w = (word or "").strip().lower()
        if w == "next":
            self._last = self.clock()
            return self._move(1)
        if w == "confirm":
            return self._pick()
        return MenuResult(ignored=f"not a menu word: {w!r}")


def _cmd_list(a) -> int:
    cur = None
    if a.config and Path(a.config).exists():
        cur = read_procedure(Path(a.config))
    for e in procedures():
        mark = "*" if e.id == cur else " "
        print(f"{mark} {e.id:<12} {e.setting:<10} {e.title}  ({e.file})")
    return 0


def _cmd_menu(a) -> int:
    src = open(a.events, encoding="utf-8") if a.events and a.events != "-" else sys.stdin
    clock = {"t": 0.0}
    menu = ProcedureMenu(procedures(), clock=lambda: clock["t"])
    print(json.dumps({"t": 0.0, "screen": menu.screen()}))
    for line in src:
        line = line.strip()
        if not line or line.startswith("#") or line == "DRYRUN":
            continue
        ev = json.loads(line)
        clock["t"] = float(ev.get("t", clock["t"]))
        res = menu.on_voice(ev["voice"]) if "voice" in ev else (
            menu.on_touch(ev) if ("gesture" in ev or "data" in ev) else menu.tick())
        print(json.dumps({"t": clock["t"], "screen": res.screen, "picked": res.picked,
                          "cancelled": res.cancelled, "ignored": res.ignored}))
        if res.picked and a.request:
            print(json.dumps({"request": str(write_request(res.picked, Path(a.request)))}))
        if not menu.active:
            break
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="list the procedures; * marks the one the config names")
    s.add_argument("--config", default=str(CONFIG_PATH))
    s = sub.add_parser("show", help="print the procedure id the config names")
    s.add_argument("--config", default=str(CONFIG_PATH))
    s = sub.add_parser("set", help="write a procedure id into the config (root for /etc/arglasses)")
    s.add_argument("id")
    s.add_argument("--config", default=str(CONFIG_PATH))
    s = sub.add_parser("request", help="hand a picked id to the root unit (run as the arglasses user)")
    s.add_argument("id")
    s.add_argument("--request", default=str(REQUEST_PATH))
    s = sub.add_parser("apply-request", help="root side: apply a request written by `request` or the G2 menu")
    s.add_argument("--request", default=str(REQUEST_PATH))
    s.add_argument("--config", default=str(CONFIG_PATH))
    s = sub.add_parser("menu", help="simulate the G2 menu from JSONL events (gesture or voice per line)")
    s.add_argument("--events", help="JSONL file, '-' for stdin")
    s.add_argument("--request", help="also write the request for a pick to this path")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "list":
            return _cmd_list(a)
        if a.cmd == "show":
            print(read_procedure(Path(a.config)))
            return 0
        if a.cmd == "set":
            set_procedure(Path(a.config), a.id)
            print(f"{PROCEDURE_KEY}: {a.id} -> {a.config}; restart: sudo systemctl restart arglasses-runtime")
            return 0
        if a.cmd == "request":
            print(write_request(a.id, Path(a.request)))
            return 0
        if a.cmd == "apply-request":
            pid = apply_request(Path(a.request), Path(a.config))
            print(f"lofi_procpick: {PROCEDURE_KEY} set to {pid} in {a.config}", file=sys.stderr)
            return 0
        return _cmd_menu(a)
    except (PickError, OSError) as e:
        print(f"lofi_procpick: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
