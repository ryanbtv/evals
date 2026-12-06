#!/usr/bin/env bash
# Usage: wait.sh OUT_DIR MAX_SECONDS  -> blocks until DONE/FAILED/DEAD or timeout; polls every 30 s.
d=$1; max=${2:-36000}; t=0
while :; do
  out=$(bash "$(dirname "$0")/status.sh" "$d"); rc=$?
  if [ $rc -ne 2 ]; then echo "$out"; exit $rc; fi
  [ $t -ge $max ] && { echo "TIMEOUT $out"; exit 3; }
  sleep 30; t=$((t+30))
done
