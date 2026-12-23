from pathlib import Path
import json
from values import Graph,serial
P=Path(__file__).parent
V=lambda x:['var',x]
L=lambda x:['lit',x]
C=lambda f,*x:['call',f,*x]
G=lambda a,i:['get',a,L(i) if type(i)==int else i]
N=lambda a:['length',a]
A=lambda a,b:['add',a,b]
S=lambda a,b:['sub',a,b]
T=lambda *a:['tuple',*a]
B=lambda n,a,b:['let',n,a,b]
Q=lambda a,ch,j,y,n:['choose',a,ch,[[j,y]],n]
LT=lambda a,b,y,n:Q(['compare',a,b],'order',0,y,n)
EQ=lambda a,b,y,n:Q(['compare',a,b],'order',1,y,n)
F=lambda ps,body:dict(params=ps.split(),body=body)
def defs(task,mode):
 d={'eqtest':F('a b',Q(['equal',V('a'),V('b')],'truth' if mode=='bool' else 'option',1 if mode=='bool' else 0,L(1),L(0)))}
 x=V('x');i=V('i');j=V('j');n=V('n');A0=V('A')
 if task in ('lists','matrices','trees'):
  d['main']=F('x',C('eqtest',G(x,0),G(x,1)))
 elif task=='set':
  d['seen']=F('A i j',LT(j,i,EQ(C('eqtest',G(A0,j),G(A0,i)),L(1),L(1),C('seen',A0,i,A(j,L(1)))),L(0)))
  again=C('unique',A0,A(i,L(1)),n)
  d['unique']=F('A i n',LT(i,n,EQ(C('seen',A0,i,L(0)),L(1),again,T(G(A0,i),again)),L([])))
  d['main']=F('x',C('unique',x,L(0),N(x)))
 elif task=='lookup':
  E=V('E');q=V('q');r=V('r')
  d['find']=F('E q i',LT(i,N(E),B('r',G(E,i),EQ(C('eqtest',G(r,0),q),L(1),['case','option',1,G(r,1)],C('find',E,q,A(i,L(1))))),L({'case':['option',0,[]]})))
  d['main']=F('x',C('find',G(x,0),G(x,1),L(0)))
 elif task=='checker':
  d['main']=F('x',C('eqtest',T(A(G(x,0),G(x,1)),S(G(x,0),G(x,1))),G(x,2)))
 else:raise ValueError(task)
 return d
tag=lambda x:{'case':['key',1,x]}
fixtures={
 'lists':[[1,2,3,5],[1,2,3,5]],
 'matrices':[[[1,2],[3,4]],[[1,2],[3,4]]],
 'trees':{'dag_control':{'depth':6,'leaf':7}},
 'set':[[1,2],[2,1],[1,2],[3,0]],
 'lookup':[[[tag([1,2]),8],[tag([2,1]),9],[tag([2,1]),10]],tag([2,1])],
 'checker':[5,2,[7,4]]}
expected={'lists':1,'matrices':1,'trees':1,'set':[[1,2],[[2,1],[[3,0],[]]]],'lookup':{'case':['option',1,9]},'checker':0}
def inp(g,t):
 if t=='trees':return g.tup((g.shared(6,7),g.copied(6,7)))
 return g.build(fixtures[t])
if __name__=='__main__':
 p=P/'programs';p.mkdir(exist_ok=True)
 for t in fixtures:
  for m in ('bool','evidence'):
   (p/f'{t}-{m}.json').write_text(json.dumps({'task':t,'mode':m,'declarations':{'key':2},'input':fixtures[t],'definitions':defs(t,m)},separators=(',',':'))+'\n')
