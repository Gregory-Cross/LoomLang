"""Same mathematical certificate for all four program representations."""
import json
def graph(l,r,rows,matching,A,B):
 return dict(l=l,r=r,rows=rows,M=matching,A=A,B=B)
def tight(c):
 l,r=c['l'],c['r'];rows=c['rows'];M=c['M'];A=set(c['A']);B=set(c['B'])
 if len(rows)!=l or len(M)!=l:return False
 if any(not 0<=i<l for i in A) or any(not 0<=j<r for j in B):return False
 if any(any(not 0<=j<r for j in row) or len(row)!=len(set(row)) for row in rows):return False
 pairs=[(i,j) for i,j in enumerate(M) if j!=r]
 if any(not 0<=j<r or j not in rows[i] for i,j in pairs):return False
 if len({j for i,j in pairs})!=len(pairs):return False
 if any(i not in A and j not in B for i,row in enumerate(rows) for j in row):return False
 return len(pairs)==len(A)+len(B)
def cases():
 def row(id,family,c,expected=1):
  assert tight(c)==bool(expected),(id,c)
  return dict(id=id,family=family,expected=expected,**c)
 sample=graph(4,4,[[0,1],[1,2],[2],[2]],[0,1,2,4],[0,1],[2])
 yield row('mixed4','small',sample)
 yield row('empty','small',graph(0,0,[],[],[],[]))
 yield row('zero-left','small',graph(0,4,[],[],[],[]))
 yield row('isolated4','small',graph(4,4,[[]]*4,[4]*4,[],[]))
 yield row('rect4x8','small',graph(4,8,[list(range(8)) for _ in range(4)],list(range(4)),list(range(4)),[]))
 for n in (2,4,8,16,32,64):
  left=n in (2,8,32)
  yield row(f'dense{n}-'+('L' if left else 'R'),'dense',graph(n,n,[list(range(n)) for _ in range(n)],list(range(n)),list(range(n)) if left else [],[] if left else list(range(n))))
  if n in (4,16):
   yield row(f'dense{n}-L','dense-control',graph(n,n,[list(range(n)) for _ in range(n)],list(range(n)),list(range(n)),[]))
 for n in (4,8,16,32,64,128):
  yield row(f'sparse{n}','sparse',graph(n,n,[[i] for i in range(n)],list(range(n)),list(range(n)),[]))
 bad=dict(sample,M=[2,1,2,4])
 yield row('bad-nonedge','wrong',bad,0)
 yield row('bad-duplicate','wrong',dict(sample,M=[1,1,2,4]),0)
 yield row('bad-cover','wrong',dict(sample,A=[0,1],B=[3]),0)
 yield row('bad-size','wrong',dict(sample,A=[0,1,2],B=[2]),0)
if __name__=='__main__':
 for r in cases():print(json.dumps(r,separators=(',',':')))
