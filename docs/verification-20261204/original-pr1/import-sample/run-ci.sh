#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project=${1:?supply the original project with its pinned, complete external Mathlib checkout}
evidence=${2:?supply an evidence directory}
work=${RUNNER_TEMP:?}/eight-import-pair-build
mkdir -p -- "$evidence"
exec > >(tee "$evidence/run.log") 2>&1
finish() {
  code=$?
  trap - EXIT
  set +e
  if [[ -d $work/logs ]]; then
    mkdir -p -- "$evidence/logs"
    for log in "$work"/logs/*.log; do
      [[ -f $log ]] && gzip -c "$log" > "$evidence/logs/$(basename "$log").gz"
    done
  fi
  [[ ! -f $work/inputs.json ]] || cp -- "$work/inputs.json" "$evidence/inputs.json"
  printf 'Driver exit %d\n' "$code"
  exit "$code"
}
trap finish EXIT
export LEAN_NUM_THREADS=1 RUST_MIN_STACK=67108864
unset LAKE_CACHE_DIR LAKE_ARTIFACT_CACHE LAKE_RESTORE_ARTIFACTS LEAN_PATH
curl -fsSL --retry 3 --retry-all-errors --max-time 120 \
  https://rh-cache.taucetiproject.org/bootstrap/e50d09817ad81469f737e8f637561e6ccf86c670/modules.jsonl.gz -o "$evidence/../eight-baseline-reference.jsonl.gz"
curl -fsSL --retry 3 --retry-all-errors --max-time 120 \
  https://math.mit.edu/~drew/grh/project-oleans.sha256 -o "$evidence/../eight-official-oleans.sha256"
python3 "$here/verify.py" prepare-fixed "$work" "$project" "$evidence/../eight-baseline-reference.jsonl.gz" "$evidence/../eight-official-oleans.sha256"
python3 "$here/verify.py" run "$work" "$evidence/results.json"
