"""Frozen author test panel; all explicit certificates, no solver."""
from checker import *
import pathlib,json,hashlib,sys
out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
def full(A,b,n,which,vals,d=1):
 return encode(A,b,n,("solution",d,vals,None) if which=="solution" else ("contradiction",vals,None))
def S(a,b,tag,payload):return (a,b,Case("certificate",tag,payload))
ident=[[1,0],[0,1]]
cases=[
 ("full-half",False,full([[2]],[1],1,"solution",[1],2)),
 ("full-contradiction",False,full([[1],[1]],[0,1],1,"contradiction",[1,-1])),
 ("full-unit",False,full([[1]],[2],1,"solution",[2])),
 ("full-zero-row",False,full([[0]],[1],1,"contradiction",[1])),
 ("full-empty",False,full([],[],0,"solution",[])),
 ("full-two-row",False,full(ident,[1,2],2,"solution",[1,2])),
 ("full-late-row",False,full(ident,[1,2],2,"solution",[1,3])),
 ("full-late-column",False,full([[1,0],[1,1]],[0,1],2,"contradiction",[1,-1])),
 ("full-negative-valid",False,full(ident,[1,-2],2,"solution",[1,-2])),
 ("full-wrong-sign",False,full(ident,[1,-2],2,"solution",[1,2])),
 ("full-negative-zero",False,(2,2,tuple(tuple(signed(t) for t in row) for row in ident),(signed(1),signed(0)),Case("certificate",0,(1,(signed(1),Case("signed",1,0)))))),
 ("full-short-vector",False,full(ident,[1,2],2,"solution",[1])),
 ("full-extra-vector",False,full(ident,[1,2],2,"solution",[1,2,0])),
 ("full-late-shape",False,full([[1,0],[0]],[1,2],2,"solution",[1,2])),
 ("full-zero-denominator",False,full([[1]],[2],1,"solution",[0],0)),
 ("full-system-substitution",False,full([[1]],[3],1,"solution",[3])),
 ("scalar-solution",True,S(1,2,0,2)),
 ("scalar-unit",True,S(1,1,0,1)),
 ("scalar-contradiction",True,S(0,1,1,1)),
 ("scalar-zero-ok",True,S(0,0,0,2)),
 ("scalar-wrong-x",True,S(1,2,0,1)),
 ("scalar-outside-coefficient",True,S(2,1,0,1)),
 ("scalar-wrong-y",True,S(0,1,1,0)),
 ("scalar-non-natural",True,S(1,2,0,signed(2))),
 ("scalar-extra-field",True,S(1,2,0,2)+(0,)),
 ("scalar-missing-field",True,(1,2)),
 ("scalar-wrong-tag",True,(0,1,Case("truth",1,()))),
]
data=[];traces={}
for name,scalar,obj in cases:
 source_oracle=scalar_oracle(obj) if scalar else direct_oracle(obj)
 expected=("solution" if obj[-1].tag==0 else "contradiction") if source_oracle else "refused"
 doc=document(obj,name,{"W":10000000,"C":10000000},scalar)
 model=PaperModel(doc,trace=True);res=model.run();status=read_conclusion(res)
 assert status==expected,(name,status,expected)
 last=model.trace[-1]
 doc["grant"]={"W":model.w,"C":model.c}
 doc["selection"]=[last["definition"],last["site"],last["visit"]]
 # Actual JSON is stable and contains exact old descriptor name as an input label, not new approval.
 p=out/(name+".json");p.write_text(json.dumps(doc,indent=2)+"\n")
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 # Full source system binding excludes the certificate; exact ordered structural bytes, not just dimensions.
 system=value_json(obj[:2] if scalar else obj[:4])
 sh=hashlib.sha256(json.dumps(system,separators=(",",":"),sort_keys=True).encode()).hexdigest()
 if name=="scalar-solution" or name=="full-half":traces[name]=model.trace[-1]
 data.append(dict(start=name,scope="scalar" if scalar else "full",input=value_json(obj),oracle=expected,model_result=value_json(res),paid=[model.w,model.c],events=model.count,activations=model.activations,last=last,input_sha256=h,system_sha256=sh))
 if name in ("scalar-solution","scalar-unit","full-half"):
  cut=deepcopy(doc);cut_name=name+"-W-minus-one";cut["start"]=cut_name;cut["grant"]["W"]-=1
  p=out/(cut_name+".json");p.write_text(json.dumps(cut,indent=2)+"\n")
  data.append(dict(start=cut_name,scope="scalar" if scalar else "full",input=value_json(obj),oracle="work-stop",model_result="NOT RUN cut model",paid=[model.w-1,model.c],events=model.count-1,activations=None,last=last,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),system_sha256=sh))
assert len(data)==30
p=out.parent/"MODEL-PREDICTIONS.json";p.write_text(json.dumps(data,indent=2)+"\n")
(out.parent/"PROGRAM-FULL.json").write_text(json.dumps(PROGRAM,indent=2)+"\n")
(out.parent/"PROGRAM-SCALAR.json").write_text(json.dumps(SCALAR,indent=2)+"\n")
for r in data:print(r["start"],r["oracle"],r["paid"],r["events"])
assert next(r for r in data if r["start"]=="full-unit")["system_sha256"]!=next(r for r in data if r["start"]=="full-system-substitution")["system_sha256"]
