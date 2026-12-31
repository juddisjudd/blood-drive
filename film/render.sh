#!/usr/bin/env bash
# Renders the film to docs/. Needs uv and ffmpeg. Run: film/render.sh PATH_TO_BLOODSHOT
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -W)"
root="$here/.."
work="$root/build/film"
mkdir -p "$work"
uv run --no-project --with fonttools --with skia-pathops python "$here/shapes.py" "$here/bodoni-moda-italic.ttf" "$here/film.ttf" "$root/assets/inter-medium.ttf" "$work/shapes.txt"
uv run --no-project --with pillow python "$here/screens.py" "$root/assets" "$work"
uv run --no-project --with numpy --with scipy python "$here/sound.py" "$here/lines" "$work/sound.wav"
cd "$1"
cp "$here/blood_drive.blood" src/examples/flagship/
./scripts/bloodshot build blood_drive
export BLOOD_DRIVE_FILM="$work"
cuts=(0.0s 9.5s 19.0s 28.5s)
jobs=()
for i in 0 1 2; do
  ./target/blood_drive.exe --render "$work/part$i.rgb.mov" --from "${cuts[$i]}" --to "${cuts[$((i + 1))]}" --no-verify &
  jobs+=($!)
done
for job in "${jobs[@]}"; do wait "$job"; done
cd "$work"
printf "file 'part%s.rgb.mov'\n" 0 1 2 > parts.txt
# Bloodshot's tone curve turns bright red pink; this turns it back and leaves greys alone.
grade="colorchannelmixer=rr=1.24:rg=-0.06:rb=-0.06:gr=-0.46:gg=1.58:gb=0:br=-0.42:bg=0:bb=1.54"
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -i sound.wav -vf "format=gbrp,$grade,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 21 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000" -c:a aac -b:a 192k -movflags +faststart "$root/docs/blood-drive.mp4"
# The preview starts on the lit title, because the film itself opens on black.
ffmpeg -v error -y -i "$root/docs/blood-drive.mp4" -filter_complex "[0:v]fps=15,scale=820:-1:flags=lanczos,split[a][b];[a]trim=start=2,setpts=PTS-STARTPTS[late];[b]trim=end=2,setpts=PTS-STARTPTS[early];[late][early]concat[v]" -map "[v]" -c:v libwebp_anim -quality 50 -compression_level 6 -loop 0 "$root/docs/blood-drive.webp"
