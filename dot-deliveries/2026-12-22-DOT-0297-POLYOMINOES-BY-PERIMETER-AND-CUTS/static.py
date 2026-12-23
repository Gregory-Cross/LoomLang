"""Bounded static E3 checks, independent of the AST's dynamic logical meter."""
import json
from pathlib import Path
from functools import lru_cache
d=json.loads(Path('start-6.json').read_text())
defs=d['program']['definitions']; edges={name:set() for name in defs};self_calls=0
def scan(name,s,tail):
    global self_calls
    nodes=defs[name]['sites'];op,*a=nodes[s]
    if op=='call':
        f,args=a
        if f==name:
            assert tail,'non-tail self-call';self_calls+=1
        else:edges[name].add(f)
        for x in args:scan(name,x,False)
    elif op=='let':scan(name,a[0],False);scan(name,a[1],tail)
    elif op=='case_of':
        scan(name,a[0],False)
        for _,x in a[2]:scan(name,x,tail)
        scan(name,a[3],tail)
    elif op in ('prim','get','length'):
        args=a[1] if op=='prim' else a
        for x in args:
            z=x
            while nodes[z][0]=='let':z=nodes[z][2]
            assert nodes[z][0]!='case_of','B14 direct analysis operand'
            scan(name,x,False)
    elif op=='tuple':
        for x in a[0]:scan(name,x,False)
    else:assert op in ('literal','local')
for name,f in defs.items():scan(name,f['root'],True)
def rank(name,seen):
    assert name not in seen,'non-self cycle'
    return 1+max((rank(f,seen|{name}) for f in edges[name]),default=0)
def jsondepth(x):
    if type(x)==dict:return 1+max(map(jsondepth,x.values()),default=0)
    if type(x)==list:return 1+max(map(jsondepth,x),default=0)
    return 0
peak=rank('main',set());assert peak<=64
print('nonself call depth bound',peak,'self calls all whole-result',self_calls,'JSON depth',jsondepth(d))
for n in range(1,7):
    b=Path('start-'+str(n)+'.json').read_bytes()
    p=json.loads(b);assert p['program']==d['program']
    assert len(b)<=8000000 and b[-1:]==b'\n' and jsondepth(p)<=64
    assert len({json.dumps(v,sort_keys=True) for v in p['pool'].values()})==len(p['pool'])
    assert p['pool'][p['admissions'][p['offered'][0]]]==n
    assert p['selection']==['main','entry',1] and p['grant']=={}
    print(n,'bytes',len(b),'pool entries',len(p['pool']))
print('nonself edges',json.dumps({k:sorted(v) for k,v in sorted(edges.items())},sort_keys=True))
