"""Stage the regular sources with the repository's own run.py functions and compile them with the system OCaml.
usage: build_linux.py REFERENCE_OCAML_DIR OUT"""
import sys,subprocess,hashlib
from pathlib import Path
src,out=Path(sys.argv[1]),Path(sys.argv[2]); sys.path.insert(0,str(src)); sys.dont_write_bytecode=True
import run as R
out.mkdir()
locks=R.lock_entries(R.SOURCE_LOCK+R.SWITCH_LOCKS["regular"],18)
names=R.stage_sources(out,False,locks)
exp=dict(locks)
for n,b in R.REGULAR_SOURCES.items(): exp[Path(n)]=R.expected_binding(n,b)
assert all(R.binding(out/n,n)==exp[Path(n)] for n in names),"staged bytes differ from the lock"
print(len(names),"staged regular sources equal the repository's lock")
compat=out/"compat.ml"
compat.write_text("""module List = struct include Stdlib.List
let find_index p l = let rec go i = function [] -> None | x :: r -> if p x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = filter_map (fun x -> x) (mapi f l)
let find_mapi f l = let rec go i = function [] -> None | x :: r -> (match f i x with None -> go (i+1) r | s -> s) in go 0 l
let is_empty = function [] -> true | _ -> false end
""")
order=[]
for m in R.MODULES:
    if m+".mli" in map(str,names): order.append(m+".mli")
    order.append(m+".ml")
extra=sys.argv[3:]
subprocess.run(["ocamlfind","ocamlopt","-c","compat.ml"],cwd=out,check=True)
r=subprocess.run(["ocamlfind","ocamlopt","-o","evaluator","compat.cmx","-open","Compat",*order],cwd=out,capture_output=True,text=True)
print(r.stderr[-3000:]); print("exit",r.returncode)
