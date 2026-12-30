#!/usr/bin/env bash
# Kopjon paketën e ndërtuar te Community (vetëm nëse kontrolli kalon dhe MSFS është mbyllur)
set -e; cd "$HOME/Projects/b744-msfs24"; P=projekti/Packages/fosswings-aircraft-b744
pgrep -f FlightSimulator2024.exe >/dev/null && { echo "MSFS është hapur"; exit 1; }
node --expose-internals prova/motori.js || { echo 'Kod që motori i lojës nuk e njeh: nuk instalohet'; exit 1; }
python3 skripte/kontroll.py $P 2>/dev/null | tee /dev/stderr | command grep -q '^gabime 0$'
python3 prova/krahaso.py 2>/dev/null || { echo 'Ndërtuesi prishi gjeometri: nuk instalohet'; exit 1; }
rsync -a --delete $P/ /mnt/ssd2/Community/Community/fosswings-aircraft-b744/; cp LICENSE-CREDITS.txt /mnt/ssd2/Community/Community/fosswings-aircraft-b744/
echo "U instalua: $(du -sh /mnt/ssd2/Community/Community/fosswings-aircraft-b744 | cut -f1)"
