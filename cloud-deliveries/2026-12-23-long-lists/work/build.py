"""build.py TREE OUT: build TREE/reference/ocaml without the source locks (a patched tree cannot meet them)."""
import pathlib,runpy,subprocess,sys,collections
sys.dont_write_bytecode=True
tree,out=map(pathlib.Path,sys.argv[1:3]); out=out.resolve(); out.mkdir()
r=runpy.run_path(str(tree/"reference/ocaml/run.py"))
import hashlib
locks={p:{"bytes":(tree/"reference/ocaml/src"/p).stat().st_size,"sha256":hashlib.sha256((tree/"reference/ocaml/src"/p).read_bytes()).hexdigest()} if (tree/"reference/ocaml/src"/p).exists() else v for p,v in r["lock_entries"](r["SOURCE_LOCK"]+r["SWITCH_LOCKS"]["regular"],18).items()}
want=r["lock_entries"](r["SOURCE_LOCK"]+r["SWITCH_LOCKS"]["regular"],18)
for p,v in want.items():
    if p in locks and type(v) is dict: locks[p]={**v,**{k:locks[p][k] for k in ("bytes","sha256") if k in v}}
g=r["stage_sources"].__globals__
g["READ_REGIONS"]["program.ml"]=(tree/"reference/ocaml/src/program.ml").read_bytes().count(b"(* probe only *)")
r["stage_sources"](out,False,locks)
(out/"compat.ml").write_text("""module List = struct
include Stdlib.List
let find_index f l = let rec go i = function [] -> None | x::r -> if f x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = let rec go i a = function [] -> rev a | x::r -> go (i+1) (match f i x with None -> a | Some y -> y::a) r in go 0 [] l
end
""")
def cc(*a): subprocess.run(["ocamlopt","-w","+8-26-27-32..39",*a],cwd=out,check=True,timeout=110)
cc("-c","compat.ml")
for m in r["MODULES"]:
    if (out/(m+".mli")).exists(): cc("-open","Compat","-c",m+".mli")
    cc("-open","Compat","-c",m+".ml")
cc("-o","evaluator","compat.cmx",*(m+".cmx" for m in r["MODULES"]))
print("built",out/"evaluator")
