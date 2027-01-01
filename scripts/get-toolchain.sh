#!/usr/bin/env bash
# Puts the pinned Blood compiler in .toolchain.
set -euo pipefail
cd "$(dirname "$0")/.."

version=0.0.30
sha=cd2afe5aeeb4a63d72cf7800b27bb349a99b069ddbae7592852778dbf9fddbec
if [ -e .toolchain ]; then echo ".toolchain already exists. Delete it first to install again." >&2; exit 1; fi

mkdir -p .cache
zip=.cache/blood.zip
curl -fsSL --retry 3 -o "$zip" "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-windows-x86_64.zip"
echo "$sha  $zip" | sha256sum -c --status || { echo "checksum mismatch: $zip" >&2; exit 1; }
mkdir .toolchain
/c/Windows/System32/tar.exe -xf "$zip" -C .toolchain
.toolchain/bin/blood.exe --version
