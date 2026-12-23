import json
from pathlib import Path
P=Path(__file__).parent
def chain(xs):
 t=[]
 for x in reversed(xs):t=[x,t]
 return t
def node(a):
 if not a:return []
 m=len(a)//2;return [a[m],node(a[:m]),node(a[m+1:])]
def ev1(x):
 a,b,g,rows=x
 for u,v,q,r in rows:
  if (u,v)!=(a,b) or not v or r>=v or u!=q*v+r:return 0
  a,b=v,r
 return int((a,b)==(g,0))
def avl(t):
 if not t:return 0,[],True
 k,l,r=t;hl,L,okl=avl(l);hr,R,okr=avl(r);return 1+max(hl,hr),L+[k]+R,okl and okr and abs(hl-hr)<=1 and all(x<k for x in L) and all(x>k for x in R)
def bst(t,k):return 0 if not t else int(t[0]==k or bst(t[1] if k<t[0] else t[2],k))
def prime(n):return n>1 and all(n%d for d in range(2,n))
def ev(i,x):
 if i==1:return ev1(x)
 if i==2:return bst(*x)
 if i==3:return int(x%2==0)
 if i==4:return int(avl(x)[2])
 if i==5:return next((i for i,(a,b) in enumerate(zip(*x)) if a!=b),len(x[0]))
 if i==6:return chain([k for k in range(x) if prime(k)])
 if i==7:return [sum(t['case'][2] for t in x if t['case'][1]==1),sum(t['case'][1]==0 for t in x)]
 if i==8:
  p,q=x;n=len(p);return int(len(q)==n and all(0<=a<n for a in p+q) and all(q[p[j]]==j and p[q[j]]==j for j in range(n)))
 if i==9:return chain([chain(col) for col in zip(*x)]) if x else []
 if i==10:
  a,b=x;return chain([sum(u*v for j,u in enumerate(a) for k,v in enumerate(b) if j+k==i) for i in range(len(a)+len(b)-1)]) if a and b else []
 if i==11:
  E,s,t,p=x;return int(bool(p) and p[0]==s and p[-1]==t and len(set(p))==len(p) and all([a,b] in E for a,b in zip(p,p[1:])))
 if i==12:return [x+1,x+1]
o=lambda t,v:{'case':['option',t,v]}
good=[[21,14,1,7],[14,7,2,0]]
cases={
1:[[21,14,7,good],[21,14,7,[[21,14,1,6],[14,6,2,2]]],[21,14,7,good[:1]],[21,14,7,good+[[7,0,0,0]]],[0,0,0,[]],[9,0,8,[]],[7,3,1,[[7,3,2,1],[3,1,3,0]]],[12,4,4,[[12,4,2,4]]]],
2:[[node(list(range(127))),0],[node(list(range(127))),126],[node(list(range(0,254,2))),121],[[],4],[[2,[],[]],2],[node(list(range(31))),7]],
3:[0,1,2,7,10,21],
4:[[],[1,[],[]],node([1,2,3,4,5,6,7]),[4,[2,[1,[],[]],[]],[]],[5,[3,[],[6,[],[]]],[8,[],[]]],[4,[4,[],[]],[5,[],[]]],[8,[4,[2,[],[]],[6,[5,[],[]],[]]],[12,[10,[],[]],[14,[],[]]]]],
5:[[[],[]],[[1,2],[1,2]],[[0]*80,[1]+[0]*79],[[1]*80,[1,1,2]+[1]*77],[[7]*8,[7]*7+[8]]],
6:[0,1,2,3,10,16],
7:[[],[o(0,[])],[o(1,0)],[o(1,7),o(0,[]),o(1,1),o(0,[])],[o(0,[]),o(1,22),o(1,4)]],
8:[[[],[]],[[0],[0]],[[2,0,1],[1,2,0]],[[2,0,1],[2,1,0]],[[0,0],[0,1]],[[0,1],[0]],[[1,2],[0,1]]],
9:[[],[[],[]],[[1]],[[1,2,3],[4,5,6]],[[0,5],[2,7],[9,1]]],
10:[[[],[1,2]],[[3],[4]],[[1,2],[3,4]],[[0,2,0],[1,0,3]],[[1,2,3,4],[4,3,2]]],
11:[[[],1,1,[1]],[[],1,2,[]],[[[1,2],[2,3]],1,3,[1,2,3]],[[[2,1],[2,3]],1,3,[1,2,3]],[[[1,2],[2,1],[1,3]],1,3,[1,2,1,3]],[[[1,2]],2,1,[1,2]],[[[1,3]],1,3,[1,3]]],
12:[0,1,2,7,31,127,255]}
rows=[]
for i,items in cases.items():
 for x in items:
  W,C=(30000,3000)
  if i==2:W,C=900,100
  if i==5:W,C=2000,150
  if i==12:
   bits=lambda x:max(1,x.bit_length())
   a=bits(x);z=bits(x+1);W=5+(a+1+3*(a+1)+4*bits(2*(a+3)))+2*z+3;C=z+3
  rows.append(dict(task=i,input=x,expected=ev(i,x),W=W,C=C))
(P/'HIDDEN-TESTS.json').write_text(json.dumps(rows,indent=2)+'\n')
