"""Scoped E3 wire-name adapter. One explicit provisional spelling; no evaluator import."""
import json
from collections import defaultdict
FORMED="formed"   # Assumption A1: retain ["formed",k], k is per committed formation.
def enc(v):return json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def strict_load(line):
 def unique(pairs):
  x={}
  for k,v in pairs:
   if k in x:raise ValueError("duplicate key "+k)
   x[k]=v
  return x
 return json.loads(line,object_pairs_hook=unique)
def key(x):return enc(x)
def form(k):return [FORMED,k]
def isformed(x):return type(x)==list and len(x)==2 and x[0]==FORMED and type(x[1]) is int
def named(x):return type(x)==str or (type(x)==list and len(x)==2 and x[0] in (FORMED,"builtin","canonical"))
def refkey(k):return k in {"reference","admitted_input","canonical_zero","obtained_reference"} or k.endswith("_reference")
def reflist(k):return k in {"slots","argument_references","operand_references"} or k.endswith("_references")
def canonical_bytes(rows):return ("".join(enc(x)+"\n" for x in rows)).encode()
def readwhole(raw,doc):
 if not raw or not raw.endswith(b"\n"):raise ValueError("missing complete LF stream")
 rows=[strict_load(l) for l in raw.splitlines()]
 if canonical_bytes(rows)!=raw:raise ValueError("not sorted compact canonical bytes")
 if any(r.get("start")!=doc["start"] or r.get("batch")!=doc["batch"] or r.get("observer")!=rows[0].get("observer") for r in rows):raise ValueError("mixed start or observer")
 if len(rows)==1 and rows[0].get("kind")=="pre-entry":return rows
 if rows[0].get("kind")!="private-event" or rows[0].get("event")!="entry" or rows[0].get("committed_prefix_before")!=0:raise ValueError("not first entry")
 if rows[-1].get("kind")!="public-projection" or any(r.get("kind") not in ("private-event","private-structure") for r in rows[:-1]):raise ValueError("not complete record")
 count=0; paid=[0,0]
 for r in rows[:-1]:
  if r["kind"]=="private-event":
   if r["committed_prefix_before"]!=count:raise ValueError("prefix discontinuity")
   count=r["committed_prefix_after"]
   paid=[a+b for a,b in zip(paid,r["event_debit"])]
   if paid!=r["committed_pair"]:raise ValueError("debit discontinuity")
  elif r["committed_prefix"]!=count:raise ValueError("structural prefix discontinuity")
 return rows
def numeric(v):
 if type(v)==int:return v
 if v[0]=="natural":
  assert len(v[2])==v[1]
  return int(v[2][::-1],2)
 raise ValueError("not natural")
def seeds(doc):
 pool=doc["pool"]; seen=set()
 def follow(x):
  if x in seen:return
  seen.add(x);v=pool[x]
  if type(v)==list:
   if v[0]=="tuple":
    for y in v[1]:follow(y)
   elif v[0]=="case":follow(v[4])
 for k,v in pool.items():
  if type(v)==int or type(v)==list and v[0]=="natural":follow(k)
 for l in doc.get("builtin_pool",[]):follow(l)
 for h in doc["offered"]:
  if h in doc["admissions"]:follow(doc["admissions"][h])
 for d in doc["program"]["definitions"].values():
  for n in d.get("sites",{}).values():
   if n[0]=="literal":follow(n[1])
 def nm(l):
  v=pool[l]
  return ["canonical","natural-zero"] if (type(v)==int or type(v)==list and v[0]=="natural") and numeric(v)==0 else l
 content={}; names={}; children={}
 for l in sorted(seen):
  v=pool[l];n=nm(l)
  if type(v)==int or v[0]=="natural":t=("n",numeric(v));kids=[]
  elif v[0]=="tuple":kids=[nm(z) for z in v[1]];t=("t",tuple(map(key,kids)))
  else:kids=[nm(v[4])];t=("c",v[1],v[2],v[3],key(kids[0]))
  if t in content and content[t]!=n:raise ValueError("duplicate canonical seeds")
  content[t]=n;names[key(n)]=n;children[key(n)]=kids
 e=content.setdefault(("t",()),["builtin","empty-tuple"])
 no=content.setdefault(("c","option",2,0,key(e)),["builtin","none"])
 for n,k in [(e,[]),(no,[e])]:names[key(n)]=n;children[key(n)]=k
 return content,names,children
def stage(row):
 s=next((f for f in row.get("fragments",[]) if f.get("phase")=="Stage"),None)
 pub=next((f["publication"] for f in row.get("fragments",[]) if f.get("phase")=="Commit"),None)
 return s,pub
def fkey(s):
 if "natural" in s:return ("n",s["natural"])
 h=s.get("header")
 if h is None:
  if s.get("route")=="tuple" and "arity" in s:return ("n",s["arity"])
  raise ValueError("unbound formation content")
 slots=s["slots"]
 if h["kind"]=="tuple":return ("t",tuple(map(key,slots)))
 if h["kind"]=="case":return ("c",h["choice"],h["count"],h["alternative"],key(slots[0]))
 raise ValueError("unknown formation kind")
def commit_id(r):
 return r.get("committed_prefix_after") if r.get("kind")=="private-event" and r.get("committed_prefix_after",0)>r.get("committed_prefix_before",0) else None
def posmap(row):
 return row.get("source",{}).get("operands") or row.get("ready_arguments") or []
def namepaths(x,path=()):
 if type(x)==dict:
  for k,v in x.items():
   if (refkey(k) or x.get("phase")=="PositionCheck" and k in {"tuple","index"}) and named(v):yield path+(k,),v
   elif reflist(k) and type(v)==list:
    for i,n in enumerate(v):
     if named(n):yield path+(k,i),n
   else:yield from namepaths(v,path+(k,))
 elif type(x)==list:
  if isformed(x):yield path,x
  else:
   for i,v in enumerate(x):yield from namepaths(v,path+(i,))
def at(x,path):
 for k in path:x=x[k]
 return x
def put(x,path,v):
 p=at(x,path[:-1]);p[path[-1]]=v
def clone(x):return json.loads(enc(x))
