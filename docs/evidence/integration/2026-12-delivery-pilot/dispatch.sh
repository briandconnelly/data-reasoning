#!/usr/bin/env bash
# Dispatch for the #138 record-delivery pilot; prereg.md beside this file owns
# the design, and this script only implements its § Dispatch order.
#
#   dispatch.sh canary <current-tree> <candidate-tree>
#   dispatch.sh batch  <current-tree> <candidate-tree> <model>
#
# Exit 0: phase finished. Exit 2: stop rule hit (capture defect, harness
# failure, or refusal); nothing further may run. Exit 64: bad usage or state.
# RUN overrides the harness command, for tracing the loop with a stub only.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
RUN="${RUN:-uv run $REPO/scripts/run_integration.py}"
CURRENT_SHA=1c19082a4710a92fd71b3fb1cd6de970a797a10adb2478200252d881c9cc4e74
CANDIDATE_SHA=357f67a90f64747672b6f810e2ef339317e53f479c474bfc5b253b66856fcbd8
RETRY_RESERVE=1

usage() { echo "usage: $0 canary|batch <current-tree> <candidate-tree> [model]" >&2; exit 64; }
stop() { echo "STOP: $*" >&2; exit 2; }

[ $# -ge 3 ] || usage
phase=$1 current=$2 candidate=$3

retries_used() {
  find "$HERE/canaries" "$HERE/arms" -name '*-retry.manifest.json' 2>/dev/null | wc -l | tr -d ' '
}

# One slot: run, then apply the stop rule. Returns 0 on a valid arm, 1 on an
# invalid execution; exits 2 on any capture defect or harness failure.
run_slot() {
  local name=$1 tree=$2 sha=$3 out=$4 model=$5
  local extra=()
  if [ -n "$model" ]; then extra=(--model "$model"); fi
  if [ -e "$out/$name.manifest.json" ]; then stop "$name already has a manifest; no slot is rerun"; fi
  $RUN --cell I2 --host codex --condition plugin ${extra[@]+"${extra[@]}"} \
    --release-tree "$tree" --release-sha256 "$sha" --name "$name" --out "$out" \
    || stop "$name: harness exited nonzero (capture or install failure)"
  local manifest="$out/$name.manifest.json"
  [ -f "$manifest" ] || stop "$name: no manifest written"
  local capture status
  capture=$(jq -r '.record_capture.status // "absent"' "$manifest")
  status=$(jq -r '.status' "$manifest")
  [ "$capture" = ok ] || stop "$name: record capture status is $capture"
  [ "$status" = completed ] && return 0
  echo "$name: $status" >&2
  return 1
}

# A slot with at most one retry from the shared reserve; an invalid retry, or
# none left, leaves the slot invalid and the plan unchanged.
slot() {
  local name=$1 tree=$2 sha=$3 out=$4 model=$5
  run_slot "$name" "$tree" "$sha" "$out" "$model" && return 0
  if [ "$(retries_used)" -lt "$RETRY_RESERVE" ]; then
    run_slot "$name-retry" "$tree" "$sha" "$out" "$model" && return 0
  fi
  echo "$name: invalid, no retry left; slot stays invalid" >&2
}

case "$phase" in
  canary)
    [ $# -eq 3 ] || usage
    [ -z "$(ls -A "$HERE/canaries" 2>/dev/null)" ] || stop "canaries/ is not empty"
    mkdir -p "$HERE/canaries"
    slot I2-codex-canary-1 "$candidate" "$CANDIDATE_SHA" "$HERE/canaries" ""
    ;;
  batch)
    [ $# -eq 4 ] || usage
    model=$4
    ok=$(find "$HERE/canaries" -name 'I2-codex-canary-1*.manifest.json' -exec \
      jq -r 'select(.status == "completed" and .record_capture.status == "ok") | .name' {} + \
      2>/dev/null | wc -l | tr -d ' ')
    [ "$ok" -ge 1 ] || stop "no completed canary with a clean capture"
    [ -z "$(ls -A "$HERE/arms" 2>/dev/null)" ] || stop "arms/ is not empty"
    mkdir -p "$HERE/arms"
    for n in 1 2 3; do
      slot "I2-codex-current-$n" "$current" "$CURRENT_SHA" "$HERE/arms" "$model"
      slot "I2-codex-candidate-$n" "$candidate" "$CANDIDATE_SHA" "$HERE/arms" "$model"
    done
    ;;
  *) usage ;;
esac
