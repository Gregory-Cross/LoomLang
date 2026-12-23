#!/bin/bash
# bash measure.sh RUNTIME_FOLDER FRAGMENT WORK : reads and times of both checks. gcc -O2. The counting build is apart from the timed one.
R=$1; X=$2; W=$3; H=$(cd "$(dirname "$0")" && pwd)
MAIN=measure bash "$H/build.sh" "$R" "$X" "$W" timed "" -O2; MAIN=measure bash "$H/build.sh" "$R" "$X" "$W" tally "" -O2 -DTALLY
cd "$W" || exit 2
grep -m1 'model name' /proc/cpuinfo
two() { ./tally "$@"; ./timed "$@" | tail -n +2; }
echo "== ordinary offers"
for f in numerals mixed longlabels; do for n in 10 1000 100000; do two $f $n; done; done
two numerals 500000; two deep 100000; two deep 400000
echo "== powers of two, an ordinary table"; for n in 1000 5000; do two powers $n; done
echo "== labels whose places in the table agree"; for n in 128 256 512 1024 2048 4096; do two places $n; done
echo "== one numeral of so many digits"; export RUNS=1; for n in 25000 50000 100000 200000; do ./timed digits $n; done
