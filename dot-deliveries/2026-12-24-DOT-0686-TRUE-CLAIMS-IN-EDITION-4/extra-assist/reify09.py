"""Independent static translation of the named public program09 JSON only.
Produces a finite Lean AST literal; does not run Loom code."""
import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1])
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=="1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250"
def unique(pairs):
 out={}
 for k,v in pairs:
  assert k not in out,k
  out[k]=v
 return out
j=json.loads(b,object_pairs_hook=unique)
defs=j["program"]["definitions"]
decl=dict(j["declarations"])
choices={"option":2,"order":3,"truth":2}|decl
def S(s):
 assert isinstance(s,str) and s.isascii()
 return json.dumps(s)
def L(xs):return "["+",".join(xs)+"]"
def C(c):return "⟨"+S(c)+","+str(choices[c])+"⟩"
def value(k,active=()):
 assert k not in active
 v=j["pool"][k]
 if type(v)==int:
  assert v>=0
  return f"(.nat {v})"
 if v[0]=="tuple":
  return "(.tuple "+L(value(r,active+(k,)) for r in v[1])+")"
 assert v[0]=="case" and v[2]==choices[v[1]] and 0<=v[3]<v[2],v
 return f"(.case {C(v[1])} {v[3]} {value(v[4],active+(k,))})"
def D(name,d):
 seen=set()
 assert set(d)=={"parameters","root","sites"}
 def E(k,scope):
  if k in seen:
   raise ValueError("repeated except same child of prim: "+name+"."+k)
  seen.add(k)
  s="⟨"+S(name)+","+S(k)+"⟩"
  v=d["sites"][k]
  op,*a=v
  def go(x):return E(x,scope)
  if op=="local":
   assert scope.count(a[0])==1
   return f"(.loc {s} {scope.index(a[0])})"
  if op=="literal":return f"(.lit {s} {value(a[0])})"
  if op=="let":return f"(.letIn {s} {go(a[0])} {E(a[1],[name+'.'+k]+scope)})"
  if op=="call":
   assert len(a[1])==len(defs[a[0]]["parameters"]) and a[1]
   return f"(.call {s} {list(defs).index(a[0])} {L(map(go,a[1]))})"
  if op=="tuple":return f"(.tup {s} {L(map(go,a[0]))})"
  if op=="case":
   assert 0<=a[1]<choices[a[0]]
   return f"(.cas {s} {C(a[0])} {a[1]} {go(a[2])})"
  if op=="case_of":
   sub=go(a[0]);assert len({i for i,_ in a[2]})==len(a[2])
   as_=[f"({i},{E(r,[name+'.'+k+'.b'+str(t)]+scope)})" for t,(i,r) in enumerate(a[2])]
   assert all(0<=i<choices[a[1]] for i,_ in a[2])
   els="none" if a[3] is None else f"(some {go(a[3])})"
   return f"(.caseOf {s} {sub} {C(a[1])} {L(as_)} {els})"
  if op=="prim":
   assert a[0] in ("add","sub","compare")
   l=go(a[1][0]);r=l if a[1][0]==a[1][1] else go(a[1][1])
   return f"(.prim {s} .{a[0]} {l} {r})"
  if op=="length":return f"(.len {s} {go(a[0])})"
  if op=="get":return f"(.get {s} {go(a[0])} {go(a[1])})"
  raise ValueError(v)
 body=E(d["root"],[name+"."+p for p in d["parameters"]])
 assert seen==set(d["sites"])
 return f"⟨{S(name)},{len(d['parameters'])},.plain {body}⟩"
print("""import OldBridge686
import Shelf.Walk.ShortestShelf
namespace TrueClaims686
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
/- Independent resolved AST read from named examples/09-shortest-walk/program.json. -/
def graph09 : LoomE4.Program :=""")
print("⟨"+L(f"⟨{S(c)},{n}⟩" for c,n in j["declarations"])+", [")
print(",\n".join(D(n,d) for n,d in defs.items()))
print("],"+str(list(defs).index(j["program"]["entry"]))+"⟩")
print("""theorem graph09_eq : OldBridge686.program LoomE3.ShortestShelf.program=graph09 := by rfl
#print axioms graph09_eq
end TrueClaims686""")
