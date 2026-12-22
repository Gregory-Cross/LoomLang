"""Run the proposed checker only on toy records, not actual evidence."""
import json
import copy
import sys
from pathlib import Path
from importlib import import_module
from collections import Counter

def altered(value):
    if type(value) is int: return value+1
    if isinstance(value,str): return value+"!"
    if value is None: return ["other"]
    if type(value) is bool: return not value
    if isinstance(value,list): return value+["other"]
    if isinstance(value,dict): return {**value,"extra":"other"}
    raise ValueError

def main(module):
    verify=import_module(module).verify
    here=Path(__file__).parent
    data=json.loads((here/"DESK-RECORDS.json").read_bytes())
    out=dict(frozen=[],own=[],mutations=[])
    for label,v in data["frozen"].items():
        s=json.loads((here.parent/"inputs/compiler/m2/editions/E3/mixed"/(label+".json")).read_bytes())
        for obs,rows in v.items():
            res=verify(s,rows if rows is not None else [],obs)
            out["frozen"].append(dict(label=label,observer=obs,rows=0 if rows is None else len(rows),result=res))
    for label,v in data["own"].items():
        s,rows=v["start"],v["rows"]; res=verify(s,rows)
        out["own"].append(dict(label=label,rows=len(rows),result=res))
        if res[0]!="YES": continue
        for i,row in enumerate(rows):
            candidates=[]
            for field in row:
                m=copy.deepcopy(rows); m[i][field]=altered(row[field])
                candidates.append((field,m))
            m=copy.deepcopy(rows);del m[i]; candidates.append(("missing-line",m))
            m=copy.deepcopy(rows);m.insert(i,copy.deepcopy(row));candidates.append(("duplicate-line",m))
            if i+1<len(rows):
                m=copy.deepcopy(rows);m[i],m[i+1]=m[i+1],m[i]
                candidates.append(("swap-next",m))
            for field,m in candidates:
                r=verify(s,m)
                out["mutations"].append(dict(start=label,row=i+1,kind=row["kind"],change=field,result=r))
    (here/f"RESULTS-{module}.json").write_text(json.dumps(out,indent=2)+"\n")
    for key in out:
        print(key,len(out[key]),dict(Counter(x["result"][0] for x in out[key])))
        if key!="mutations":
            for x in out[key]:
                if x["result"][0]!="YES": print(x)
    survivors=[x for x in out["mutations"] if x["result"][0]=="YES"]
    print("survivors",survivors)
    print("mutations by row-kind",dict(Counter(x["kind"] for x in out["mutations"])))
if __name__=="__main__": main(sys.argv[1])
