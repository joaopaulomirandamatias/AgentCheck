#!/usr/bin/env bash
set -euo pipefail
# Never print Git configuration values (which may contain authorization data).
git rev-parse --is-inside-work-tree >/dev/null
if git config --local --name-only --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then
  echo 'Unexpected local Git HTTP extraheader; refusing to run tests.' >&2
  exit 1
else
  status=$?
  if [ "$status" -ne 1 ]; then
    echo 'Unable to inspect local Git configuration.' >&2
    exit 2
  fi
fi
echo 'No local Git HTTP extraheader found.'
