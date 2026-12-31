#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

fetch() {
  local url="$1" sha="$2" out="$3"
  if [ -f "$out" ] && echo "$sha  $out" | sha256sum -c --status; then return; fi
  mkdir -p "$(dirname "$out")"
  curl -fL --retry 3 -sS -o "$out.part" "$url"
  echo "$sha  $out.part" | sha256sum -c --status || { echo "checksum mismatch: $out" >&2; exit 1; }
  mv "$out.part" "$out"
}

fetch https://github.com/anomalyco/transcribe.cpp/releases/download/hex-prebuilt-20261226/transcribe-7e3eca5-windows-x86_64-vulkan.tar.gz \
  b424aa7524ab279c011b5d9d5b495dd13deb66d44a3cc8fdc0d8d7d975b6ebbd .cache/transcribe.tar.gz
rm -rf talk/vendor/transcribe && mkdir -p talk/vendor
tar -xzf .cache/transcribe.tar.gz -C talk/vendor
if [ "${1:-}" = "--engine-only" ]; then echo "The speech engine is ready."; exit; fi
fetch https://huggingface.co/handy-computer/parakeet-unified-en-0.6b-gguf/resolve/7e948f21b7bdbac698d3318db9d350f1096f3b6c/parakeet-unified-en-0.6b-Q8_0.gguf \
  4b50b6dd862bf6e346929aaf4f5eaacec003bfa3f56462d6c874b41ef2f38795 models/parakeet-unified-en-0.6b-Q8_0.gguf
echo "Voice files are ready."
