"""python3 try30.py mine|outside : every question on a program, against the answers frozen in questions.py; then broken shapes."""
import sys;sys.path.insert(0,'.')
from common import *;from questions import *
import time
mode=sys.argv[1];t=json.load(open(sys.argv[2]));t.setdefault('builtin_pool',[])
prof='a4-pair'
def V(n,rows,kind,ev):
    v=value(n,rows,'solution' if kind==Y else 'none',ev)
    if mode=='mine':return v
    return (n,v[1],1,1,tuple(map(z,ev[0])),ev[1]) if kind==Y else (n,v[1],1,2,tuple(map(z,ev)),1)
yes={Y:'linear.0(⟨⟩)',N:'linear.1(⟨⟩)'} if mode=='mine' else {Y:1,N:2}
no='truth.0(⟨⟩)' if mode=='mine' else 0
wrong=0;tot=0
for name,n,rows,kind,ev in Q:
    r=run(start(t,V(n,rows,kind,ev)));ok=r[0]==yes[kind];wrong+=not ok;tot+=1
    if len(sys.argv)>3 or not ok:print('ok' if ok else 'WRONG',name,r[0],r[1])
print('questions',tot,'wrong',wrong)
bad=0
for why,n,rows,kind,ev in WRONG:
    r=run(start(t,V(n,rows,kind,ev)));ok=r[0]==no;bad+=not ok
    if len(sys.argv)>3 or not ok:print('ok' if ok else 'WRONG',why,r[0],r[1])
print('wrong evidence',len(WRONG),'not refused',bad)
# broken shapes: whatever comes back, it must not be a yes
s=lambda j,v:R_.tag('signed',j,v)
import run as R_
g=value(2,[[1,2,1],[3,-1,0]],'solution',([1,3],7));h=value(2,[[1,2,3],[2,4,7]],'none',[-2,1])
if mode=='mine':
    shapes={'not a tuple':5,'two fields':g[:2],'four fields':g+(0,),'unknowns no number':((),)+g[1:],'one unknown fewer':(1,)+g[1:],'one more':(3,)+g[1:],
    'row without right side':(2,(g[1][0],g[1][1][:2]),g[2]),'row too long':(2,(g[1][0],g[1][1]+(z(0),)),g[2]),'plain number in a row':(2,(g[1][0],(3,z(-1),z(0))),g[2]),
    'signed of a tuple':(2,((s(0,()),)+g[1][0][1:],g[1][1]),g[2]),'sign of another choice':(2,((R_.tag('option',0,1),)+g[1][0][1:],g[1][1]),g[2]),
    'rows no tuple':(2,7,g[2]),'evidence a number':(2,g[1],3),'evidence of three':(2,g[1],R_.tag('evidence',0,g[2][3]+(1,))),'denominator a tuple':(2,g[1],R_.tag('evidence',0,(g[2][3][0],()))),
    'other kind of evidence':(2,g[1],R_.tag('evidence',1,g[2][3])),'multipliers a number':(2,h[1],R_.tag('evidence',1,9)),'multiplier unsigned':(2,h[1],R_.tag('evidence',1,(z(-2),1))),
    'row too long in none':(2,(h[1][0]+(z(5),),h[1][1]),h[2]),'last row short in none':(2,(h[1][0],h[1][1][:2]),h[2]),'unknowns no number, none':((),h[1],h[2]),'rows empty, unknowns a tuple':((),(),R_.tag('evidence',0,((),1)))}
    got={k:run(start(t,v))[0] for k,v in shapes.items()}
    print('shapes',len(got),'yes among them',[k for k,v in got.items() if str(v).startswith('linear')],set(map(str,got.values())))
    m=((2,((s(1,0),z(2),z(1)),),R_.tag('evidence',0,((s(1,0),z(1)),2))),'linear.0(⟨⟩)');r=run(start(t,m[0]));print('minus zero counts as zero:',r[0]==m[1])
