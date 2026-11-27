#!/usr/bin/env bash
set -euo pipefail

DIRECTORY="${1:-downloads}"
cd "$DIRECTORY"
sha256sum -c SHA256SUMS

