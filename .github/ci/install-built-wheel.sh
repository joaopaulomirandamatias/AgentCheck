#!/usr/bin/env bash
set -euo pipefail
# The builder's digest is the expected value, never recompute it at install time.
if [[ $# -lt 2 || $# -gt 3 || "$1" != /* || ( $# -eq 3 && "$3" != --test-extra ) ]]; then
  echo 'Usage: install-built-wheel.sh ABSOLUTE_WHEEL_DIR REPORT [--test-extra]' >&2
  exit 2
fi
shopt -s nullglob
wheels=( "$1/"*.whl )
[[ ${#wheels[@]} -eq 1 && -f "${wheels[0]}" && ! -L "${wheels[0]}" ]]
[[ -f "$1/wheel.sha256" && ! -L "$1/wheel.sha256" ]]
digest=$(cat -- "$1/wheel.sha256")
[[ "$digest" =~ ^[0-9a-f]{64}$ ]]
uri=$(python -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).absolute().as_uri())' "${wheels[0]}")
requirement=agentcheck
if [[ ${3:-} == --test-extra ]]; then
  requirement='agentcheck[test]'
fi
lock=$(mktemp)
trap 'rm -f -- "$lock"' EXIT
printf '%s @ %s --hash=sha256:%s\n' "$requirement" "$uri" "$digest" > "$lock"
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
bash "$script_dir/run-clean-pip.sh" install --no-index --no-deps --only-binary=:all: --no-cache-dir --ignore-installed --require-hashes --report "$2" -r "$lock"
