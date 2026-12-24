"""One postorder width/count pass; original formula retained, per-subtree bound optional."""
import old_bound as B
from functools import lru_cache
component=lru_cache(None)(B.components)
def cert_tree(n,c,bins):
 # returns width of original certificate content; candidate n counted in this node's D.
 i=B.is_tag(c,'pcert',2,1)
 if not i:
  wc=B.width(c);d=max(3,B.width(n),wc);bins.setdefault(d,[0,0,0])[0]+=1
  return wc
 p=c[4];r=0
 if B.istuple(p) and len(p)==2 and B.istuple(p[1]):
  g,fs=p;r=len(fs);w=max(B.bits(2),B.width(g),B.bits(r))
  for row in fs:
   if B.istuple(row) and len(row)==4:
    q,k,t,child=row
    w=max(w,B.bits(4),B.width(q),B.width(k),B.width(t),cert_tree(q,child,bins))
   else:w=max(w,B.width(row))
 else:w=B.width(c)
 d=max(3,B.width(n),w)
 C=bins.setdefault(d,[0,0,0]);C[1]+=1;C[2]+=r
 return w
def refined(v):
 if not (B.istuple(v) and len(v)==2 and B.is_tag(v[1],'claim',3,0)):return B.bound(v)
 n,c=v[0],v[1][4];bins={}
 w=cert_tree(n,c,bins);D=max(3,B.bits(2),B.width(n),w)
 total=component(D)['check0']
 for d,(l,i,r) in bins.items():
  a=component(d);total=B.plus(total,B.times(l,a['leaf']),B.times(i,a['internal']),B.times(r,a['row']))
 return total
