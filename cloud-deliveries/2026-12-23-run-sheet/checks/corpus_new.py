"""Every real run of the corpus through ask() and verdict(); compared with what the evaluator gave through a pipe."""
import sys,pickle,json,collections,pathlib,tempfile,concurrent.futures as cf
sys.path.insert(0,sys.argv[1]); import run_sheet as r
P=pathlib.Path; ev=sys.argv[2]; res=[x for x in pickle.load(open(sys.argv[3],'rb')) if x[3] is not None]
def go(x):
    suite,n,o,b,a,key,rc,out,err=x
    s,f=r.ask(b,o,ev); v,why=r.verdict(s,f)
    kind=json.loads(out.splitlines()[-1])['kind'] if out else ''
    want='refused' if rc==2 or kind=='pre-entry' else 'finished'
    return (rc,kind,v),(s['exit'],f['record'],f['stderr'])==(rc,out,err),v==want,(suite,n,o,why)
c=collections.Counter()
with cf.ThreadPoolExecutor(8) as e:
    for k,same,ok,info in e.map(go,res):
        c[k+(same,ok)]+=1
        if not(same and ok): print('DIFF',k,same,ok,info)
for k,v in sorted(c.items(),key=str): print(v,k)
print(sum(c.values()),'runs')
