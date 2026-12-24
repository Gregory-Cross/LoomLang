S=$1; f=$2; E=$S/img/$f/evaluator; H=$(sha256sum $E | cut -c1-64); cd $S
a=$(python3 -I -B two/reference/ocaml/tests/kept.py $E 2>&1 | grep FAILED | cut -c1-140 | head -2 | tr '\n' ' '); b=$(python3 -I -B five/reference/ocaml/tests/kept.py $E 2>&1 | tail -1); c=$(python3 -I -B two/compiler/m2/editions/E3/tests/run.py evaluator $E $H 2>&1 | tail -1 | cut -c1-80); d=$(python3 two/reference/ocaml/linux-quickstart.py $S/img/$f suites 2>&1 | grep -c PASS)
echo "$f | kept after 6: ${a:-PASS} | kept before 6: $b | frozen: $c | suites $d of 13"
