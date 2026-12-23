"""Build replay ledgers and exact concatenations without altering captured bytes."""
import json,pathlib,hashlib,collections,sys
from names import namepaths,at,enc
from forward import forward
from inverse import inverse
P=pathlib.Path;q=P(sys.argv[1]);d=q/"delivery";a=q/"adapter-final";raw=q/"raw"
sha=lambda b:hashlib.sha256(b).hexdigest()
rs=list(map(json.loads,(a/"results.jsonl").open()));assert len(rs)==3114
prior={}
for f in sorted((q/"inputs").glob("dot-deliveries/*0302*/evaluator/R1-CASES-*.jsonl")):
 for x in map(json.loads,f.open()):prior[(x["name"],x["observer"])]=x
def chunk_lines(name,items):
 j=1;body=b""
 for x in items:
  ln=(enc(x)+"\n").encode()
  if len(body)+len(ln)>160000:
   (d/(f"{name}-{j:02}.jsonl")).write_bytes(body);j+=1;body=b""
  body+=ln
 if body:(d/(f"{name}-{j:02}.jsonl")).write_bytes(body)
counts=collections.defaultdict(collections.Counter); ledger=[]
for r in rs:
 c=counts[r["group"]];c["captures"]+=1;c[r["status"]]+=1
 old=(raw/(r["id"]+".stdout")).read_bytes()
 r2={k:r[k] for k in ("group","batch","start","observer","exit","incomplete","input_sha256","stdout_sha256","stdout_bytes","stderr_sha256","stderr_bytes","status")}
 if r["group"]=="E3":
  ref=prior[(r["start"],r["observer"])]
  assert r["stdout_sha256"]==ref["canonical_sha256"] and r["stderr_sha256"]==ref["diagnostic_sha256"]
  c["0302-byte-matches"]+=1
 if r["status"]=="roundtrip":
  b=(a/(r["id"]+".new")).read_bytes();x=list(map(json.loads,old.splitlines()));y=list(map(json.loads,b.splitlines()));assert len(x)==len(y)
  changed=sum(n!=at(s,p) for t,s in zip(x,y) for p,n in namepaths(t))
  total=sum(1 for t in x for p,n in namepaths(t));c["record_lines"]+=len(x);c["name_refs"]+=total;c["changed_refs"]+=changed
  c["formations"]+=r["formation_count"];c["changed_formation_names"]+=r["name_differences"]
  r2.update(new_sha256=sha(b),inverse_sha256=r["inverse_sha256"],lines=len(x),formations=r["formation_count"],changed_formation_names=r["name_differences"],name_refs=total,changed_refs=changed)
 else:r2["diagnostic"]=r.get("diagnostic",r.get("reason"))
 ledger.append(r2)
chunk_lines("RUN-LEDGER",ledger)
(d/"COUNTS.json").write_text(json.dumps(counts,indent=2,sort_keys=True)+"\n")
wanted=[r for r in rs if r["group"]=="288" and r["observer"]=="linked-exact"]
ids=["MixA","MixB","Repeat-F","ZeroSeed","ZeroNew","NoneHit-F","EmptyLen-F","BareArg","Fail","CallShort"]
wanted += [next(r for r in rs if r["group"]=="E3" and r["start"]==x and r["observer"]=="linked-exact") for x in ids]
assert len(wanted)==40 and all(r["status"]=="roundtrip" for r in wanted)
# Record bytes kept exactly; several blocks for blob-size ease. Index gives raw offsets and digests.
index=[]
writers={k:[1,bytearray()] for k in ("starts","old","expected")}
def append(kind,data):
 n,body=writers[kind]
 if len(body)+len(data)>160000 and body:
  (d/f"{kind.upper()}-{n:02}.jsonl").write_bytes(body);n+=1;body=bytearray()
 assert len(data)<=160000,(kind,len(data))
 meta=dict(file=f"{kind.upper()}-{n:02}.jsonl",offset=len(body),bytes=len(data),sha256=sha(data))
 body.extend(data);writers[kind]=[n,body];return meta
for r in wanted:
 i=r["id"];ds=(raw/(i[:4]+".input")).read_bytes();os=(raw/(i+".stdout")).read_bytes();ns=(a/(i+".new")).read_bytes()
 index.append(dict(start=r["start"],batch=r["batch"],group=r["group"],observer=r["observer"],start_bytes=append("starts",ds),old=append("old",os),expected=append("expected",ns)))
for k,(n,b) in writers.items():
 if b:(d/f"{k.upper()}-{n:02}.jsonl").write_bytes(b)
(d/"EXPECTED-INDEX.json").write_text(json.dumps(index,indent=2)+"\n")
for r in index:
 for k in ("start_bytes","old","expected"):
  meta=r[k];data=(d/meta["file"]).read_bytes()[meta["offset"]:meta["offset"]+meta["bytes"]]
  assert sha(data)==meta["sha256"]
print("40 exact starts/old/expected streams indexed and verified")
# supplementary nested ready captures
ready=d/"ready-visit"
for i in range(4):
 doc=json.loads((ready/f"ready-{i}.json").read_bytes())
 for obs in ("ordinary","linked-exact"):
  f=ready/f"ready-{i}-{obs}.stdout";old=f.read_bytes()
  new,s=forward(old,doc);assert inverse(new,doc)==old
  (ready/f"ready-{i}-{obs}.expected").write_bytes(new)
print("8 ready visit actual captures forward/inverse exact")
print(json.dumps(counts,sort_keys=True))
