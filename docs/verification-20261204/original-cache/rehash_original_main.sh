#!/usr/bin/env bash
# An existing workspace on the same machine may be reused after a download interruption.
set -euo pipefail

if [[ $# != 2 ]]; then
  echo "Usage: bash docs/verification-20261204/original-cache/rehash_original_main.sh ARCHIVE_GIT_REPO CACHE_WORK_DIRECTORY" >&2
  exit 2
fi
archive_repo=$(cd -- "$1" && pwd)
tools_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
mkdir -p -- "$2"
cd -- "$2"
python3 "$tools_dir/verify_original_cache.py" --repo "$archive_repo"
command -v lake >/dev/null || { echo "Install elan with lake on PATH first." >&2; exit 1; }

client=dfb571ff830b527224f1af09b00c7cccfc3b7ab3
if [[ ! -d .git ]]; then
  [[ -z "$(ls -A)" ]] || { echo "Choose an empty work directory for the first run." >&2; exit 1; }
  available=$(df --block-size=1 --output=avail . | tail -1)
  if (( available < 105000000000 )); then
    echo "The publisher specifies about 105 GB free for a fresh restore. Available: $available bytes." >&2
    exit 1
  fi
  git init -q
fi
if ! git cat-file -e "$client^{commit}" 2>/dev/null; then
  git fetch --no-tags --depth=1 https://github.com/homeowmorphism/riemann-hypothesis-original.git "$client"
fi
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  git checkout --quiet --detach "$client"
fi
[[ "$(git rev-parse HEAD)" == "$client" ]] || { echo "Work directory is at another commit." >&2; exit 1; }
git diff --quiet HEAD -- || { echo "The cache client has tracked edits." >&2; exit 1; }
[[ -z "$(git ls-files --others --exclude-standard)" ]] || { echo "Unexpected untracked files in the client." >&2; exit 1; }
[[ "$(git rev-parse HEAD:src)" == 24df20b62d9976ccd20da819bc20b16f808f0fdd ]]
[[ "$(git rev-parse HEAD:lean-toolchain)" == a8afa7d1b02d96f0671eba854a8dc4b416beb473 ]]
[[ "$(git rev-parse HEAD:lake-manifest.json)" == b4d1ec31575a26b2159ec3a262b482bc051f3f6f ]]
[[ "$(git rev-parse HEAD:lakefile.toml)" == 975bd703cae6b766d2aba2b89738a644be30efcc ]]
export LEAN_ABORT_ON_PANIC=1
lake exe cache get
lake --no-build --rehash build Main
