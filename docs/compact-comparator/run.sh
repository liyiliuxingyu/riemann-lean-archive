#!/usr/bin/env bash
# Run from a clean checkout with Ubuntu's bubblewrap, curl, git, tar, zstd and Python 3.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
project="$repo/project/lean/compact"
run_dir=$(mktemp -d "${RUNNER_TEMP:-/tmp}/compact-comparator.XXXXXXXX")
evidence="${RUNNER_TEMP:-$run_dir}/compact-comparator-evidence"
mkdir -p "$evidence"
exec > >(tee "$evidence/run.log") 2>&1
printf 'Evidence directory: %s\n' "$evidence"
date -u
git -C "$repo" rev-parse HEAD
df -h "$project" "$run_dir" /tmp
free -h
cd "$project"

# Bind the run to the compact edition of the archive, independently of changes elsewhere in main.
test "$(git rev-parse HEAD:project/lean/compact/src)" = b834f80c6399db99d54ce171ba541c4a95a4f90f
git diff --exit-code HEAD -- .
test -z "$(git ls-files --others --exclude-standard -- src)"
test ! -e .lake
sha256sum --check <<'SUMS'
b729a3ccbc3290cf9d9356d8dd8009ad19b5bad10bb50d5a4711ff3d5133b055  Challenge.lean
af227d4d6a09bd1449d297a745a7a28d1ecd22ecf85ec62deb2825bd0f164304  comparator.json
f36c58efd8ff5e936868990c4ce23598d84dd3c2acf0cd1c64423fcd888c6010  lakefile.toml
1390a02c1729c30db51ee0b19ea7199a129ed899ac571a48956da719573590ae  lake-manifest.json
ca5f1f601d34c49079e38d7e7041eb0f2a9c227fbc1df0f404820069a052330c  lean-toolchain
SUMS

# The build and export use the official Linux namespace sandbox. Check its availability before installation.
bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all --die-with-parent --new-session -- /usr/bin/true
toolchain="$run_dir/toolchain"
archive="$run_dir/lean.tar.zst"
asset=https://github.com/leanprover/lean4/releases/download/v4.35.0/lean-4.35.0-linux.tar.zst
curl --fail --location --silent --show-error --retry 4 --output "$archive" "$asset"
printf '%s  %s\n' 7289597a44543246c9227b8cae501767e095ce17f6d448b95fc4a8dc97268f6d "$archive" | sha256sum --check
mkdir "$toolchain"
tar --zstd -xf "$archive" -C "$toolchain" --strip-components=1
rm "$archive"
export PATH="$toolchain/bin:$PATH"
unset COMPARATOR_BWRAP LEAN_PATH LEAN_SRC_PATH LEAN_SYSROOT LAKE_HOME LAKE_BUILD_DIR
test "$(lean --githash)" = eb6cafb7290e8bd5f2937522d8d804f58f02bafc
lean --version
lake --version
ulimit -s unlimited
ulimit -n 65536
# Resolve only the pinned packages and download Mathlib's official compiled cache.
lake exe cache get
git diff --exit-code HEAD -- lake-manifest.json
git -C .lake/packages/mathlib rev-parse HEAD | grep -Fx 56a005855ea17e0b0958f73ec801ae140b0a1679
df -h "$project" "$run_dir" /tmp
# Lake resolves dependencies inside its own sandbox. The build and exporter have no network.
lake comparator --paranoid |& tee "$evidence/comparator.log"
grep -Fx 'Your solution is okay!' "$evidence/comparator.log"
for checker in 'Lean paranoid' lean4lean nanoda con-leche con-ron 'Lean default'; do
  grep -Fx "$checker kernel accepts the solution" "$evidence/comparator.log"
done

# Re-export independently with the same target order as Lake v4.35.0 CLI/Check.lean.
# Stream the bytes to SHA-256 so no second 5.17 GB export needs to stay on disk.
roots=(riemannHypothesis riemannZeta_eq_zero_re LFunction_ne_zero_of_half_lt_re
       LFunction_eq_zero_re LFunction_eq_zero_re_of_isPrimitive)
targets=(Quot Quot.mk Quot.lift Quot.ind "${roots[@]}" propext Quot.sound Classical.choice
         Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble Nat.land Nat.lor
         Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat
         String String.mk Char optParam autoParam semiOutParam outParam)
lean_path=$(lake env printenv LEAN_PATH)
sandbox=(bwrap --ro-bind / / --tmpfs /home --tmpfs /root --tmpfs /tmp --tmpfs /run --tmpfs /var
         --dev /dev --proc /proc --ro-bind "$project" "$project" --ro-bind "$toolchain" "$toolchain"
         --unshare-all --die-with-parent --new-session --clearenv --setenv HOME /tmp
         --setenv PATH "$toolchain/bin:/usr/bin:/bin" --setenv LEAN_PATH "$lean_path" --chdir "$project" --)
for module in Challenge Main; do
  # The checker writes the export to stdout. All diagnostics stay on stderr.
  "${sandbox[@]}" "$toolchain/bin/leanexport" "$module" -- "${targets[@]}" |
    python3 -c 'import hashlib, sys
digest = hashlib.sha256()
length = 0
for block in iter(lambda: sys.stdin.buffer.read(1048576), b""):
    length += len(block)
    digest.update(block)
print(f"{digest.hexdigest()} {length} {sys.argv[1]}")' "$module"
done | tee "$evidence/exports.txt"
grep -Fx '20eb99a04b40f6afe1b44931e7ee82b15208542517dc588ace9634acffc41694 354827875 Challenge' "$evidence/exports.txt"
grep -Fx 'ab7b4223b9bd748a1aa68bdb63afb6d6264121fc834aadba7ba3d3796c32115b 5172274528 Main' "$evidence/exports.txt"
date -u
