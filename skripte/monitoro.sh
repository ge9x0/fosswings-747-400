#!/bin/bash
# Ndjek simulatorin (vetëm lexim): kutia.py regjistron çdo sekondë, lexo_proven.py çdo 60 s. Mbaron kur mbaron prova, del gabim te ekranet ose mbyllet loja.
cd "$(dirname "$0")/.."; O=kutia/monitor; mkdir -p $O; : >$O/ngjarjet.txt; : >$O/prova.txt
until (exec 3<>/dev/tcp/127.0.0.1/5111) 2>/dev/null; do sleep 5; done; echo "$(date +%T) SimConnect hapur"
( while :; do python3 -u skripte/kutia.py 14400 >>$O/ngjarjet.txt 2>&1; sleep 10; done ) & K=$!
trap 'kill $K 2>/dev/null; pkill -P $K 2>/dev/null' EXIT
m=-1; q=0; f=0
while :; do sleep 60
  if ! pgrep -f FlightSimulator2024.exe >/dev/null; then echo "$(date +%T) loja u mbyll"; break; fi
  timeout 50 python3 skripte/lexo_proven.py >$O/tani.txt 2>/dev/null || continue
  l=$(head -1 $O/tani.txt); echo "$(date +%T) $l" >>$O/prova.txt; p=$(echo "$l" | sed -n 's/.*pa provuar \([0-9]*\).*/\1/p'); [ -z "$p" ] && continue
  if [ "$p" -lt 770 ] && [ "$p" = "$m" ]; then q=$((q+1)); else q=0; fi; m=$p
  c=$(ls -t kutia/*.csv | head -1); g=$(python3 -c "import csv,sys;r=list(csv.DictReader(open('$c')));print(' '.join(k for k in r[-1] if k.startswith('gabim') and float(r[-1][k] or 0)))" 2>/dev/null)
  [ -n "$g" ] && { echo "$(date +%T) GABIM EKRANI: $g"; break; }
  [ $q -ge 2 ] && { echo "$(date +%T) prova mbaroi ose u ndal"; break; }
done
cat $O/tani.txt; tail -30 $O/ngjarjet.txt
