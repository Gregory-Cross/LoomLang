"""The author's panel and starts against our solver and evaluator; the five starts the author could not finish; empty board alone, with output size.
usage: close.py SRC"""
from common import *
from ttt import graph
from price_bound import bound
import subprocess,time
from collections import Counter
tup=lambda x:tuple(map(tup,x)) if type(x) is list else x
P=prog(); c=Counter(); rows={}
for f in ('PREDICTIONS','TTT-PREDICTIONS','SCALE-NATIVE'):
    for l in open(os.path.join(SRC,'restored',f+'.jsonl')): q=json.loads(l); rows[q['key']]=q
for r in json.load(open(os.path.join(SRC,'restored','PANEL.json'))):
    x=tup(r['input']); q=P.run(x); assert verdict(q)==(r['expected'] or 0),r['key']; p=rows[r['key']]
    if p['status']=='MODEL_RETURN': assert (p['W'],p['C'],p['E'])==q[2:],r['key']; c['panel: verdict and price agree']+=1
    else: c['panel: '+p['status']+' '+r['key']]+=1
    R,C,s,w=x if len(x)==4 else (0,)*4
    try: v=values(R)[s]
    except Exception: v=None
    c['panel expected %s, claim %s'%('accept' if r['expected'] else 'refuse','true or graph malformed' if v is None or v==w else 'false')]+=1
print(dict(c),flush=True)
for f in ('P1win','P2win','draw','falseP1','falseP2','wrongclaim'):
    d=json.load(open(os.path.join(SRC,'reader',f+'.json'))); print('reader',f,e3.native(d))
def path(n): return (((1,1,()),)+tuple((1,0,(i-1,)) for i in range(1,n)),((1,0,n),)+tuple((1,i,0) for i in range(1,n)),n-1,1)
X,R,s=graph((0,)*9); x=(R,cert(R),s,3); print('empty board: bound of PRICE.md W,C,E',bound(x),'used',P.run(x)[2:],flush=True)
raw=json.dumps(doc(x)).encode(); t=time.time(); p=subprocess.Popen([e3.EVAL,'rev/s','ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE); 
import threading; threading.Thread(target=lambda:(p.stdin.write(raw),p.stdin.close())).start(); n=0
while (b:=p.stdout.read(1<<20)): n+=len(b)
print('empty board: bytes of record',n,'exit',p.wait(),'seconds %.0f'%(time.time()-t),flush=True)
for k in ('ttt-prefix3','ttt-first-0','ttt-first-1','ttt-first-4','path-6671'):
    v=tup(rows[k]['input']); t=time.time(); q=e3.native(doc(v,rows[k]['W'],rows[k]['C']),timeout=900); assert q[2:]==(rows[k]['W'],rows[k]['C'],rows[k]['E']); print('NATIVE, allowance exactly the author price',k,q,'%.0fs'%(time.time()-t),flush=True)
