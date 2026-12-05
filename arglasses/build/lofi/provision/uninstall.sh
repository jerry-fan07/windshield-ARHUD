#!/usr/bin/env bash
# uninstall.sh: undo build/lofi/provision/install.sh on the belt Pi (item lofi-provision, critique c005 #8).
#
#   sudo bash build/lofi/provision/uninstall.sh            # stop and remove the units, /opt/arglasses and the wrapper
#   sudo bash build/lofi/provision/uninstall.sh --purge    # also the key file, /etc/arglasses, the session logs
#                                                          # under /var/lib/arglasses* and the user arglasses
#   bash build/lofi/provision/uninstall.sh --dry-run [--purge]   # print every command; change nothing
#   bash build/lofi/provision/uninstall.sh --root DIR [--purge]  # remove files under DIR only (tests)
#
# Without --purge the key file and live.yaml in /etc/arglasses and the session logs in /var/lib/arglasses stay, so a
# reinstall picks them up. apt packages are never removed (other software may use them); the list is printed.
# --purge overwrites the key file before deleting it where shred(1) exists.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

UNITS=(arglasses-runtime.service arglasses-procedure.path arglasses-procedure.service arglasses-poweroff.path
       arglasses-poweroff.service arglasses-gateway.service)
APT_PACKAGES=(git gcc libc6-dev ca-certificates curl bluez python3-venv python3-picamera2 python3-numpy python3-pil
              python3-yaml python3-srt)
SVC_USER=arglasses

ROOT=""
DRY_RUN=0
PURGE=0

log() { printf 'uninstall.sh: %s\n' "$*" >&2; }
die() { printf 'uninstall.sh: ERROR: %s\n' "$*" >&2; exit 1; }

while (($# > 0)); do
  case "$1" in
    --root) [[ $# -ge 2 ]] || die "--root needs a directory"; ROOT="$(realpath -m -- "$2")"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --purge) PURGE=1; shift ;;
    -h|--help) sed -n '2,/^set -euo pipefail/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
    *) die "unknown argument: $1 (see --help)" ;;
  esac
done

ETC="$ROOT/etc/arglasses"
KEYFILE="$ETC/claude.env"
OPT="$ROOT/opt/arglasses"
UNIT_DIR="$ROOT/etc/systemd/system"
BIN_DIR="$ROOT/usr/local/bin"
STATE_DIRS=("$ROOT/var/lib/arglasses" "$ROOT/var/lib/arglasses-gateway")

staging() { [[ -n "$ROOT" ]]; }
dry() { [[ "$DRY_RUN" -eq 1 ]]; }
run() {
  if dry; then printf '+'; printf ' %q' "$@"; printf '\n'; else "$@"; fi
}

if staging && [[ "$ROOT" == / ]]; then die "--root / is the real system; leave --root out"; fi
if ! staging && ! dry && [[ "$(id -u)" -ne 0 ]]; then die "run as root (sudo), or use --dry-run"; fi
[[ -f "$here/install.sh" ]] || die "run this from build/lofi/provision"

if ! staging; then
  for u in "${UNITS[@]}"; do run systemctl disable --now "$u" || true; done
fi
for u in "${UNITS[@]}"; do run rm -f -- "$UNIT_DIR/$u"; done
if ! staging; then
  run systemctl daemon-reload
  run systemctl reset-failed "${UNITS[@]}" || true
fi
run rm -f -- "$BIN_DIR/arglasses-pick"
run rm -rf -- "${OPT:?}"

if [[ "$PURGE" -eq 1 ]]; then
  if [[ -f "$KEYFILE" ]] && command -v shred >/dev/null 2>&1; then run shred -u -- "$KEYFILE"; fi
  run rm -rf -- "${ETC:?}" "${STATE_DIRS[@]}"
  if ! staging && getent passwd "$SVC_USER" >/dev/null 2>&1; then run userdel "$SVC_USER"; fi
else
  log "kept $ETC (key file, live.yaml) and ${STATE_DIRS[*]} (session logs, gateway pairing); --purge removes them"
fi
log "apt packages left installed: ${APT_PACKAGES[*]}"
log "done"
