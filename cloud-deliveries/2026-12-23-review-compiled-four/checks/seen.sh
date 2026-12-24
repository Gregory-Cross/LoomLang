#!/bin/bash
# seen.sh WORK FAULT ... : do the reviewer's own checks see the reviewer's own faults? A check "sees" if it prints BAD, WRONG, DIFFERS or breaks off.
cd "$(dirname "$0")"; W=$1; shift
for f in "$@"; do export TREE=$W/faults/$f WORK=$W/seen/$f; mkdir -p $WORK; line="$f |"
  t() { n=$1; shift; timeout 100 "$@" > $WORK/$n.txt 2>&1; e=$?; if [ $e != 0 ] || grep -q "BAD\|WRONG\|DIFFER\|Traceback" $WORK/$n.txt; then line="$line $n SEES;"; else line="$line $n -;"; fi; }
  t grid python3 grid.py production 7/50; t fuzz python3 nat_fuzz.py 9 20000; SAN=1 t starve python3 starve.py production mul funded construction; t held python3 starve.py production funded construction; t progs python3 progs.py production 1000 1015; t probes python3 probes.py
  echo "$line"; rm -rf $WORK/img $WORK/obj; done
