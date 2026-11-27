#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_ROOT="${1:-$REPO_ROOT/release-work}"
EXPORT_JOBS="${IRIS_EXPORT_JOBS:-2}"
API_KEY_FILE="${IRIS_ES_API_KEY_FILE:?IRIS_ES_API_KEY_FILE을 지정하세요.}"
LABEL_DIR="${IRIS_LABEL_DIR:-}"
SET_ROOT="$WORK_ROOT/sets"
ASSET_ROOT="$WORK_ROOT/assets"

mkdir -p "$SET_ROOT" "$ASSET_ROOT"

export_one() {
  local set_id="$1"
  local metadata="$REPO_ROOT/scenarios/$set_id/scenario.json"
  local output_dir="$SET_ROOT/$set_id"
  local index expected actual

  index="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["index"])' "$metadata")"
  expected="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["indexed_documents"])' "$metadata")"

  mkdir -p "$output_dir"
  cp "$metadata" "$output_dir/scenario.json"
  cp "$REPO_ROOT/scenarios/$set_id/README.md" "$output_dir/README.md"
  cp "$REPO_ROOT/DATA_LICENSE.md" "$output_dir/DATA_LICENSE.md"

  python3 "$REPO_ROOT/scripts/export_elasticsearch.py" \
    --api-key-file "$API_KEY_FILE" \
    --index "$index" \
    --output "$output_dir/events.jsonl" \
    --batch-size 5000 \
    >"$output_dir/export-result.json" \
    2>"$output_dir/export-progress.log"

  actual="$(wc -l < "$output_dir/events.jsonl")"
  if [[ "$actual" != "$expected" ]]; then
    echo "$set_id 문서 수 불일치: expected=$expected actual=$actual" >&2
    return 1
  fi
  echo "$set_id export complete: $actual events"
}

export REPO_ROOT WORK_ROOT API_KEY_FILE SET_ROOT
export -f export_one

running=0
for number in 01 02 03 04 05 06; do
  export_one "set$number" &
  running=$((running + 1))
  if (( running >= EXPORT_JOBS )); then
    wait -n
    running=$((running - 1))
  fi
done
wait

for number in 01 02 03 04 05 06; do
  "$REPO_ROOT/scripts/package_release.sh" "$SET_ROOT/set$number" "$ASSET_ROOT"
done

if [[ -n "$LABEL_DIR" ]]; then
  ground_truth="$WORK_ROOT/ground-truth"
  mkdir -p "$ground_truth"
  cp "$LABEL_DIR/malicious_events_class_1.jsonl" "$ground_truth/"
  cp "$LABEL_DIR/malicious_events_class_1_and_2.jsonl" "$ground_truth/"
  cp "$REPO_ROOT/DATA_LICENSE.md" "$ground_truth/"
  cp "$REPO_ROOT/scenarios/manifest.json" "$ground_truth/"
  "$REPO_ROOT/scripts/package_release.sh" "$ground_truth" "$ASSET_ROOT"
fi

echo "Release assets: $ASSET_ROOT"
