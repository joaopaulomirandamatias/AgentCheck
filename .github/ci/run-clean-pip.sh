#!/usr/bin/env bash
set -euo pipefail
# Keep pip configuration local to this process and its subprocesses.
for name in "${!PIP_@}"; do
  unset "$name"
done
export PIP_CONFIG_FILE=/dev/null
exec python -m pip "$@"
