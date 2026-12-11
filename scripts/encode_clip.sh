#!/usr/bin/env bash
# Une los frames de un clip en MP4 1920x1080 (escalado lanczos si el render es menor)
# y genera una versión de previsualización con los efectos de sonido colocados.
# Uso: encode_clip.sh <dir_frames> <salida_sin_extension> <dir_sfx> ["seg:archivo.wav:dB" ...]
set -euo pipefail
FR="$1"; OUT="$2"; SFX="$3"; shift 3
ffmpeg -v error -y -framerate 24 -i "$FR/f%04d.png" \
  -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.4" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "$OUT.mp4"
# vertical 9:16: recorte de 608 px que puede seguir la acción (CROP_X = expresión ffmpeg en función de t)
CROP_X="${CROP_X:-656}"
ffmpeg -v error -y -i "$OUT.mp4" -vf "crop=608:1080:'${CROP_X}':0,scale=1080:1920:flags=lanczos" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p "${OUT}_9x16.mp4"
if [ "$#" -gt 0 ]; then
  inputs=(); filters=""; i=1
  for cue in "$@"; do
    IFS=: read -r t f db <<< "$cue"
    inputs+=(-i "$SFX/$f")
    ms=$(python3 -c "print(int(float('$t')*1000))")
    filters+="[$i:a]adelay=${ms}|${ms},volume=${db}dB[a$i];"
    i=$((i+1))
  done
  mix=""; for ((k=1;k<i;k++)); do mix+="[a$k]"; done
  ffmpeg -v error -y -i "$OUT.mp4" "${inputs[@]}" \
    -filter_complex "${filters}${mix}amix=inputs=$((i-1)):normalize=0,apad[aout]" \
    -map 0:v -map "[aout]" -shortest -c:v copy -c:a aac -b:a 192k "${OUT}_preview_sfx.mp4"
fi
echo "ENCODE_DONE $OUT"
