#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="${1:?usage: package_release.sh <set-directory> [output-directory]}"
OUTPUT_DIR="${2:-release-assets}"
SET_NAME="$(basename "$(realpath "$SOURCE_DIR")")"
ARCHIVE="$OUTPUT_DIR/iris-eval-$SET_NAME.tar.zst"

mkdir -p "$OUTPUT_DIR"
tar -I 'zstd -10 -T0' -cf "$ARCHIVE" -C "$(dirname "$SOURCE_DIR")" "$SET_NAME"

SIZE="$(stat -c %s "$ARCHIVE")"
LIMIT=$((1900 * 1024 * 1024))
if (( SIZE >= LIMIT )); then
  split -b 1900M -d -a 2 "$ARCHIVE" "$ARCHIVE.part-"
  rm "$ARCHIVE"
fi

(
  cd "$OUTPUT_DIR"
  sha256sum iris-eval-* > SHA256SUMS
)

echo "Prepared $SET_NAME in $OUTPUT_DIR"

