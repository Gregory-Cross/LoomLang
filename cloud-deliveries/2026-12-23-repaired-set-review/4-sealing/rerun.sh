#!/bin/bash
# bash rerun.sh E3-FOLDER DECIDED-SOURCE TODAY-SOURCE WORK-FOLDER [quick]   (Linux, OCaml 4.14, Python 3)
# E3-FOLDER holds the page, the descriptor and tests/ as reviewed; the two source folders hold an evaluator's sources, its objects and `ref`.
# Builds the changed and the faulty evaluators, does both trial changes with seal.py as it is and as patched, then all attacks. `quick`: no attacks.
set -e
E=$(realpath "$1") D=$(realpath "$2") T=$(realpath "$3"); mkdir -p "$4"; W=$(realpath "$4"); H=$(dirname "$(realpath "$0")"); cd "$W"
py() { python3 -B "$@"; }
b() { py "$H/build.py" "$D" "$@"; }
b len-decided 'let q = Nat.add Nat.one size, size in' 'let q = Nat.add (Nat.of_int 2) size, size in' 1
py "$H/build.py" "$T" len-today 'let q = Nat.add Nat.one size, size in' 'let q = Nat.add (Nat.of_int 2) size, size in' 1
N='let hit,result = if mixed then false,fresh () else Index.intern index (key,slots) ~fresh in'
M='if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name'
b f-compound "$N" 'let hit,result = Index.intern index (key,slots) ~fresh in' 1 "$M" 'Index.intern index key ~fresh:fresh_name' 1
I='if mixed then None else match Contents.find_opt key'
b f-natural "$I" 'match Contents.find_opt key' 1
b f-seeded "$I" 'if mixed then Hashtbl.find_opt numbers.by_content key else match Contents.find_opt key' 1
b f-zero "$I" 'if mixed then (match Hashtbl.find_opt numbers.by_content key with Some Canonical_zero -> Some Canonical_zero | _ -> None) else match Contents.find_opt key' 1
for w in none empty; do b f-$w "$M" "if mixed then (match Index.intern index key ~fresh:(fun () -> Formed 0) with _, r when r = (Option.get constants).c_$w -> true, r | _ -> false, fresh_name ()) else Index.intern index key ~fresh:fresh_name" 1; done
b f-interned '(List.filter (fun (k,_) -> k <> "interned") fields)' 'fields' 1
b f-labels 'word descriptors "canonical" <> "K0" || word descriptors "hash" <> "H0"' 'false' 1
b f-counter 'w.number <- w.number+1; Formed w.number' 'w.number <- w.number+1; Formed (w.number - 1)' 1
ln -sfn "$D" ref-decided-src; ln -sfn "$T" ref-today
judge() { (cd "$1/tests"; py run.py evaluator "$2" "$(py run.py digest "$2")" $3 $4 | tail -2 | tr '\n' ' '; echo); }
rm -rf patched; cp -r "$E" patched; (cd patched/tests; patch -s -p1 < "$H/corrections.patch")
for tool in as-it-is patched; do
  echo "=== trial 1, seal.py $tool"; rm -rf t1; cp -r "$E" t1; py "$H/change1.py" t1
  if [ $tool = patched ]; then cp patched/tests/{seal.py,sentences.py,README.md} t1/tests/; old=$E/tests; else old=; fi
  (cd t1/tests; py sentences.py ../EDITION.md || true); py "$H/rows1.py" t1; py "$H/regen.py" t1/tests decided="$W/len-decided/ref" today="$W/len-today/ref"
  (cd t1/tests; py seal.py "trial 1: the length of a tuple costs one work more" $old)
  judge t1 "$W/len-decided/ref" decided; judge t1 "$W/len-decided/ref" decided renamed; judge t1 "$W/len-today/ref" today; echo "the evaluator of before, planted as the fault:"; judge t1 "$D/ref" decided
  py "$H/second.py" t1/tests 2; py "$H/second.py" "$E/tests" 2 | tail -1
  for v in page both; do
    echo "=== trial 2, $v, seal.py $tool"; rm -rf t2; cp -r "$E" t2; py "$H/change2.py" t2 $v; [ $tool = patched ] && cp patched/tests/{seal.py,sentences.py,README.md} t2/tests/
    (cd t2/tests; py sentences.py ../EDITION.md || true); py "$H/rows2.py" t2; (cd t2/tests; py seal.py "trial 2: the decided names stand on the page" $old)
    judge t2 "$D/ref" decided; judge t2 "$D/ref" decided renamed; echo "the names from before the decision, beside the page that states the decision:"; judge t2 "$T/ref" today
    for f in f-compound f-natural f-seeded f-zero f-none f-empty f-interned f-labels f-counter; do echo -n "$f: "; judge t2 "$W/$f/ref" decided; done; py "$H/second.py" t2/tests 1
  done
  echo "=== today taken out, seal.py $tool"; py - <<'P'
import json, pathlib
t = pathlib.Path("t2/tests"); (t/"records-today.jsonl.gz").unlink(); p = t/"expected.jsonl"; r = [json.loads(l) for l in open(p, encoding="utf-8")]
for x in r: del x["today"]
p.write_bytes("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in r).encode()); p = t/"run.py"; s = p.read_text(); assert s.count('("decided", "today")') == 1; p.write_text(s.replace('("decided", "today")', '("decided",)'))
P
  (cd t2/tests; py seal.py "without today" 2>&1 | tail -5 || true); judge t2 "$D/ref" decided || true
done
[ "$5" = quick ] && exit 0
py "$H/attacks.py" "$E" "$W" "$W/attempts-as-it-is.jsonl"
py "$H/attacks.py" "$E" "$W" "$W/attempts-patched.jsonl" patched/tests
