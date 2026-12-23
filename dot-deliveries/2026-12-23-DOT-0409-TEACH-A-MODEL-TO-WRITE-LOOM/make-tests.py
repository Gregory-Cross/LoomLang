import json
from math import gcd,prod
from pathlib import Path
P=Path(__file__).parent
def chain(a):
 r=[]
 for x in reversed(a):r=[x,r]
 return r
def tree(t):
 if len(t)==1:return [t[0]]
 return sum([tree(x) for x in t],[])
def leaves(t):return [] if not t else t if len(t)==1 else leaves(t[0])+leaves(t[1])
cases={
1:[[],[0],[1,2,3],[7,0,7,2],[31,1,2,0,5]],
2:[[],[0],[3,3],[9,2,8,9],[1,2,4,8,16]],
3:[chain(x) for x in ([],[0],[1,2],[7,7,0,3],[1,2,3,4,5])],
4:[[[],[]],[[1],[]],[[0,2,2,5],[2,0,3]],[[3,1],[0]],[[1,3],[1]],[[1,3],[2,0]]],
5:[[0,0],[0,7],[9,0],[6,4],[21,14],[17,13]],
6:[[[],0],[[5],5],[[5],0],[[[1],[2]],2],[[[1],[[],[4]]],4],[[[1],[[],[4]]],3]],
7:[[1,[]],[0,[]],[12,[2,2,3]],[12,[2,6]],[6,[1,6]],[8,[2,3]],[0,[0]]],
8:[[[],0],[[0],0],[[1,2,1,1],1],[[4,3],2],[[6,6,7,6],6]],
9:[[[],[]],[[1],[0]],[[1,2],[3,4]],[[0,3,2],[5,0,4]],[[6,7],[2,3]]],
10:[[0,0],[1,0],[1,1],[9,3],[15,3],[16,3],[16,4],[8,3]]}
def ev(i,x):
 if i==1:return sum(x)
 if i==2:return max(x,default=0)
 if i==3:
  a=[]
  while x:a.append(x[0]);x=x[1]
  return chain(a[::-1])
 if i==4:
  a,b=x;return int(len(b)==max(0,len(a)-1) and all(a[j+1]>=a[j] and b[j]==a[j+1]-a[j] for j in range(len(a)-1)))
 if i==5:return gcd(*x)
 if i==6:return int(x[1] in leaves(x[0]))
 if i==7:return int(all(f>=2 for f in x[1]) and prod(x[1])==x[0])
 if i==8:return x[0].count(x[1])
 if i==9:return sum(a*b for a,b in zip(*x))
 if i==10:return int(x[1]**2<=x[0]<(x[1]+1)**2)
r=[dict(task=i,input=x,expected=ev(i,x),W=250000,C=30000) for i,a in cases.items() for x in a]
(P/'HIDDEN-TESTS.json').write_text(json.dumps(r,indent=2)+'\n')
