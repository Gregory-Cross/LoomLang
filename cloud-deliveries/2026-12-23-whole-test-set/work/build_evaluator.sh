#!/bin/sh
# Copied unchanged but for this line from the branch review-of-stops-and-refusals, shared/build_reference.sh
# Builds the reference evaluator (and with "probe" its probe image) with OCaml 4.14.1 on Linux, then runs suite b14.
# usage: build_reference.sh REPO EMPTY_DIR [probe]     The staged sources are compared with the locks in run.py; compat.ml only adds
# four List functions that this older library lacks. Expected b14 capture: 841304 bytes, sha256 aff4f776...7f327c (run.py:331).
set -e
REPO=$1; OUT=$2; KIND=${3:-regular}; mkdir -p "$OUT"
python3 -B - "$REPO" "$OUT" "$KIND" <<'P'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/reference/ocaml")
import run
out, probe = Path(sys.argv[2]), sys.argv[3] == "probe"
locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS["probe" if probe else "regular"], 18)
staged = run.PROBE_SOURCES if probe else run.REGULAR_SOURCES
for n in run.stage_sources(out, probe, locks):
    want = run.expected_binding(n, staged[n]) if n in staged else locks[Path(n)]
    assert run.binding(out / n, n) == want, n
print("staged sources equal their locks")
P
cd "$OUT"
cat > compat.ml <<'E2'
module List = struct include List
  let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l
  let is_empty = function [] -> true | _ -> false
  let rec take n = function x::r when n>0 -> x::take (n-1) r | _ -> []
  let rec drop n = function _::r when n>0 -> drop (n-1) r | l -> l
  let find_mapi f l = let rec go i = function [] -> None | x::r -> (match f i x with None -> go (i+1) r | s -> s) in go 0 l
  let filter_mapi f l = List.filter_map (fun x -> x) (List.mapi f l)
end
E2
ocamlopt -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
  [ -f $m.mli ] && ocamlopt -open Compat -w -a -c $m.mli
  ocamlopt -open Compat -w -a -c $m.ml; L="$L $m.cmx"
done
ocamlopt -o ref compat.cmx $L
[ "$KIND" = probe ] || python3 - "$REPO" <<'P'
import hashlib, json, subprocess, sys
out = b""
for s in json.load(open(sys.argv[1] + "/reference/ocaml/b14-program-starts.json")):
    d = json.dumps(s, ensure_ascii=False, separators=(",", ":")).encode().hex()
    for o in ("ordinary", "linked-exact"):
        out += subprocess.run(["./ref", s["batch"] + "/" + s["start"], o, "program", d], capture_output=True, check=False).stdout
print("b14 capture", len(out), hashlib.sha256(out).hexdigest())
P
