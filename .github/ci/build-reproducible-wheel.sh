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
constraint="$root/.github/ci/build-py312.txt"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
shopt -s nullglob
build() {
  local src="$work/source-$1" dst="$work/wheel-$1"
  mkdir -- "$src" "$dst"
  git archive "$revision" | tar -xf - -C "$src"
  (cd "$src" && python -m pip wheel --no-deps --no-cache-dir --verbose --build-constraint "$constraint" --wheel-dir "$dst" .)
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
# Never overwrite a pre-existing output directory.
mkdir -- "$out"
mv -- "${first[0]}" "$out/"
(cd "$out" && sha256sum -- *.whl)
