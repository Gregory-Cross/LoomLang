"""Derive componentwise body-count vectors from one exact public graph."""
import json,sys
p=json.load(open(sys.argv[1]));D=p['program']['definitions']
ops=['read','call','get','length','tuple','case','add','sub','compare','and','or','xor']
Z=[0]*len(ops)
def plus(*a):return list(map(sum,zip(*a))) if a else Z[:]
def unit(o):x=Z[:];x[ops.index(o)]=1;return x
out={}
for f,d in D.items():
 def go(n):
  s=d['sites'][n];tag=s[0]
  if tag in ('local','literal'):return unit('read')
  if tag=='let':return plus(go(s[1]),go(s[2]))
  if tag=='prim':return plus(unit(s[1]),*(go(c) for c in s[2]))
  if tag=='get':return plus(unit('get'),go(s[1]),go(s[2]))
  if tag=='length':return plus(unit('length'),go(s[1]))
  if tag=='call':return plus(unit('call'),*(go(c) for c in s[2]))
  if tag=='tuple':return plus(unit('tuple'),*(go(c) for c in s[1]))
  if tag=='case':return plus(unit('case'),go(s[3]))
  if tag=='case_of':
   xs=[go(a[1]) for a in s[3]]+([go(s[4])] if s[4] is not None else [Z])
   return plus(go(s[1]),list(map(max,zip(*xs))))
  raise ValueError(s)
 vs=[go(d['root'])] if d.get('root') else [go(r['body']) for r in d['rules']]
 out[f]=dict(maxima=list(map(max,zip(*vs))),rule_maxima=vs)
print(json.dumps(dict(order=ops,bodies=out),indent=2))
