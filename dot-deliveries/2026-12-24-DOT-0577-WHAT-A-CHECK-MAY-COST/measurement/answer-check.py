"""Supplement, after paid-cost panel: independently query projection result only; do not publish raw records."""
import json,subprocess,sys
import measure as M
from late import late
def check(p,v,k,i,expected,grant):
 b=M.make_start(p,v,4,k+'-'+i,grant)
 a=subprocess.run([str(M.Q.parent/'q0575/work/eval4/evaluator'),'cost/'+k+'-'+i,'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=12)
 assert a.returncode==0 and not a.stderr
 assert len(a.stdout)<=32*1024*1024
 r=json.loads(a.stdout.splitlines()[-1]);assert r['kind']=='public-projection'
 actual=r['projection'].get('result')
 assert actual==expected,(i,actual)
 print(i,'expected answer matched',len(a.stdout),M.sha(a.stdout))
p=M.construct08()
def pc(g,q,k,t):return ('case','claim',3,0,('case','pcert',2,1,(g,((q,k,t,('case','pcert',2,0,())),))))
for i,(v,g,a) in enumerate([((5,pc(2,2,2,2)),(5646,388),'prime.0(⟨⟩)'),((21,('case','claim',3,1,(3,7))),(687,42),'composite.0(⟨⟩)'),((65537,pc(2,2,16,32768)),(111226,6870),'truth.0(⟨⟩)')],1):
 check(p,v,'08','reader-'+str(i),a,dict(zip(('W','C'),g)))
for i,v in late():check(p,v,'08','late-'+i,'truth.0(⟨⟩)',{'W':10000000,'C':10000000})
for k,i,v,g in M.panel():
 if k=='08' and (i=='fresh-63'):check(p,v,k,i,'prime.0(⟨⟩)',g)
