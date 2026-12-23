"""Independent wrong-shape data and semantic oracle; candidate model and real runs distinct."""
import sys,pathlib,json,hashlib,resource,fcntl,subprocess,tempfile,time
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"work"))
import library as lib
Case=lib.Case;z=lib.z
N=lambda j:Case("option",j,())
q=lambda a,b=1:(z(a),b)
def invalid_nat():
 return [z(0),z(-1),(),(0,),(0,1),Case("truth",0,()),N(0),Case("order",2,()),Case("zrow",0,(1,)),Case("option",1,2)]
def invalid_int():
 return [0,7,(),(0,), (z(0),1),N(0),Case("truth",1,()),Case("order",0,()),Case("zrow",0,()),Case("zrow",1,(0,))]
def invalid_fraction(raw):
 return [0,(),(z(0),),(z(0),1,0),z(-1),(0,1),(Case("zrow",1,()),1),(z(1),z(0)),(z(1),0),(z(1),()) if raw else q(2,4)]
def valid(kind,op):
 if kind=="integer":
  if op=="fromnat":return [2]
  if op=="check":return list(map(z,[7,2,3,1]))
  if op in ("neg","size"):return [z(-1)]
  if op in ("mul","div"):return [z(0),z(0)]
  return [z(2),z(-3)]
 if op=="fromint":return [z(-1)]
 if op in ("harmeach","harmfinal"):return [0]
 if op=="gcd":return [0,0]
 if op in ("read","neg","inv"):return [q(1,2)]
 if op=="checkadd":return [q(1,2),q(1,3),q(5,6),z(-1),z(1)]
 if op=="checkmul":return [q(1,2),q(1,3),q(1,6),z(1),z(0)]
 if op=="solve":return [q(1),q(0),q(0),q(1),q(2),q(3)]
 if op in ("mul","div"):return [q(0),q(0)]
 return [q(1,2),q(1,3)]
def denial(kind,op,val=None):
 if kind=="integer":return 0 if op=="check" else N(0)
 if op in ("checkadd","checkmul"):return 0
 # only fraction-bearing position; zero denominator exact, never natural denominator for gcd etc
 zero=type(val) is tuple and len(val)==2 and isinstance(val[0],Case) and val[0].ch=="zrow" and type(val[0].v) is int and type(val[1]) is int and val[1]==0
 return Case("qout",1 if zero else 2,())
def cases():
 for kind,ops in (("integer",lib.IOPS),("fraction",lib.FOPS)):
  for op in ops:
   args=valid(kind,op);assert len(args)==lib.arity(kind,op)
   for j in range(len(args)):
    ty="natural" if (kind=="integer" and op=="fromnat") or (kind=="fraction" and op in ("gcd","harmeach","harmfinal")) else "integer" if kind=="integer" or op=="fromint" or (op in ("checkadd","checkmul") and j>=3) else "raw" if op=="read" or (op in ("checkadd","checkmul") and j==2) else "fraction"
    bad=invalid_nat() if ty=="natural" else invalid_int() if ty=="integer" else invalid_fraction(ty=="raw")
    assert len(bad)==len(set(bad))==10
    for k,v in enumerate(bad):
     xs=args.copy();xs[j]=v;p=xs[0] if len(xs)==1 else tuple(xs)
     expected=denial(kind,op,v if ty in ("raw","fraction") else None)
     yield dict(key=f"reader-{kind}-{op}-{j}-{k}",kind=kind,op=op,coordinate=j,category=ty,payload=p,expect=expected)
   if len(args)>1:
    for k,p in enumerate((tuple(args[:-1]),tuple(args+[args[0]]),args[0])):
     yield dict(key=f"reader-{kind}-{op}-envelope-{k}",kind=kind,op=op,coordinate=-1,category="envelope",payload=p,expect=denial(kind,op))
 # exact hand-price controls explicitly frozen. First also present as wrong shape but separate key.
 yield dict(key="reader-hand-1",kind="integer",op="fromnat",payload=(),expect=N(0),coordinate=0,category="hand",hand=[42,4,15])
 yield dict(key="reader-hand-2",kind="integer",op="size",payload=z(-1),expect=1,coordinate=0,category="hand",hand=[87,5,18])
 yield dict(key="reader-hand-3",kind="fraction",op="fromint",payload=z(-1),expect=Case("qout",0,q(-1)),coordinate=0,category="hand",hand=[74,9,22])
def sha(b):return hashlib.sha256(b).hexdigest()
def docs():return {k:json.loads((HERE.parent/"work"/(k+"-F.json")).read_bytes()) for k in ("integer","fraction")}
def encode(o):return (json.dumps(o,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode()
def render(v):return v if type(v) is int else lib.display(v)
def prepare():
 ds=docs()
 with open("MODEL.jsonl","x") as f:
  for r in cases():
   cmd=lib.command(r["kind"],r["op"],r.pop("payload"));expected=r.pop("expect")
   r["expected"]=render(expected);r["cmd"]=lib.pack(cmd)
   try:
    v,m=lib.model(ds[r["kind"]],cmd);r.update(model_result=render(v),W=m.W,C=m.C,E=m.E,model_match=v==expected)
    if "hand" in r:r["hand_match"]=[m.W,m.C,m.E]==r["hand"]
   except (RuntimeError,AssertionError,RecursionError,ValueError,KeyError) as e:
    r.update(model_error=type(e).__name__+":"+str(e),W=100000,C=100000,E=None,model_match=False)
   b=lib.encode(lib.make_start(ds[r["kind"]],cmd,r["W"],r["C"],r["key"],r["kind"]))
   r.update(sha=sha(b),bytes=len(b))
   f.write(encode(r).decode());f.flush()
   if not r["model_match"] or r.get("hand_match") is False:print("DIFF",r,flush=True)
 print("model complete")
CAP=64*1024*1024
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def capture(exe,raw,doc):
 t=time.monotonic()
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  ec=None;problem=None
  try:ec=subprocess.run([str(exe),doc["batch"]+"/"+doc["start"],"ordinary","program-stdin",str(len(raw))],input=raw,stdout=out,stderr=err,timeout=4.8,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:problem="timeout"
  size=out.tell();es=err.tell();out.seek(0);err.seek(0);b=out.read(CAP+1);e=err.read(CAP+1)
  if size>CAP or es>CAP:problem="stream-cap"
  elif ec is not None and ec<0:problem=f"signal{-ec}"
  ans=dict(exit=ec,problem=problem,stdout_sha=sha(b),stderr_sha=sha(e),stdout_bytes=len(b),stderr_bytes=len(e),child_seconds=time.monotonic()-t)
  if e:ans["diagnostic"]=e[:1000].decode(errors="replace")
  if problem or ec!=0 or e or not b.endswith(b"\n"):return ans|{"status":"incomplete" if problem else "error"}
  paid=[0,0];ordinal=0;projection=[]
  try:
   for l in b.splitlines():
    r=json.loads(l)
    if r.get("kind")=="private-event":
     assert r["committed_prefix_before"]==ordinal;ordinal=r["committed_prefix_after"]
     for i,d in enumerate(r["event_debit"]):paid[i]+=d
     assert paid==r["committed_pair"]
    elif r.get("kind")=="public-projection":projection.append(r["projection"])
   assert len(projection)==1
  except (AssertionError,ValueError,KeyError):return ans|{"status":"record-error"}
  return ans|dict(status="return" if "result" in projection[0] else "nonreturn",result=projection[0].get("result"),paid=paid,E=ordinal)
def native(exe,lock):
 ds=docs();exe=pathlib.Path(exe).resolve()
 assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
 rows=[json.loads(l) for l in open("MODEL.jsonl")];active=0
 with open("NATIVE.jsonl","x") as f,open(lock,"a+b") as lk:
  locked=False;batch=0
  try:
   for r in rows:
    if active>=120:
     f.write(encode(dict(key=r["key"],status="NOT RUN budget")).decode());continue
    if not locked or batch>=100 or time.monotonic()-begin>=4.4:
     if locked:fcntl.flock(lk,fcntl.LOCK_UN)
     fcntl.flock(lk,fcntl.LOCK_EX);locked=True;batch=0;begin=time.monotonic()
    cmd=lib.unpack(r["cmd"]);d=lib.make_start(ds[r["kind"]],cmd,r["W"],r["C"],r["key"],r["kind"]);b=lib.encode(d);assert sha(b)==r["sha"]
    t=time.monotonic();ans=capture(exe,b,d);active+=time.monotonic()-t;batch+=1
    ans.update(key=r["key"],kind=r["kind"],op=r["op"],coordinate=r["coordinate"],semantic_match=ans.get("status")=="return" and ans.get("result")==r["expected"],price_match=ans.get("paid")==[r["W"],r["C"]] and ans.get("E")==r["E"],expected=r["expected"])
    f.write(encode(ans).decode());f.flush()
    if not ans["semantic_match"] or not ans["price_match"]:print("DIFF",ans,flush=True)
    if time.monotonic()-begin>=4.4:
     fcntl.flock(lk,fcntl.LOCK_UN);locked=False
  finally:
   if locked:fcntl.flock(lk,fcntl.LOCK_UN)
 print("native active seconds",active,flush=True)
if __name__=="__main__":
 if sys.argv[1]=="model":prepare()
 else:native(*sys.argv[2:])
