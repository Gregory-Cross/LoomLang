"""Build isolated regular-source twins, no edits to source/official pins."""
import pathlib,hashlib,runpy,subprocess,sys,shutil,json,os,time
q=pathlib.Path(__file__).resolve().parents[1]
mods=("nat","json","json_in","probe_switch","core","resolved_graph","arithmetic","program","admission","driver")
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stage(ed):
 out=q/('reg-'+ed);out.mkdir(exist_ok=True)
 r=runpy.run_path(str(q/ed/'reference/ocaml/run.py'))
 locks=r['lock_entries'](r['SOURCE_LOCK']+r['SWITCH_LOCKS']['regular'],18)
 for p,want in locks.items():
  raw='probe_switch_regular.ml' if p.name=='probe_switch.ml' else p
  assert r['binding'](q/ed/'reference/ocaml/src'/raw,p.as_posix())==want
 names=r['stage_sources'](out,False,locks)
 for n in names:
  want=r['expected_binding'](n,r['REGULAR_SOURCES'][n]) if n in r['REGULAR_SOURCES'] else locks[pathlib.Path(n)]
  assert r['binding'](out/n,n)==want,n
 # exact Linux compatibility used by bound quickstart (read in full)
 (out/'compat.ml').write_text('''module List = struct
include Stdlib.List
let find_index f l = let rec go i = function [] -> None | x::r -> if f x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = let rec go i a = function [] -> rev a | x::r -> go (i+1) (match f i x with None -> a | Some y -> y::a) r in go 0 [] l
end
''')
 return out
def replace_one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def make(ed):
 base=stage(ed);out=q/('twin-'+ed);out.mkdir(exist_ok=True)
 for p in base.glob('*.ml*'):
  s=p.read_text()
  for key,value in {'input_bound':4096,'depth_bound':12,'walk_bound':24,'form_bound':8,'event_bound':8,'digits_bound':8}.items():
   import re
   s,n=re.subn(r'(?m)^(\s*let '+key+r' = )[0-9_]+$',lambda m:m[1]+str(value),s)
   if n: print(ed,p.name,key,value,flush=True)
  (out/p.name).write_text(s)
 return out
def build(out,changed=None):
 def cc(*args):subprocess.run(['ocamlc',*args],cwd=out,check=True,timeout=60)
 if changed is None:
  cc('-c','compat.ml')
  for m in mods:
   if (out/(m+'.mli')).exists():cc('-open','Compat','-c',m+'.mli')
   cc('-open','Compat','-c',m+'.ml')
 else:
  cc('-open','Compat','-c',changed+'.ml')
 cc('-o','evaluator','compat.cmo',*(m+'.cmo' for m in mods))
if __name__=='__main__':
 ed=sys.argv[1];t=time.monotonic();p=make(ed);build(p);print('elapsed',time.monotonic()-t,flush=True)
