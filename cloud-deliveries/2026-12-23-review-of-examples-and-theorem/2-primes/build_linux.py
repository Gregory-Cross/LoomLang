"""Stage and build a reference evaluator on Linux. usage: build_linux.py REFDIR OUT"""
import sys,importlib.util,pathlib,subprocess
ref=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir()
sys.dont_write_bytecode=True
sp=importlib.util.spec_from_file_location('run',ref/'run.py');R=importlib.util.module_from_spec(sp);sys.modules['run']=R;sp.loader.exec_module(R)
R.stage_sources(out,False,R.lock_entries(R.SOURCE_LOCK+R.SWITCH_LOCKS['regular'],18))
(out/'compat.ml').write_text('module List = struct include List let find_index p l = let rec go i = function [] -> None | x :: t -> if p x then Some i else go (i+1) t in go 0 l let filter_mapi f l = List.filter_map (fun x -> x) (List.mapi f l) let is_empty l = (l = []) end\n')
order=[]
for m in R.MODULES:
    if (out/(m+'.mli')).exists(): order.append(m+'.mli')
    order.append(m+'.ml')
subprocess.run(['ocamlfind','ocamlopt','-c','compat.ml'],cwd=out,check=True)
r=subprocess.run(['ocamlfind','ocamlopt','-O3','-package','zarith','-linkpkg','-w','-a','-o','evaluator','compat.cmx','-open','Compat',*order],cwd=out,capture_output=True,text=True)
print(r.returncode,(r.stdout+r.stderr)[-1500:])
