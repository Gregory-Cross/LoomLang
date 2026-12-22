"""Cross-check independently derived paper predictions for actual generated starts."""
import json
from pathlib import Path
from evaluator_r2 import Eval
expect={
 "H02":([3,0],{"kind":"return","value":1}),
 "H04":([14,7],{"kind":"return","value":["tuple",["case","a",0,1],["case","a",1,1]]}),
 "H05":([6,0],{"kind":"return","value":1}),
 "H10":([10,4],{"kind":"return","value":1}),
 "H13":([5,0],{"kind":"failure","definition":"f1","arguments":[1,1],"held":[]}),
 "H26":([15,7],{"kind":"return","value":["tuple",["tuple",1],["case","a",1,["tuple",1]]]}),
 "H29":([2,0],{"kind":"return","value":["case","option",0,["tuple"]]}),
}
for id,(debit,proj) in expect.items():
    d=json.loads(Path("starts",id+".json").read_text())
    x=Eval(d,(10000,10000)).run()
    assert x["debit"]==debit and {k:v for k,v in x["outcome"].items() if k!="name"}==proj
    assert x["sample"]==[[1,0],[9999,10000]]
    print(id,"PASS",debit,proj,x["sample"])
# The two identical paid tuple formations are separate events with one logical name.
x=json.loads(Path("traces/H06.json").read_text())
q=[(r["site"],r["result_name"],r["interned"],r["request"]) for r in x["reached"] if r["row"]=="tuple.form"]
assert q[0][1]==q[1][1] and q[0][2] is False and q[1][2] is True and q[0][0]!=q[1][0] and q[0][3]==q[1][3]
print("H06 independent formation events and logical interning",q)
