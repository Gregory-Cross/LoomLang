#!/bin/sh
# build.sh REPO OUT : patched reference evaluator, OCaml 4.14.1 on Linux. Staging by the repository's own run.py, with its locks.
set -e
REPO=$1; OUT=$2; mkdir -p "$OUT"
python3 -B - "$REPO" "$OUT" <<'P'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1]+"/reference/ocaml")
import run
out=Path(sys.argv[2]); locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS["regular"],18)
for n in run.stage_sources(out,False,locks):
    want=run.expected_binding(n,run.REGULAR_SOURCES[n]) if n in run.REGULAR_SOURCES else locks[Path(n)]
    assert run.binding(out/n,n)==want,n
print("18 staged sources equal the locks of run.py")
P
cd "$OUT"
cat > compat.ml <<'E2'
module List = struct include List
  let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l
  let filter_mapi f l = List.filter_map (fun x -> x) (List.mapi f l)
  let is_empty = function [] -> true | _ -> false
  let rec take n = function x::r when n>0 -> x::take (n-1) r | _ -> []
  let rec drop n = function _::r when n>0 -> drop (n-1) r | l -> l
  let find_mapi f l = let rec go i = function [] -> None | x::r -> (match f i x with None -> go (i+1) r | s -> s) in go 0 l
end
E2
ocamlopt -c compat.ml; L=
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
  [ -f $m.mli ] && ocamlopt -open Compat -w -a -c $m.mli
  ocamlopt -open Compat -w -a -c $m.ml; L="$L $m.cmx"
done
ocamlopt -o ref compat.cmx $L; sha256sum ref
