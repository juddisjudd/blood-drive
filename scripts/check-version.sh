#!/usr/bin/env bash
# Fails when the version is not the same everywhere. With a tag, checks that too: scripts/check-version.sh v1.2.3
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/^pub const VERSION: str = "\(.*\)"$/\1/p' paint/version.blood)
drive_pkg=$(sed -n 's/^    version: "\(.*\)"$/\1/p' drive/package.blood)
talk_pkg=$(sed -n 's/^    version: "\(.*\)"$/\1/p' talk/package.blood)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "paint/version.blood has no version like 1.2.3" >&2; exit 1; }
[ "$version" = "$drive_pkg" ] || { echo "paint/version.blood says $version, drive/package.blood says $drive_pkg" >&2; exit 1; }
[ "$version" = "$talk_pkg" ] || { echo "paint/version.blood says $version, talk/package.blood says $talk_pkg" >&2; exit 1; }
if [ $# -gt 0 ] && [ "$1" != "v$version" ]; then echo "The tag is $1, but the code says $version" >&2; exit 1; fi
echo "$version"
