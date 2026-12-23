"""Check-author-independent harmless synthetic fixtures. No native evaluator, no Lean process."""
from pathlib import Path
import argparse,json,subprocess,tempfile,shutil,sys,os,io,contextlib,importlib.util
A=argparse.ArgumentParser();A.add_argument('source',type=Path);A.add_argument('root',type=Path);A.add_argument('--patched',action='store_true');A.add_argument('--only',nargs='*');args=A.parse_args();S=args.source.resolve();R=args.root.resolve()
def call(p,*a):
 r=subprocess.run([sys.executable,'-B',str(p),*map(str,a)],capture_output=True,text=True,timeout=20);return r.returncode, (r.stdout+r.stderr)[-2500:].replace(str(p.parents[4]) if len(p.parents)>4 else '/none','[fixture]')
def module(p):
 spec=importlib.util.spec_from_file_location('guard',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
FIXES={'Q0':'control','Q1':'negative','Q2':'negative','P0':'control','P1':'negative','P2':'negative','B0':'control','B1':'negative','B2':'negative','C0':'control','C1':'negative','C2':'negative','C3':'negative','C4':'negative'}

def quote(root,k):
 e=root/'reference/lean/E3';(e/'checks').mkdir(parents=True);(e/'LoomE3').mkdir();page=root/'compiler/m2/editions/E3';page.mkdir(parents=True);shutil.copyfile(R/'compiler/m2/editions/E3/EDITION.md',page/'EDITION.md');shutil.copyfile(S/'checks/quotes.py',e/'checks/quotes.py')
 text='-- SOURCE compiler/m2/editions/E3/EDITION.md: "Failure pays nothing."\n'
 if k=='Q1':text=text.replace('nothing','everything')
 if k=='Q2':text+='-- SOURCE compiler/m2/editions/E3/EDITION.md: Missing quotation marks here.\n'
 (e/'LoomE3/T.lean').write_text(text);return call(e/'checks/quotes.py')
def pins(root,k):
 e=root/'reference/lean/E3';(e/'checks').mkdir(parents=True);page=root/'compiler/m2/editions/E3';page.mkdir(parents=True)
 for n in ('EDITION.md','descriptor.json'):shutil.copyfile(R/'compiler/m2/editions/E3'/n,page/n)
 for n in ('pins.py','pins.json'):shutil.copyfile(S/'checks'/n,e/'checks'/n)
 if k in ('P1','P2'):
  p=page/('EDITION.md' if k=='P1' else 'descriptor.json');p.write_bytes(p.read_bytes()+b'\n')
 return call(e/'checks/pins.py')
def build(root,k):
 # This deliberately exercises only the Python wrapper. No added axiom, no actual Lean source evaluated.
 (root/'T.lean').write_text('def illustrative : Nat := '+('by sorry' if k=='B1' else '0')+'\n');m=module(S/'checks/build.py')
 def stub(a,c):return (0,'axioms: '+('0' if k=='B2' else '1151')+' theorems, with those that Lean generates; none rests on more than [propext, Classical.choice, Quot.sound]\n' if 'Audit.lean' in ' '.join(a) else 'Build completed successfully.\n',1024)
 m.run=stub;s=io.StringIO()
 with contextlib.redirect_stdout(s):r=m.check(root)
 return r,s.getvalue()
def compare(root,k):
 check=root/'checks';check.mkdir();shutil.copyfile(S/'checks/compare.py',check/'compare.py');shutil.copyfile(S/'checks/starts.jsonl',check/'starts.jsonl');shutil.copyfile(S/'checks/expected.jsonl',check/'expected.jsonl')
 # Read the fixed answers only as a stub output corpus, not as new evaluator evidence.
 starts=[x for x in (check/'starts.jsonl').read_text().split('\n') if x];exp=[json.loads(x) for x in (check/'expected.jsonl').read_text().split('\n') if x];assert len(starts)==len(exp)==132
 stub=[];changed=False
 for text,row in zip(starts,exp):
  doc=json.loads(text);name=doc.get('start','');a={'start':name,'ordinary':row['ordinary'],'linked-exact':row['linked-exact']}
  for o in ('ordinary','linked-exact'):
   if 'refused' in a[o]:a[o]={'refused':'document: synthetic refused response'}
  if not changed and a['ordinary'].get('run',{}).get('end',{}).get('kind')=='return':
   if k=='C1':a['ordinary']['run']['end']['result']='review-example-different-value';changed=True
   if k=='C3':a['start']='wrong-start-identity';changed=True
  stub.append(json.dumps(a,ensure_ascii=False,separators=(',',':')))
 raw=('\n'.join(stub)+('' if k=='C4' else '\n')).encode()
 if k=='C2':raw=b'';(check/'empty.jsonl').write_bytes(b'')
 (root/'stub.out').write_bytes(raw);program=root/'stub.py';program.write_text('#!/usr/bin/env python3\nfrom pathlib import Path\nimport sys\nsys.stdout.buffer.write(Path(__file__).with_name("stub.out").read_bytes())\n');program.chmod(0o755)
 params=['--lean',program]
 if k=='C2':params+=['--evaluator','unused-stub','--starts',check/'empty.jsonl']
 return call(check/'compare.py',*params)

def main():
 results=[]
 for k,kind in FIXES.items():
  if args.only and k not in args.only:continue
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);routine={'Q':quote,'P':pins,'B':build,'C':compare}[k[0]];code,log=routine(root,k);want=code==0 if kind=='control' else code!=0
   results.append({'id':k,'control_kind':kind,'exit':code,'expected_disposition_met':want,'log':log.replace(tmp,'[fixture]').replace(sys.executable,'[python]')})
 if args.patched:assert all(r['expected_disposition_met'] for r in results),results
 print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
