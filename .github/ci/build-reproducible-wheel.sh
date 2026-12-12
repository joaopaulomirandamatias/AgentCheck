#!/usr/bin/env bash
set -euo pipefail
# Build only the checked-out, tracked project. No publication or remote target.
if [[ $# -lt 1 || $# -gt 2 || "$1" != /* || ( $# -eq 2 && "$2" != --verify-repeat ) ]]; then
  echo 'Usage: build-reproducible-wheel.sh ABSOLUTE_OUTPUT_DIR [--verify-repeat]' >&2
  exit 2
fi
out=$1
root=$(git rev-parse --show-toplevel)
cd "$root"
revision=$(git rev-parse HEAD)
SOURCE_DATE_EPOCH=$(git show -s --format=%ct "$revision")
[[ "$SOURCE_DATE_EPOCH" =~ ^[0-9]+$ ]]
export SOURCE_DATE_EPOCH TZ=UTC PYTHONHASHSEED=0
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
shopt -s nullglob
# Do not inherit pip options or config files that can alter build isolation or sources.
# This process-local setting also applies to pip build-isolation subprocesses.
for name in "${!PIP_@}"; do
  unset "$name"
done
export PIP_CONFIG_FILE=/dev/null
# Download only hash-locked build dependencies from the tracked revision.
mkdir -- "$work/build-wheels"
git show "$revision:.github/ci/build-py312-hashes.txt" > "$work/build-lock.txt"
python -m pip download --require-hashes --only-binary=:all: --no-cache-dir --dest "$work/build-wheels" -r "$work/build-lock.txt"
build_wheels=( "$work/build-wheels/"*.whl )
[[ ${#build_wheels[@]} -eq 1 && -f "${build_wheels[0]}" ]]
build() {
  local src="$work/source-$1" dst="$work/wheel-$1"
  mkdir -- "$src" "$dst"
  git archive "$revision" | tar -xf - -C "$src"
  (cd "$src" && python -m pip wheel --no-deps --no-cache-dir --no-index --find-links "$work/build-wheels" --only-binary=:all: --verbose --build-constraint .github/ci/build-py312.txt --wheel-dir "$dst" .)
}
echo "Wheel build source: $revision; SOURCE_DATE_EPOCH=$SOURCE_DATE_EPOCH"
build first
first=( "$work/wheel-first/"*.whl )
[[ ${#first[@]} -eq 1 && -f "${first[0]}" ]]
if [[ ${2:-} == --verify-repeat ]]; then
  build second
  second=( "$work/wheel-second/"*.whl )
  [[ ${#second[@]} -eq 1 && -f "${second[0]}" ]]
  if [[ "${first[0]##*/}" != "${second[0]##*/}" ]] || ! cmp -s -- "${first[0]}" "${second[0]}"; then
    echo 'Independent source snapshot wheel builds differ.' >&2
    sha256sum -- "${first[0]}" "${second[0]}" >&2
    exit 1
  fi
  echo 'Independent source snapshot wheel builds are byte-identical.'
fi
# Capture the digest before exporting the selected, verified archive.
digest=$(sha256sum -- "${first[0]}")
digest=${digest%% *}
[[ "$digest" =~ ^[0-9a-f]{64}$ ]]
# Never overwrite a pre-existing output directory.
mkdir -- "$out"
mv -- "${first[0]}" "$out/"
printf '%s\n' "$digest" > "$out/wheel.sha256"
printf '%s  %s\n' "$digest" "${first[0]##*/}"
