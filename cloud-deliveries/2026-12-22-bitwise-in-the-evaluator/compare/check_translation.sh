#!/bin/sh
# Tests translate.mjs without the patch: starts with the old operations only go to e4.mjs (a4-pair) and to the base evaluator (a3b-pair).
# Then plants one fault at a time in a copy of translate.mjs; each must be noticed, and the unchanged copy must not.
# Usage: check_translation.sh E4.mjs BASE_EVALUATOR EMPTY_FOLDER [PROGRAMS] [FORMED]
set -e
here=$(cd "$(dirname "$0")" && pwd); e4=$1; ref=$2; dir=$3; ops=add,sub,compare
node "$here/starts.mjs" "$e4" programs "${4:-400}" plant $ops > "$dir/s.txt"; node "$here/starts.mjs" "$e4" formed "${5:-400}" plant $ops >> "$dir/s.txt"
python3 - "$here/translate.mjs" "$dir" <<'P'
import sys
src = open(sys.argv[1], encoding="utf-8").read()
F = [("none", "", ""),
 ("the counter moves on a hit too", "if (!hit) table.set(key, `[\"formed\",${++counter}]`);", "counter++; if (!hit) table.set(key, `[\"formed\",${counter}]`);"),
 ("a zero of the pool keeps its label", "if (d === '0') name = ZERO;", ""),
 ("the values of the document are forgotten", "const table = installed(parse(startText))", "const table = new Map()"),
 ("tuples of the pool are all installed", "if (typeof e === 'string' || e[0] === '\"natural\"') install(l);", "install(l);"),
 ("the constants are not installed", "if (!table.has(none))", "if (false)"),
 ("a tuple is looked up by the new names of its fields", "?.map(x => rename(ser(x)))", "?.map(x => ser(x))"),
 ("a length takes a new name each time", "key = naturalKey(g(pub, 'arity'))", "key = 'length' + old.length"),
 ("`interned` is false always", "String(hit)", "'false'")]
for n, (name, a, b) in enumerate(F):
    assert not a or src.count(a) == 1, name
    open("%s/t%d.mjs" % (sys.argv[2], n), "w", encoding="utf-8").write(src.replace(a, b) if a else src)
    open("%s/t%d.name" % (sys.argv[2], n), "w").write(name)
P
n=0; while [ -f "$dir/t$n.mjs" ]; do echo "$(cat "$dir/t$n.name"): $(node "$here/compare.mjs" "$e4" "$ref" e3 "$dir/s.txt" --translate "$dir/t$n.mjs" 2>&1 | tail -1)"; n=$((n+1)); done
