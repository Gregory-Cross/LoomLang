import json,copy,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
base=json.loads((p/"new-docs/N31-selection-zero.json").read_bytes())
base["selection"]=["d","out",1]
rows=[]
def save(id,mid,d,why,diag=None):
 d=copy.deepcopy(d);d["start"]=id;d["context"]["program"]="P"+id;d["context"]["admission_map"]="M"+id
 raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode()
 (p/"new-docs"/(id+".json")).write_bytes(raw)
 rows.append(dict(id=id,target_mutant=mid,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="tool-error",result=None,paid=[0,0],paid_events=0,linked=None,ordinary=None,reason=why,expected_diagnostic=diag))
d=copy.deepcopy(base)
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["call","f",["a","b"]],"a":["literal","v0"],"b":["literal","v0"]}}
d["program"]["definitions"]["f"]={"parameters":["p"],"root":"x","sites":{"x":["literal","v0"]}}
save("N44-extra-call","M006",d,"E3-a calls must match positive arity; two arguments to unary f is document error, no entry.")
d=copy.deepcopy(base);d["declarations"]=[["a",1]]
d["program"]["definitions"]["f"]={"parameters":["p"],"rules":[{"patterns":[["con","a",0,[["var","x"],["var","y"]]]],"body":"out"}],"sites":{"out":["literal","v0"]}}
save("N45-two-subpatterns","M010",d,"E3-a a constructor pattern contains zero or one subpattern, never two, even in an uncalled definition.")
d=copy.deepcopy(base);d["declarations"]=[["a",1]]
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["case_of","sub","a",[[1,"one"]],None],"sub":["local","d.p"],"one":["literal","v0"]}}
d["selection"]=["d","sub",1]
save("N46-range-and-coverage","M029",d,"E3-a branch ordinal 1 invalid for count 1, and branch 0 not covered. No else: two independent grounds, no ordered report.",
     "program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined\n")
d=copy.deepcopy(base);d["pool"]["a0"]=["case","a",1,0,"e"];d["pool"]["t"]=["tuple",["a0","a0"]];d["admissions"]["h0"]="t"
save("N47-repeated-root-fault","M039",d,"E3-a rooted tuple traverses two occurrences of illegal undeclared case, count separately. Two grounds, no report.",
     "program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined\n")
(p/"ADAPTIVE-1-PREDICTIONS.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False)+"\n")
