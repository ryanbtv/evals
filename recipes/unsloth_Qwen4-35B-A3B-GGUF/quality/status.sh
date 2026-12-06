#!/usr/bin/env bash
# Usage: status.sh OUT_DIR   -> prints one of RUNNING / DONE / FAILED / DEAD and exits 0/0/1/1 (RUNNING exits 2)
# Completion is judged by the sentinel files and the PID, never by log greps alone.
d=$1
if [ -f "$d/DONE" ]; then echo "DONE $(cat "$d/DONE")"; exit 0; fi
if [ -f "$d/FAILED" ]; then echo "FAILED $(cat "$d/FAILED")"; exit 1; fi
pid=$(cat "$d/pid" 2>/dev/null)
if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
  echo "RUNNING pid=$pid lines=$(cat "$d"/*.jsonl 2>/dev/null | wc -l) last: $(tail -1 "$d/run.log")"; exit 2
fi
echo "DEAD pid=$pid (no DONE/FAILED sentinel) last: $(tail -2 "$d/run.log")"; exit 1
