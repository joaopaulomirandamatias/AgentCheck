#!/usr/bin/env bash
set -euo pipefail
builder="$(cd -- "$(dirname -- "$0")" && pwd)/build-reproducible-wheel.sh"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_CONFIG GIT_CONFIG_COUNT GIT_INDEX_FILE
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
mkdir -p "$work/repo/.github/ci" "$work/bin"
cd "$work/repo"
git init -q
printf 'synthetic constraint\n' > .github/ci/build-py312.txt
printf 'tracked\n' > marker
git add .
git -c user.name=synthetic -c user.email=synthetic@example.invalid commit -qm fixture
printf 'untracked\n' > untracked
# A stub controls only the builder output; real wheel builds are tested separately in CI.
cat > "$work/bin/python" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
[[ "$1 $2 $3" == "-m pip wheel" && "${SOURCE_DATE_EPOCH:-}" =~ ^[0-9]+$ && ${TZ:-} == UTC && ${PYTHONHASHSEED:-} == 0 ]]
[[ $(cat marker) == tracked && ! -e untracked ]]
shift 3
dst= constraint= no_cache= no_deps=
while (($#)); do
  case "$1" in
    --wheel-dir) dst=$2; shift 2;;
    --build-constraint) constraint=$2; shift 2;;
    --no-cache-dir) no_cache=yes; shift;;
    --no-deps) no_deps=yes; shift;;
    --verbose|.) shift;;
    *) exit 2;;
  esac
done
[[ -d "$dst" && "$constraint" == .github/ci/build-py312.txt && $(cat "$constraint") == "synthetic constraint" && "$no_cache" == yes && "$no_deps" == yes ]]
case "${MOCK_MODE:-same}" in
  same) printf same > "$dst/fixture.whl";;
  mismatch) printf "%s" "$PWD" > "$dst/fixture.whl";;
  missing) :;;
  multiple) touch "$dst/a.whl" "$dst/b.whl";;
  *) exit 2;;
esac
STUB
chmod +x "$work/bin/python"
export PATH="$work/bin:$PATH"
bash "$builder" "$work/same" --verify-repeat
[[ $(cat "$work/same/fixture.whl") == same ]]
for mode in mismatch missing multiple; do
  status=0
  MOCK_MODE=$mode bash "$builder" "$work/$mode" --verify-repeat || status=$?
  [[ "$status" -eq 1 && ! -e "$work/$mode" ]]
done
mkdir "$work/existing"
printf sentinel > "$work/existing/sentinel"
status=0
bash "$builder" "$work/existing" --verify-repeat || status=$?
[[ "$status" -ne 0 && $(cat "$work/existing/sentinel") == sentinel && ! -e "$work/existing/fixture.whl" ]]
echo 'Wheel builder synthetic regression checks passed.'
