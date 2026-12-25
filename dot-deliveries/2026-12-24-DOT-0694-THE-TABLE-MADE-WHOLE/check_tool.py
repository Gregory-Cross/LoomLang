import json, pathlib, sys
from allowance import calculate
root=pathlib.Path(sys.argv[1])
rows=[]
def check(ed,prog,doc,expected):
    result=calculate(ed,prog,doc)
    got=[result["W"],result["C"]]
    rows.append({"edition":ed,"program":prog,"expected":expected,"got":got,"match":got==expected,"counts":result["counts"]})
for prog,ed,name,expected in [
    ("06","E3","06-check-a-double",[[80,5],[80,5]]),
    ("07","E3","07-exact-difference",[[75,4],[41,2]]),
    ("08","E4","08-prime-proof-tree",[[14301,978],[14301,978]]),
    ("09","E3","09-shortest-walk",[[6615,378],[6615,378]]),
    ("13","E3","13-code-distance",[[9480,520],[9480,520]])]:
    for i in range(2):
        doc=json.loads((root/"examples"/name/f"input-{i+1}.json").read_text())
        check(ed,prog,doc,expected[i])
for claim,eqs,digits,expected in [
    ("solution",["110=1","011=0","101=1"],"100",[73728,73728]),
    ("no solution",["110=1","011=1","101=1"],"111",[57344,57344])]:
    check("E4","17",{"data":{"question":{"unknowns":3,"equations":eqs,"claim":claim},"evidence":{"digits":digits}}},expected)
doc=json.loads((root/"examples/13-code-distance/input-1.json").read_text())
for ed,prog,inp in [("E4","13",doc),("E4","11",doc),("E3","13",{"data":{"question":doc["data"]["question"],"evidence":{"witness":doc["data"]["evidence"]["witness"],"lower":[]}}})]:
    try:
        calculate(ed,prog,inp)
        rows.append({"edition":ed,"program":prog,"expected":"no allowance","match":False})
    except ValueError as e:
        rows.append({"edition":ed,"program":prog,"expected":"no allowance","got":str(e),"match":True})
print(json.dumps(rows,indent=2))
assert all(x["match"] for x in rows)
