#!/bin/bash
# From q0192, with sealed inputs under their original repository path.
set -eu
ulimit -v 1048576
p=inputs/dot-deliveries/2026-12-21-DOT-0185-CHEAPER-RANK
o=delivery/cross
for n in 4 6 8; do
  case "$n" in
    4) f="$p/compact/H4.json"; healthy=3128; c=3115 ;;
    6) f="$p/compact/H6.json"; healthy=47417; c=47404 ;;
    8) f="$p/preferred/H8.min.json"; healthy=1858633; c=1858620 ;;
  esac
  for x in neither W C; do
    if [ "$x" = neither ]; then s=H$n; k=$healthy;
    elif [ "$x" = W ]; then s=H$n-W; k=$healthy;
    else s=H$n-C; k=$c;
    fi
    # k selects only reporting points. It does not end the run or affect any
    # generated row, debit, digest, or value. On mismatch deciles are withheld.
    flock check.lock python -B "$o/independent.py" "$f" --short "$x" --expect-record-count "$((k+1))" > "$o/$s.json" 2> "$o/$s.log"
    flock check.lock python -B "$o/legacy185.py" "$f" --short "$x" --expect-private-records "$k" > "$o/$s-prior-wire.json" 2> "$o/$s-prior-wire.log"
  done
  flock check.lock python -B "$o/independent.py" "$f" --tail-policy let-only > "$o/H$n-let-only.json" 2> "$o/H$n-let-only.log"
  if [ "$n" != 8 ]; then
    flock check.lock python -B "$o/independent.py" "$f" --tail-policy off > "$o/H$n-no-reuse.json" 2> "$o/H$n-no-reuse.log"
  fi
done
