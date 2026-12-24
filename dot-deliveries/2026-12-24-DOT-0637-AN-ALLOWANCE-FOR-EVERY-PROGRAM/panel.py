"""Friendly constructive graph examples only. No general search."""
import pathlib,json,sys,hashlib
D=pathlib.Path(__file__).parent
def finite(n):
 return dict(question=dict(n=n,s=1,t=n,edges=[[i,i+1,1]for i in range(1,n)],claim='distance',distance=n-1),evidence=dict(S=[1]*n,T=[1]*n,P=list(range(n)),path=list(range(1,n))))
def cycle(n):
 edges=[[i,(i+1)%n]for i in range(n)]
 rot=[[2*i,2*((i-1)%n)+1]for i in range(n)]
 faces=[list(range(0,2*n,2)), [1]+list(range(2*n-1,1,-2))]
 darts=[None]*(2*n)
 for v,row in enumerate(rot):
  for j,di in enumerate(row):darts[di]=[v,j,None,None,di^1]
 for h,row in enumerate(faces):
  for j,di in enumerate(row):darts[di][2:4]=[h,j]
 forest=[[0,0,n]]+[[0,i,i-1]for i in range(1,n)]
 return dict(question=dict(n=n,edges=edges,claim='planar'),evidence=dict(rotations=rot,darts=darts,faces=faces,forest=forest))
def freeze():
 rows=[]
 for name,f,ns in [('09',finite,(2,3,4,6,10)),('11',cycle,(3,4,5,6,8))]:
  for n in ns:rows.append(dict(number=name,n=n,data=f(n)))
 return rows
if __name__=='__main__':print(json.dumps(freeze(),separators=(',',':')))
