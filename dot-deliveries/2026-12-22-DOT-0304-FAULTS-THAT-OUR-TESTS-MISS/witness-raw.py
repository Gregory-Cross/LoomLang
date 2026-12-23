"""Retain a few exact raw ordinary/linked witness pairs for source report."""
import argparse,json,hashlib,resource,subprocess,tempfile
from pathlib import Path
import runner as r
p=argparse.ArgumentParser()
for n in ("base","delivery","work","lock"):p.add_argument("--"+n,type=Path,required=True)
a=p.parse_args()
for n in vars(a):setattr(a,n,getattr(a,n).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
d=a.delivery/"selected-raw";d.mkdir(exist_ok=True)
pairs=[("M139","N03-self-restart","ordinary"),("M176","N01-preceding-get","ordinary"),
       ("M177","N43-formed-empty","ordinary"),("M160","N05-selection-first-visit","linked-exact"),
       ("M094","N49-held-subject-cut","ordinary"),("M099","N50-arithmetic-held-stop","ordinary")]
rows=[]
with r.lock(a.lock):
 for mid,name,obs in pairs:
  raw=(a.delivery/"new-docs"/(name+".json")).read_bytes()
  for kind,exe in (("base",a.base/"evaluator"),("mutant",a.work/"variants"/(mid+".exe"))):
   with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
    result=subprocess.run([str(exe),r.start_key(raw),obs,"program-stdin",str(len(raw))],input=raw,stdout=f,stderr=e,timeout=2,check=False)
    f.seek(0);e.seek(0);body,err=f.read(r.CAP+1),e.read(r.CAP+1)
   assert len(body)<=r.CAP and len(err)<=r.CAP
   stem=f"{mid}-{name}-{obs}-{kind}"
   assert len(body)<250*1024
   (d/(stem+".jsonl")).write_bytes(body)
   if err:(d/(stem+".stderr")).write_bytes(err)
   rows.append(dict(id=mid,name=name,observer=obs,image=kind,exit=result.returncode,sha256=r.sha(body),bytes=len(body),stderr_sha256=r.sha(err)))
r.dump(a.delivery/"SELECTED-RAW-INDEX.json",rows)
print(len(rows))
