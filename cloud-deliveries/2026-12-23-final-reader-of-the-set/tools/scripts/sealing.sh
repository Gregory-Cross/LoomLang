#!/bin/sh
# sealing.sh LAB REF WORK NAME... : seals changed copies of LAB; each NAME is one attempt below. Limited in number of processes, as an ordinary user
L=$1; R=$2; W=$3; shift 3; P=dcb7e1195994d6e46c964d49a40f652890a6df68; S=$(dirname "$(readlink -f "$0")"); mkdir -p $W; chmod 755 $W
for n in "$@"; do (
 G=$W/$n; rm -rf $G; mkdir $G; git -c advice.detachedHead=false clone -q $L $G/r; cd $G/r; git config user.name x; git config user.email x@example.invalid; git checkout -q $P 2>/dev/null 
 E=$G/r/compiler/m2/editions/E3; cp -r $L/compiler/m2/editions/E3/tests $E/tests; cp $R $G/ref; C=$P; O="--without-compiled nothing"; K=final
 [ $n = gutted-cases ] || printf 'print("1 cases, 0 wrong, 0 not run")\n' > $E/tests/cases.py      # quicker; the attempt gutted-cases shows what this means
 . $S/attempts/$n.sh
 chown -R 65534:65534 $G
 (cd ${D:-/}; HOME=$G TMPDIR=$G setpriv --reuid=65534 --regid=65534 --clear-groups prlimit --nproc=200 timeout 110 python3 -I -B $E/tests/seal.py $K $C ${Q:-$G/ref} "attempt" $O) > $G/out 2>&1; c=$?
 echo "== $n: seal.py exit $c; $(grep -E "REFUSED|^sealed|CAREFUL|ends with exit" $G/out | head -4 | cut -c1-160 | tr '\n' ';')"
 [ $c = 0 ] && for a in "" renamed; do python3 -I -B $E/tests/run.py evaluator ${Q:-$G/ref} $(sha256sum ${Q:-$G/ref} | cut -c1-64) $a > $G/run 2>&1; echo "   run.py $a: exit $?, $(tail -1 $G/run)"; done
) & done; wait
