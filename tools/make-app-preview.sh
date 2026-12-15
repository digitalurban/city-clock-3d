#!/bin/bash
# App Store previews, cut from the showcase film's own shots, rendered at Apple's preview sizes.
#   python3 -m http.server 5180        (repo root, another terminal)
#   tools/make-app-preview.sh <music.mp3>          -> app/preview/city-clock-preview-{iphone,ipad}.mp4
# 29.5 s each (Apple allows 15-30 s), 30 fps, H.264 High with a stereo AAC track.
# The music is not in the repo: pass the soundtrack file. Without one the previews get a silent track.
# On Linux without a GPU set GL=swiftshader and CHROME=<path to chrome>.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$ROOT/app/preview"; mkdir -p "$OUT"
MUSIC="$1"
# film seconds to keep: title, people clock, steam train, alarm street party, moonlit night, end card
KEEP="0-5.5,18-26.5,31-36,47.5-52,62-66,73.5-75.5"; LEN=29.5
TMP="$(mktemp -d)"
for dev in "iphone 1920 886" "ipad 1600 1200" "mac 1920 1080"; do
  set -- $dev
  URL="${URL:-http://127.0.0.1:8765/}" W=$2 H=$3 DSF=1 KEEP=$KEEP CUT="$TMP/$1.mp4" node "$ROOT/tools/record.mjs"
  if [ -n "$MUSIC" ]; then A=(-i "$MUSIC"); else A=(-f lavfi -i anullsrc=r=48000:cl=stereo); fi
  ffmpeg -y -loglevel error -i "$TMP/$1.mp4" "${A[@]}" \
    -filter_complex "[1:a]atrim=0:$LEN,afade=in:st=0:d=0.5,afade=out:st=$(echo "$LEN-2" | bc):d=2,aformat=sample_rates=48000:channel_layouts=stereo[a]" \
    -map 0:v -map '[a]' -t $LEN -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -r 30 -preset slow -crf 18 \
    -maxrate 10M -bufsize 20M -c:a aac -b:a 256k -movflags +faststart "$OUT/city-clock-preview-$1.mp4"
  echo "$OUT/city-clock-preview-$1.mp4"
done
rm -rf "$TMP"
