# again.sh TREE DIVISION-PRICE VARIANT WORK : makes the documents and their records anew and puts them into edition 4's set in TREE. About a minute.
# TREE: a copy of the repository with edition 4's patches (and with those of the new prices, if they are decided), its set without these documents.
# DIVISION-PRICE: the folder cloud-deliveries/2026-12-23-division-price of its branch. VARIANT: draft, or c12 with both new prices. WORK: a new folder. Needs ocamlopt, gcc, python3 with scipy.
set -e; TREE=$(realpath "$1"); AT=$(realpath "$2"); V=$3; mkdir "$4"; W=$(realpath "$4"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
LOOM_REPO=$TREE python3 build_evaluator.py "$W/ev"
python3 build.py "$W/ev/evaluator" "$W/new"                                              # the allowances and the records, from this evaluator
python3 second.py "$AT" "$V" "$W/new/starts.jsonl" "$W/new/records.jsonl" --quiet        # the two programs written from the page. OTHER anywhere: stop and look
python3 hand.py "$W/new/starts.jsonl" "$W/new/records.jsonl" "$V" > "$W/by-hand.md"      # the sums, exit 1 if one differs
python3 add.py "$TREE" "$W/ev/evaluator" "$AT" "$V"
T=$TREE/compiler/m2/editions/E4/tests; C="$W/ev/evaluator {key} {observer} program-stdin {bytes}"
python3 "$T/run_test.py" & A=$!; python3 "$T/run.py" --set large --cmd "$C" & B=$!; python3 "$T/run.py" --set large --renamed --cmd "$C" & R=$!
wait $A; wait $B; wait $R      # each must end with exit 0
