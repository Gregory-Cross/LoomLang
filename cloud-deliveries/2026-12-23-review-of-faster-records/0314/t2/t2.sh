# t2.sh TREE OUT [--log] : the repository's checks, one after another, without the twins where the check has an option for that
S=$(dirname $0); T=$1; O=$2; L=$3; mkdir -p $O
for c in ${CHECKS:-e3_offer e3_shared a1_order a1_kinds a1_offer a1_form e3_stops a1_jumps a1_analysis a1_case}; do
 a=; [ -n "$L" ] && a="--log $O/$c.jsonl"; case $c in a1_jumps|a1_analysis|a1_case) a="$a --starts";; esac; t=$(date +%s)
 timeout 900 python3 -B $S/load.py $T $c.py $O/$c $a > $O/$c.out 2>&1; e=$?; echo "$c exit $e $(($(date +%s)-t)) s: $(grep -c ^BAD $O/$c.out) BAD; $(grep ^BAD $O/$c.out | head -1 | cut -c1-160) $(tail -n 1 $O/$c.out | cut -c1-200)"
 [ -n "$STOP" ] && [ $e != 0 ] && break
done
