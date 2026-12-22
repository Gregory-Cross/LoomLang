"""Extra single-component logical changes in NEW toy proof records."""
import copy, json
from pathlib import Path
from collections import Counter
from checker import verify

d=json.loads(Path("DESK-RECORDS.json").read_bytes())
out=[]
for name, v in d["own"].items():
    st,lines=v["start"],v["rows"]
    assert verify(st,lines)[0]=="YES"
    for i,r in enumerate(lines):
        tests=[]
        # Single component changes keep the record schema and shapes.
        for field in ("request","debit","post","pre","deficits","selected_debit","available"):
            if r.get(field) is None: continue
            for j,x in enumerate(r[field]):
                if type(x) is int:
                    z=copy.deepcopy(r[field]);z[j]+=1;tests.append((field,j,z))
        for j,op in enumerate(r.get("operands",[])):
            z=copy.deepcopy(r["operands"]); z[j]["origin"]+=1
            tests.append(("operands",f"{j}.origin",z))
            z=copy.deepcopy(r["operands"]);z[j]["name"]=["pool","m" if op["name"]!=["pool","m"] else "n"]
            tests.append(("operands",f"{j}.name",z))
        ops=r.get("operands",[])
        if len(ops)>1 and ops!=ops[::-1]: tests.append(("operands","reverse",ops[::-1]))
        if r.get("name") is not None:
            tests.append(("name","same-shape",["pool","m" if r["name"]!=["pool","m"] else "n"]))
        if r.get("result"):
            z=copy.deepcopy(r["result"])
            z["content"]=z["content"]+1 if type(z["content"]) is int else 0
            tests.append(("result","content",z))
        if type(r.get("visit")) is int: tests.append(("visit","bool",bool(r["visit"])))
        for field,part,new in tests:
            m=copy.deepcopy(lines);m[i][field]=new
            res=verify(st,m);out.append(dict(start=name,row=i+1,kind=r["kind"],field=field,part=part,result=res))
Path("SEMANTIC-CONTROLS.json").write_text(json.dumps(out,indent=2)+"\n")
print(len(out), dict(Counter(x["result"][0] for x in out)))
print("survivors",[x for x in out if x["result"][0]=="YES"])
assert all(x["result"][0]=="NO" and x["result"][1]==x["row"] for x in out)
