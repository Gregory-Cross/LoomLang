#!/usr/bin/env python3
"""Isolated eight matching proof/program discriminants; no edit to healthy sources or cache."""
from pathlib import Path
import tempfile,shutil,subprocess,os,json,sys,hashlib
q=Path(__file__).resolve().parent;root=q.parent
lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'
defn=[
('01 omit distinct left','Math','(ms.map Prod.fst).Nodup ∧ (ms.map Prod.snd).Nodup','True ∧ (ms.map Prod.snd).Nodup'),
('02 cover everything by fiat','Math','∀ e ∈ es, e.1 ∈ ls ∨ e.2 ∈ rs','∀ e ∈ es, e.1 ∈ ls ∨ e.2 ∈ rs ∨ True'),
('03 omit right endpoint range','Meaning','&& ltB (get e 1) r','&& true'),
('04 allow equal matching endpoint','Meaning','!eqB (get e 0) (get f 0) && !eqB (get e 1) (get f 1)','!eqB (get e 0) (get f 0) || !eqB (get e 1) (get f 1)')]
def run(src,env=None,out=None,extra=()):
  args=[str(lean),'-j1','-s65536','--root='+str(src.parent),*extra,str(src)]
  if out:args+=['-o',str(out)]
  en={**os.environ,'LEAN_PATH':str(q/'olean')};en.update(env or {})
  p=subprocess.run(['flock','-w180',str(root/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; time timeout 120s "$@"','_',*args],env=en,cwd=src.parent,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  if p.returncode in (124,137) or p.returncode<0:raise RuntimeError('cap or signal, not refusal')
  return p
def mod(m):return q/'work/Shelf4/Matching'/f'{m}.lean'
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def fail(p,tag):
 s=p.stdout.decode(errors='replace')
 assert p.returncode!=0 and 'error:' in s and not any(x in s.lower() for x in ['unknown module prefix','does not exist','out of memory','maximum heartbeats']), (tag,s[:1500])
 (q/f'fault-{tag}.log').write_text(s)
 print(tag,'proof refused actual changed text',flush=True)
def main():
 for title,m,a,b in defn:
  with tempfile.TemporaryDirectory(dir=q) as td:
   f=Path(td)/f'{m}.lean';f.write_text(replace(mod(m).read_text(),a,b));p=run(f);fail(p,title[:2])
 # Program mutant still compiles, so compare actual dumped constructors with independent healthy source stream.
 with tempfile.TemporaryDirectory(dir=q) as td:
  t=Path(td);obj=t/'olean';shutil.copytree(q/'olean',obj,copy_function=os.link)
  target=obj/'Shelf4/Matching/Program.olean';target.unlink()
  f=t/'Program.lean';s=mod('Program').read_text()
  # Change exact comparison decoder success into rejection.
  s=replace(s,'(.lit ⟨"eqResult", "yes"⟩ (.nat 1))','(.lit ⟨"eqResult", "yes"⟩ (.nat 0))')
  f.write_text(s);p=run(f,{'LEAN_PATH':str(obj)},target);assert p.returncode==0,p.stdout[:1000]
  dump=t/'Dump.lean';dump.write_text((q/'work/Dump15.lean').read_text())
  p=run(dump,{'LEAN_PATH':str(obj)},extra=('--run',));assert p.returncode==0
  a=p.stdout
  # run combines stderr timing with stdout; strip trailing time lines only by comparing content prefix.
  b=(q/'independent15.txt').read_bytes()
  assert a[:len(b)]!=b
  print('05 generated source mutant differs from independent graph',hashlib.sha256(a).hexdigest(),flush=True)
 with tempfile.TemporaryDirectory(dir=q) as td:
  f=Path(td)/'program.json';d=json.load(open(q/'delivery/shelf/program.json'));site=next(s for s,e in d['program']['definitions']['verify']['sites'].items() if e[0:2]==['prim','and']);d['program']['definitions']['verify']['sites'][site][1]='or';f.write_text(json.dumps(d))
  a=subprocess.check_output(['python','-B',str(q/'stage-narrow/reference/lean/E4-shelf/checks/read_json.py'),str(f)])
  assert a!=(q/'dump15.txt').read_bytes()
  print('06 submitted graph mutant differs from theorem graph',hashlib.sha256(a).hexdigest(),flush=True)
 # False theorem headers, actual Lean type-check (not byte pin).
 for tag,code in [('07','''example {x σ k o} (h:Runs program σ x k o) (hr:o.result=.returned (.nat 1)) :
   ∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,x=input l r g m ls rs ∧ CertGood l r g m ls rs ∧ Maximum g m ∧ m.length<m.length := ordinaryYes h hr'''),
 ('08','''example (l r:Nat)(g m:Graph)(ls rs:List Nat) :
  validB (.nat l) (.nat r) (encEdges g) (encEdges m) (encNats ls) (encNats rs)=true ↔
   CertGood l r g m ls rs ∧ m.length+1=ls.length+rs.length := verify_typed l r g m ls rs''')]:
  with tempfile.TemporaryDirectory(dir=q) as td:
   f=Path(td)/'Control.lean';f.write_text('import Shelf4.Matching.Whole\nopen LoomE4 Matching15 MatchingGenerated LoomE4.MatchingShelf\n'+code+'\n')
   fail(run(f),tag)
if __name__=='__main__':main()
