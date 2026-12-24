import json,subprocess,sys
import measure as M
import old_bound as B
from refined import refined
L=('case','pcert',2,0,())
def cert(g,rows):return ('case','pcert',2,1,(g,tuple(rows)))
def claim(c):return ('case','claim',3,0,c)
inputs=[
 ((11,claim(cert(2,[(2,1,5,L),(5,1,2,cert(2,[(2,2,2,L)]))]))),(20409,1464),(4,0,2,2,3),'prime.0(⟨⟩)'),
 ((49,('case','claim',3,1,(7,7))),(758,46),(6,1,0,0,0),'composite.0(⟨⟩)'),
 ((17,claim(cert(3,[(2,4,8),(2,4,8,65536)]))),(174127,10761),(17,0,1,1,2),'truth.0(⟨⟩)'),
 ((65536,),(390,40),(17,2,0,0,0),'truth.0(⟨⟩)')]
P=M.load(M.D/'P08-reconstructed.json')
for j,(v,g,s,e) in enumerate(inputs,1):
 assert B.bound(v)==g and B.size(v)==s
 for obs in ('ordinary','linked-exact'):
  key='08-reader-'+str(j)
  b=M.make_start(P,v,4,key,dict(zip(('W','C'),g)))
  a=subprocess.run([str(M.Q.parent/'q0575/work/eval4/evaluator'),'cost/'+key,obs,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12)
  r=dict(id=j,observer=obs,size=s,grant=g,refined=refined(v),exit=a.returncode,record_bytes=len(a.stdout),record_sha=M.sha(a.stdout),start_sha=M.sha(b))
  if a.returncode or a.stderr:r['status']='refused-or-fault'
  elif len(a.stdout)>32*1024*1024:r['status']='cap'
  else:
   paid=[0,0];last={}
   for l in a.stdout.splitlines():
    last=json.loads(l);paid=last.get('committed_pair',paid)
   r.update(paid=paid,remaining=[x-y for x,y in zip(g,paid)],complete=last.get('kind')=='public-projection',expected=last.get('projection',{}).get('result')==e)
   r['status']='pass' if r['complete'] and r['expected'] else 'difference'
  print(json.dumps(r),flush=True)
