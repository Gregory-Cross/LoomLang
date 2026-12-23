"""build.py REPO OUT: own Linux build of main's regular evaluator; staging and pins are run.py's, compiler is OCaml 4.14."""
import hashlib,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
repo,out=Path(sys.argv[1]),Path(sys.argv[2]); sys.path.insert(0,str(repo/'reference/ocaml')); import run as R
out.mkdir(parents=True)
locks=R.lock_entries(R.SOURCE_LOCK+R.SWITCH_LOCKS['regular'],18)
names=R.stage_sources(out,False,locks)
want=dict(locks); want.update({Path(n):R.expected_binding(n,b) for n,b in R.REGULAR_SOURCES.items()})
bad=[n for n in names if R.binding(out/n,n)!=want[Path(n)]]
assert not bad,bad
print(len(names),'staged files equal the pins of run.py')
(out/'compat.ml').write_text('''module List = struct include Stdlib.List
let find_index p l = let rec go i = function [] -> None | x::t -> if p x then Some i else go (i+1) t in go 0 l
let filter_mapi f l = List.filter_map (fun x -> x) (List.mapi f l) end\n''')
def c(*a): subprocess.run(a,cwd=out,check=True)
c('ocamlopt','-w','-a','-c','compat.ml')
for m in R.MODULES:
    for e in ('.mli','.ml'):
        if (out/(m+e)).exists(): c('ocamlopt','-w','-a','-open','Compat','-c',m+e)
c('ocamlopt','-o','evaluator','compat.cmx',*[m+'.cmx' for m in R.MODULES])
print('image',hashlib.sha256((out/'evaluator').read_bytes()).hexdigest())
