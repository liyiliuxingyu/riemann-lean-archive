#!/usr/bin/env bash
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(mktemp -d "${RUNNER_TEMP:?}/candidate-slice.XXXXXXXX")
evidence="$RUNNER_TEMP/candidate-slice-evidence"
mkdir -- "$evidence"
exec > >(tee "$evidence/setup.log") 2>&1
trap 'printf "Driver exit %d\n" "$?"' EXIT
export LEAN_NUM_THREADS=2 RUST_MIN_STACK=67108864 LEAN_ABORT_ON_PANIC=1
export MATHLIB_NO_CACHE_ON_UPDATE=1 MATHLIB_CACHE_DIR="$root/mathlib-downloads"
export GIT_TERMINAL_PROMPT=0
unset LEAN_PATH LEAN_SYSROOT ELAN_TOOLCHAIN LAKE_CACHE_DIR LAKE_ARTIFACT_CACHE LAKE_RESTORE_ARTIFACTS MATHLIB_CACHE_GET_URL

# Only reclaim unrelated SDKs on the disposable x64 Linux hosted image.
if [[ ${RUNNER_ENVIRONMENT:-} == github-hosted && ${RUNNER_OS:-} == Linux && ${RUNNER_ARCH:-} == X64 ]]; then
  if (( $(df -B1 --output=avail "$root" | tail -1) < 30 * 1024**3 )); then
    sudo -n rm -rf --one-file-system -- /usr/local/lib/android /usr/share/dotnet /usr/local/.ghcup /opt/ghc /opt/hostedtoolcache/CodeQL
  fi
fi
df -h "$root"
python3 "${GRH_PREPARE_DRIVER:-$here/prepare.py}" sources "$root/project"
python3 "${GRH_PREPARE_DRIVER:-$here/prepare.py}" dependencies "$root/project"

url=https://github.com/leanprover/lean4/releases/download/v4.33.1/lean-4.33.1-linux.tar.zst
archive="$root/lean-release.tar.zst"
curl --fail --show-error --silent --location --retry 3 --retry-all-errors --output "$archive" "$url"
digest=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["lean_archive_sha256"])' "$here/slice-inputs.json")
printf '%s  %s\n' "$digest" "$archive" | sha256sum -c -
tar --zstd -xf "$archive" -C "$root"
rm -- "$archive"
export PATH="$root/lean-4.33.1-linux/bin:$PATH"
cd "$root/project"
expected=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["lean_commit"])' "$here/slice-inputs.json")
[[ $(lean --githash) == "$expected" ]]
lean --version
lake --version
# Only the public Mathlib master container is eligible. No previous Actions cache is restored.
lake exe cache get --cache-from=master Mathlib 2>&1 | tee "$evidence/mathlib-cache.log"
lake --no-build --rehash build +Mathlib 2>&1 | tee "$evidence/mathlib-rehash.log"
grep -Fq 'All targets up-to-date' "$evidence/mathlib-rehash.log"

if [[ ${GRH_SETUP_ONLY:-} == 1 ]]; then
  printf 'project=%s\n' "$root/project" >> "${GITHUB_OUTPUT:?}"
  printf '%s\n' "$root/lean-4.33.1-linux/bin" >> "${GITHUB_PATH:?}"
  exit 0
fi

python3 "${GRH_BUILD_DRIVER:-$here/slice.py}" \
  --project "$root/project" --work "$root/work" \
  --output "$evidence/output" --seed "$here/seed"
