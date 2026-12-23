"""Stage the reference evaluator with its own run.py and compile it with a local ocamlopt.
usage: build.py REPOSITORY NEW_FOLDER   (then checks one recorded suite digest)"""
import sys,subprocess,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
repo,out=Path(sys.argv[1]),Path(sys.argv[2]); sys.path.insert(0,str(repo/'reference/ocaml'))
import run
out.mkdir(parents=True)
locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS["regular"],18) if len(sys.argv)<4 else None
if locks is not None: run.stage_sources(out,False,locks)
shim='''module List=struct include Stdlib.List
let is_empty=function []->true|_->false
let find_mapi f l=let rec go i=function []->None|x::r->(match f i x with None->go(i+1) r|s->s) in go 0 l
let filter_mapi f l=Stdlib.List.filter_map (fun x->x) (Stdlib.List.mapi f l)
let find_index p l=let rec go i=function []->None|x::r->if p x then Some i else go(i+1) r in go 0 l
end
module In_channel=Stdlib.In_channel
'''
(out/'compat414.ml').write_text(shim)
fs=[n for m in run.MODULES for n in ([m+'.mli'] if m in run.INTERFACES else [])+[m+'.ml']]
subprocess.run(['ocamlopt','-w','-a','-c','compat414.ml'],cwd=out,check=True)
subprocess.run(['ocamlopt','-w','-a','-open','Compat414','-c',*fs],cwd=out,check=True)
subprocess.run(['ocamlopt','-o','evaluator','compat414.cmx',*(m+'.cmx' for m in run.MODULES)],cwd=out,check=True)
if locks is not None:
  for suite in ('a3b','b14','b16'):
    starts,count=run.SUITES[suite]; h=hashlib.sha256();n=0;k=0
    for name,obs,*rest in starts({}):
      for o in obs:
        r=subprocess.run([str((out/'evaluator').resolve()),name,o,*rest],capture_output=True,stdin=subprocess.DEVNULL,check=True); h.update(r.stdout);n+=len(r.stdout);k+=1
    print(suite,k,n,'recorded digest' if (n,h.hexdigest())==run.REFERENCE_RECORDS[suite][None] and k==count else 'DIFFERENT')
