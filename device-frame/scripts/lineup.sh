#!/bin/zsh
# Lay framed phones out side by side on one canvas (a "3-up", or a strip of any count).
#
# Usage: lineup.sh [options] --out FILE FRAMED.png...
#   --out FILE       Output PNG (required)
#   --canvas WxH     Canvas size (default: 2300x1293)
#   --height PX      Height each framed phone is resized to (default: 1160)
#   --spacing PX     Distance between phone centres (default: 680)
#   --bg COLOR       Canvas colour (default: black; use "none" for transparent)
#   --dim-edges PCT  Brightness of the first and last phone, 100 = unchanged (default: 100).
#                    For strips wider than the canvas, where the outer phones are cropped.
#   --stagger PX     Move the 1st, 3rd, ... phone down by PX and the 2nd, 4th, ... up by PX
#                    (default: 0, all on one line).
#   --two-up         The close-up of two phones: the same as --height 2080 --spacing 1060
#                    --stagger 437. Give it two images. The left phone runs off the bottom
#                    of the canvas and the right one off the top. Put it before any option
#                    that should override one of its three values.
#   --force          Overwrite an existing output.
#
# Inputs are the transparent PNGs that frame.sh makes, in left-to-right order. The row is
# centred on the canvas; phones that fall outside it are cropped.
#
# Requires ImageMagick 7 (`magick`).

set -euo pipefail

OUT=""
CANVAS="2300x1293"
HEIGHT=1160
SPACING=680
BG="black"
DIM=100
STAGGER=0
FORCE=0
typeset -a INPUTS

while (( $# )); do
  case "$1" in
    --out)       OUT="$2"; shift 2;;
    --canvas)    CANVAS="$2"; shift 2;;
    --height)    HEIGHT="$2"; shift 2;;
    --spacing)   SPACING="$2"; shift 2;;
    --bg)        BG="$2"; shift 2;;
    --dim-edges) DIM="$2"; shift 2;;
    --stagger)   STAGGER="$2"; shift 2;;
    --two-up)    HEIGHT=2080; SPACING=1060; STAGGER=437; shift;;
    --force)     FORCE=1; shift;;
    -h|--help)   sed -n '2,23p' "$0"; exit 0;;
    -*) echo "unknown option: $1" >&2; exit 2;;
    *)  INPUTS+=("$1"); shift;;
  esac
done

command -v magick >/dev/null || { echo "ImageMagick 7 (magick) not found. brew install imagemagick" >&2; exit 1; }
[[ -n "$OUT" ]] || { echo "--out FILE is required" >&2; exit 2; }
N=${#INPUTS}
(( N )) || { echo "no input images given" >&2; exit 2; }
for f in "${INPUTS[@]}"; do [[ -f "$f" ]] || { echo "not a file: $f" >&2; exit 1; }; done
if [[ -f "$OUT" && $FORCE -eq 0 ]]; then echo "exists, not overwriting (use --force): $OUT" >&2; exit 1; fi

typeset -a ARGS
ARGS=(-size "$CANVAS" "xc:$BG")
for (( i = 1; i <= N; i++ )); do
  # Offset of this phone's centre from the canvas centre.
  X=$(( (i - 1) * SPACING - (N - 1) * SPACING / 2 ))
  # Odd phones move down by the stagger, even ones up.
  (( i % 2 )) && Y=$STAGGER || Y=$(( -STAGGER ))
  (( X >= 0 )) && GEO="+${X}" || GEO="${X}"
  (( Y >= 0 )) && GEO="${GEO}+${Y}" || GEO="${GEO}${Y}"
  ARGS+=( \( "${INPUTS[$i]}" -resize "x${HEIGHT}" )
  if (( DIM != 100 && N > 1 && (i == 1 || i == N) )); then ARGS+=(-modulate "$DIM"); fi
  ARGS+=( \) -gravity center -geometry "$GEO" -compose Over -composite )
done

mkdir -p "${OUT:h}"
magick "${ARGS[@]}" -strip "$OUT"
echo "made $OUT ($(magick "$OUT" -format "%wx%h" info:), $N phones at x${HEIGHT}, ${SPACING}px apart)"
