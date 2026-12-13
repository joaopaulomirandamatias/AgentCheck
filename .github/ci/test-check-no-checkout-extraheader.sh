#!/usr/bin/env bash
set -euo pipefail
check="$(cd -- "$(dirname -- "$0")" && pwd)/check-no-checkout-extraheader.sh"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
# Isolate the synthetic test from inherited repository/config locations.
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_CONFIG GIT_CONFIG_COUNT
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
mkdir "$work/repo"
git -C "$work/repo" init -q
cd "$work/repo"
bash "$check"
for key in http.extraheader http.https://github.com/.extraheader; do
  git config --local "$key" 'synthetic-header-placeholder'
  status=0
  output=$(bash "$check" 2>&1) || status=$?
  test "$status" -eq 1
  [[ "$output" != *synthetic-header-placeholder* ]]
  git config --local --unset-all "$key"
done
bash "$check"
git init --bare -q "$work/bare"
cd "$work/bare"
status=0
bash "$check" || status=$?
test "$status" -eq 2
echo 'Checkout credential guard regression checks passed.'
