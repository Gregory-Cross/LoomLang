from pathlib import Path
import sys,os,csv,json,fcntl
import run as h
root=h.root
ref=h.work/'ref/evaluator'
h.work=root/'reduction-work';h.work.mkdir(exist_ok=True)
def ref_run(raw,ob):
 d=json.loads(raw);return h.run([ref,d['batch']+'/'+d['start'],ob,'program-stdin',len(raw)],ref.parent,12,raw)
def facts(p):
    ss=p.stdout.splitlines()
    term=json.loads(ss[-1]) if ss else {}
    return {'exit':p.returncode,'bytes':len(p.stdout),'sha256':h.sha(p.stdout),'max_line':max(map(len,ss),default=0),'lines':len(ss),'terminal_kind':term.get('kind'),'terminal_phase':term.get('phase'),'terminal_keys':list(term),'stop':term.get('stop'),'result_kind':term.get('result',{}).get('kind') if isinstance(term.get('result'),dict) else None,'stderr':p.stderr.decode(errors='replace')[:170]}
def one(kind,n,ob):
  raw=h.doc(kind,n,0);r=ref_run(raw,ob)
  try:
    e=h.compile_bundle(raw);_,o,_=h.prepare(raw,ob);c=h.native(e,o)
    return {'kind':kind,'n':n,'observer':ob,'reference':facts(r),'native':facts(c),'equal':r.returncode==c.returncode==0 and r.stdout==c.stdout}
  except Exception as e:return {'kind':kind,'n':n,'observer':ob,'reference':facts(r),'error':str(e)}
rows=[]
def append(row):
 rows.append(row);(h.out/'reductions.json').write_text(json.dumps(rows,indent=2)+'\n')
lo=128;hi=20000
while hi-lo>1:
 n=(hi+lo)//2
 with open(h.lock,'a') as l:
  fcntl.flock(l,fcntl.LOCK_EX);r=ref_run(h.doc('compare',n,0),'ordinary')
 f=facts(r);append({'search_n':n,'reference':f})
 if f['exit']!=0:raise RuntimeError(f)
 if f['max_line']>4000000:hi=n
 else:lo=n
for kind,ns in [('compare',[lo-1,lo,hi,hi+1]),('depth',[64,65])]:
 for n in ns:
  for ob in ['ordinary','linked-exact']:
   with open(h.lock,'a') as l:
    fcntl.flock(l,fcntl.LOCK_EX);append(one(kind,n,ob))
