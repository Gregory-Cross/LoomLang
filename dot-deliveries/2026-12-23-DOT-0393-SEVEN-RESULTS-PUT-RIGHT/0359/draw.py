"""Data-driven SVG of the verified cube, exact integer segment/rotation checks."""
from fixtures import headliners,independent
from functools import cmp_to_key
from itertools import combinations
from pathlib import Path
import xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on(a,b,c):return cross(a,b,c)==0 and min(a[0],b[0])<=c[0]<=max(a[0],b[0]) and min(a[1],b[1])<=c[1]<=max(a[1],b[1])
def intersect(a,b,c,d):return ((cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0) or on(a,b,c) or on(a,b,d) or on(c,d,a) or on(c,d,b))
def cyclic(a,b):return len(a)==len(b) and any(a==b[i:]+b[:i] for i in range(len(b)))
def main():
 n,E,_,(R,D,H,A)=dict(headliners())['cube']
 xy=((70,70),(350,70),(350,350),(70,350),(145,145),(275,145),(275,275),(145,275))
 assert independent((n,E,0,(R,D,H,A)))=='planar' and len(set(xy))==n
 for (u,v),(w,z) in combinations(E,2):
  if not {u,v}&{w,z}:assert not intersect(xy[u],xy[v],xy[w],xy[z])
  else:
   assert not any(on(xy[u],xy[v],xy[a]) for a in (w,z) if a not in (u,v))
   assert not any(on(xy[w],xy[z],xy[a]) for a in (u,v) if a not in (w,z))
 for u,v in E:
  assert all(not on(xy[u],xy[v],xy[i]) for i in range(n) if i not in (u,v))
 # Exact integer circular order of drawn outgoing rays, compare up to global reflection.
 orientation=[]
 for u,rot in enumerate(R):
  def vector(d):
   w=D[d^1][0];return xy[w][0]-xy[u][0],xy[w][1]-xy[u][1]
  def half(a):return int(a[1]<0 or (a[1]==0 and a[0]<0))
  def cmp(a,b):
   x,y=vector(a),vector(b)
   if half(x)!=half(y):return -1 if half(x)<half(y) else 1
   q=x[0]*y[1]-x[1]*y[0];assert q!=0
   return -1 if q>0 else 1
  actual=tuple(sorted(rot,key=cmp_to_key(cmp)))
  orientation.append(1 if cyclic(actual,rot) else -1 if cyclic(actual,tuple(reversed(rot))) else 0)
 assert set(orientation) in ({1},{-1})
 lines=['<svg xmlns="http://www.w3.org/2000/svg" width="420" height="420" viewBox="0 0 420 420" role="img" aria-label="Plane cube with six faces and eight numbered vertices">','<title>Cube graph drawn without crossings</title>','<rect width="420" height="420" fill="#fcfbf7"/>']
 colours=['#deebf7','#fce8c8','#e2f0d9','#f4dfea','#d4ece8','#e8e4fd']
 for fi,h in enumerate(H):
  vs=[D[d][0] for d in h]
  if set(vs)==set(range(4)):
   lines.append(f'<text x="210" y="38" fill="#334155" text-anchor="middle" font-size="16">face {fi} (outside)</text>');continue
  pts=' '.join(f'{xy[v][0]},{xy[v][1]}' for v in vs)
  lines.append(f'<polygon points="{pts}" fill="{colours[fi]}" stroke="none"/>')
  x=sum(xy[v][0] for v in vs)//len(vs);y=sum(xy[v][1] for v in vs)//len(vs)
  lines.append(f'<text x="{x}" y="{y}" dominant-baseline="middle" text-anchor="middle" font-size="16" fill="#46566a">f{fi}</text>')
 for u,v in E:
  a,b=xy[u],xy[v];lines.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#24364a" stroke-width="3"/>')
 for i,(x,y) in enumerate(xy):
  lines.append(f'<circle cx="{x}" cy="{y}" r="12" fill="#eff6ff" stroke="#24364a" stroke-width="2"/>')
  lines.append(f'<text x="{x}" y="{y}" font-size="12" dominant-baseline="middle" text-anchor="middle" fill="#172c43">{i}</text>')
 lines.append('<text x="210" y="395" text-anchor="middle" fill="#172c43" font-size="18">8 vertices − 12 edges + 6 faces = 2</text></svg>')
 svg='\n'.join(lines)+'\n';ET.fromstring(svg);(P/'cube.svg').write_text(svg)
 print('exact 12 edge segments, no nonincident intersection or vertex hit, all 8 cyclic orders agree up to common reflection',orientation[0])
if __name__=='__main__':main()
