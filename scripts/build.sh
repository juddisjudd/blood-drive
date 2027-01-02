#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
.toolchain/bin/blood.exe build blood_drive.main -o build/blood-drive.exe
.toolchain/bin/blood.exe build blood_talk.main -o build/blood-drive-talk.exe
