"""Common strict transport/type/size boundary, not a tariff or inference rule."""
import json,hashlib
class Refused(Exception):pass
class Cap(Exception):pass
LIMIT_BYTES=1_000_000
LIMIT_TREE=120_000
LIMIT_DEPTH=80
LIMIT_VALUE=4096
LIMIT_WIDTH=1024
LIMIT_STATES=256
LIMIT_DOMAIN=128
def sha(b):return hashlib.sha256(b).hexdigest()
def pairs(p):
 d={}
 for k,v in p:
  if k in d:raise Refused("duplicate JSON key")
  d[k]=v
 return d
def reject_number(x):raise Refused("noninteger JSON number")
def loads(raw):
 if len(raw)>LIMIT_BYTES:raise Cap("bounded input bytes")
 try:d=json.loads(raw,object_pairs_hook=pairs,parse_float=reject_number,parse_constant=reject_number)
 except (ValueError,RecursionError) as e:
  if "integer string conversion" in str(e):raise Cap("natural digits") from e
  raise Refused("JSON") from e
 tree(d);return d
def tree(v,limit=LIMIT_TREE,depth=LIMIT_DEPTH):
 # Bounded occurrence expansion AND conservative character-size accounting.
 # Repeated object references and repeated dictionary keys count again.
 todo=[(v,0)];seen=0;weight=0
 chars_cap=min(LIMIT_BYTES,limit*64)
 while todo:
  x,d=todo.pop();seen+=1;weight+=4
  if seen>limit or d>depth:raise Cap("unfolded tree/depth")
  t=type(x)
  if t is int:
   if x<0:raise Refused("negative natural")
   if x.bit_length()>LIMIT_WIDTH:raise Cap("natural width")
   weight+=max(1,x.bit_length())
  elif x is None or t is str:
   if t is str:weight+=10*len(x)+2
  elif t in (tuple,list,frozenset):
   if len(x)>limit-seen-len(todo):raise Cap("unfolded tree")
   todo.extend((a,d+1) for a in x)
  elif t is dict:
   if len(x)>limit-seen-len(todo):raise Cap("unfolded tree")
   if any(type(k) is not str for k in x):raise Refused("key type")
   weight+=sum(10*len(k)+5 for k in x)
   todo.extend((a,d+1) for a in x.values())
  else:raise Refused("bool/float/foreign object")
  if weight>chars_cap:raise Cap("unfolded text/size")
 return seen+(weight+31)//32
def compact(x):
 tree(x);raw=json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()+b"\n"
 if len(raw)>LIMIT_BYTES:raise Cap("encoded bytes")
 return raw
def domain(D,choices):
 # exact certificate shape grammar, from E3-a. Result can be empty only at top.
 if type(D) not in (list,tuple):raise Refused("domain collection")
 if len(D)>LIMIT_DOMAIN:raise Cap("domain collection size")
 tree(D,LIMIT_VALUE)
 def visit(D):
  if type(D) not in (list,tuple):raise Refused("domain")
  if len(D)>LIMIT_DOMAIN:raise Cap("domain collection size")
  out=[]
  for s in D:
   if type(s) not in (list,tuple) or not s:raise Refused("shape")
   if s[0]=="n":
    if len(s)!=3 or type(s[1]) is not int or type(s[2]) is not int or s[1]<0 or s[1]>s[2] or s[2].bit_length()>LIMIT_WIDTH:raise Refused("interval")
    v=tuple(s)
   elif s[0]=="t":
    if len(s)!=2 or type(s[1]) not in (list,tuple):raise Refused("tuple shape")
    v=("t",tuple(visit(x) for x in s[1]))
    if any(not x for x in v[1]):raise Refused("empty field domain")
   elif s[0]=="c":
    if len(s)!=4 or type(s[1]) is not str or s[1] not in choices or type(s[2]) is not int or not 0<=s[2]<choices[s[1]]:raise Refused("case shape/tag")
    v=("c",s[1],s[2],visit(s[3]))
    if not v[3]:raise Refused("empty payload domain")
   else:raise Refused("shape kind")
   if v in out:raise Refused("duplicate shape")
   out.append(v)
  return tuple(sorted(out,key=repr))
 return visit(D)
def invoice(p):
 if p is None:return None
 if type(p) not in (list,tuple) or len(p)!=2:raise Refused("price pair")
 q=[]
 for v in p:
  if type(v) not in (list,tuple) or len(v)!=3 or any(type(x) is not int or x<0 or x.bit_length()>LIMIT_WIDTH for x in v):raise Refused("price triple")
  q.append(tuple(v))
 if any(l>h for l,h in zip(*q)):raise Refused("inverted price")
 return tuple(q)
def summary(x,choices):
 if type(x) not in (list,tuple) or len(x)!=3:raise Refused("summary")
 D=domain(x[0],choices);S,F=invoice(x[1]),invoice(x[2])
 if bool(D)!=(S is not None) or S is None and F is None:raise Refused("empty/inconsistent outcomes")
 return D,S,F
def choices(doc):
 d={"option":2,"order":3,"truth":2}
 for k,v in (doc["declarations"].items() if type(doc["declarations"]) is dict else doc["declarations"]):
  if type(k) is not str or k in d or type(v) is not int or v<0:raise Refused("declaration")
  d[k]=v
 return d
def premise(doc):
 # This is deliberately NOT the full E3 reader.
 tree(doc)
 if not {"W","C"}<=doc["grant"].keys() or len(doc["offered"])!=1 or doc["offered"][0] not in doc["admissions"]:
  raise Refused("required grant or offered-handle premise absent")
 if doc["context"]["descriptors"]["profile"]!="a3b-pair":raise Refused("prototype covers a3b-pair only")
 if doc["context"]["descriptors"]["hash"]!="e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e":raise Refused("descriptor binding")
 # Schedule only ordinary uninterrupted or a documented explicit schedule.
 s=doc["context"]["schedule"]
 if s!="no-external-interruption" and not isinstance(s,dict):raise Refused("schedule")
 return choices(doc)
CONDITION="CONDITIONAL: resolved/admitted E3 a3b-pair ordinary start; well-formed pool, scope, B14, schedule and reader admission are external premises"
def pack(raw,definition,args,table,bounds):
 return {"format":"E3-price-proof-v1","document_sha256":sha(raw),"observer":"ordinary","condition":CONDITION,"definition":definition,"args":args,"table":table,"bounds":bounds}
def unpack(raw,cert):
 doc=loads(raw);ch= premise(doc);tree(cert)
 if set(cert)!={"format","document_sha256","observer","condition","definition","args","table","bounds"} or cert["format"]!="E3-price-proof-v1" or cert["observer"]!="ordinary" or cert["condition"]!=CONDITION or cert["document_sha256"]!=sha(raw):raise Refused("certificate binding")
 if cert["definition"]!=doc["program"]["entry"] or type(cert["args"]) not in (list,tuple) or len(cert["args"])!=1:raise Refused("root")
 args=tuple(domain(x,ch) for x in cert["args"])
 if not all(args):raise Refused("nonempty arguments")
 if type(cert["table"]) not in (list,tuple) or not 1<=len(cert["table"])<=LIMIT_STATES:raise Cap("table rows")
 table={}
 for row in cert["table"]:
  if set(row)!={"definition","args","rank","summary"}:raise Refused("row members")
  f=row["definition"];rank=row["rank"]
  if type(f) is not str or f not in doc["program"]["definitions"] or type(rank) is not int or not 0<=rank<LIMIT_STATES:raise Refused("rank/definition")
  a=tuple(domain(x,ch) for x in row["args"])
  if not all(a) or len(a)!=len(doc["program"]["definitions"][f]["parameters"]):raise Refused("arity/domain")
  key=(f,a)
  if key in table:raise Refused("duplicate row")
  table[key]=(rank,summary(row["summary"],ch))
 b=cert["bounds"]
 if type(b) is not dict or set(b)!={"prefix","result_width"}:raise Refused("bound fields")
 pref=invoice(b["prefix"]);w=b["result_width"]
 if pref is None:raise Refused("missing prefix")
 if w is not None:
  if type(w) not in (list,tuple) or len(w)!=2 or any(type(x) is not int or x<1 for x in w) or w[0]>w[1]:raise Refused("width")
  w=tuple(w)
 return doc,(cert["definition"],args),table,{"prefix":pref,"result_width":w}
