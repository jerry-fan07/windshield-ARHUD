#!/usr/bin/env bash
# Thin wrapper around lofi_bringup.py (B-8 bring-up). Usage:
#   bash build/lofi/bringup/bringup.sh --dry-run [--out DIR]   # check + m28 on the recorded fixtures and the mock
#   bash build/lofi/bringup/bringup.sh check --out DIR [...]   # any lofi_bringup.py subcommand, passed through
#   bash build/lofi/bringup/bringup.sh m28 --out DIR --unit-id SERIAL
# Output goes to --out, else $ARGLASSES_OUT, else (dry run only) a fresh temporary directory. Every file a dry run
# writes begins with the line DRYRUN; a dry run is not a measurement.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
py="${PYTHON:-python3}"
if [[ "${1:-}" == "--dry-run" ]]; then
  shift
  out=""
  if [[ "${1:-}" == "--out" && -n "${2:-}" ]]; then out="$2"; shift 2; fi
  out="${out:-${ARGLASSES_OUT:-$(mktemp -d)}}"
  "$py" "$here/lofi_bringup.py" check --dry-run --out "$out" "$@"
  "$py" "$here/lofi_bringup.py" m28 --dry-run --out "$out"
  echo "bringup.sh: dry run done; records in $out"
  exit 0
fi
if [[ $# -eq 0 ]]; then
  sed -n '2,8p' "$0"
  exit 2
fi
exec "$py" "$here/lofi_bringup.py" "$@"
