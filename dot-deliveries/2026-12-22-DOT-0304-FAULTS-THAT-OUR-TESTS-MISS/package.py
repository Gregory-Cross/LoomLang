"""Write compact, replayable matrix/result packet from completed bounded campaign files."""
import argparse, collections, hashlib,json,pathlib,shutil
from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+"\n")
def lines_split(root,name,rows,lim=180000):
    chunk=[];size=0;n=1
    for row in rows:
        s=json.dumps(row,separators=(",",":"),ensure_ascii=False)+"\n"
        if chunk and size+len(s.encode())>lim:
            (root/f"{name}-{n:02}.jsonl").write_text("".join(chunk));n+=1;size=0;chunk=[]
        chunk.append(s);size+=len(s.encode())
    if chunk:(root/f"{name}-{n:02}.jsonl").write_text("".join(chunk))
def main():
 p=argparse.ArgumentParser()
 for name in ("prepared","work","delivery","prior"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();d=a.delivery;w=a.work
 mutants=sum([load(d/name) for name in ("MUTATIONS.json","SUPPLEMENT-MUTATIONS.json","UNIT-MUTATIONS.json")],[])
 ids=[x["id"] for x in mutants]
 initial={x["id"]:load(w/"matrix"/(x["id"]+".json")) for x in mutants if (w/"matrix"/(x["id"]+".json")).exists()}
 prior={x["id"]:load(w/"prior-matrix"/(x["id"]+".json")) for x in mutants if (w/"prior-matrix"/(x["id"]+".json")).exists()}
 cover=load(w/"COVER.json") if (w/"COVER.json").exists() else None
 base=[json.loads(l) for l in (w/"baseline.jsonl").read_bytes().splitlines()]
 names=list(dict.fromkeys(x["id"] for x in base))+["N43-formed-empty"]
 base_by={(x["id"],x["observer"]):x["capture"] for x in base}
 for x in load(w/"supplement-baseline.json"):base_by[x["id"],x["observer"]]=x["capture"]
 for pfile in sorted(w.glob("adaptive*-results.json")):
    for x in load(pfile):base_by[x["id"],x["observer"]]=x["baseline"]
 if cover: final=cover["matrices"]
 else:final={mid:{x["id"]:x["codes"] for x in m["matrix"]} for mid,m in initial.items()}
 with (d/"E3-NEW-INITIAL-MATRIX.tsv").open("w") as f:
  f.write("mutation\tbuild\t"+"\t".join(names)+"\n")
  for mid in ids:
   result=initial.get(mid)
   codes={x["id"]:x["codes"] for x in result["matrix"]} if result else {}
   state=result["compile"]["status"] if result else "NOT RUN"
   f.write("\t".join([mid,state,*[codes.get(name,"??") for name in names]])+"\n")
 with (d/"FINAL-MEASURED-MATRIX.tsv").open("w") as f:
  cols=(cover["doc_ids"] if cover else names)
  f.write("mutation\t"+"\t".join(cols)+"\n")
  for mid in ids:f.write("\t".join([mid,*[final.get(mid,{}).get(name,"??") for name in cols]])+"\n")
 # Prior-prefix matrices in the single immutable size/ID order.
 priorder=sorted(load(a.prior/"index.json"),key=lambda x:(x["bytes"],x["id"]))
 assert len(priorder)==1315
 with (d/"PRIOR-PREFIX-MATRIX.tsv").open("w") as f:
  f.write("mutation\tchecked_documents\teligible\tcutoff_verified_new_bytes\tfirst_distinguishing_doc\tunknown_cells\tcodes_in_prior_order\n")
  for mid,x in sorted(prior.items()):
   assert [z["id"] for z in x["matrix"]]==[i["id"] for i in priorder[:len(x["matrix"])]]
   codes="".join(z["codes"] for z in x["matrix"])
   cut=x.get("cutoff_verified_new")
   f.write("\t".join(str(v) for v in [mid,len(x["matrix"]),x.get("eligible",len(priorder)),cut[0] if cut else None,
       x["witnesses"][0]["id"] if x["witnesses"] else None,x.get("unknown_cells",0),codes])+"\n")
 exnames={"E3-"+k for k in load(a.prepared/"public/compiler/m2/editions/E3/checks.json")["examples"]}
 table=[]
 for row in mutants:
  mid=row["id"];x=initial.get(mid)
  orig={z["id"]:z["codes"] for z in x["matrix"]} if x else {}
  matrix=final.get(mid,{})
  def count(which,mat):
   return collections.Counter(c for name,codes in mat.items() if which(name) for c in codes)
  o3=count(lambda n:n.startswith("E3-"),orig); f3=count(lambda n:n.startswith("E3-"),matrix)
  cn=count(lambda n:n.startswith("N"),matrix);cp=count(lambda n:n.startswith("028"),matrix)
  distinct=lambda ctr:sum(ctr[k] for k in "PRDE")
  table.append(dict(id=mid,rule=row["rule"],reason=row["reason"],compile=x["compile"] if x else {"status":"NOT RUN"},
                    original_e3_counts=dict(o3),final_e3_counts=dict(f3),final_180_example_counts=dict(count(lambda n:n in exnames,matrix)),final_20_derived_counts=dict(count(lambda n:n.startswith("E3-") and n not in exnames,matrix)),new_counts=dict(cn),prior_counts=dict(cp),
                    e3_noticed=bool(distinct(f3)),measured_noticed=bool(distinct(f3)+distinct(cn)+distinct(cp))))
 lines_split(d,"MUTATION-RESULTS",table)
 # Keep original detailed sample witnesses, separate from final rechecked ones.
 lines_split(d,"ORIGINAL-MUTANT-WITNESSES",[dict(id=mid,witnesses=x["witnesses"]) for mid,x in sorted(initial.items())])
 lines_split(d,"PRIOR-WITNESSES",[dict(id=mid,witnesses=x["witnesses"]) for mid,x in sorted(prior.items())])
 status=[]
 for p in sorted((w/"status-recheck").glob("*.json")):
  status.extend(dict(mutant=p.stem,**x) for x in load(p))
 lines_split(d,"EXIT-RECHECK",status)
 # freeze/audit baselines and diagnostics.
 for name in ["new-validation.json","supplement-validation.json","speed-validation.json"]+[x.name for x in sorted(w.glob("adaptive*-results.json"))]:
  if (w/name).exists():shutil.copyfile(w/name,d/name)
 x=load(w/"E3-baseline-audit.json");lines_split(d,"E3-BASELINE",x["rows"])
 # Exact chosen docs and witnesses, avoiding giant full raw corpora.
 if cover:
  chosen=d/"chosen-starts";chosen.mkdir(exist_ok=True)
  idx={v["id"]:v for v in priorder}
  checks=load(a.prepared/"public/compiler/m2/editions/E3/checks.json")
  prior_comp={(x["id"],x["observer"]):x for x in map(json.loads,(a.prior/"comparison.jsonl").read_bytes().splitlines())}
  def file_for(doc):
   if doc.startswith("N"):return d/"new-docs"/(doc+".json")
   if doc.startswith("028"):return a.prior/"starts"/(doc+".json")
   n=doc[3:]; return a.prepared/"public/compiler/m2/editions/E3"/(checks["examples"][n]["file"] if n in checks["examples"] else "derived/"+n+".json")
  selected=[]
  for name in cover["solution"]["selected"]:
   f=file_for(name);data=f.read_bytes();(chosen/(name+".json")).write_bytes(data)
   obs=[base_by.get((name,o)) for o in ("ordinary","linked-exact")]
   if name.startswith("028"):obs=[prior_comp[name,o] for o in ("ordinary","linked-exact")]
   selected.append(dict(id=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),notice_mutants=cover["selected_notices"][name],
                        observations=obs))
  dump(d/"CHOSEN.json",dict(**cover["solution"],covered=cover["covered"],selected_documents=selected,survivors=cover["survivors"]))
  lines_split(d,"SMALLEST-WITNESS",[dict(mutant=k,**v) for k,v in cover["smallest_measured"].items()])
  required={v["id"] for v in cover["smallest_measured"].values() if v["id"].startswith("028")}
  wr=d/"prior-witness-starts";wr.mkdir(exist_ok=True)
  for name in required:shutil.copyfile(file_for(name),wr/(name+".json"))
 # print summary for main report
 built=sum(x["compile"]["status"]=="built" for x in table)
 e3=sum(x["e3_noticed"] for x in table)
 measured=sum(x["measured_noticed"] for x in table)
 print(json.dumps(dict(frozen=len(ids),completed=len(initial),built=built,e3_noticed=e3,
                       e3_survivors=built-e3,measured_coverage=measured,unnoticed=built-measured,
                       prior_checkpoints=len(prior),prior_attempts=sum(len(x["matrix"]) for x in prior.values()),
                       not_built=[x["id"] for x in table if x["compile"]["status"]!="built"],
                       undetected_completed=[x["id"] for x in table if x["compile"]["status"]=="built" and not x["measured_noticed"]],
                       cover=(cover["solution"] if cover else None)),indent=2))
if __name__=="__main__":main()
