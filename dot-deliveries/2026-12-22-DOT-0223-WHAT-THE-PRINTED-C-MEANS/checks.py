"""Checks only newly written fragment model, using read-only listed starts."""
from pathlib import Path
import json
import hashlib
from reader import decode, Refused
from source_plan import sources

D=Path(__file__).resolve().parent
def load(n):return json.loads((D/n).read_text())
def save(n,obj):(D/n).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
texts=load("TEXT-FIXTURES.json")
expected=load("EXPECTED-PLANS.json")
assert len(texts)==len(expected)==20 and list(texts)==list(expected)
plans={};rows=[];controls=[]
for k,x in texts.items():
    plan=decode(x)
    plans[k]=plan
    rows.append({"case":k,"status":"AGREE" if plan==expected[k] else "DIFFER","lines":len(x.splitlines()),
                 "nodes":len(plan["rows"]),"actions":sum(len(f["actions"]) for f in plan["functions"].values()),
                 "text_sha256":hashlib.sha256(x.encode()).hexdigest()})
    assert plan==expected[k],k
    # One benign punctuation/lexical error on the first metadata declaration.
    # Nothing is compiled; no invalid execution plan is submitted. Preserve
    # all declarations' values. The malformed text stays a local model string.
    lines=x.splitlines()
    # Frozen first line declaration for each case: formals, args or written.
    assert lines[0].endswith(";")
    lines[0]=lines[0][:-1]
    try:
        decode("\n".join(lines)+"\n")
    except Refused as e:
        assert e.line==1,(k,e.line)
        controls.append({"case":k,"arm":"missing-declaration-terminator","status":"REFUSED","line":e.line,"reason":e.reason})
    else:
        controls.append({"case":k,"arm":"missing-declaration-terminator","status":"UNEXPECTED ACCEPT"})
        raise AssertionError(k)
keys=list(texts)
for i,k in enumerate(keys):
    q=keys[(i+1)%len(keys)]
    other=decode(texts[q])
    assert other==expected[q]
    assert other!=expected[k],(k,q)
    differ=[a for a in other if other[a]!=expected[k][a]]
    controls.append({"case":k,"arm":"other-ordinary-source-text","other":q,"status":"VALID DIFFERENT STATIC PLAN","fields":differ})
assert len(controls)==40
profile_rows=[]
manifest=json.loads((D.parent/"public-inputs.json").read_text())
wanted=[f for f in manifest["files"] if f["path"].startswith("compiler/m2/editions/E3/mixed/")]
assert len(wanted)==20
for f in sorted(wanted,key=lambda x:x["path"]):
    b=(D.parent/"inputs"/f["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest()==f["sha256"]
    d=json.loads(b)
    profile=d["context"]["descriptors"]["profile"]
    assert profile in {"a3a-pair","a3b-pair"}
    profile_rows.append({"file":Path(f["path"]).name,"profile":profile,"status":"NOT RUN: E3 image gate C347–348"})
# A separate purely ordinary mathematical sample on known carriers, for paper
# interpretation of return place only. Never derives runtime/host records.
def example_value(tree,env,defs):
    site,op,data,args=tree
    if op=="LOCAL":return env[data]
    if op=="LITERAL":return {"v0":0,"v1":1,"v2":2}[data]
    if op=="LET":
        a=example_value(args[0],env,defs)
        # owner is invariant in this recursive expression tree
        owner=next(iter(env)).split(".")[0]
        return example_value(args[1],{**env,owner+"."+site:a},defs)
    xs=[example_value(k,env,defs) for k in args]
    if op=="CALL":
        formals,body=defs[data]
        return example_value(body,dict(zip(formals,xs)),defs)
    if op=="ADD":return xs[0]+xs[1]
    if op=="SUB":return max(0,xs[0]-xs[1])
    if op=="TUPLE":return tuple(xs)
    if op=="LENGTH":return len(xs[0])
    if op=="GET":
        subject,i=xs
        return subject[i] if isinstance(subject,tuple) and i<len(subject) else {"case":"none"}
    raise AssertionError(op)
value_rows=[]
for k,(defs,_) in sources.items():
    if k.startswith(("19-","20-")):
        value_rows.append({"case":k,"result":"No ordinary result from unbounded self tail; NOT RUN. Finite work refusal under admitted finite grant."})
    else:
        value_rows.append({"case":k,"result":example_value(defs[0][2],{"d.p":3},{x[0]:(x[1],x[2]) for x in defs})})
save("PARSED-PLANS.json",plans)
save("RESULTS.json",{"positive":rows,"controls":controls,"frozen_starts":profile_rows,"declared_sample_values":value_rows})
for row in rows:print(row["status"],row["case"],row["nodes"],row["actions"])
for row in controls:print(row["status"], row["case"],row["arm"],row.get("line",row.get("other")))
print("positive",len(rows),"agree",sum(r["status"]=="AGREE" for r in rows),"nodes",sum(r["nodes"] for r in rows),"actions",sum(r["actions"] for r in rows))
print("controls",len(controls),"refused",sum(r["status"]=="REFUSED" for r in controls),"different",sum(r["status"]=="VALID DIFFERENT STATIC PLAN" for r in controls))
print("frozen starts",len(profile_rows),"NOT RUN",len(profile_rows))
print("paper samples",len(value_rows),"finite result",len(value_rows)-2)
