import json,glob,sys,itertools; from e3 import *
d=json.load(open(glob.glob(sys.argv[1]+'/raw/school-strict.start.json')[0])); P,v,W,C=from_doc(d)
print(show(v))
z=lambda n: Case('zrow',0,n) if n>=0 else Case('zrow',1,-n-1)
def Z(x): return tuple(map(Z,x)) if type(x) in(list,tuple) else z(x)
def inp(n,A,m,c): return (n,Z(A),m,Z(c) if m==2 else (c[0],c[1],Z(c[2]),Z(c[3]),Z(c[4])))
T=[(1,[[0]],0,(1,1,[[0]],[1],())),(2,[[2,2],[2,2]],0,(1,1,[[1,1],[1,1]],[1,1],())),(1,[[0]],0,(0,1,[[0]],[1],())),(2,[[-1,0],[0,0]],1,(1,0,[[1,0],[0,1]],[0,0],[0,1])),(2,[[1,1],[1,1]],2,[-2,1]),(1,[[1]],1,(1,1,[[1]],[1],[1])),(1,[[-1]],0,(1,1,[[1]],[-1],())),(2,[[-1,0],[0,0]],1,(1,1,[[1,0],[0,1]],[-1,0],[0,1])),(1,[[-1]],0,(1,2,[[1]],[1],()))]
for t in T: print(t,P.run(inp(*t))[:3])
print('control',P.run(inp(2,[[2,1],[1,2]],0,(2,2,[[2,0],[1,2]],[4,3],())))[:3], P.run(inp(2,[[1,1],[1,1]],1,(1,1,[[1,0],[1,1]],[1,0],[1,-1])))[:3],P.run(inp(1,[[-1]],2,[1]))[:3])
