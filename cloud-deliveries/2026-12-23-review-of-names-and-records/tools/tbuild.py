# Drives build_reference.py of a playground with suites that hold refused starts.
import sys,json,hashlib,io,contextlib,subprocess
S,base,out=sys.argv[1:4]; sys.path.insert(0,f'{S}/{base}/playground/test'); sys.path.insert(0,f'{S}/{base}/reference/ocaml')
import build_reference as B; run=B.run
starts,count=run.SUITES['a3b']; plan=list(starts({})); doc=json.loads(bytes.fromhex(plan[0][3]))
def other(f): d=json.loads(json.dumps(doc)); f(d); return (plan[0][0],plan[0][1],'program',json.dumps(d,separators=(',',':')).encode().hex())
no=other(lambda d:d['context'].__setitem__('scope','elsewhere'))
rec=run.REFERENCE_RECORDS['a3b']
ev=lambda p:b''.join(subprocess.run([f'{S}/ref55/evaluator',n,o,*r],capture_output=True).stdout for n,os,*r in p for o in os)
def rr(p): b=ev(p); return {None:(len(b),hashlib.sha256(b).hexdigest())}
suites={'a3b':(plan,rec),'with refusals':(plan+[no],rr(plan+[no])),
 'FAULT should be refused but runs':(plan+[plan[0]],rr(plan+[no])),
 'FAULT should run but is refused':(plan[1:]+[no],rr(plan[1:]+[plan[0]]))}
run.SUITES={k:((lambda p:lambda _:p)(p),sum(len(x[1]) for x in p)) for k,(p,_) in suites.items()}
run.REFERENCE_RECORDS={k:r for k,(_,r) in suites.items()}
if len(sys.argv)>4: run.SUITES={'usage':(lambda _:[('a/b',('ordinary',),sys.argv[4])],1)}; run.REFERENCE_RECORDS={'usage':{None:(0,hashlib.sha256(b'').hexdigest())}}
sys.argv=['x','--ocamlopt',f'{S}/conda/envs/oc/bin/ocamlopt','--out',out]; B.main()
