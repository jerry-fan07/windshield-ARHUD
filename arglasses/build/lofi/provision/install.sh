#!/usr/bin/env bash
# install.sh: headless set-up of the LoFi belt Pi 5 (build/lofi/provision; item lofi-provision, critique c005 #8).
#
#   sudo bash build/lofi/provision/install.sh                  # every stage, on the Pi (Raspberry Pi OS Lite, Bookworm)
#   sudo bash build/lofi/provision/install.sh --set-key        # store the Anthropic API key (read from stdin, no echo)
#   sudo bash build/lofi/provision/install.sh --set-model ID   # store the Claude model id the runtime uses
#   bash build/lofi/provision/install.sh --dry-run             # print every command; change nothing (any host)
#   bash build/lofi/provision/install.sh --root DIR --stage config   # write files under DIR only (tests)
#
# Stages, in order (pick some with repeated --stage NAME):
#   preflight  Bookworm, aarch64, Python 3.11, a Pi 5 (warning only)
#   apt        git, gcc, python3-venv, python3-picamera2 and the Debian Python packages the locks pin to
#   user       the system user arglasses, added to the groups video and input
#   app        copy of this arglasses/ tree to /opt/arglasses/app (the runtime's WorkingDirectory)
#   venv       /opt/arglasses/venv (--system-site-packages, for apt picamera2) from requirements.lock
#   gateway    men-g2-ble-gateway at GATEWAY_COMMIT, its liblc3 submodule at LIBLC3_COMMIT, and its own isolated
#              venv from gateway-requirements.lock
#   liblc3     build liblc3.so with the gateway README's Linux command
#   vosk       the Vosk model, only if its sha256 is known (pins.env VOSK_SHA256 or --vosk-sha256)
#   config     /etc/arglasses (root, 0755), claude.env (root:root 0600) and live.yaml
#   units      systemd units to /etc/systemd/system and the arglasses-pick wrapper to /usr/local/bin
#   enable     enable the gateway and the two path units; the runtime only once --live exists and live.yaml does
#
# pip is run with PIP_CONFIG_FILE=/dev/null and --index-url https://pypi.org/simple, so no /etc/pip.conf (piwheels)
# is read, and with --require-hashes --no-deps --only-binary :all:, so every file it installs matches a sha256 in a
# lock. Packages apt already provides at the pinned version (numpy 1.24.2, Pillow 9.4.0) are left as they are.
# Nothing here writes into the repository. Every number and pin has its source in pins.env, the lock inputs
# (*.in, requirements.exclude) and README.md.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
app_src="$(cd "$here/../../.." && pwd)"          # the arglasses/ directory this script belongs to
# shellcheck source=pins.env
source "$here/pins.env"

ALL_STAGES=(preflight apt user app venv gateway liblc3 vosk config units enable)
STAGING_STAGES=(app config units)                 # the only stages allowed with --root
UNITS=(arglasses-gateway.service arglasses-runtime.service arglasses-poweroff.service arglasses-poweroff.path
       arglasses-procedure.service arglasses-procedure.path)
APT_PACKAGES=(git gcc libc6-dev ca-certificates curl bluez python3-venv python3-picamera2 python3-numpy python3-pil
              python3-yaml python3-srt)
SVC_USER=arglasses
SVC_GROUPS=(video input)
PIP_FLAGS=(--index-url https://pypi.org/simple --require-hashes --no-deps --only-binary :all:)
# onnxocr is installed for its model files only (requirements.exclude); these missing dependencies are expected.
PIP_CHECK_ALLOW='^onnxocr [^ ]+ requires (loguru|colorlog|omegaconf),'

ROOT=""
DRY_RUN=0
SET_KEY=0
SET_MODEL=""
VOSK_SHA="$VOSK_SHA256"
STAGES=()

log() { printf 'install.sh: %s\n' "$*" >&2; }
warn() { printf 'install.sh: WARNING: %s\n' "$*" >&2; }
die() { printf 'install.sh: ERROR: %s\n' "$*" >&2; exit 1; }
usage() { sed -n '2,/^set -euo pipefail/p' "$0" | sed '$d; s/^# \{0,1\}//'; }

while (($# > 0)); do
  case "$1" in
    --root) [[ $# -ge 2 ]] || die "--root needs a directory"; ROOT="$(realpath -m -- "$2")"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --stage) [[ $# -ge 2 ]] || die "--stage needs a name"; STAGES+=("$2"); shift 2 ;;
    --set-key) SET_KEY=1; shift ;;
    --set-model) [[ $# -ge 2 ]] || die "--set-model needs an id"; SET_MODEL="$2"; shift 2 ;;
    --vosk-sha256) [[ $# -ge 2 ]] || die "--vosk-sha256 needs a hash"; VOSK_SHA="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown argument: $1 (see --help)" ;;
  esac
done

ETC="$ROOT/etc/arglasses"
KEYFILE="$ETC/claude.env"
LIVE_CFG="$ETC/live.yaml"
LIVE_EXAMPLE="$app_src/build/lofi/live/config.example.yaml"
OPT="$ROOT/opt/arglasses"
APP="$OPT/app"
VENV="$OPT/venv"
GW="$OPT/men-g2-ble-gateway"
GW_VENV="$OPT/gateway-venv"
MODELS="$OPT/models"
UNIT_DIR="$ROOT/etc/systemd/system"
BIN_DIR="$ROOT/usr/local/bin"

staging() { [[ -n "$ROOT" ]]; }
dry() { [[ "$DRY_RUN" -eq 1 ]]; }
is_root() { [[ "$(id -u)" -eq 0 ]]; }
in_list() { local x="$1"; shift; local y; for y in "$@"; do [[ "$x" == "$y" ]] && return 0; done; return 1; }

# Run a command, or print it under --dry-run.
run() {
  if dry; then printf '+'; printf ' %q' "$@"; printf '\n'; else "$@"; fi
}

# Write stdin to a file with a mode (printed, not written, under --dry-run).
write_file() {
  local path="$1" mode="$2"
  if dry; then cat >/dev/null; printf '+ write %q (mode %s)\n' "$path" "$mode"; return 0; fi
  install -m "$mode" /dev/null "$path"
  cat >>"$path"
}

pip_env() { env PIP_CONFIG_FILE=/dev/null PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INPUT=1 "$@"; }

apt_version() { dpkg-query -W -f='${Version}' "$1" 2>/dev/null || true; }

# ---------------------------------------------------------------- stages

stage_preflight() {
  local codename arch pyminor problems=0
  codename="$(sed -n 's/^VERSION_CODENAME=//p' /etc/os-release 2>/dev/null | tr -d '"' || true)"
  arch="$(uname -m)"
  pyminor="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo none)"
  if [[ "$codename" != "$OS_CODENAME" ]]; then
    warn "OS release is '${codename:-unknown}', the locks are built for $OS_CODENAME"; problems=1
  fi
  if [[ "$arch" != aarch64 ]]; then warn "machine is $arch, the locks are built for aarch64"; problems=1; fi
  if [[ "$pyminor" != "$PYTHON_MINOR" ]]; then
    warn "python3 is $pyminor, the locks are built for CPython $PYTHON_MINOR"; problems=1
  fi
  if ! grep -q 'raspberrypi,5-model-b' /proc/device-tree/compatible 2>/dev/null; then
    warn "not a Raspberry Pi 5 (/proc/device-tree/compatible); continuing"
  fi
  if [[ "$problems" -ne 0 ]]; then
    if dry; then warn "a real run would stop here (preflight)"; else die "preflight failed; see the warnings"; fi
  fi
}

stage_apt() {
  run apt-get update
  run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${APT_PACKAGES[@]}"
  dry && return 0
  local v
  v="$(apt_version python3-numpy)"
  [[ "$v" == "1:${APT_NUMPY_VERSION}"* ]] || die "python3-numpy is '$v', requirements.lock pins numpy==${APT_NUMPY_VERSION}"
  v="$(apt_version python3-pil)"
  [[ "$v" == "${APT_PILLOW_VERSION}"* ]] || die "python3-pil is '$v', requirements.lock pins pillow==${APT_PILLOW_VERSION}"
  v="$(apt_version python3-srt)"
  [[ "$v" == "${APT_SRT_VERSION}"* ]] || die "python3-srt is '$v', expected ${APT_SRT_VERSION} (vosk imports srt)"
}

stage_user() {
  if ! getent passwd "$SVC_USER" >/dev/null 2>&1; then
    run useradd --system --user-group --home-dir /var/lib/arglasses --no-create-home --shell /usr/sbin/nologin \
      "$SVC_USER"
  fi
  local g
  for g in "${SVC_GROUPS[@]}"; do
    if ! getent group "$g" >/dev/null 2>&1; then
      # SupplementaryGroups= naming a missing group makes the unit fail at exec with status 216/GROUP.
      if dry; then warn "group $g does not exist on this host"; continue; fi
      die "group $g does not exist; arglasses-runtime.service names it in SupplementaryGroups="
    fi
    run usermod -aG "$g" "$SVC_USER"
  done
}

stage_app() {
  run install -d -m 0755 "$OPT"
  run rm -rf -- "${APP:?}"
  run install -d -m 0755 "$APP"
  if dry; then
    printf '+ tar -C %q --exclude=__pycache__ --exclude=.pytest_cache -cf - . | tar -C %q --no-same-owner -xf -\n' \
      "$app_src" "$APP"
  else
    tar -C "$app_src" --exclude=__pycache__ --exclude=.pytest_cache --exclude='*.pyc' -cf - . \
      | tar -C "$APP" --no-same-owner -xf -
  fi
  if dry; then printf '+ write %q (source tree, commit, uncommitted path count)\n' "$APP/PROVENANCE.txt"; return 0; fi
  local commit dirty
  commit="$(git -C "$app_src" rev-parse HEAD 2>/dev/null || echo 'not a git checkout')"
  # --no-optional-locks: read only; never take the source checkout's index lock.
  dirty="$(git -C "$app_src" --no-optional-locks status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
  printf 'source %s\ncommit %s\nuncommitted_paths %s\ncopied_utc %s\n' "$app_src" "$commit" "$dirty" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" | write_file "$APP/PROVENANCE.txt" 0644
}

pip_check() {
  local py="$1" out bad
  out="$("$py" -m pip check 2>&1 || true)"
  bad="$(printf '%s\n' "$out" | grep -v -E "$PIP_CHECK_ALLOW" | grep -v -E '^No broken requirements found\.$|^$' || true)"
  [[ -z "$bad" ]] || die "pip check in $py: $bad"
}

stage_venv() {
  run python3 -m venv --system-site-packages "$VENV"
  run pip_env "$VENV/bin/python3" -m pip install "${PIP_FLAGS[@]}" -r "$here/requirements.lock"
  dry && return 0
  pip_check "$VENV/bin/python3"
  "$VENV/bin/python3" -c 'import numpy, sys; sys.exit(0 if numpy.__file__.startswith("/usr/lib/python3/") else 1)' \
    || die "the venv's numpy is not the apt copy picamera2 was built against"
  "$VENV/bin/python3" -c 'import numpy, cv2, onnxruntime, shapely, pyclipper, zxingcpp, yaml, anthropic, vosk, picamera2' \
    || die "an import failed in $VENV (see the traceback above)"
}

stage_gateway() {
  if [[ ! -d "$GW/.git" ]]; then run git clone --quiet --no-checkout "$GATEWAY_REPO" "$GW"; fi
  run git -C "$GW" checkout --quiet --detach "$GATEWAY_COMMIT"
  run git -C "$GW" submodule update --quiet --init --checkout liblc3
  run python3 -m venv "$GW_VENV"
  run pip_env "$GW_VENV/bin/python3" -m pip install "${PIP_FLAGS[@]}" -r "$here/gateway-requirements.lock"
  dry && return 0
  [[ "$(git -C "$GW" rev-parse HEAD)" == "$GATEWAY_COMMIT" ]] || die "gateway is not at $GATEWAY_COMMIT"
  [[ "$(git -C "$GW" config -f .gitmodules submodule.liblc3.url)" == "$LIBLC3_REPO" ]] \
    || die "the gateway's liblc3 submodule URL is not $LIBLC3_REPO"
  [[ "$(git -C "$GW/liblc3" rev-parse HEAD)" == "$LIBLC3_COMMIT" ]] || die "liblc3 is not at $LIBLC3_COMMIT"
  pip_check "$GW_VENV/bin/python3"
  "$GW_VENV/bin/python3" -c 'import aiohttp, bleak, PIL, yaml' || die "an import failed in $GW_VENV"
}

stage_liblc3() {
  # men-g2-ble-gateway README.md (ea00f2b), "LC3 codec setup", Linux.
  run gcc -O3 -std=c11 -shared -fPIC -I"$GW/liblc3/include" "$GW"/liblc3/src/*.c -o "$GW/liblc3/liblc3.so" -lm
}

stage_vosk() {
  if [[ "$VOSK_SHA" == TODO ]]; then
    warn "Vosk model NOT installed: its sha256 is TODO in pins.env. Download $VOSK_URL on a trusted machine,"
    warn "check it, then rerun: sudo bash $0 --stage vosk --vosk-sha256 <hex>"
    return 0
  fi
  [[ "$VOSK_SHA" =~ ^[0-9a-f]{64}$ ]] || die "--vosk-sha256 must be 64 lowercase hex digits"
  local tmp="$OPT/.vosk-download"
  run install -d -m 0700 "$tmp"
  run curl -fsSL --proto '=https' --tlsv1.2 -o "$tmp/model.zip" "$VOSK_URL"
  if ! dry; then
    printf '%s  %s\n' "$VOSK_SHA" "$tmp/model.zip" | sha256sum -c --quiet - || die "Vosk model sha256 mismatch"
  fi
  run install -d -m 0755 "$MODELS"
  run python3 -m zipfile -e "$tmp/model.zip" "$MODELS/"
  run rm -rf -- "${tmp:?}"
  dry || [[ -d "$MODELS/$VOSK_MODEL" ]] || die "the zip did not unpack to $MODELS/$VOSK_MODEL"
}

keyfile_init() {
  if [[ ! -e "$KEYFILE" ]]; then
    write_file "$KEYFILE" 0600 <<'EOF'
# /etc/arglasses/claude.env: secrets for arglasses-runtime.service (EnvironmentFile=). root:root, mode 0600.
# PID 1 reads this file as root before it starts the service; the service user cannot read it.
# Set the values with install.sh, never by pasting a key on a command line or into a chat:
#   sudo bash build/lofi/provision/install.sh --set-key         (reads the key from stdin, no echo)
#   sudo bash build/lofi/provision/install.sh --set-model ID    (ID: <set to a current Claude model id>)
# Both stay commented out (absent) until set; with either absent the live loop's cloud checks report off.
#ANTHROPIC_API_KEY=
#ARGLASSES_CLAUDE_MODEL=
EOF
  fi
  run chmod 0600 "$KEYFILE"
  if is_root; then run chown root:root "$KEYFILE"; fi
  if ! dry; then
    [[ "$(stat -c %a "$KEYFILE")" == 600 ]] || die "$KEYFILE is not mode 0600"
  fi
}

keyfile_set() {
  local var="$1" value="$2" tmp
  dry && { printf '+ set %s in %q (mode 0600)\n' "$var" "$KEYFILE"; return 0; }
  [[ -d "$ETC" ]] || install -d -m 0755 "$ETC"
  keyfile_init
  tmp="$(mktemp "$ETC/.claude.env.XXXXXX")"      # mktemp creates the file with mode 0600
  grep -v -E "^#?${var}=" "$KEYFILE" >"$tmp" || true
  printf '%s=%s\n' "$var" "$value" >>"$tmp"
  chmod 0600 "$tmp"
  if is_root; then chown root:root "$tmp"; fi
  mv -f "$tmp" "$KEYFILE"
  log "$var set in $KEYFILE (mode $(stat -c %a "$KEYFILE")); restart: sudo systemctl restart arglasses-runtime"
}

stage_config() {
  run install -d -m 0755 "$ETC"
  keyfile_init
  if [[ -e "$LIVE_CFG" ]]; then
    log "kept $LIVE_CFG"
  elif [[ -f "$LIVE_EXAMPLE" ]]; then
    if grep -q -E '^[[:space:]]*egress_enabled:[[:space:]]*(true|yes|on)' "$LIVE_EXAMPLE"; then
      die "$LIVE_EXAMPLE turns egress on; the default must be off (P34)"
    fi
    run install -m 0644 "$LIVE_EXAMPLE" "$LIVE_CFG"
    log "$LIVE_CFG from the live loop's example; pick a procedure: sudo arglasses-pick set <id>"
  else
    warn "no $LIVE_EXAMPLE yet (lofi-live-loop has not landed): $LIVE_CFG not written, runtime stays disabled"
  fi
}

stage_units() {
  run install -d -m 0755 "$UNIT_DIR" "$BIN_DIR"
  local u
  for u in "${UNITS[@]}"; do run install -m 0644 "$here/systemd/$u" "$UNIT_DIR/$u"; done
  write_file "$BIN_DIR/arglasses-pick" 0755 <<'EOF'
#!/bin/sh
# Installed by build/lofi/provision/install.sh: the procedure picker (lofi_procpick.py) on the installed app copy.
exec /usr/bin/python3 /opt/arglasses/app/build/lofi/provision/lofi_procpick.py "$@"
EOF
  if ! staging; then run systemctl daemon-reload; fi
}

runtime_has_live() {
  [[ -x "$VENV/bin/python3" ]] || return 1
  (cd "$APP" && "$VENV/bin/python3" -m build.lofi.runtime.lofi_runtime --help 2>/dev/null) | grep -q -- '--live'
}

stage_enable() {
  run systemctl enable --now arglasses-gateway.service arglasses-poweroff.path arglasses-procedure.path
  if dry; then
    printf '+ systemctl enable --now arglasses-runtime.service   # only if %s exists and --live is in --help\n' \
      "$LIVE_CFG"
    return 0
  fi
  # `-m build...` must find this tree's build/ package, not a PyPI package named build.
  (cd "$APP" && "$VENV/bin/python3" -c 'import importlib.util as u, os, sys
s = u.find_spec("build.lofi.runtime.lofi_runtime")
sys.exit(0 if s and s.origin and s.origin.startswith(os.getcwd() + os.sep) else 1)') \
    || die "python -m build.lofi.runtime.lofi_runtime does not resolve to $APP (a package named build shadows it?)"
  if [[ -f "$LIVE_CFG" ]] && runtime_has_live; then
    run systemctl enable --now arglasses-runtime.service
  else
    warn "arglasses-runtime.service installed but NOT enabled: needs $LIVE_CFG and lofi_runtime.py --live"
  fi
}

write_provenance() {
  { printf 'installed_utc %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf 'gateway %s\nliblc3 %s\nvosk_sha256 %s\n' "$GATEWAY_COMMIT" "$LIBLC3_COMMIT" "$VOSK_SHA"
    (cd "$here" && sha256sum requirements.lock gateway-requirements.lock pins.env)
    [[ -f "$GW/liblc3/liblc3.so" ]] && sha256sum "$GW/liblc3/liblc3.so"
    dpkg-query -W "${APT_PACKAGES[@]}" 2>/dev/null || true
  } | write_file "$OPT/PROVENANCE.txt" 0644
}

# ---------------------------------------------------------------- main

if staging && ! dry; then
  [[ "$ROOT" != / ]] || die "--root / is the real system; leave --root out"
fi
if ! staging && ! dry && ! is_root; then
  die "run as root (sudo), or use --dry-run, or --root DIR for a staging copy"
fi

if [[ "$SET_KEY" -eq 1 || -n "$SET_MODEL" ]]; then
  if [[ -n "$SET_MODEL" ]]; then
    [[ "$SET_MODEL" =~ ^[A-Za-z0-9._:@-]{1,128}$ ]] || die "the model id has characters an EnvironmentFile would mangle"
    keyfile_set ARGLASSES_CLAUDE_MODEL "$SET_MODEL"
  fi
  if [[ "$SET_KEY" -eq 1 ]]; then
    dry && { keyfile_set ANTHROPIC_API_KEY unused; exit 0; }
    key=""
    if [[ -t 0 ]]; then IFS= read -r -s -p 'Anthropic API key: ' key || true; echo >&2
    else IFS= read -r key || true; fi
    key="${key%$'\r'}"
    [[ "$key" =~ ^[A-Za-z0-9_-]{8,512}$ ]] || die "the key must be 8-512 characters of A-Z a-z 0-9 _ -"
    keyfile_set ANTHROPIC_API_KEY "$key"
    unset key
  fi
  [[ ${#STAGES[@]} -eq 0 ]] && exit 0
fi

if [[ ${#STAGES[@]} -eq 0 ]]; then
  if staging; then STAGES=("${STAGING_STAGES[@]}"); else STAGES=("${ALL_STAGES[@]}"); fi
fi
for s in "${STAGES[@]}"; do
  in_list "$s" "${ALL_STAGES[@]}" || die "unknown stage $s (have: ${ALL_STAGES[*]})"
  if staging && ! in_list "$s" "${STAGING_STAGES[@]}"; then
    die "stage $s changes the real system; with --root only ${STAGING_STAGES[*]} run (or use --dry-run)"
  fi
done
for s in "${ALL_STAGES[@]}"; do
  if in_list "$s" "${STAGES[@]}"; then
    log "stage $s"
    "stage_$s"
  fi
done
if ! staging && ! dry && in_list enable "${STAGES[@]}"; then write_provenance; fi
log "done (${STAGES[*]})"
