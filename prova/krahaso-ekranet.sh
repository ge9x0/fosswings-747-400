#!/usr/bin/env bash
# Në të majtë figura nga manuali, në të djathtë pamja e prova/ekrani.js.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pdftoppm -f 16 -l 16 -scale-to 3400 -x 298 -y 620 -W 654 -H 575 -singlefile -png burime/manuale/fmc/fmc.pdf "$tmp/ident"
magick dorezim/crt-196.png -crop 752x757+19+48 +repage -resize 784x784 -background black -gravity center -extent 784x784 pamje/ekr_PFD.png +append pamje/PFD-krahasim.png
magick dorezim/crt-196.png -crop 752x757+791+48 +repage -resize 784x784 -background black -gravity center -extent 784x784 pamje/ekr_MFD.png +append pamje/ND-krahasim.png
magick "$tmp/ident.png" -resize 940x800 -background black -gravity center -extent 940x800 pamje/cdu_ident.png +append pamje/CDU-krahasim.png
# Për ECS dhe DRS majtas është sfondi statik i Sparky, djathtas instrumenti aktiv.
ref="burime/sparky/747-400/cockpit_3d/generic/CRT Displays/EICAS Lower"
for page in ECS DRS; do
    magick "$ref/$page/background-1.png" -background black -alpha remove -resize 784x784 -gravity center -extent 784x784 "$tmp/ref.png"
    magick "pamje/eicas_$page.png" -crop 784x784+784+0 +repage "$tmp/current.png"
    magick "$tmp/ref.png" "$tmp/current.png" +append "pamje/$page-krahasim.png"
done
