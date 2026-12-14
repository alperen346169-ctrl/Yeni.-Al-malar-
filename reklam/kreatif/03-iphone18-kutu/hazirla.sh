#!/usr/bin/env bash
# Orijinal 10 sn referansı Higgsfield'e verilecek 5 sn'lik parçalara böler.
# Kullanım: ./hazirla.sh orijinal.mp4
set -euo pipefail
IN="$1"; OUT="$(dirname "$0")/girdi"; mkdir -p "$OUT"
kes() { ffmpeg -y -loglevel error -ss "$1" -i "$IN" -t 5 -an \
  -vf "scale=720:1280:flags=lanczos,fps=30" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p "$OUT/$2"; }
kes 0.6 A-inis-0.6-5.6.mp4      # tek deneme için: iniş + el sallama + çevirmeye giriş
kes 5.0 B-cevirme-5.0-10.0.mp4  # ikinci parça: Noel Baba tutup çeviriyor, bacaya oturuyor
ffmpeg -y -loglevel error -ss 0.7 -i "$IN" -frames:v 1 "$OUT/A-ilk-kare.png"   # ilk kare düzenlemesi için
echo "Hazır: $OUT"; ls -1 "$OUT"
