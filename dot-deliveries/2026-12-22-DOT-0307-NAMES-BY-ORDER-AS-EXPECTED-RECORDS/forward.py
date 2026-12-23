"""Old actual complete record to fresh ordinal record, refuses ambiguous routes."""
import sys,json
from collections import defaultdict
from names import *
def forward(raw,doc,provisional=False):
 rows=readwhole(raw,doc)
 if rows[0]["kind"]=="pre-entry":return raw,{"formation_count":0,"name_differences":0,"ambiguities":[]}
 _,names,kids=seeds(doc)
 candidates=defaultdict(list,{k:[v] for k,v in names.items()})
 back={k:v for k,v in names.items()}; origin={}; binds={}; call_parent={}; last=None; failure_args=[]; out=[]; amb=[]; ordinal=0; differences=0
 def compatible(n,old):return n is not None and key(back.get(key(n)))==key(old)
 def choose(old,hints,path):
  cs=candidates.get(key(old),[])
  if not cs:raise ValueError("unbound old name "+key(old)+" at "+str(path))
  hs=[]
  for n in hints:
   if compatible(n,old) and n not in hs:hs.append(n)
  if len(hs)==1:return hs[0]
  if len(cs)==1:return cs[0]
  amb.append({"row":len(out)+1,"path":list(path),"old":old,"candidates":hs or cs})
  return (hs or cs)[-1]
 def ev(x):
  if type(x)==dict:return origin.get(x.get("commit_ordinal"))
 def bound(x,act=None):
  if type(x)!=dict:return None
  return binds.get((x.get("activation",act),x.get("binder"),x.get("bound_by_commit",x.get("bound_at_prefix"))))
 def resolve_obj(x,act,path):
  if type(x)!=dict:return None
  old=x.get("reference")
  if old is None:return None
  hints=[bound(x,act),ev(x.get("paid_event")),ev(x.get("argument_paid_event")),ev(x.get("subject_origin"))]
  if type(x.get("origin"))==dict and x["origin"].get("origin")=="Q-CaseNone":hints.append(names.get(key(old)))
  return choose(old,hints,path)
 for row in rows:
  r=clone(row);s,pub=stage(row);comm=commit_id(row);act=row.get("activation");fresh=None
  forming=bool(s and "interned" in s)
  if forming and (not comm or not pub):raise ValueError("formation staged without Commit; spelling assumption unresolved")
  source=row.get("source") or {}
  positions={}
  for j,o in enumerate(posmap(row) or next((f.get("prepayment",[]) for f in row.get("fragments",[]) if f.get("phase")=="Quote"),[])):
   if "reference" in o:
    positions[o.get("position",j+1)]=resolve_obj(o,act,("operand",j))
  src=None
  if "reference" in source:
   if row.get("event") in ("literal","entry"):src=names.get(key(source["reference"]))
   elif row.get("event")=="local":src=bound(source,act)
   if src is None:src=resolve_obj(source,act,("source",))
  sb=ev(row.get("subject_origin"))
  if forming:
   ordinal+=1;fresh=form(ordinal)
   old=s["reference"];back[key(fresh)]=old
   # Register only after operands resolved. Context hints pick operands over result.
   candidates[key(old)].append(fresh)
   if key(fresh)!=key(old):differences+=1
  output=fresh
  if not output and s and "reference" in s:
   old=s["reference"];rs=s.get("result_source",{})
   h=[src]
   if "none" in str(rs.get("kind","")) or row.get("primitive",{}).get("route","").endswith("wrong-kind"):h.append(names.get(key(old)))
   if s.get("route")=="in-range" or "slot" in str(rs.get("kind","")):
    t=positions.get(1);i=next((x.get("index") for x in s.get("accesses",[]) if x.get("access")=="field-slot"),rs.get("index"))
    if t is not None and type(i)==int and 0<=i<len(kids.get(key(t),[])):h.append(kids[key(t)][i])
   output=choose(old,h,("event-output",))
  # Projected value traversal; uses origin only where it is uniquely supplied.
  proj={}
  if row["kind"]=="public-projection" and ("result" in row.get("projection",{}) and last is not None or "failure" in row.get("projection",{}) and failure_args):
   def traversal(n,seq):
    ch=kids.get(key(n),[])
    seq.append((n,None))
    for x in ch:
     seq.append((n,x));traversal(x,seq)
   seq=[]
   for n in (failure_args if "failure" in row.get("projection",{}) else [last]):traversal(n,seq)
   acc=row.get("private_projection_accesses",[])
   if len(acc)==len(seq) and all(compatible(n,x.get("reference")) and (child is None or compatible(child,x.get("obtained_reference"))) for x,(n,child) in zip(acc,seq)):
    for i,(n,child) in enumerate(seq):proj[i]=(n,child)
  for path,old in list(namepaths(row)):
   hints=[]
   parent=at(row,path[:-1]);k=path[-1]
   if path[0]=="start_context":hints=[names.get(key(old))]
   elif path[0]=="private_projection_accesses" and path[1] in proj:
    pair=proj[path[1]];hints=[pair[1] if k=="obtained_reference" else pair[0]]
   elif "fragments"==path[0] and type(path[1]) is int:
    frag=row["fragments"][path[1]]
    isstage=frag.get("phase") in ("Stage","Commit")
    if isstage and (path[-2:] == ("publication","reference") or len(path)==3 and k=="reference"):
     hints=[output]
    elif "slots" in path and fresh is not None:
     hints=[positions.get(path[-1]+1)]
     if row.get("event")=="compare":hints=[names.get(key(old))]
    elif "result_source" in path:
     if isstage:hints=[output]
     else:hints=[positions.get(1),src]
    elif k=="obtained_reference" and type(parent)==dict and parent.get("access")=="field-slot":hints=[output]
    elif frag.get("phase")=="PositionCheck" and k in {"tuple","index"}:hints=[positions.get(1 if k=="tuple" else 2)]
    elif type(parent)==dict:
     j=parent.get("position",parent.get("parameter_position"));hints=[ev(parent.get("paid_event")),ev(parent.get("argument_paid_event")),positions.get(j),bound(parent,act)]
     if "bindings" in path:
      if row.get("event")=="entry":hints=[names.get(key(old))]
      elif row.get("event")=="call":hints=[positions.get(path[path.index("bindings")+1]+1)]
   elif path[0]=="source":
    if len(path)==2 and k=="reference":hints=[src]
    if k=="subject_reference":hints=[ev(parent.get("subject_origin"))]
    if type(parent)==dict:hints.extend([ev(parent.get("paid_event")),ev(parent.get("argument_paid_event")),bound(parent,act)])
   elif path[0]=="primitive" and "result_source" in path:
    hints=[output]
   elif type(parent)==dict:
    hints=[ev(parent.get("paid_event")),ev(parent.get("argument_paid_event")),bound(parent,act)]
    if "subject" in str(k) or path[0]=="accesses" and k=="reference":hints.append(sb)
    if path==("reference",) and row.get("transition")=="let-extension":hints=[ev(row.get("initializer_paid_event")),last]
    if path[0] in {"pending_construction","pending_primitives","pending_arguments"} and "contribution_reads" in path:
     outer=row[path[0]][path[1]]
     pos=parent.get("position")
     for c in outer.get("completed",[]):
      if c.get("position")==pos:hints=[ev(c.get("paid_event")),names.get(key(old)) if c.get("origin",{}).get("origin")=="Q-CaseNone" else None]
    if "selected" in path or "rejected" in path:
     if "accesses" in path and parent.get("parameter_position") is not None:
      v=positions.get(parent["parameter_position"]);depth=parent.get("payload_depth",0)+(1 if k=="obtained_reference" else 0)
      for _ in range(depth):v=(kids.get(key(v)) or [None])[0]
      hints=[v]
    if path[0]=="selection" and row.get("selection",{}).get("kind")=="Q-CaseNone":hints=[names.get(key(old))]
    if path[0]=="accesses" and k=="obtained_reference" and sb is not None:hints=kids.get(key(sb),[])
    if path[0]=="selection" and k=="reference" and sb is not None:
     hints.extend(kids.get(key(sb),[]))
    if k=="reference" and "payload_depth" in parent and "argument_paid_event" in parent:
     arg=ev(parent.get("argument_paid_event")); depth=parent.get("payload_depth",0)
     for _ in range(depth):arg=(kids.get(key(arg)) or [None])[0]
     hints=[arg]
    if k=="argument_reference":hints=[ev(parent.get("argument_paid_event"))]
   if path[:2]==("failure","argument_references"):hints=[positions.get(path[-1]+1)]
   n=choose(old,hints,path)
   if n!=old:put(r,path,n)
  ss,pp=stage(r)
  if forming:
   ss.pop("interned");pp.pop("interned")
   kids[key(fresh)]=ss.get("slots",[])
  # Derive binding references from already translated records rather than content membership.
  def collect(x):
   if type(x)==dict:
    if "binder" in x and "reference" in x:
     b=x.get("bound_by_commit",x.get("bound_at_prefix"))
     if b is not None:
      bkey=(x.get("activation",act),x["binder"],b)
      binds.setdefault(bkey,x["reference"])
    for y in x.values():collect(y)
   elif type(x)==list:
    for y in x:collect(y)
  if pp:
   if "activation" in pp:
    for b in pp.get("bindings",[]):
     binds[(pp["activation"],b["binder"],b.get("bound_by_commit",comm))]=b["reference"]
   collect(pp)
  if r.get("kind")=="private-structure":
   collect(r.get("selection",{}));collect(r.get("selected",{}))
   if r.get("transition")=="let-extension":collect(r)
   if r.get("transition")=="rule-selection" and r.get("selection")=="unmatched":failure_args=r.get("failure",{}).get("argument_references",[])
  if comm and row.get("event")=="call" and pp and pp.get("activation") is not None:
   call_parent[pp["activation"]]=(comm,act)
  def returned(v,activation):
   nonlocal last
   last=v;seen=set()
   while activation in call_parent and activation not in seen:
    seen.add(activation);call,activation=call_parent[activation];origin[call]=v
  if comm and output is not None:origin[comm]=output;returned(output,act)
  if r.get("transition")=="analysis-select" and r.get("selection",{}).get("kind")=="Q-CaseNone":returned(r["selection"]["reference"],act)
  out.append(r)
 if amb and not provisional:raise ValueError("ambiguous provenance: "+enc(amb[:3]))
 return canonical_bytes(out),{"formation_count":ordinal,"name_differences":differences,"ambiguities":amb}
if __name__=="__main__":
 raw=open(sys.argv[1],"rb").read();doc=json.load(open(sys.argv[2]));out,s=forward(raw,doc)
 sys.stdout.buffer.write(out)
