#!/usr/bin/env bash
# Copies the built package to Community (checks first).
set -e; cd "$HOME/Projects/fosswings-747-400"; P=project/Packages/fosswings-aircraft-b744
pgrep -f FlightSimulator2024.exe >/dev/null && { echo "MSFS is running"; exit 1; }
node --expose-internals tests/engine_syntax.js || { echo 'Code the sim engine does not support: not installing'; exit 1; }
python3 scripts/check_package.py $P 2>/dev/null | tee /dev/stderr | command grep -q '^errors 0$'
python3 tests/compare_build.py 2>/dev/null || { echo 'The builder damaged geometry: not installing'; exit 1; }
rsync -a --delete $P/ /mnt/ssd2/Community/Community/fosswings-aircraft-b744/; cp LICENSE-CREDITS.txt /mnt/ssd2/Community/Community/fosswings-aircraft-b744/
echo "Installed: $(du -sh /mnt/ssd2/Community/Community/fosswings-aircraft-b744 | cut -f1)"
