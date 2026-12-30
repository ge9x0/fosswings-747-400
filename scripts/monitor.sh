#!/bin/bash
# Records the running simulator, read only.
cd "$(dirname "$0")/.."; O=kutia/monitor; mkdir -p $O; : >$O/events.txt; : >$O/test.txt
until (exec 3<>/dev/tcp/127.0.0.1/5111) 2>/dev/null; do sleep 5; done; echo "$(date +%T) SimConnect open"
( while :; do python3 -u scripts/flight_recorder.py 14400 >>$O/events.txt 2>&1; sleep 10; done ) & K=$!
trap 'kill $K 2>/dev/null; pkill -P $K 2>/dev/null' EXIT
m=-1; q=0; f=0
while :; do sleep 60
  if ! pgrep -f FlightSimulator2024.exe >/dev/null; then echo "$(date +%T) sim closed"; break; fi
  timeout 50 python3 scripts/read_click_test.py >$O/now.txt 2>/dev/null || continue
  l=$(head -1 $O/now.txt); echo "$(date +%T) $l" >>$O/test.txt; p=$(echo "$l" | sed -n 's/.*untested \([0-9]*\).*/\1/p'); [ -z "$p" ] && continue
  if [ "$p" -lt 770 ] && [ "$p" = "$m" ]; then q=$((q+1)); else q=0; fi; m=$p
  c=$(ls -t kutia/*.csv | head -1); g=$(python3 -c "import csv,sys;r=list(csv.DictReader(open('$c')));print(' '.join(k for k in r[-1] if k.startswith('error') and float(r[-1][k] or 0)))" 2>/dev/null)
  [ -n "$g" ] && { echo "$(date +%T) DISPLAY ERROR: $g"; break; }
  [ $q -ge 2 ] && { echo "$(date +%T) test finished or stopped"; break; }
done
cat $O/now.txt; tail -30 $O/events.txt
