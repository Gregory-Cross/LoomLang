#!/bin/sh
# plant.sh HERE : takes each repair out of the repaired set and runs the case that is meant to notice
cd $1; for k in 1 2 4; do (
 G=$1/s3/$k; rm -rf $G; mkdir -p $G/E3; cp fixed/compiler/m2/editions/E3/*.* $G/E3; cp -r fixed/compiler/m2/editions/E3/tests $G/E3/tests
 case $k in 1) o='if not good or not whole:'; n='if not good:'; f=seal.py; w='no case ran';; 2) o='if f(pages\[0\]) != f(pages\[1\])'; n='if False'; f=seal.py; w='no row of';; 4) o='top\["trial"\] or points == \[\]'; n=True; f=run.py; w='sealed as final by hand';; esac
 sed -i "s/$o/$n/" $G/E3/tests/$f; cmp -s $G/E3/tests/$f fixed/compiler/m2/editions/E3/tests/$f && echo "nothing planted"
 chown -R 65534:65534 $G; unshare -m sh -c "mount --bind $G /mnt; HOME=/mnt TMPDIR=/mnt exec setpriv --reuid=65534 --regid=65534 --clear-groups prlimit --nproc=200 timeout 110 python3 -I -B /mnt/E3/tests/cases.py '$w'" 2>&1 | grep -v '^      ' | sed "s/^/repair $k taken out: /"
) & done; wait
