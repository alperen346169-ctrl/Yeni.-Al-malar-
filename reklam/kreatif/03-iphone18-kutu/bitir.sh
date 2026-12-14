#!/usr/bin/env bash
# Higgsfield sonucunu 1080x1920'ye büyütür, ilk kareden itibaren yazıyı basar.
# Kullanım: ./bitir.sh higgsfield.mp4 [cikti.mp4]
#   SURE=3.5 (varsayılan) yazı ilk 3,5 sn görünür, sonra söner. SURE=0 -> video boyunca kalır.
set -euo pipefail
IN="$1"; OUTF="${2:-$(dirname "$0")/iphone18-kutu-pek-yakinda-9x16.mp4}"
DIR="$(cd "$(dirname "$0")" && pwd)"; F="$DIR/font/Anton.ttf"; SURE="${SURE:-3.5}"
T=$(mktemp -d); printf '18 PRO MAX' >"$T/1"; printf 'KUTU AÇILIŞI' >"$T/2"; printf 'PEK YAKINDA :)' >"$T/3"
if [ "$SURE" = "0" ]; then A="1"; else A="if(lt(t,$SURE-0.4),1,max(0,($SURE-t)/0.4))"; fi
Y=300
ST="fontfile=$F:borderw=6:bordercolor=black@0.85:shadowx=0:shadowy=8:shadowcolor=black@0.5:x=(w-text_w)/2:alpha='$A'"
ffmpeg -y -loglevel error -i "$IN" -vf "\
scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,fps=30,\
drawtext=$ST:textfile=$T/1:fontsize=190:fontcolor=white:y=$Y,\
drawtext=$ST:textfile=$T/2:fontsize=150:fontcolor=white:y=$Y+215,\
drawtext=$ST:textfile=$T/3:fontsize=120:fontcolor=0xFFD400:y=$Y+400" \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUTF"
rm -rf "$T"; echo "Hazır: $OUTF"
