#!/usr/bin/env bash
# The only filesystem formatted here is a newly created regular file.
set -Eeuo pipefail
if [[ ${GITHUB_ACTIONS:-} != true || ${RUNNER_ENVIRONMENT:-} != github-hosted ||
      ${RUNNER_OS:-} != Linux || ${RUNNER_ARCH:-} != X64 ]] ||
   ! grep -Fxq 'VERSION_ID="24.04"' /etc/os-release; then
  echo "Requires a fresh, standard GitHub-hosted Ubuntu 24.04 x64 runner." >&2
  exit 2
fi

tools_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd -- "${RUNNER_TEMP:?}"
evidence="$PWD/original-compressed-evidence"
mkdir -m 700 -- "$evidence"
exec > >(tee -a "$evidence/runner.log") 2>&1
stage=host-preflight
work=
image=
volume=
gib=$((1024**3))
reserve_gib=7
min_gib=54
max_gib=72
available() { df -B1 --output=avail "$1" | tail -1; }
# A RAM-backed /tmp cannot supply persistent scratch to a 16-GiB runner.
candidates=()
for path in "$RUNNER_TEMP" /var/tmp /mnt; do
  [[ -d "$path" && -w "$path" && ! -L "$path" ]] || continue
  case $(findmnt -n -o FSTYPE -T "$path") in
    ext4|xfs|btrfs) candidates+=("$path") ;;
  esac
done
select_disk() {
  parent=
  free_bytes=0
  local path bytes
  for path in "${candidates[@]}"; do
    bytes=$(available "$path")
    if (( bytes > free_bytes )); then parent=$path; free_bytes=$bytes; fi
  done
  [[ -n $parent ]]
}
on_candidate_disk() {
  local path
  for path in "${candidates[@]}"; do
    if [[ $(stat -c %d "$1") == "$(stat -c %d "$path")" ]]; then return 0; fi
  done
  return 1
}

cleanup() {
  local code=$?
  trap - EXIT INT TERM
  set +e
  printf 'Exit stage=%s code=%s\n' "$stage" "$code"
  df -h "$evidence"
  if [[ -n $work ]]; then df -h "$work" "$volume"; fi
  if [[ -n $volume ]] && mountpoint -q "$volume"; then
    sudo -n btrfs filesystem usage -b "$volume"
    if ! sudo -n umount "$volume"; then
      echo "Unmount failed; retaining image for VM teardown."
      printf 'exit_code=1\nlast_stage=unmount\n' > "$evidence/runner-status.txt"
      exit 1
    fi
  fi
  if [[ -n $work ]]; then
    rm -f -- "$image"
    rmdir -- "$volume" "$work"
  fi
  printf 'exit_code=%s\nlast_stage=%s\n' "$code" "$stage" > "$evidence/runner-status.txt"
  exit "$code"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

df -h "$RUNNER_TEMP" "$GITHUB_WORKSPACE" /var/tmp /mnt
select_disk || { echo "No disk-backed writable parent for the image."; exit 3; }
if [[ ${RECLAIM_SDK_SPACE:-false} == true ]] && (( free_bytes < (min_gib + reserve_gib) * gib )); then
  stage=optional-sdk-cleanup
  # Allowlisted paths on this job's throwaway VM. Skip SDKs on external filesystems.
  for sdk in /usr/local/lib/android /usr/share/dotnet /usr/local/.ghcup /opt/ghc /opt/hostedtoolcache/CodeQL; do
    if [[ -d "$sdk" && ! -L "$sdk" ]] && on_candidate_disk "$sdk"; then
      echo "Removing unused hosted SDK: $sdk"
      sudo -n rm -rf --one-file-system -- "$sdk"
    fi
    select_disk
    if (( free_bytes >= (min_gib + reserve_gib) * gib )); then break; fi
  done
fi

stage=btrfs-tools
if ! command -v mkfs.btrfs >/dev/null || ! command -v btrfs >/dev/null || ! command -v zstd >/dev/null; then
  sudo -n apt-get -qq update
  sudo -n apt-get -qy install --no-install-recommends btrfs-progs zstd
fi
stage=physical-capacity
select_disk
image_gib=$((free_bytes / gib - reserve_gib))
if (( image_gib < min_gib )); then
  echo "Insufficient physical capacity: observed $free_bytes bytes, need $(((min_gib + reserve_gib)*gib)) bytes before mounting."
  exit 3
fi
if (( image_gib > max_gib )); then image_gib=$max_gib; fi
echo "Image parent=$parent; host available=$free_bytes bytes; image cap=$image_gib GiB; host reserve=$reserve_gib GiB."

stage=create-new-image
work=$(mktemp -d -- "$parent/original-compressed.XXXXXXXX")
image="$work/cache.btrfs"
volume="$work/volume"
mkdir -- "$volume"
# Work was created by mktemp. Refuse any existing path and format before attaching a loop device.
(set -C; : > "$image")
[[ -f "$image" && ! -L "$image" ]]
truncate -s "$((image_gib*gib))" "$image"
sudo -n mkfs.btrfs -q -d single -m dup "$image"
sudo -n mount -t btrfs -o loop,compress-force=zstd:3,noatime,nodiscard,nodev,nosuid "$image" "$volume"
sudo -n chown -- "$(id -u):$(id -g)" "$volume"
findmnt -T "$volume"
[[ $(findmnt -n -o FSTYPE -T "$volume") == btrfs ]]
stage=monitored-restore-and-rehash
python3 "$tools_dir/supervise.py" "$volume" "$image" "$evidence" "$tools_dir"
if [[ ${CHECK_EXACT_TREES:-false} == true ]]; then
  stage=exact-archive-and-candidate-rehash
  python3 "$tools_dir/../exact-trees/check.py" "$volume" "$evidence/exact-trees"
fi
stage=complete
