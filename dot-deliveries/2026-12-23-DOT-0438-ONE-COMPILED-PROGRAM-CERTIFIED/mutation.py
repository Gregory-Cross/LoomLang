"""Safe static experiments: never execute altered C.
Semantic counterpart documents tested only in bound page model, not C runtime."""
from trial import HERE, ROOT, a1_emit, checker,raw,sha
import pathlib,json,copy,importlib.util,re,collections
M=next((ROOT/"dot-deliveries").glob("*0406*"))/"corrected.py"
spec=importlib.util.spec_from_file_location("page0406",M);page=importlib.util.module_from_spec(spec);spec.loader.exec_module(page)
def pair(doc,mut,observer):
 a,c=page.evaluate(raw(doc),observer);b,d=page.evaluate(raw(mut),observer)
 assert a==b==0 and c!=d,(doc["start"],a,b)
 A=[json.loads(x)for x in c.splitlines()]; B=[json.loads(x)for x in d.splitlines()]
 li=next(i for i,(u,v)in enumerate(zip(A,B))if u!=v)
 return dict(observer=observer,original_sha=sha(c),altered_sha=sha(d),first_line=li+1,original=A[li],altered=B[li],original_projection=A[-1],altered_projection=B[-1])
def main():
 docs=[json.loads(x)for x in (HERE/"DOCS.jsonl").read_bytes().splitlines()]
 groups={k:0 for k in ("operator","literal","operands")}
 rows=[];mutdir=HERE/"MUTANTS";mutdir.mkdir(exist_ok=True)
 for d in docs:
  if min(groups.values())>=10:break
  ok_c,meta=a1_emit.emit(raw(d),"production")
  need,err=checker.check(d,ok_c)
  if not need:continue
  sites,root,pool,g,post,parent,num,N=checker.obligations(d)
  for s in post:
   op,label,ch=g[s];i=num[s]
   for cat in ("operator","literal","operands"):
    if groups[cat]>=10:continue
    mut=copy.deepcopy(d); ms=mut["program"]["definitions"]["d"]["sites"];expect=checker.required_lines(d)
    if cat=="operator" and op in ("add","sub"):
     alt="sub"if op=="add" else"add";ms[s][1]=alt
     old=next(x for x in expect if x.startswith('{"'+s+'","d.'+s+'",'))
     new=old.replace(','+op.upper()+',',','+alt.upper()+',',1)
    elif cat=="literal" and op=="literal":
     alt=next(k for k in pool if k!=label);ms[s][1]=alt
     old=next(x for x in expect if x.startswith('{"'+s+'","d.'+s+'",'))
     new=old.replace(',"'+label+'",LITERAL',',"'+alt+'",LITERAL',1)
    elif cat=="operands" and op in ("add","sub") and len(ch)==2:
     # Exact child array swap; candidate source counterpart swaps children.
     ms[s][2]=list(reversed(ms[s][2]))
     old=f"static const size_t args_{i}[]={{"+','.join(str(num[c])for c in ch)+"};"
     new=f"static const size_t args_{i}[]={{"+','.join(str(num[c])for c in reversed(ch))+"};"
    else:continue
    assert old!=new and ok_c.count(old.encode())==1
    changed=ok_c.replace(old.encode(),new.encode(),1)
    yes,reason=checker.check(d,changed);assert not yes
    witness=[]
    try:
     for obs in ("ordinary","linked-exact"):witness.append(pair(d,mut,obs))
    except AssertionError:continue
    key=f"{cat}{groups[cat]:02}"
    (mutdir/(key+".doc.json")).write_bytes(raw(d));(mutdir/(key+".right.c")).write_bytes(ok_c);(mutdir/(key+".wrong.c")).write_bytes(changed);(mutdir/(key+".counterpart.json")).write_bytes(raw(mut))
    rows.append(dict(id=key,source=d["start"],site=s,kind=cat,old=old,new=new,checker=reason,original_sha=sha(ok_c),mutant_sha=sha(changed),model_witness=witness))
    groups[cat]+=1
 print("mutation rows",len(rows),groups)
 (HERE/"MUTATION.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n"for r in rows))
 assert min(groups.values())==10
 # Legitimate harmless C style changes are rejected: conservative false-refusals.
 controls=[]
 for d in docs[:5]:
  c,m=a1_emit.emit(raw(d),"production")
  yes,why=checker.check(d,c)
  harmless=c.replace(b"ticket loom_a1_tickets",b"ticket  loom_a1_tickets",1)
  n,y=checker.check(d,harmless)
  assert yes and not n
  controls.append(dict(id=d['start'],change='one horizontal whitespace between tokens',accepted=n,reason=y))
 (HERE/"RIGHT-REFUSALS.json").write_text(json.dumps(controls,indent=2)+"\n")
 # All exact source panel documents on existing independent page model for both observers.
 model=[]
 for d in docs:
  row={"id":d["start"],"observers":{}}
  for obs in ("ordinary","linked-exact"):
   rc,b=page.evaluate(raw(d),obs)
   lines=[json.loads(x)for x in b.splitlines()]
   row["observers"][obs]={"exit":rc,"bytes":len(b),"sha256":sha(b),"projection":lines[-1]if lines else None}
  model.append(row)
 (HERE/"PAGE-RESULTS.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n"for r in model))
 print("model",len(model),{ob:collections.Counter(r["observers"][ob]["exit"]for r in model)for ob in ("ordinary","linked-exact")})
if __name__=="__main__":main()
