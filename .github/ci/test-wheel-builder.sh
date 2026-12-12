#!/usr/bin/env bash
set -euo pipefail
builder="$(cd -- "$(dirname -- "$0")" && pwd)/build-reproducible-wheel.sh"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_CONFIG GIT_CONFIG_COUNT GIT_INDEX_FILE
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
mkdir -p "$work/repo/.github/ci" "$work/bin"
cd "$work/repo"
printf 'synthetic constraint\n' > .github/ci/build-py312.txt
printf 'synthetic hash lock\n' > .github/ci/build-py312-hashes.txt
printf 'tracked\n' > marker
git init -q
git add .
git -c user.name=synthetic -c user.email=synthetic@example.invalid commit -qm fixture
printf 'untracked\n' > untracked
printf 'untrusted worktree lock\n' > .github/ci/build-py312-hashes.txt
# A stub controls only pip output; real wheel builds are tested separately in CI.
cat > "$work/bin/python" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
[[ "$1 $2" == "-m pip" && "${SOURCE_DATE_EPOCH:-}" =~ ^[0-9]+$ && ${TZ:-} == UTC && ${PYTHONHASHSEED:-} == 0 ]]
[[ ${PIP_CONFIG_FILE:-} == /dev/null ]]
for name in "${!PIP_@}"; do
  [[ "$name" == PIP_CONFIG_FILE ]] || exit 2
done
if [[ $3 == download ]]; then
  shift 3
  dst= lock= hash= binary= no_cache=
  while (($#)); do
    case "$1" in
      --dest) dst=$2; shift 2;;
      -r) lock=$2; shift 2;;
      --require-hashes) hash=yes; shift;;
      --only-binary=:all:) binary=yes; shift;;
      --no-cache-dir) no_cache=yes; shift;;
      *) exit 2;;
    esac
  done
  [[ -d "$dst" && $(cat "$lock") == "synthetic hash lock" && "$hash" == yes && "$binary" == yes && "$no_cache" == yes ]]
  case "${MOCK_MODE:-same}" in
    download-failure) exit 1;;
    download-missing) exit 0;;
    download-multiple) touch "$dst/extra.whl";;
  esac
  printf 'verified backend' > "$dst/backend.whl"
  exit 0
fi
[[ $3 == wheel && $(cat marker) == tracked && ! -e untracked ]]
shift 3
dst= constraint= no_cache= no_deps= no_index= links= binary=
while (($#)); do
  case "$1" in
    --wheel-dir) dst=$2; shift 2;;
    --build-constraint) constraint=$2; shift 2;;
    --no-cache-dir) no_cache=yes; shift;;
    --no-deps) no_deps=yes; shift;;
    --no-index) no_index=yes; shift;;
    --find-links) links=$2; shift 2;;
    --only-binary=:all:) binary=yes; shift;;
    --verbose|.) shift;;
    *) exit 2;;
  esac
done
[[ -d "$dst" && "$constraint" == .github/ci/build-py312.txt && $(cat "$constraint") == "synthetic constraint" && "$no_cache" == yes && "$no_deps" == yes && "$no_index" == yes && "$binary" == yes && $(cat "$links/backend.whl") == "verified backend" ]]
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
printf "[global]\nfind-links = /synthetic/unlocked\n" > "$work/pip.conf"
export PIP_CONFIG_FILE="$work/pip.conf" PIP_FIND_LINKS=/synthetic/unlocked PIP_NO_BUILD_ISOLATION=0 PIP_INDEX_URL=https://example.invalid/simple PIP_REQUIREMENT=/synthetic/unlocked.txt
bash "$builder" "$work/same" --verify-repeat
[[ "$PIP_CONFIG_FILE" == "$work/pip.conf" && "$PIP_FIND_LINKS" == /synthetic/unlocked && "$PIP_NO_BUILD_ISOLATION" == 0 ]]
[[ $(cat "$work/same/fixture.whl") == same ]]
expected=$(printf same | sha256sum)
[[ $(cat "$work/same/wheel.sha256") == "${expected%% *}" ]]
for mode in mismatch missing multiple download-failure download-missing download-multiple; do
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
