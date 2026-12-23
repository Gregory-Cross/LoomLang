from structures import *
from examples import *
calls={}
def walk(e):
 if not isinstance(e,tuple) or not e:return
 if isinstance(e[0],str) and e[0]=='call':yield e[1]
 for x in e[1:] if isinstance(e[0],str) else e:yield from walk(x)
for f,(_,e) in d.items():calls[f]=set(walk(e))
def reach(f):
 z=set();todo=list(calls[f])
 while todo:
  g=todo.pop()
  if g in z:continue
  z.add(g);todo.extend(calls[g]-z)
 return z
recursive={f for f in d if f in reach(f)}
def visit(e):
 if not isinstance(e,tuple) or not e:return 0
 if not isinstance(e[0],str):return sum(visit(x) for x in e)
 if e[0]=='call':return 1+sum(visit(x) for x in e[2])+(0 if e[1] in recursive else expand(e[1]))
 if e[0]=='lit':return 1
 return 1+sum(visit(a) for a in e[1:])
@functools.cache
def expand(f):return visit(d[f][1])
rows={f:expand(f) for f in d}
print('recursive components:',sorted(recursive))
print('max expansion',max(rows.values()),'plus wrapper allowance 10')
print(json.dumps(rows,sort_keys=True))
assert max(rows.values())+10<=20000
