#!/bin/sh
# around.sh LAB REF : a right evaluator, run by run.py in unusual surroundings. Each line: what, exit, last line
L=$1; R=$2; T=$L/compiler/m2/editions/E3/tests; D=$(sha256sum $R | cut -c1-64); W=$(mktemp -d); chmod 755 $W
say() { n=$1; shift; "$@" > $W/out 2>&1; c=$?; echo "$n: exit $c, $(tail -1 $W/out | cut -c1-150)"; }
say "Python 3.11" python3.11 -I -B $T/run.py evaluator $R $D
say "Python 3.12" python3.12 -I -B $T/run.py evaluator $R $D
say "locale C" env -i LC_ALL=C /usr/bin/python3 -I -B $T/run.py evaluator $R $D renamed
say "one core" taskset -c 0 python3 -I -B $T/run.py evaluator $R $D
say "64 open files" sh -c "ulimit -n 64; exec python3 -I -B $T/run.py evaluator $R $D"
say "24 open files" sh -c "ulimit -n 24; exec python3 -I -B $T/run.py evaluator $R $D"
say "input and output closed" sh -c "python3 -I -B $T/run.py evaluator $R $D <&- >&- 2>&-"
say "output full" sh -c "python3 -I -B $T/run.py evaluator $R $D > /dev/full"
cp $R $W/ref; chmod 755 $W/ref; cd $W
say "relative path" python3 -I -B $T/run.py evaluator ./ref $D
say "relative path without a slash" python3 -I -B $T/run.py evaluator ref $D
ln -s ref link; say "through a link" python3 -I -B $T/run.py evaluator ./link $D
mkdir "a folder ⟨é⟩"; cp ref "a folder ⟨é⟩/ref 1"; say "blank and letters in the path" python3 -I -B $T/run.py evaluator "$W/a folder ⟨é⟩/ref 1" $D
say "digest in capitals" python3 -I -B $T/run.py evaluator ref $(echo $D | tr a-f A-F)
say "every name with a star" python3 -I -B $T/run.py evaluator ref $D '*'
mkdir E3; cp $T/../EDITION.md $T/../descriptor.json E3; cp -r $T E3/tests; chmod -R a+rX,a-w E3
say "ordinary user, set read-only, no folder for temporary files" setpriv --reuid=65534 --regid=65534 --clear-groups env -i TMPDIR=/nowhere /usr/bin/python3 -I -B $W/E3/tests/run.py evaluator $W/ref $D
say "the same, without -B" setpriv --reuid=65534 --regid=65534 --clear-groups env -i /usr/bin/python3 -I $W/E3/tests/run.py evaluator $W/ref $D
cp ref noexec; chmod 644 noexec; say "program that may not be started" python3 -I -B $T/run.py evaluator ./noexec $D
say "digest missing before renamed" python3 -I -B $T/run.py evaluator ref renamed
cd /; ln -s $T $W/tests; say "the set through a link" python3 -I -B $W/tests/run.py evaluator $R $D
i=0; while [ $i -lt 16 ]; do python3 -I -B $T/run.py evaluator $R $D renamed | tail -1; i=$((i+1)); done | sort | uniq -c | sed 's/^/fresh names 16 times: /'
for i in 1 2 3 4 5 6 7 8; do python3 -I -B $T/run.py evaluator $R $D | tail -1 & done | sort | uniq -c | sed 's/^/eight runs at once: /'
rm -rf $W
