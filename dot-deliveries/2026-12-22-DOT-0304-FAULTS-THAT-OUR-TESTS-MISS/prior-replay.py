"""Reproduce root's exact prior-bank joins and baseline captures from the amended inputs."""
import argparse, hashlib,json,pathlib,sys,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
for x in ("inputs","workshop","out"):p.add_argument("--"+x,type=Path,required=True)
a=p.parse_args();here=Path(__file__).resolve().parent
manifest=json.loads((here/"INPUT_BINDINGS.json").read_bytes())
rows=manifest["files"]
idx={}
for row in rows:
 idx[row["path"]]=row["sha256"]
def take(path):
 b=(a.inputs/path).read_bytes();assert hashlib.sha256(b).hexdigest()==idx[path];return b
def source_rows(paths):
 found={}
 for f in paths:
  for l in take(f).splitlines(keepends=True):
   d=json.loads(l);k=d["start"];assert k not in found;found[k]=(d,l)
 return found
a.out.mkdir();(a.out/"starts").mkdir();(a.out/"raw").mkdir()
result=[]
for number,count in [(281,1215),(282,100)]:
 prefixes=[str(Path(k).parent) for k in idx if f"-DOT-{number:04}-" in k and k.endswith("/REPORT.md")]
 assert len(prefixes)==1
 prefix=prefixes[0]+"/"
 doc_files=sorted(k for k in idx if k.startswith(prefix) and (Path(k).name.startswith("DOCUMENTS-") and k.endswith(".jsonl") if number==281 else Path(k).name=="STARTS.jsonl"))
 ans_files=sorted(k for k in idx if k.startswith(prefix) and Path(k).name.startswith("ANSWERS-") and k.endswith(".jsonl"))
 docs,ans=source_rows(doc_files),source_rows(ans_files)
 assert len(docs)==len(ans)==count and docs.keys()==ans.keys()
 for k,(d,l) in sorted(docs.items()):
  assert "/" not in k
  i=f"{number:04}-{k}";(a.out/"starts"/(i+".json")).write_bytes(l)
  result.append(dict(id=i,bank=number,start=k,sha256=hashlib.sha256(l).hexdigest(),bytes=len(l),key=(d.get("fixture_key") or d["batch"]+"/"+d["start"])+("/"+d["reading"] if "reading" in d else ""),answer=ans[k][0]))
(a.out/"index.json").write_text(json.dumps(result,ensure_ascii=False)+"\n")
check_digest=next(v for k,v in idx.items() if "-DOT-0302-" in k and k.endswith("/evaluator/check.py"))
assert hashlib.sha256((a.workshop/"check.py").read_bytes()).hexdigest()==check_digest
sys.path.insert(0,str(a.workshop.resolve()))
from check import run_document, observation, lines
exe=(a.workshop/"build/evaluator").resolve()
with (a.out/"baseline.jsonl").open("x") as f:
 for row in result:
  b=(a.out/"starts"/(row["id"]+".json")).read_bytes()
  assert hashlib.sha256(b).hexdigest()==row["sha256"]
  for observer in ("ordinary","linked-exact"):
   state,body,err=run_document(exe,b,observer)
   (a.out/"raw"/(row["id"]+"-"+observer+".jsonl")).write_bytes(body)
   if err:(a.out/"raw"/(row["id"]+"-"+observer+".stderr")).write_bytes(err)
   try:obs=observation(lines(body),state)
   except Exception as e:obs={"parse_error":str(e)}
   print(json.dumps(dict(id=row["id"],observer=observer,**state,observation=obs),ensure_ascii=False),file=f)
shutil.copyfile(here/"prior-tools/compare.py",a.out/"compare.py")
subprocess.run([sys.executable,"-B",str(a.out/"compare.py")],check=True)
