#!/usr/bin/env bash
# Dispatch for the #138 record-delivery pilot; prereg.md beside this file owns
# the design, and this script only implements its § Dispatch order.
#
#   dispatch.sh canary <current-tree> <candidate-tree>
#   dispatch.sh batch  <current-tree> <candidate-tree>
#
# The batch takes its model and host version from dispatch-state/canary-pass,
# which only the scorer writes, after checking the canary by hand.
# Exit 0: phase finished. Exit 2: stop; dispatch-state/STOPPED now exists and
# nothing further may run. Exit 64: bad usage or a refused state (no STOPPED).
# RUN overrides the harness command, for tracing the loop with a stub only.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
RUN="${RUN:-uv run $REPO/scripts/run_integration.py}"
STATE="$HERE/dispatch-state"
CURRENT_SHA=1c19082a4710a92fd71b3fb1cd6de970a797a10adb2478200252d881c9cc4e74
CANDIDATE_SHA=357f67a90f64747672b6f810e2ef339317e53f479c474bfc5b253b66856fcbd8
PROMPT_SHA=fe76b3fb8040a8f46965f00f87038e2e64d2250e5e261cc5a34442d78c55c9d8
EVENTS_SHA=0e2f4502d01f8c04ebf7bf5d704d80e478e8af672dfdd8eb14748ed11f4bb0ea
CAP=8 # 7 planned runs and 1 retry
RETRY_RESERVE=1

usage() { echo "usage: $0 canary|batch <current-tree> <candidate-tree>" >&2; exit 64; }
refuse() { echo "REFUSED: $*" >&2; exit 64; }
stop() { echo "STOP: $*" >&2; echo "$(date -u +%FT%TZ) $*" >> "$STATE/STOPPED"; exit 2; }

[ $# -eq 3 ] || usage
phase=$1 current=$2 candidate=$3
case "$phase" in canary | batch) ;; *) usage ;; esac

mkdir -p "$STATE"
mkdir "$STATE/lock" 2>/dev/null || refuse "another dispatch holds $STATE/lock"
trap 'rmdir "$STATE/lock"' EXIT
[ -e "$STATE/STOPPED" ] && refuse "a stop is recorded in $STATE/STOPPED; only a new design review clears it"
touch "$STATE/launched.log"

launched() { wc -l < "$STATE/launched.log" | tr -d ' '; }
retries_used() { { grep -c -- '-retry$' "$STATE/launched.log" || true; } | tr -d ' '; }

# Pins every run must show; on the batch, model and host version too.
check_pins() {
  local m=$1 sha=$2 model=$3 host=$4
  [ "$(jq -r '.prompt_sha256' "$m")" = "$PROMPT_SHA" ] || stop "$m: prompt hash differs"
  [ "$(jq -r '.fixture_sha256["events.csv"]' "$m")" = "$EVENTS_SHA" ] || stop "$m: fixture differs"
  [ "$(jq -r '.fixture_sha256 | length' "$m")" = 1 ] || stop "$m: fixture has other files"
  [ "$(jq -r '.release_tree.tree_sha256' "$m")" = "$sha" ] || stop "$m: release tree differs"
  [ "$(jq -r '.installed_plugin.tree_sha256' "$m")" = "$sha" ] || stop "$m: installed copy differs"
  if [ -n "$model" ]; then
    [ "$(jq -r '.model' "$m")" = "$model" ] || stop "$m: resolved model is not $model"
    [ "$(jq -r '.host_version' "$m")" = "$host" ] || stop "$m: host version is not $host"
  fi
}

# One run. Returns 0 on a valid run, 1 on an invalid execution; stops on any
# capture defect, pin violation, harness failure, or the cap.
run_slot() {
  local name=$1 tree=$2 sha=$3 out=$4 model=$5 host=$6
  grep -qx -- "$name" "$STATE/launched.log" && refuse "$name was launched before; no slot is rerun"
  [ "$(launched)" -lt "$CAP" ] || stop "cap of $CAP runs reached"
  echo "$name" >> "$STATE/launched.log"
  local extra=()
  if [ -n "$model" ]; then extra=(--model "$model"); fi
  $RUN --cell I2 --host codex --condition plugin ${extra[@]+"${extra[@]}"} \
    --release-tree "$tree" --release-sha256 "$sha" --name "$name" --out "$out" \
    || stop "$name: harness exited nonzero (capture, install or clean-tree failure)"
  local m="$out/$name.manifest.json"
  [ -f "$m" ] || stop "$name: no manifest written"
  [ "$(jq -r '.record_capture.status // "absent"' "$m")" = ok ] || stop "$name: capture defect"
  check_pins "$m" "$sha" "$model" "$host"
  [ "$(jq -r '.status' "$m")" = completed ] && return 0
  echo "$name: $(jq -r '.status' "$m")" >&2
  return 1
}

# A slot with at most one retry from the shared reserve. Returns 1 when the
# slot ends invalid; the plan continues unchanged.
slot() {
  run_slot "$@" && return 0
  local name=$1
  shift
  if [ "$(retries_used)" -lt "$RETRY_RESERVE" ]; then
    run_slot "$name-retry" "$@" && return 0
  fi
  echo "$name: invalid, no retry left; slot stays invalid" >&2
  return 1
}

if [ "$phase" = canary ]; then
  [ "$(launched)" = 0 ] || refuse "runs are already logged in $STATE/launched.log"
  [ -z "$(ls -A "$HERE/canaries" "$HERE/arms" 2>/dev/null)" ] || refuse "an output directory is not empty"
  mkdir -p "$HERE/canaries"
  slot I2-codex-canary-1 "$candidate" "$CANDIDATE_SHA" "$HERE/canaries" "" "" \
    || stop "no valid canary and the retry reserve is spent"
  echo "canary done; the scorer checks it and writes $STATE/canary-pass or STOPPED" >&2
  exit 0
fi

# batch
pass="$STATE/canary-pass"
[ -f "$pass" ] || refuse "no recorded canary pass ($pass)"
name=$(sed -n 's/^manifest=//p' "$pass")
want=$(sed -n 's/^manifest_sha256=//p' "$pass")
model=$(sed -n 's/^model=//p' "$pass")
host=$(sed -n 's/^host_version=//p' "$pass")
m="$HERE/canaries/$name.manifest.json"
[ -n "$name" ] && [ -f "$m" ] || refuse "canary-pass names no canary manifest"
[ "$(shasum -a 256 "$m" | cut -d' ' -f1)" = "$want" ] || refuse "canary manifest differs from the recorded pass"
[ -n "$model" ] && [ "$(jq -r .model "$m")" = "$model" ] || refuse "canary-pass model is not the canary's resolved model"
[ -n "$host" ] && [ "$(jq -r .host_version "$m")" = "$host" ] || refuse "canary-pass host version is not the canary's"
grep -q '^I2-codex-current-1$' "$STATE/launched.log" && refuse "the batch was started before"
[ -z "$(ls -A "$HERE/arms" 2>/dev/null)" ] || refuse "arms/ is not empty"
mkdir -p "$HERE/arms"
for n in 1 2 3; do
  slot "I2-codex-current-$n" "$current" "$CURRENT_SHA" "$HERE/arms" "$model" "$host" || true
  slot "I2-codex-candidate-$n" "$candidate" "$CANDIDATE_SHA" "$HERE/arms" "$model" "$host" || true
done
echo "batch done; score at close (prereg § Verdict)" >&2
