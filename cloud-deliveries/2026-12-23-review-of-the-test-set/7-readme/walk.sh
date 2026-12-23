#!/bin/sh
# usage: walk.sh REFERENCE_EVALUATOR SET_AS_DELIVERED SET_WITH_PATCH      every run of the walk, one line or two each
here=$(cd "$(dirname "$0")" && pwd); export LOOM_REF=$1; old=$2; new=$3
d=$(python3 -B "$old/run.py" digest "$here/wrap.py")
one() { # label, folder, fault, options
  label=$1; dir=$2; fault=$3; shift 3
  out=$(LOOM_FAULT=$fault python3 -B "$dir/run.py" evaluator "$here/wrap.py" "$d" decided "$@" 2>&1); code=$?
  printf '%-34s exit %s, FAILED documents %s, READ documents %s, same words: %s | %s\n' "$label" $code \
    "$(echo "$out" | grep '^FAILED .*, ' | cut -d, -f1 | sort -u | wc -l)" "$(echo "$out" | grep '^READ [a-z0-9]' | cut -d, -f1 | sort -u | wc -l)" \
    "$(echo "$out" | grep -c '^READ: the same')" "$(echo "$out" | tail -1)"
}
one "delivered set, right answers" "$old" ""
one "patched, without the option" "$new" ""
for f in "" price lazy silent count byte reason accepts refuses leaks; do one "--own-words, fault: ${f:-none}" "$new" "$f" --own-words; done
one "--own-words, one document" "$new" "" --own-words binary-has-w-digits
out=$(python3 -B "$new/run.py" evaluator "$LOOM_REF" "$(python3 -B "$new/run.py" digest "$LOOM_REF")" decided | tail -1); echo "patched, reference evaluator: $out"
out=$(python3 -B "$new/run.py" evaluator "$LOOM_REF" "$(python3 -B "$new/run.py" digest "$LOOM_REF")" decided --own-words | tail -1); echo "patched, reference evaluator, --own-words: $out"
