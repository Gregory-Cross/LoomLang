"""Second derivation: interpret the serialized document directly. No import of ledger A.
No actual evaluator or external source. This is a finite mathematical model, not wire replay."""
import json,copy
def width(x):return len(format(x,'b'))
def h(v):return width(v) if type(v) is int else 1
def case(c,j,p):return ('case',c,j,p)
empty=('tuple',())
none=case("option",0,empty)
def render(v):
 if type(v) is int:return v
 if v[0]=='tuple':return '⟨'+','.join(str(render(x)) for x in v[1])+'⟩'
 return v[1]+'.'+str(v[2])+'('+str(render(v[3]))+')'
def bit(v,i):return int(format(v,'b')[::-1][i])
class Cut(Exception):
 def __init__(self,axis):self.axis=axis
class Failed(Exception):
 def __init__(self,f,args):self.f=f;self.args=args
class Model:
 def __init__(self,d):
  self.d=d;self.defs=d['program']['definitions']; self.values={};self.idx={};self.counter=0
  def decode(label):
   if label in self.values:return self.values[label]
   v=d['pool'][label]
   if type(v) is int:res=v
   elif v[0]=='tuple':res=('tuple',tuple(decode(a) for a in v[1]))
   elif v[0]=='case':res=case(v[1],v[3],decode(v[4]))
   elif v[0]=='natural':res=sum(int(x)*2**i for i,x in enumerate(v[2]))
   else:raise AssertionError(v)
   self.values[label]=res;return res
  for k in d['pool']:decode(k)
  assert len(set(self.values.values()))==len(self.values)
  # All panel compounds rooted by builtin_pool, offered or literals (indeed all named compounds are builtin roots).
  self.idx={v:('Z' if v==0 else k) for k,v in self.values.items()}
  if empty not in self.idx:self.idx[empty]="E"
  if none not in self.idx:self.idx[none]="N"
  self.lines=[];self.details=[];self.pending=[];self.open_subjects=[];self.vis={};self.struct_vis={};self.prefix=0;self.spent=[0,0]
  self.w=d['grant'].get('W');self.c=d['grant'].get('C');self.nextact=1;self.depth=1;self.depthmax=1;self.assigned=set()
  self.binds={}
 def named(self,v):return self.idx[v]
 def asref(self,obt):return self.named(obt[0])
 def refwire(self,name):
  if name=='Z':return ['canonical','natural-zero']
  if name=='E':return ['builtin','empty-tuple']
  if name=='N':return ['builtin','none']
  if name[:1]=='#':return ['formed',int(name[1:])]
  return name
 def header(self,v):
  r={"reference":self.refwire(self.named(v)),"kind":"natural" if type(v) is int else v[0]}
  if type(v) is int:r["width"]=width(v)
  elif v[0]=='tuple':r['arity']=len(v[1])
  else:r.update(choice=v[1],ordinal=v[2],count=self.choices()[v[1]],slots=1)
  return r
 def contribution_header(self,v):
  d={"reference":self.refwire(self.named(v)),"kind":"natural" if type(v) is int else v[0]}
  if type(v) is int:d["width"]=width(v)
  return d
 def choices(self):return {"option":2,"order":3,"truth":2,**dict(self.d["declarations"])}
 def state(self):return [self.w,self.c]
 def structural(self,kind,site,detail=None,**kwargs):
  self.lines.append(dict(structure=kind,site=site,**kwargs))
  self.details.append({"prefix":self.prefix,"pair":self.spent[:],"available":self.state(),"pending":copy.deepcopy(self.pending),"pending_subjects":copy.deepcopy(self.open_subjects),"detail":detail or {}})
 def format_obt(self,o):return {"reference":self.refwire(self.named(o[0])),"paid_event":o[1],"origin":o[2]}
 def event(self,site,row,w,c,output,act,operands=(),formation=False,source=None,details=None):
  assert len(self.lines)<1000 and act<=12
  before=self.state();prev=self.prefix;vis=self.vis.get(site,0)+1;self.vis[site]=vis
  operands=list(operands); os=[self.asref(o) for o in operands]
  arithmetic=row in ('add.natural','sub.natural')
  if self.w<w:status='work'
  elif self.c<c:status='construction'
  else:status='paid'
  paid=status=='paid';check='WorkCheck' if (c==0 or arithmetic) else 'PairCheck'
  metadata=dict(details or {})
  metadata["operands_ordered"]=[self.format_obt(o) for o in operands]
  metadata["pending"]=copy.deepcopy(self.pending)
  metadata["pending_subjects"]=copy.deepcopy(self.open_subjects)
  metadata["source"]=source if source is not None else "OPEN"
  metadata["fragments"]=["Quote",check]
  metadata["check"]={"work_affordable":self.w>=w}
  if check=="PairCheck":metadata["check"]["construction_affordable"]=self.c>=c
  metadata["holds"]=[];metadata["released_holds"]=[]
  if arithmetic and status!="work":
   metadata["fragments"]+=["WorkHold","SizePass","ConstructionCheck"]
   metadata["holds"].append([w,0]);metadata["check"]["construction_affordable"]=self.c>=c
   if status=="construction":
    metadata["fragments"].append("Release");metadata["released_holds"].append([w,0])
  if paid:
   metadata["fragments"]+=["FullHold","Stage","Commit"];metadata["holds"].append([w,c])
  if status=="work" and arithmetic:
   x,y=[o[0] for o in operands];a,b=width(x),width(y);m=max(a,b)
   if row.startswith('add'):S=[a+1] if a==b and a>=2 else [m,m+1]
   elif a<b:S=[1]
   elif a==b:S=list(range(1,max(1,a-1)+1))
   elif a==b+1:S=list(range(1,a+1))
   else:S=[a-1,a]
   D=sorted({max(0,x-self.c) for x in S})
   metadata["construction_width_set"]=S;metadata["construction_deficit_image"]=D
   metadata["construction_deficit_status"]="sufficient" if max(D)==0 else "short" if min(D)>0 else "undetermined"
   metadata["minimum_construction_deficit"]=min(D)
   metadata["symbolic_deficit"]={"descriptor":"e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e","row":row,"event":[site,vis,act],"operands":os,"effective_C":self.c,"expression":"max(0,bits(result)-C)"}
   metadata["deficits"]=[w-self.w,D[0] if len(D)==1 else "OPEN"]
   q=[w,S[0] if len(S)==1 else "OPEN"]
  else:
   metadata["deficits"]=[max(0,w-self.w),max(0,c-self.c)]
   q=[w,c]
  interned=None
  if paid and formation:
   interned=output in self.idx
   if not interned:
    self.counter+=1;self.idx[output]="#"+str(self.counter)
  if paid:
   self.prefix+=1;self.w-=w;self.c-=c;self.spent[0]+=w;self.spent[1]+=c
  metadata["price_known"]=q
  metadata["last_paid_event_before"]=prev if prev else None
  metadata["last_debit_before"]=next((r["event_debit"] for r in reversed(self.lines) if r.get("status")=="paid"),[0,0])
  metadata["outstanding_at_end"]=[0,0]
  metadata["sample"]=None # ordinary buys none; actual omitted member vs null is OPEN
  metadata["formation_interned"]=interned
  metadata["result_reference"]=self.refwire(self.named(output)) if paid and output is not None else None
  if paid and formation:
   metadata["stage_header"]=self.header(output)
   if type(output) is int:metadata["stage_digits_low_first"]=format(output,'b')[::-1]
   elif output[0]=='tuple':metadata["stage_slots"]=[self.refwire(self.named(v)) for v in output[1]]
   else:metadata["stage_slots"]=[self.refwire(self.named(output[3]))]
  if arithmetic or row.startswith('compare.') or row.startswith('get.'):
   # Header work has already been calculated. Derive semantic access obligations; not host/probe trace.
   vals=[o[0] for o in operands];metadata["quote_headers"]=[self.contribution_header(v) for v in vals]
   if arithmetic:
    metadata["digits"]={"size_pass":"unreached","emit_pass":"unreached"}
    if status!="work":
     x,y=vals;a,b=width(x),width(y)
     # PI addition explicitly scans position low to high, left before right. Sub page establishes one read of each digit, not these particular accessor encodings.
     tr=[[s,idx,bit(v,idx)] for idx in range(max(a,b)) for s,v in enumerate(vals,1) if idx<width(v)]
     metadata["digits"]["size_pass"]={"ordered_reads":tr} if row=="add.natural" else {"read_set":tr,"exact_order":"OPEN"}
     metadata["digits"]["emit_pass"]=({"ordered_reads":tr,"result_digits_low_first":format(output,'b')[::-1]} if row=="add.natural" else {"read_set":tr,"exact_order":"OPEN","result_digits_low_first":format(output,'b')[::-1]}) if paid else "unreached"
   if row.startswith("compare."):
    reads=[]
    if paid and row.endswith("same-width"):
     x,y=vals
     for idx in reversed(range(width(x))):
      a,b=bit(x,idx),bit(y,idx);reads.extend([[1,idx,a],[2,idx,b]])
      if a!=b:break
    metadata["comparison_digit_reads"]=reads
    metadata["comparison_ordinal"]=output[2] if paid and row!='compare.wrong-kind' else None
   if row.startswith("get."):
    t,i=vals; pos="unreached";reads=[];slot=None
    if paid:
     if row=="get.wrong-kind":pos="wrong-kind-no-position-test"
     else:
      j=len(t[1]);pos={"arity":j,"inside":i<j}
      if j and width(i)<=width(j):reads=[[k,bit(i,k)] for k in range(width(i))]
      if i<j:slot={"position_zero_based":i,"reference":self.refwire(self.named(t[1][i]))}
    metadata["position_check"]=pos;metadata["position_digit_set"]=reads;metadata["slot_read"]=slot
  if row.startswith("length."):metadata["quote_headers"]=[self.header(operands[0][0])]
  self.lines.append(dict(site=site,row=row,request=q,result=self.named(output) if paid and output is not None else None,operands=os,status=status,activation=act,visit=vis,interned=interned,before=before,committed_prefix=prev,event_debit=[w,c] if paid else [0,0],after=self.state(),committed_pair=self.spent[:]))
  self.details.append(metadata)
  if not paid:raise Cut(status)
  return (output,self.prefix,{"paid_event":self.prefix})
 def eval(self,f,o,env,act,tail=False):
  site=f+"."+o;n=self.defs[f]["sites"][o];k=n[0]
  if k=="literal":return self.event(site,"literal.read",1,0,self.values[n[1]],act,source={"literal":n[1]})
  if k=="local":
   v,p,bound=env[n[1]]
   return self.event(site,"local.read",1,0,v,act,source={"binder":n[1],"bound_at_prefix":bound,"binding_origin":p})
  if k=="let":
   v=self.eval(f,n[1],env,act)
   self.structural("let-extension",site,activation=act,binding=site,value=self.asref(v),detail={"initializer":self.format_obt(v),"bound_at_prefix":self.prefix})
   new=dict(env);new[site]=(v[0],v[1],self.prefix);return self.eval(f,n[2],new,act,tail)
  if k=="case_of":
   visit=self.struct_vis.get(site,0)+1;self.struct_vis[site]=visit
   info=dict(site=site,activation=act,visit=visit);self.open_subjects.append(info)
   self.structural("analysis-enter",site,activation=act,visit=visit)
   try:v=self.eval(f,n[1],env,act)
   except Cut:
    self.structural("analysis-subject-cut",site,activation=act,visit=visit,detail={"originating_cut":next({"site":x["site"],"visit":x["visit"],"activation":x["activation"],"axis":x["status"]} for x in reversed(self.lines) if "row" in x)})
    self.open_subjects.pop();raise
   self.open_subjects.pop()
   value=v[0];pos=None;binding=None;bv=None;target=None;new=dict(env);kind="outside"
   if type(value) is tuple and value[0]=='case' and value[1]==n[2]:
    pos=next((a for a,x in enumerate(n[3]) if x[0]==value[2]),None)
    if pos is not None:
     kind="branch";binding=site+".b"+str(pos);bv=value[3];target=n[3][pos][1]
     new[binding]=(bv,v[1],self.prefix)
    else:kind="else";target=n[4]
   else:bv=none
   self.structural("analysis-select",site,activation=act,visit=visit,subject=self.asref(v),choice=n[2],selection=kind,position=pos,binding=binding,value=self.named(bv) if bv is not None else None,detail={"subject_origin":v[2],"subject_paid_event":v[1],"subject_header":self.header(value),"payload_read":self.refwire(self.named(bv)) if kind=="branch" else None})
   return (none,v[1],{"structural":"Q-CaseNone","site":site,"visit":visit}) if kind=="outside" else self.eval(f,target,new,act,tail)
  if k in ('tuple','call','case','prim','get','length'):
   children=n[1] if k=="tuple" else n[2] if k in ('call','prim') else [n[3]] if k=="case" else n[1:] 
   frame={"site":site,"activation":act,"form":k,"completed":[],"current_child":None,"position":None}
   self.pending.append(frame);ops=[]
   for j,ch in enumerate(children,1):
    frame.update(current_child=f+"."+ch,position=j)
    v=self.eval(f,ch,env,act);ops.append(v)
    info=self.format_obt(v);info.update(position=j,site=f+"."+ch)
    if k in ('case','tuple'):info["contribution"]=h(v[0]);info["contribution_header"]=self.contribution_header(v[0])
    frame['completed'].append(info)
   self.pending.pop();vals=[o[0] for o in ops];detail={"ready":copy.deepcopy(frame["completed"])}
   if k=="tuple":return self.event(site,"tuple.form",sum(map(h,vals))+len(vals)+1,len(vals)+1,('tuple',tuple(vals)),act,ops,True,details=detail)
   if k=="case":return self.event(site,"case.form",h(vals[0])+2,2,case(n[1],n[2],vals[0]),act,ops,True,details=detail)
   if k=="length":
    x=vals[0]
    if type(x) is tuple and x[0]=='tuple':
     j=len(x[1]);return self.event(site,"length.tuple",1+width(j),width(j),j,act,ops,True,details=detail)
    return self.event(site,"length.wrong-kind",h(x)+1,0,none,act,ops,details=detail)
   if k=="get":
    t,i=vals;good=type(t) is tuple and t[0]=='tuple' and type(i) is int
    row="inside" if good and i<len(t[1]) else "outside" if good else "wrong-kind"
    return self.event(site,"get."+row,1+h(t)+h(i),0,t[1][i] if row=="inside" else none,act,ops,details=detail)
   if k=="prim":
    a,b=vals;op=n[1]
    if type(a) is not int or type(b) is not int:return self.event(site,op+".wrong-kind",h(a)+h(b)+1,0,none,act,ops,details=detail)
    u,v=width(a),width(b);m=max(u,v);p=width(2*(u+v+2));T=4*p
    if op=="add":result=a+b;R=m+1;gamma=2*(m+1);c=width(result);row="add.natural"
    elif op=="sub":result=max(a-b,0);R=u;gamma=2*(m+1);c=width(result);row="sub.natural"
    else:result=case("order",0 if a<b else 1 if a==b else 2,empty);R=3;gamma=1+(2*m if u==v else 0);c=2;row="compare.same-width" if u==v else "compare.different-width"
    detail["price_parts"]={"a":u,"b":v,"m":m,"p":p,"alpha":u+v,"R":R,"T":T,"gamma":gamma,"construction":"OPEN" if op in ('add','sub') and self.w<u+v+R+T+gamma else c}
    return self.event(site,row,u+v+R+T+gamma,c,result,act,ops,True,details=detail)
   if k=="call":
    dest=n[1];producers=[v[1] for v in ops]
    assert all(0<p<=self.prefix and p not in self.assigned for p in producers) and len(set(producers))==len(producers)
    self.assigned.update(producers);detail["assignments"]=producers
    detail["target"]=dest;detail["tail_self_replacement"]=bool(tail and f==dest)
    try:call=self.event(site,"call.ordinary",1,0,None,act,ops,details=detail)
    except Cut:
     if "rules" in self.defs[dest]:self.structural("rule-selection",site,activation=act,visit=self.vis[site],arguments=[self.asref(x) for x in ops],target=dest,selection="unreached",attempts=[],bindings={})
     raise
    producer=call[1];self.nextact+=1;newact=self.nextact
    depthold=self.depth
    if not detail["tail_self_replacement"]:self.depth+=1;self.depthmax=max(self.depthmax,self.depth)
    if "rules" not in self.defs[dest]:
     new={dest+"."+p:(x[0],x[1],self.prefix) for p,x in zip(self.defs[dest]["parameters"],ops)}
     result=self.eval(dest,self.defs[dest]["root"],new,newact,True)
    else:
     attempts=[];traces=[];selection="unmatched";bindings={};new={}
     def match(pattern,value,rpos,depth,number,log):
      if pattern[0]=="var":
       new[f"{dest}.r{rpos}.{pattern[1]}"]=(value,producer,self.prefix);return True
      log.append({"rule":rpos,"parameter_position":number,"payload_depth":depth,"header":self.header(value)})
      _,choice,j,child=pattern
      if type(value) is int or value[0]!='case':
       log.append({"mismatch_model":"kind","parameter_position":number,"payload_depth":depth});return False
      if (value[1],value[2])!=(choice,j):
       log.append({"mismatch_model":"tag","parameter_position":number,"payload_depth":depth});return False
      log.append({"slot":1,"reference":self.refwire(self.named(value[3]))})
      if not child:
       log.append({"header":self.header(value[3])})
       if value[3]!=empty:log.append({"mismatch_model":"non-empty-payload","parameter_position":number,"payload_depth":depth+1})
       return value[3]==empty
      return match(child[0],value[3],rpos,depth+1,number,log)
     for idx,r in enumerate(self.defs[dest]["rules"]):
      new={};log=[]
      good=all(match(p,x[0],idx,0,j,log) for j,(p,x) in enumerate(zip(r['patterns'],ops),1))
      attempts.append(good);traces.append(log)
      if good:
       selection=idx;bindings={b:self.named(v[0]) for b,v in new.items()};break
     self.structural("rule-selection",site,activation=newact,visit=self.vis[site],arguments=[self.asref(x) for x in ops],target=dest,selection=selection,attempts=attempts,bindings=bindings,detail={"read_trace":traces,"argument_origins":[self.format_obt(x) for x in ops],"argument_producers":producers,"binding_prefix":self.prefix,"incoming_call":producer})
     if selection=="unmatched":raise Failed(dest,vals)
     result=self.eval(dest,self.defs[dest]["rules"][selection]["body"],new,newact,True)
    self.depth=depthold
    return (result[0],producer,{"paid_event":producer})
  raise AssertionError(k)
 def run(self):
  if self.w is None or self.c is None:return [],{"pre-entry":"missing-required-grant"},[]
  disp=self.d["program"]["entry"];value=self.values[self.d["admissions"][self.d["offered"][0]]]
  try:
   obtained=self.event(disp+".entry","top.entry",1,0,value,1,source={"input":self.refwire(self.named(value))})
   env={disp+"."+self.defs[disp]["parameters"][0]:(value,obtained[1],1)}
   result=self.eval(disp,self.defs[disp]["root"],env,1,True)
   result={"result":render(result[0])}
  except Cut as e:result={"stop":{"axis":e.axis}}
  except Failed as e:result={"failure":{"held":[],"payload":{"definition":e.f,"arguments":[render(v) for v in e.args]}}}
  return self.lines,result,self.details
