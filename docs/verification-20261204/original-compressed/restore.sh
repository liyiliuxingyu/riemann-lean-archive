#!/usr/bin/env bash
set -Eeuo pipefail
root=$1
evidence=$2
tools_dir=$3
cd -- "$root"
stage() {
  printf '%s\n' "$1" > "$evidence/stage.new"
  mv -- "$evidence/stage.new" "$evidence/stage.txt"
  printf '\nSTAGE %s %s\n' "$(date -u +%FT%TZ)" "$1"
}
toolchain=leanprover/lean4:v4.33.1
client=dfb571ff830b527224f1af09b00c7cccfc3b7ab3
baseline=b32465bf0a42b702d7834fbb5f983fe413fa5aa6
export ELAN_HOME="$root/elan" ELAN_TOOLCHAIN="$toolchain" TMPDIR="$root/tmp"
export MATHLIB_CACHE_DIR="$root/mathlib-downloads" XDG_CACHE_HOME="$root/cache"
export LEAN_ABORT_ON_PANIC=1 GIT_TERMINAL_PROMPT=0
mkdir -- "$TMPDIR" "$XDG_CACHE_HOME" "$MATHLIB_CACHE_DIR" "$root/net-bin"
install -m 755 "$tools_dir/limited-curl" "$root/net-bin/curl"
export PATH="$ELAN_HOME/bin:$root/net-bin:$PATH"
fetch() { curl --fail --location --retry 5 --retry-all-errors --connect-timeout 30 --max-time 900 -o "$2" "$1"; }

stage install-pinned-elan-and-lean
fetch https://github.com/leanprover/elan/releases/download/v4.2.3/elan-x86_64-unknown-linux-gnu.tar.gz elan.tar.gz
echo 'df0b2b3a439961ffcbb3985214365ffe40f49bc871df04dff268c7d8e21ca8b2  elan.tar.gz' | sha256sum -c -
tar -xzf elan.tar.gz elan-init
./elan-init -y --no-modify-path --default-toolchain none
fetch https://github.com/leanprover/lean4/releases/download/v4.33.1/lean-4.33.1-linux.tar.zst lean.tar.zst
echo '890afd185370f85666025b883914ab4f4b339136f8c96167b69cfb62aecaf235  lean.tar.zst' | sha256sum -c -
tar --zstd -xf lean.tar.zst
rm -- lean.tar.zst elan.tar.gz elan-init
elan toolchain link "$toolchain" "$root/lean-4.33.1-linux"
[[ $(realpath -- "$(elan which lean)") == "$root/lean-4.33.1-linux/bin/lean" ]]
lean --version | tee "$evidence/lean-version.txt"
lake --version | tee "$evidence/lake-version.txt"
grep -Fq 'commit 819816b2e0a3bf405af45ae5c7af2491d8f5bee6' "$evidence/lean-version.txt"

stage compare-archive-baseline-to-cache-inventory
git init -q --bare archive.git
git --git-dir=archive.git fetch --no-tags --depth=1 --filter=blob:none \
  https://github.com/liyiliuxingyu/riemann-lean-archive.git "$baseline"
python3 "$tools_dir/../original-cache/verify_original_cache.py" --repo archive.git

stage checkout-frozen-cache-client
git init -q client
cd client
git fetch --no-tags --depth=1 https://github.com/homeowmorphism/riemann-hypothesis-original.git "$client"
git checkout -q --detach "$client"
[[ $(git rev-parse HEAD) == "$client" ]]
[[ $(git rev-parse HEAD:src) == 24df20b62d9976ccd20da819bc20b16f808f0fdd ]]
[[ $(git rev-parse HEAD:lean-toolchain) == a8afa7d1b02d96f0671eba854a8dc4b416beb473 ]]
[[ $(git rev-parse HEAD:lake-manifest.json) == b4d1ec31575a26b2159ec3a262b482bc051f3f6f ]]
[[ $(git rev-parse HEAD:lakefile.toml) == 975bd703cae6b766d2aba2b89738a644be30efcc ]]
git diff --quiet HEAD --
[[ -z $(git ls-files --others --exclude-standard) ]]

stage restore-mathlib-register-and-unpack-project
# The pinned executable fetches Mathlib, verifies each project archive, registers
# the public Lake map and invokes stock leantar. A failed step propagates.
lake exe cache get 2>&1 | while IFS= read -r line || [[ -n $line ]]; do
  case "$line" in
    'Fetching Mathlib cache...') stage fetch-mathlib ;;
    'Fetching project cache (4.94 GB)...') stage fetch-pinned-project-archives ;;
    'Registering the archives with Lake (takes a few minutes)...') stage register-lake-map ;;
    'Checking 175187 completed cached archives...') stage verify-project-archives ;;
    'Restoring 175187 modules with stock leantar ('*) stage stock-leantar-restore ;;
  esac
  printf '%s\n' "$line"
done

stage check-all-restored-facets
python3 "$tools_dir/facets.py" "$PWD" "$evidence/facets.json"

stage lake-no-build-rehash-Main
lake --no-build --rehash build Main 2>&1 | tee "$evidence/rehash.log"
grep -Fq "All targets up-to-date" "$evidence/rehash.log"

stage check-frozen-source-after-rehash
git diff --quiet HEAD --
[[ -z $(git ls-files --others --exclude-standard -- src) ]]
stage completed
