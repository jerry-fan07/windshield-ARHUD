"""Headless belt-Pi provisioning checks (build/lofi/provision/; item lofi-provision, critique c005 #8).

No hardware and no network: the locks and units are parsed, `systemd-analyze verify` runs on a stubbed copy when it
is installed, the scripts run only with --dry-run or --root (a staging tree under tmp_path), and the procedure picker
and shutdown hook run against temp files and a fake clock.
"""
from __future__ import annotations

import ast
import configparser
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

LOFI = Path(__file__).resolve().parents[1]
ARGLASSES = LOFI.parents[1]
PROV = LOFI / "provision"
UNITS_DIR = PROV / "systemd"
INSTALL = PROV / "install.sh"
UNINSTALL = PROV / "uninstall.sh"
SCRIPTS = (INSTALL, UNINSTALL)
LOCKS = (PROV / "requirements.lock", PROV / "gateway-requirements.lock")
for _p in (str(PROV), str(LOFI / "runtime"), str(ARGLASSES)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import lofi_procpick as PP  # noqa: E402
import lofi_shutdown as SD  # noqa: E402

LINUX = sys.platform.startswith("linux")
needs_bash = pytest.mark.skipif(not (LINUX and shutil.which("bash")), reason="needs bash and GNU coreutils (Linux)")

SHA_RE = re.compile(r"--hash=sha256:([0-9a-f]{64})")
PIN_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9.+!_-]+)$")
TEST_KEY = "test-key-0123456789abcdef"   # a fake key, never a real one
TEST_MODEL = "test-model"                # the fake model id every test uses


# ------------------------------------------------------------------ helpers

def _logical_lines(path: Path) -> list[str]:
    """Requirement lines with backslash continuations joined; comments and blank lines dropped."""
    out, cur = [], ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split(" #", 1)[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if line.endswith("\\"):
            cur += line[:-1] + " "
            continue
        cur += line
        if cur.strip():
            out.append(" ".join(cur.split()))
        cur = ""
    if cur.strip():
        out.append(" ".join(cur.split()))
    return out


def _todo_lines(path: Path) -> list[str]:
    return [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()
            if re.match(r"^\s*#\s*TODO\b", ln)]


def _pins(path: Path) -> dict[str, str]:
    pins = {}
    for line in _logical_lines(path):
        m = PIN_RE.match(line.split()[0])
        assert m, f"{path.name}: not a name==version pin: {line[:80]}"
        pins[_norm(m.group(1))] = m.group(2)
    return pins


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _in_names(path: Path) -> dict[str, str | None]:
    """Names (and == pins, if any) in a .in or .exclude file."""
    out = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:==\s*([^\s;]+))?", line)
        assert m, f"{path.name}: cannot read {raw!r}"
        out[_norm(m.group(1))] = m.group(2)
    return out


def _pins_env() -> dict[str, str]:
    env = {}
    for raw in (PROV / "pins.env").read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        assert re.fullmatch(r"[A-Z][A-Z0-9_]*=[^\s'\"]+", raw), f"pins.env: not a plain KEY=VALUE line: {raw!r}"
        k, v = raw.split("=", 1)
        env[k] = v
    return env


def _unit_files() -> list[Path]:
    return sorted(p for p in UNITS_DIR.iterdir() if p.suffix in (".service", ".path"))


def _unit_entries(path: Path) -> list[tuple[str, str, str]]:
    """(section, key, value) for every assignment, repeats kept (systemd allows repeated keys)."""
    sec, out = "", []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line[0] in "#;":
            continue
        if line.startswith("["):
            sec = line.strip("[]")
            continue
        assert "=" in line and not line.endswith("\\"), f"{path.name}: unexpected line {raw!r}"
        k, v = line.split("=", 1)
        out.append((sec, k.strip(), v.strip()))
    return out


def _unit(path: Path) -> dict[str, dict[str, list[str]]]:
    d: dict[str, dict[str, list[str]]] = {}
    for sec, k, v in _unit_entries(path):
        d.setdefault(sec, {}).setdefault(k, []).append(v)
    return d


def _bash_array(script: Path, name: str) -> list[str]:
    m = re.search(rf"^{name}=\((.*?)\)", script.read_text(encoding="utf-8"), re.S | re.M)
    assert m, f"{script.name}: no {name}=( ... )"
    return m.group(1).split()


def _run_sh(script: Path, *args: str, stdin: str | None = None, umask: str = "000") -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", f'umask {umask}; exec bash "$0" "$@"', str(script), *args],
                          input=stdin, capture_output=True, text=True, timeout=120, cwd=str(PROV))


def _procs() -> list[PP.ProcedureEntry]:
    return PP.procedures()


# ------------------------------------------------------------------ locks

@pytest.mark.parametrize("lock", LOCKS, ids=lambda p: p.name)
def test_every_lock_line_is_a_hashed_pin_or_a_counted_todo(lock, capsys):
    lines = _logical_lines(lock)
    todos = _todo_lines(lock)
    assert lines, f"{lock.name} is empty"
    seen = set()
    for line in lines:
        head = line.split()[0]
        assert not head.startswith(("-e", "--editable", "git+", "http:", "https:", "file:")), line[:80]
        assert "@" not in head, f"{lock.name}: direct reference {head}"
        m = PIN_RE.match(head)
        assert m, f"{lock.name}: not name==version: {line[:80]}"
        hashes = SHA_RE.findall(line)
        assert hashes, f"{lock.name}: {head} has no --hash=sha256"
        rest = SHA_RE.sub("", line[len(head):]).strip()
        assert not rest, f"{lock.name}: {head}: unexpected tokens {rest!r}"
        assert _norm(m.group(1)) not in seen, f"{lock.name}: {m.group(1)} pinned twice"
        seen.add(_norm(m.group(1)))
    with capsys.disabled():
        print(f"\n[lofi-provision] {lock.name}: {len(lines)} hashed pins, TODO {len(todos)}"
              + "".join(f"\n  {t}" for t in todos))


def test_runtime_lock_matches_its_inputs_and_the_apt_pins():
    pins = _pins(PROV / "requirements.lock")
    env = _pins_env()
    assert pins["numpy"] == env["APT_NUMPY_VERSION"], "numpy must stay at the Bookworm apt version (picamera2 ABI)"
    assert pins["pillow"] == env["APT_PILLOW_VERSION"]
    for name, ver in _in_names(PROV / "requirements.in").items():
        assert name in pins, f"requirements.in names {name}, the lock does not"
        if ver:
            assert pins[name] == ver, f"{name}: requirements.in pins {ver}, the lock {pins[name]}"
    for name in _in_names(PROV / "requirements.exclude"):
        assert name not in pins, f"{name} is excluded but locked"
    # A PyPI package named build would shadow the repository's build/ for `python -m build.lofi...`.
    assert "build" not in pins
    for needed in ("anthropic", "onnxruntime", "onnxocr", "opencv-python-headless", "zxing-cpp", "vosk", "pyyaml"):
        assert needed in pins, needed


def test_onnxocr_pin_is_the_one_bench_ppocr_reads_models_from():
    text = (ARGLASSES / "bench" / "ppocr.py").read_text(encoding="utf-8")
    versions = set(re.findall(r'"dist":\s*"onnxocr",\s*"dist_version":\s*"([^"]+)"', text))
    assert versions, "bench/ppocr.py MODELS no longer names an onnxocr dist_version"
    assert versions == {_pins(PROV / "requirements.lock")["onnxocr"]}


def test_gateway_lock_matches_the_gateway_inputs_and_leaves_mcp_out():
    pins = _pins(PROV / "gateway-requirements.lock")
    for name in _in_names(PROV / "gateway-requirements.in"):
        assert name in pins, name
    assert "fastmcp" not in pins and "mcp" not in pins, "MCP stays off (--no-mcp); its stack is not installed"


def test_pins_env_commits_and_the_vosk_record(capsys):
    env = _pins_env()
    for k in ("GATEWAY_COMMIT", "LIBLC3_COMMIT"):
        assert re.fullmatch(r"[0-9a-f]{40}", env[k]), k
    for k in ("GATEWAY_REPO", "LIBLC3_REPO", "VOSK_URL"):
        assert env[k].startswith("https://"), k
    assert env["GATEWAY_COMMIT"] in (LOFI / "README.md").read_text(encoding="utf-8"), \
        "the gateway pin must be the commit build/lofi/README.md was read at"
    assert env["OS_CODENAME"] == "bookworm" and env["PYTHON_MINOR"] == "3.11"
    recs = yaml.safe_load((ARGLASSES / "data" / "lofi-rev1-3.yaml").read_text(encoding="utf-8"))
    recs = recs["records"] if isinstance(recs, dict) else recs
    vosk = next(r for r in recs if r.get("id") == "vosk-model-small-en-us-0-15")
    assert vosk["specs"]["model"]["v"] == env["VOSK_MODEL"]
    assert env["VOSK_URL"] in vosk["specs"]["model"]["src"]
    assert env["VOSK_URL"].endswith(f"/{env['VOSK_MODEL']}.zip")
    todo = [k for k, v in env.items() if v == "TODO"]
    for k in todo:
        assert k.endswith("_SHA256"), f"{k}: only a hash may be TODO"
    assert env["VOSK_SHA256"] == "TODO" or re.fullmatch(r"[0-9a-f]{64}", env["VOSK_SHA256"])
    with capsys.disabled():
        print(f"\n[lofi-provision] pins.env TODO ({len(todo)}): " + ", ".join(
            f"{k} (fetch {env['VOSK_URL']} and hash it)" if k == "VOSK_SHA256" else k for k in todo))


# ------------------------------------------------------------------ systemd units

# Directives systemd 252 (Debian bookworm) documents, limited to the ones these units may use.
ALLOWED = {
    "Unit": {"Description", "Documentation", "Wants", "Requires", "After", "Before", "BindsTo", "PartOf",
             "StartLimitIntervalSec", "StartLimitBurst", "ConditionPathExists"},
    "Service": {"Type", "User", "Group", "SupplementaryGroups", "WorkingDirectory", "EnvironmentFile", "Environment",
                "ExecStart", "ExecStartPre", "ExecStartPost", "Restart", "RestartSec", "TimeoutStopSec",
                "TimeoutStartSec", "StateDirectory", "StateDirectoryMode", "RuntimeDirectory", "RuntimeDirectoryMode",
                "RuntimeDirectoryPreserve", "NoNewPrivileges", "PrivateTmp", "ProtectHome", "ProtectSystem",
                "UMask", "Nice"},
    "Path": {"PathExists", "PathChanged", "PathModified", "Unit", "MakeDirectory", "DirectoryMode"},
    "Install": {"WantedBy", "RequiredBy", "Also"},
}
REPEATABLE = {"Environment", "Wants", "After", "Before", "Documentation", "ExecStartPre", "ExecStartPost"}


def test_unit_set_matches_install_and_uninstall():
    files = {p.name for p in _unit_files()}
    assert files == set(_bash_array(INSTALL, "UNITS")) == set(_bash_array(UNINSTALL, "UNITS"))
    assert set(_bash_array(INSTALL, "APT_PACKAGES")) == set(_bash_array(UNINSTALL, "APT_PACKAGES"))
    order = _bash_array(UNINSTALL, "UNITS")
    assert order.index("arglasses-runtime.service") < order.index("arglasses-gateway.service"), \
        "uninstall stops the runtime before the gateway it talks to"


@pytest.mark.parametrize("unit", _unit_files(), ids=lambda p: p.name)
def test_unit_parses_and_uses_only_v252_directives(unit):
    cp = configparser.ConfigParser(strict=False, interpolation=None, delimiters=("=",), comment_prefixes=("#", ";"))
    cp.optionxform = str
    cp.read_string(unit.read_text(encoding="utf-8"), source=unit.name)
    kind = unit.suffix[1:].capitalize()
    assert set(cp.sections()) <= {"Unit", kind, "Install"} and {"Unit", kind} <= set(cp.sections()), unit.name
    counts: dict[tuple[str, str], int] = {}
    for sec, k, _ in _unit_entries(unit):
        assert k in ALLOWED.get(sec, set()), f"{unit.name}: [{sec}] {k}= is not in the systemd 252 allow-list"
        counts[(sec, k)] = counts.get((sec, k), 0) + 1
    dup = [f"[{s}] {k}" for (s, k), n in counts.items() if n > 1 and k not in REPEATABLE]
    assert not dup, f"{unit.name}: repeated keys {dup}"


def test_runtime_unit():
    u = _unit(UNITS_DIR / "arglasses-runtime.service")
    s = u["Service"]
    assert s["ExecStart"] == ["/opt/arglasses/venv/bin/python3 -m build.lofi.runtime.lofi_runtime --live "
                              "--config /etc/arglasses/live.yaml"]
    assert s["Restart"] == ["on-failure"]
    assert s["EnvironmentFile"] == ["/etc/arglasses/claude.env"]
    assert s["User"] == ["arglasses"] and s["WorkingDirectory"] == ["/opt/arglasses/app"]
    assert s["RuntimeDirectory"] == ["arglasses"] and s["RuntimeDirectoryMode"] == ["0700"]
    assert "PrivateDevices" not in s, "PrivateDevices= would hide the camera device nodes"
    assert set(s["SupplementaryGroups"][0].split()) == {"video", "input"}
    assert "arglasses-gateway.service" in " ".join(u["Unit"]["After"])
    assert u["Install"]["WantedBy"] == ["multi-user.target"]


def test_gateway_unit_is_loopback_only_without_mcp():
    s = _unit(UNITS_DIR / "arglasses-gateway.service")["Service"]
    cmd = s["ExecStart"][0].split()
    assert cmd[0] == "/opt/arglasses/gateway-venv/bin/python3" and cmd[1] == "gateway_server.py"
    assert cmd[cmd.index("--host") + 1] == "127.0.0.1"
    assert "--no-mcp" in cmd and "--no-gui" in cmd
    assert s["WorkingDirectory"] == ["/opt/arglasses/men-g2-ble-gateway"]
    assert s["Restart"] == ["on-failure"] and s["User"] == ["arglasses"]
    text = INSTALL.read_text(encoding="utf-8")
    assert 'GW="$OPT/men-g2-ble-gateway"' in text and 'GW_VENV="$OPT/gateway-venv"' in text


@pytest.mark.parametrize("name,module", [("poweroff", SD), ("procedure", PP)])
def test_path_units_watch_the_request_the_modules_write(name, module):
    path = _unit(UNITS_DIR / f"arglasses-{name}.path")["Path"]
    assert path["PathExists"] == [str(module.REQUEST_PATH)]
    assert (UNITS_DIR / path["Unit"][0]).is_file()
    svc = _unit(UNITS_DIR / path["Unit"][0])
    assert svc["Service"]["Type"] == ["oneshot"]
    assert "User" not in svc["Service"], "the request is applied by root"
    exec_start = svc["Service"]["ExecStart"][0]
    assert f"--request {module.REQUEST_PATH}" in exec_start
    assert exec_start.split()[1] == f"/opt/arglasses/app/build/lofi/provision/{Path(module.__file__).name}"
    assert module.REQUEST_PATH.parent == Path("/run/arglasses")      # RuntimeDirectory=arglasses
    post = svc["Service"]["ExecStartPost"][0]
    assert post.startswith("/usr/bin/systemctl --no-block ")
    if name == "procedure":
        assert f"--config {PP.CONFIG_PATH}" in exec_start
        assert post.endswith("try-restart arglasses-runtime.service")
    else:
        assert exec_start.split()[2] == "consume" and post.endswith(" poweroff")


@pytest.mark.skipif(not shutil.which("systemd-analyze"), reason="systemd-analyze is not installed")
def test_systemd_analyze_verify_on_a_stubbed_copy(tmp_path):
    true = shutil.which("true") or "/bin/true"
    for unit in _unit_files():
        lines = []
        for raw in unit.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(Exec\w+)=(\S+)(.*)$", raw)
            lines.append(f"{m.group(1)}={true}{m.group(3)}" if m else raw)
        (tmp_path / unit.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    files = [str(tmp_path / u.name) for u in _unit_files()]
    r = subprocess.run(["systemd-analyze", "verify", "--man=no", *files], capture_output=True, text=True,
                       timeout=120, cwd=str(tmp_path), env={**os.environ, "SYSTEMD_LOG_COLOR": "0"})
    # verify exits 0 on an unknown key or a bad value and only logs it, so every log line about these units fails.
    ours = [ln for ln in (r.stderr + r.stdout).splitlines() if str(tmp_path) in ln or "arglasses-" in ln]
    assert r.returncode == 0 and not ours, f"rc={r.returncode}\n" + "\n".join(ours or [r.stderr])


# ------------------------------------------------------------------ scripts

@needs_bash
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_script_syntax_and_strict_mode(script):
    r = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    text = script.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env bash\n") and "\nset -euo pipefail\n" in text
    assert os.access(script, os.X_OK), f"{script.name} is not executable"


@pytest.mark.skipif(not shutil.which("shellcheck"), reason="shellcheck is not installed")
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_shellcheck(script):
    r = subprocess.run(["shellcheck", "-x", str(script)], capture_output=True, text=True, timeout=60,
                       cwd=str(PROV))
    assert r.returncode == 0, r.stdout + r.stderr


def test_install_pip_flags_hash_check_everything():
    text = INSTALL.read_text(encoding="utf-8")
    flags = _bash_array(INSTALL, "PIP_FLAGS")
    for f in ("--require-hashes", "--no-deps", "--only-binary", ":all:", "https://pypi.org/simple"):
        assert f in flags, f
    assert "PIP_CONFIG_FILE=/dev/null" in text
    assert 'python3 -m venv --system-site-packages "$VENV"' in text
    assert '-r "$here/requirements.lock"' in text and '-r "$here/gateway-requirements.lock"' in text
    assert "pip install --upgrade" not in text and "pip3 install" not in text


@needs_bash
def test_key_file_is_created_0600_and_set_in_place(tmp_path):
    root = tmp_path / "root"
    r = _run_sh(INSTALL, "--root", str(root), "--stage", "config", "--stage", "units")
    assert r.returncode == 0, r.stderr
    key = root / "etc" / "arglasses" / "claude.env"
    assert stat.S_IMODE(key.stat().st_mode) == 0o600, "umask 000 must not widen the key file"
    body = key.read_text(encoding="utf-8")
    assert "#ANTHROPIC_API_KEY=" in body and "#ARGLASSES_CLAUDE_MODEL=" in body
    assert "<set to a current Claude model id>" in body
    for u in _unit_files():
        assert (root / "etc" / "systemd" / "system" / u.name).read_bytes() == u.read_bytes()
    pick = root / "usr" / "local" / "bin" / "arglasses-pick"
    assert stat.S_IMODE(pick.stat().st_mode) == 0o755 and "lofi_procpick.py" in pick.read_text(encoding="utf-8")

    r = _run_sh(INSTALL, "--root", str(root), "--set-model", TEST_MODEL)
    assert r.returncode == 0, r.stderr
    r = _run_sh(INSTALL, "--root", str(root), "--set-key", stdin=TEST_KEY + "\n")
    assert r.returncode == 0, r.stderr
    assert TEST_KEY not in r.stdout + r.stderr, "the key must never be echoed"
    lines = key.read_text(encoding="utf-8").splitlines()
    assert f"ANTHROPIC_API_KEY={TEST_KEY}" in lines and f"ARGLASSES_CLAUDE_MODEL={TEST_MODEL}" in lines
    assert sum(ln.startswith(("ANTHROPIC_API_KEY=", "#ANTHROPIC_API_KEY=")) for ln in lines) == 1
    assert stat.S_IMODE(key.stat().st_mode) == 0o600
    assert not list(key.parent.glob(".claude.env.*")), "temp files left behind"

    before = key.read_bytes()
    r = _run_sh(INSTALL, "--root", str(root), "--stage", "config")       # a rerun keeps the key
    assert r.returncode == 0, r.stderr
    assert key.read_bytes() == before
    for bad in ("short", "has space in it", "x" * 513):
        r = _run_sh(INSTALL, "--root", str(root), "--set-key", stdin=bad + "\n")
        assert r.returncode != 0 and key.read_bytes() == before, bad
    r = _run_sh(INSTALL, "--root", str(root), "--set-model", "bad id\nX=1")
    assert r.returncode != 0 and key.read_bytes() == before


@needs_bash
def test_staging_refuses_stages_that_touch_the_real_system(tmp_path):
    for stage in ("apt", "user", "venv", "gateway", "enable"):
        r = _run_sh(INSTALL, "--root", str(tmp_path / "r"), "--stage", stage)
        assert r.returncode != 0 and "changes the real system" in r.stderr, stage
    r = _run_sh(INSTALL, "--root", "/", "--stage", "config")
    assert r.returncode != 0
    r = _run_sh(INSTALL, "--stage", "nosuch", "--dry-run")
    assert r.returncode != 0


@needs_bash
def test_install_dry_run_prints_and_changes_nothing(tmp_path):
    r = _run_sh(INSTALL, "--dry-run")
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "--require-hashes" in out and "--system-site-packages" in out
    env = _pins_env()
    assert f"checkout --quiet --detach {env['GATEWAY_COMMIT']}" in out
    assert "systemctl enable --now arglasses-gateway.service arglasses-poweroff.path arglasses-procedure.path" in out
    assert "+ write /etc/arglasses/claude.env (mode 0600)" in out
    r = _run_sh(INSTALL, "--dry-run", "--set-key", stdin="")
    assert r.returncode == 0 and "set ANTHROPIC_API_KEY" in r.stdout


@needs_bash
def test_uninstall_keeps_the_key_unless_purged(tmp_path):
    root = tmp_path / "root"
    assert _run_sh(INSTALL, "--root", str(root), "--stage", "config", "--stage", "units").returncode == 0
    (root / "var" / "lib" / "arglasses" / "sessions").mkdir(parents=True)
    r = _run_sh(UNINSTALL, "--root", str(root))
    assert r.returncode == 0, r.stderr
    assert not list((root / "etc" / "systemd" / "system").glob("arglasses-*"))
    assert not (root / "usr" / "local" / "bin" / "arglasses-pick").exists()
    assert (root / "etc" / "arglasses" / "claude.env").exists() and (root / "var" / "lib" / "arglasses").exists()
    r = _run_sh(UNINSTALL, "--root", str(root), "--purge")
    assert r.returncode == 0, r.stderr
    assert not (root / "etc" / "arglasses").exists() and not (root / "var" / "lib" / "arglasses").exists()
    r = _run_sh(UNINSTALL, "--dry-run", "--purge")
    assert r.returncode == 0, r.stderr
    assert "systemctl disable --now arglasses-runtime.service" in r.stdout
    assert "apt-get" not in r.stdout, "uninstall never removes apt packages"


# ------------------------------------------------------------------ procedure picker

CONFIG = """# live config (test copy)
design: lofi
procedure: "AM-1"   # picked on the bench
cloud:
  model: "<set to a current Claude model id>"
  procedure_note: "not the top-level key"
egress_enabled: false
"""


def test_procedure_list_is_the_loadable_set():
    ids = [e.id for e in _procs()]
    assert len(ids) == len(set(ids)) and ids
    assert "WL-2" in ids                       # build/lofi/live/config.py's default
    for e in _procs():
        assert PP.ID_RE.fullmatch(e.id) and (ARGLASSES / e.file).exists(), e


def test_edit_keeps_every_other_line():
    known = [e.id for e in _procs()]
    out = PP.edit_text(CONFIG, "WL-2")
    assert out.splitlines()[2] == 'procedure: "WL-2"   # picked on the bench'
    assert [ln for i, ln in enumerate(out.splitlines()) if i != 2] == \
        [ln for i, ln in enumerate(CONFIG.splitlines()) if i != 2]
    doc = yaml.safe_load(out)
    assert doc["procedure"] == "WL-2" and doc["cloud"]["procedure_note"] == "not the top-level key"
    added = PP.edit_text("design: lofi", "WL-2")
    assert yaml.safe_load(added) == {"design": "lofi", "procedure": "WL-2"}
    with pytest.raises(PP.PickError):
        PP.edit_text(CONFIG + 'procedure: "AM-2"\n', "WL-2")
    with pytest.raises(PP.PickError):
        PP.edit_text("procedure:\n  - AM-1\n", "WL-2")
    for bad in ("NOPE-9", "WL-2\nprocedure: x", "../etc", '"WL-2"', "", "WL 2"):
        with pytest.raises(PP.PickError):
            PP.check_id(bad, known)


def test_set_procedure_cli_keeps_mode(tmp_path):
    cfg = tmp_path / "live.yaml"
    cfg.write_text(CONFIG, encoding="utf-8")
    cfg.chmod(0o640)
    r = subprocess.run([sys.executable, str(PROV / "lofi_procpick.py"), "set", "WL-2", "--config", str(cfg)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert PP.read_procedure(cfg) == "WL-2" and stat.S_IMODE(cfg.stat().st_mode) == 0o640
    r = subprocess.run([sys.executable, str(PROV / "lofi_procpick.py"), "set", "NOPE-9", "--config", str(cfg)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and PP.read_procedure(cfg) == "WL-2"
    assert not [p for p in tmp_path.iterdir() if p.name.startswith(".")], "temp files left behind"


def test_request_round_trip_and_refusals(tmp_path):
    known = [e.id for e in _procs()]
    cfg = tmp_path / "live.yaml"
    cfg.write_text(CONFIG, encoding="utf-8")
    req = tmp_path / "procedure-request"
    PP.write_request("WL-2", req, known)
    assert stat.S_IMODE(req.stat().st_mode) == 0o600
    assert PP.apply_request(req, cfg, known) == "WL-2" and not req.exists()
    assert PP.read_procedure(cfg) == "WL-2"
    with pytest.raises(PP.PickError):
        PP.write_request("NOPE-9", req, known)
    # Hand-made requests: unknown id, oversize, a symlink, a directory. None changes the config; all are removed.
    for make in (lambda: req.write_text("NOPE-9\n"), lambda: req.write_text("A" * 500),
                 lambda: req.symlink_to(cfg), lambda: req.mkdir()):
        make()
        with pytest.raises(PP.PickError):
            PP.apply_request(req, cfg, known)
        assert not req.exists() and not req.is_symlink() and PP.read_procedure(cfg) == "WL-2"
    with pytest.raises(PP.PickError):
        PP.apply_request(req, cfg, known)          # no request at all


def _limits_ok(screen: str):
    from assistant.guard import check
    from lofi_cue_render import CHARS_PER_LINE, MAX_LINES
    lines = screen.split("\n")
    assert len(lines) <= MAX_LINES and all(len(ln) <= CHARS_PER_LINE for ln in lines), screen
    assert not check(screen), (screen, check(screen))


def test_procedure_menu_gestures_voice_and_timeout():
    t = {"now": 0.0}
    entries = _procs()
    ids = [e.id for e in entries]
    menu = PP.ProcedureMenu(entries, clock=lambda: t["now"], current="WL-2")
    _limits_ok(menu.screen())
    assert f"> WL-2" in menu.screen()
    assert menu.on_touch({"kind": "glasses.touch", "data": {"gesture": "swipe_down", "source": "http"}}).ignored
    r = menu.on_touch({"data": {"gesture": "swipe_down", "source": 0}})
    _limits_ok(r.screen)
    nxt = ids[(ids.index("WL-2") + 1) % len(ids)]
    assert f"> {nxt}" in r.screen
    menu.on_touch({"gesture": "swipe_up", "source": 0})
    r = menu.on_voice("confirm")
    assert r.picked == "WL-2" and not menu.active
    _limits_ok(r.screen)
    assert menu.on_touch({"gesture": "single_tap"}).ignored == "menu closed"

    menu = PP.ProcedureMenu(entries, clock=lambda: t["now"])
    for _ in range(len(ids)):                   # wraps around
        menu.on_voice("next")
    assert menu.cursor == 0
    r = menu.on_touch({"gesture": "double_tap", "source": 0})
    assert r.cancelled and r.picked is None
    _limits_ok(r.screen)

    menu = PP.ProcedureMenu(entries, clock=lambda: t["now"])
    t["now"] = PP.MENU_TIMEOUT_S + 1
    r = menu.on_touch({"gesture": "single_tap", "source": 0})
    assert r.cancelled and r.picked is None, "a tap after the timeout must not pick"


def test_procedure_menu_cli_writes_a_request(tmp_path):
    ev = tmp_path / "ev.jsonl"
    ev.write_text('{"t": 1, "gesture": "swipe_down", "source": 0}\n{"t": 2, "gesture": "single_tap", "source": 0}\n',
                  encoding="utf-8")
    req = tmp_path / "procedure-request"
    r = subprocess.run([sys.executable, str(PROV / "lofi_procpick.py"), "menu", "--events", str(ev),
                        "--request", str(req)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert req.read_text(encoding="ascii").strip() == _procs()[1].id


# ------------------------------------------------------------------ safe shutdown

def _hook(tmp_path, t):
    written = []
    hook = SD.ShutdownHook(clock=lambda: t["now"], request_path=tmp_path / "poweroff-request",
                           writer=lambda p: written.append(p) or SD.request_poweroff(p))
    return hook, written


def _touch(hook, t, at, gesture, source=0):
    t["now"] = at
    return hook.on_touch({"kind": "glasses.touch", "data": {"gesture": gesture, "source": source}})


def test_shutdown_hook_confirm_flow(tmp_path):
    t = {"now": 0.0}
    hook, written = _hook(tmp_path, t)
    assert _touch(hook, t, 0.0, "swipe_down").screen is None
    r = _touch(hook, t, 1.0, "swipe_down")
    assert r.screen == SD.SCREEN_CONFIRM and hook.state == "confirm" and not written
    r = _touch(hook, t, 3.0, "single_tap")
    assert r.requested and r.screen == SD.SCREEN_REQUESTED and hook.state == "idle"
    assert written == [tmp_path / "poweroff-request"] and SD.consume(written[0]) and not written[0].exists()
    for s in (SD.SCREEN_CONFIRM, SD.SCREEN_REQUESTED, SD.SCREEN_CANCELLED, SD.SCREEN_FAILED):
        _limits_ok(s)


def test_shutdown_hook_never_fires_by_accident(tmp_path):
    t = {"now": 0.0}
    hook, written = _hook(tmp_path, t)
    _touch(hook, t, 0.0, "swipe_down")
    assert _touch(hook, t, SD.ARM_WINDOW_S + 0.5, "swipe_down").screen is None, "swipes too far apart arm nothing"
    assert _touch(hook, t, 10.0, "single_tap").screen is None, "a tap alone does nothing"
    # http-injected gestures never arm or confirm
    _touch(hook, t, 20.0, "swipe_down", "http")
    assert _touch(hook, t, 20.5, "swipe_down", "http").ignored and hook.state == "idle"
    # double tap cancels
    _touch(hook, t, 30.0, "swipe_down")
    _touch(hook, t, 30.5, "swipe_down")
    assert _touch(hook, t, 31.0, "double_tap").cancelled
    # an injected tap on the confirm screen does not confirm
    _touch(hook, t, 40.0, "swipe_down")
    _touch(hook, t, 40.5, "swipe_down")
    assert _touch(hook, t, 41.0, "single_tap", "http").ignored and hook.state == "confirm"
    # the timeout cancels, and a tap after it does not power off
    t["now"] = 40.5 + SD.CONFIRM_TIMEOUT_S + 0.1
    assert hook.tick().cancelled and hook.state == "idle"
    assert _touch(hook, t, t["now"] + 0.1, "single_tap").screen is None
    _touch(hook, t, 80.0, "swipe_down")
    _touch(hook, t, 80.5, "swipe_down")
    assert _touch(hook, t, 80.5 + SD.CONFIRM_TIMEOUT_S + 1, "single_tap").cancelled
    assert not written


def test_shutdown_hook_long_press_and_write_failure(tmp_path):
    t = {"now": 0.0}

    def broken(_p):
        raise PermissionError("read-only")

    hook = SD.ShutdownHook(clock=lambda: t["now"], request_path=tmp_path / "x", writer=broken)
    assert _touch(hook, t, 0.0, "long_press").screen == SD.SCREEN_CONFIRM
    r = _touch(hook, t, 1.0, "single_tap")
    assert r.screen == SD.SCREEN_FAILED and not r.requested


def test_consume_accepts_only_the_exact_token(tmp_path):
    req = tmp_path / "poweroff-request"
    target = tmp_path / "victim"
    target.write_text(SD.TOKEN + "\n")
    cases = [(lambda: req.write_text("poweroff\n"), True), (lambda: req.write_text("reboot\n"), False),
             (lambda: req.write_text("poweroff" * 20), False), (lambda: req.symlink_to(target), False),
             (lambda: os.mkfifo(req), False), (lambda: req.mkdir(), False)]
    for make, ok in cases:
        make()
        assert SD.consume(req) is ok
        assert not req.exists() and not req.is_symlink()
    assert target.read_text() == SD.TOKEN + "\n", "a symlinked request must not touch its target"
    assert SD.consume(req) is False
    r = subprocess.run([sys.executable, str(PROV / "lofi_shutdown.py"), "consume", "--request", str(req)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 1
    SD.request_poweroff(req)
    assert stat.S_IMODE(req.stat().st_mode) == 0o600
    r = subprocess.run([sys.executable, str(PROV / "lofi_shutdown.py"), "consume", "--request", str(req)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and not req.exists()


def test_shutdown_menu_cli_simulates_without_writing(tmp_path):
    ev = "\n".join(['{"t": 0, "gesture": "swipe_down", "source": 0}', '{"t": 1, "gesture": "swipe_down", "source": 0}',
                    '{"t": 2, "gesture": "single_tap", "source": 0}']) + "\n"
    r = subprocess.run([sys.executable, str(PROV / "lofi_shutdown.py"), "menu"], input=ev, capture_output=True,
                       text=True, timeout=60, cwd=str(tmp_path))
    assert r.returncode == 0, r.stderr
    assert '"requested": true' in r.stdout.splitlines()[-1]
    assert not list(tmp_path.iterdir())


# ------------------------------------------------------------------ repository rules

NET_MODULES = {"socket", "ssl", "urllib", "http", "requests", "aiohttp", "websockets", "websocket", "httpx",
               "anthropic", "asyncio"}


def test_provision_modules_import_no_network_library():
    for py in sorted(PROV.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            for n in names:
                assert n.split(".")[0] not in NET_MODULES, f"{py.name} imports {n} (P34(a)(4))"


# Built from pieces so that this file does not match its own pattern.
MODEL_ID_RE = re.compile("cl" + r"aude-(?:\d|opus|sonnet|haiku|instant|fable)", re.I)
KEY_RE = re.compile("sk" + "-ant" + r"-\w")


def test_no_model_id_or_key_in_the_owned_files():
    files = [p for p in PROV.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    files += [Path(__file__), LOFI / "wiring" / "README.md"]
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        assert not MODEL_ID_RE.search(text), f"{f.relative_to(ARGLASSES)} names a Claude model id"
        assert not KEY_RE.search(text), f"{f.relative_to(ARGLASSES)} holds what looks like an API key"


def test_live_example_config_keeps_egress_off_if_present():
    ex = LOFI / "live" / "config.example.yaml"
    if not ex.exists():
        pytest.skip("build/lofi/live/config.example.yaml has not landed (lofi-live-loop)")
    doc = yaml.safe_load(ex.read_text(encoding="utf-8")) or {}
    assert doc.get("egress_enabled", False) is False, "install.sh copies this file to /etc/arglasses/live.yaml"
    if "procedure" in doc:
        assert doc["procedure"] in [e.id for e in _procs()]


def test_wiring_notes_say_the_rx_feed_waits_for_m17():
    text = (LOFI / "wiring" / "README.md").read_text(encoding="utf-8")
    notes = text.split("## Notes", 1)[1]
    assert "Rx feed" in notes and "M17" in notes and "U6248" in notes
