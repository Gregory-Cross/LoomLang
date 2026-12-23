"""Checks of the author's extract.py (the result itself). Uses the command line for the documented path, the imported function for volume."""
import sys,json,random,subprocess,os,itertools
sys.path[:0]=['x','../../ev']
from integrate import extract,encode
from interp import *;from oracle import ARITY,expect,Z;from gen import G
from build import *
from loomrun import run
L=json.load(open('L.json'));N=sorted(L['program']['definitions']);r=random.Random(5)
def cli(src,*a):
    if os.path.exists('x/o.json'):os.remove('x/o.json')
    p=subprocess.run([sys.executable,'x/extract.py',src,a[0],'x/o.json',*a[1:]],capture_output=True,text=True)
    return p.returncode,(open('x/o.json','rb').read() if os.path.exists('x/o.json') else None),p.stderr.strip().splitlines()[-1:]
def shuf(o,deep):
    if type(o) is dict:
        k=list(o);r.shuffle(k);return {x:shuf(o[x],deep) if deep else o[x] for x in k}
    return o
bad=dict(order=0,repeat=0,libtop=0,deep=0,idem=0,merge=0,cli=0);n=0
for t in range(400):
    w=r.sample(N,r.randint(1,8));e=w[0];b=encode(extract(L,w,e));n+=1
    q=w[:];r.shuffle(q);bad['order']+=encode(extract(L,q,e))!=b
    bad['repeat']+=encode(extract(L,q+w,e))!=b
    L2={k:L[k] for k in r.sample(list(L),len(L))};L2['declarations']=r.sample(L['declarations'],4);L2['pool']=shuf(L['pool'],0);L2['program']={'definitions':shuf(L['program']['definitions'],0),'entry':'main'}
    bad['libtop']+=encode(extract(L2,w,e))!=b
    L3=json.loads(json.dumps(L2));L3['program']['definitions']=shuf(L3['program']['definitions'],1)
    x=extract(L3,w,e);bad['deep']+=json.dumps(x,sort_keys=True)!=json.dumps(json.loads(b),sort_keys=True)
    X=json.loads(b);bad['idem']+=encode(extract(X,w,e))!=b
    c=r.randint(1,len(w));A=extract(L,w[:c],e);B=extract(L,[*w[c:],e],e)
    mg={'program':{'entry':e,'definitions':{**A['program']['definitions'],**B['program']['definitions']}},'declarations':sorted(map(list,{tuple(d) for d in A['declarations']+B['declarations']})),'pool':{**A['pool'],**B['pool']},'builtin_pool':[]}
    bad['merge']+=json.dumps(mg,sort_keys=True)!=json.dumps(json.loads(b),sort_keys=True)
    if t%20==0: bad['cli']+=cli('L.json',e,*q)[1]!=b
print('extraction sets',n,'differences',bad)
print('unknown',cli('L.json','add','add','nosuch'),cli('L.json','nosuch'));print('entry not selected',cli('L.json','add','mul'));print('private',cli('L.json','ladder')[0],'legacy main',cli('L.json','main')[0]);print('old name',cli('L.json','q_add'))
# every definition extracted alone, called once from a unary main: admitted? same value and price as model?
adm=0;g=G(3)
for d in N:
    p=extract(L,[d],d);P=Pool(p['pool']);k=len(p['program']['definitions'][d]['parameters'])
    if d in ARITY: x=g.args(d,'small')
    else: x=[1]*k
    enc=lambda v:v if type(v) is int else ('t',*map(enc,v)) if type(v) is tuple else (v.c,v.j,enc(v.v))
    body=('call',d,*[('get',('v','in'),('lit',P.put(j))) for j in range(k)])
    p['program']['definitions'][ 'main0']=define('main0',['in'],body)
    doc=start(p['program']['definitions'],p['declarations'],P.p,enc(tuple(x)),W=200000,C=100000,entry='main0');o=run(doc)
    m=M(doc,cap=20000)
    try: v=show(m.fn('main0')([tuple(x)]));pr=[m.W+1,m.C]
    except (Unmatched,Cap,RecursionError) as z: v=type(z).__name__;pr=None
    good=o['status'] in('return',) and str(o['result'])==v and pr==o['paid']
    adm+=o['status'] in('return','stop','failure')
    if not good or (d in ARITY and v!=show(expect(d,x))): print('  ',d,o['status'],o['stderr'][:150],o['paid'],v[:60],pr)
print('admitted alone',adm,'of',len(N))
