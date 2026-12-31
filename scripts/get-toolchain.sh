#!/usr/bin/env bash
# Puts the pinned Blood compiler in .toolchain.
set -euo pipefail
cd "$(dirname "$0")/.."

version=0.0.28
sha=096ab95093b94792736121437f43f5eed7a240d14030196c126db79dd1f6aa0b
if [ -e .toolchain ]; then echo ".toolchain already exists. Delete it first to install again." >&2; exit 1; fi

mkdir -p .cache
zip=.cache/blood.zip
curl -fsSL --retry 3 -o "$zip" "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-windows-x86_64.zip"
echo "$sha  $zip" | sha256sum -c --status || { echo "checksum mismatch: $zip" >&2; exit 1; }
mkdir .toolchain
/c/Windows/System32/tar.exe -xf "$zip" -C .toolchain
.toolchain/bin/blood.exe --version
