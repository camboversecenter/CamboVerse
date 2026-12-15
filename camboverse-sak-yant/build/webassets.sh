#!/usr/bin/env bash
# Web images for the Sak Yant "Yantra book" tab (src/sakyantBook.ts).
# Light enough for the Normal tier: no GLB is loaded, only small WebP files.
#   NN-thumb.webp  grid card, 300 px, from yantras/NN/yantra_lines.png
#   NN-lines.webp  detail drawing, 960 px, same source
#   NN-body.webp   still of the yantra on the body model (Try on tab), cut from previews/yantraNN-glb-views.jpg
# Needs ffmpeg and cwebp. Run from the repository root:
#   bash camboverse-sak-yant/build/webassets.sh
set -euo pipefail
SRC=camboverse-sak-yant
OUT=public/sakyant/book
mkdir -p "$OUT"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for n in $(seq -w 1 22); do
  lines="$SRC/yantras/$n/yantra_lines.png"
  ffmpeg -v error -y -i "$lines" -vf "scale=300:-2:flags=area,format=gray" "$tmp/t.png"
  cwebp -quiet -q 55 "$tmp/t.png" -o "$OUT/$n-thumb.webp"
  ffmpeg -v error -y -i "$lines" -vf "scale=960:-2:flags=area,format=gray" "$tmp/l.png"
  cwebp -quiet -q 78 "$tmp/l.png" -o "$OUT/$n-lines.webp"
done
for n in $(seq -w 1 22); do
  # The preview is three panels side by side; the body is the right third. Cut close on the
  # back (shoulders to waist) at the render's own size, never scaled down, lightly sharpened.
  ffmpeg -v error -y -i "$SRC/previews/yantra$n-glb-views.jpg" -vf "crop=560:620:1535:110,unsharp=5:5:0.6" "$tmp/b.png"
  cwebp -quiet -q 86 "$tmp/b.png" -o "$OUT/$n-body.webp"
done
du -ch "$OUT"/*.webp | tail -1
