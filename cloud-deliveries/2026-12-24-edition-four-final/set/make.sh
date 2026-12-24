# make.sh TREE WORK : puts the 278 documents into edition 4's test set in TREE, with allowances and records made anew. About two minutes; needs ocamlopt, gcc and Python 3, no network.
# TREE: a copy of the repository, with or without these documents. Its files are changed, nothing is committed. WORK: a new folder. If a step fails, the steps after it don't run.
set -e; TREE=$(realpath "$1"); mkdir "$2"; W=$(realpath "$2"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
T=$TREE/compiler/m2/editions/E4/tests; python3 "$TREE/reference/ocaml/linux-quickstart.py" "$W/ev" build > "$W/build.txt"; C="$W/ev/evaluator {key} {observer} program-stdin {bytes}"
python3 build.py "$W/ev/evaluator" "$W/new"                                       # the allowances, from runs of this evaluator
python3 second.py "$W/new/starts.jsonl" "$W/new/records.jsonl" --quiet            # both programs that were written from the page alone. OTHER: stop and look
python3 hand.py "$W/new/starts.jsonl" "$W/new/records.jsonl" c12 > "$W/by-hand.md"; tail -1 "$W/by-hand.md"
python3 add.py "$TREE" "$W/ev/evaluator"
python3 "$T/run_test.py" > "$W/run_test.txt"; tail -1 "$W/run_test.txt"; for o in "" --renamed; do python3 "$T/run.py" --set large $o --cmd "$C"; done
python3 "$TREE/compiler/m2/development/a4_texts.py" --cmd "$C"; python3 "$TREE/compiler/m2/development/a4_texts.py" --writer
# what compiled programs say: a4_set.py must fail first, since its list lacks the documents or has older words; then the list is written, and it must pass
export LOOM_TREE=$TREE LOOM_EVALUATOR=$W/ev/evaluator; mkdir "$W/cc"; export LOOM_WORK=$W/cc
s() { python3 linux/on_linux2.py "$TREE/compiler/m2/development/a4_set.py" "$W/$1" > "$W/$1.txt" 2>&1; }
s first || test -f "$W/first/report.json" || { tail -3 "$W/first.txt"; exit 1; }
python3 compiled.py "$TREE" "$W/first/report.json"; s again || { tail -c 900 "$W/again.txt"; exit 1; }; tail -c 300 "$W/again.txt"
