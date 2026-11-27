#!/usr/bin/env bash
set -euo pipefail

TAG="${1:-eval-v1.0.0}"
DESTINATION="${2:-downloads}"

mkdir -p "$DESTINATION"
gh release download "$TAG" \
  --repo Project-IRIS-Labs/eval-bench \
  --dir "$DESTINATION"

echo "Downloaded $TAG to $DESTINATION"

