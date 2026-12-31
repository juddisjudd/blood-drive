#!/usr/bin/env bash
# Renders the film to docs/. Run: film/render.sh PATH_TO_BLOODSHOT
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -W)"
cd "$1"
cp "$here/blood_drive.blood" src/examples/flagship/
./scripts/bloodshot build blood_drive
BLOOD_DRIVE_FILM="$here" ./target/blood_drive.exe --render "$here/../docs/blood-drive.mp4" --no-verify
ffmpeg -v error -y -i "$here/../docs/blood-drive.mp4" -vf "fps=20,scale=960:-1:flags=lanczos" -c:v libwebp_anim -quality 72 -compression_level 6 -loop 0 -an "$here/../docs/blood-drive.webp"
