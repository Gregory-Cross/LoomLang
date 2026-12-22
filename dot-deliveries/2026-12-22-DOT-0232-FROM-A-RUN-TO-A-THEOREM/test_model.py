"""Twenty benign desk-only controls; no actual run, proof or receipt tampering."""
from copy import deepcopy
from checker import read_examples,evaluate

C,M,U,T=read_examples()

def test(q,base,field,val,expected):
    rec=deepcopy(base)
    rec[field]=val
    got=evaluate(rec)
    print(q,expected,got)
    assert got==expected

test("Q01",C,"schema","unknown-format","schema")
test("Q02",C,"id","not-a-fixture","id")
test("Q03",C,"question","degree-sum","question")
test("Q04",C,"domain","unlabelled","domain")
test("Q05",C,"bound",4,"bound")
test("Q06",C,"order","unspecified","order")
test("Q07",C,"kind","bounded-universal","kind")
test("Q08",C,"scope","whole-domain","scope")
test("Q09",C,"end","incomplete","end")
test("Q10",C,"qualification","unknown","qualification")
test("Q11",C,"manifest",{k:v for k,v in C["manifest"].items() if k!="machine"},"manifest")
test("Q12",C,"provenance",{**C["provenance"],"producer":None},"provenance")
test("Q13",C,"provenance",{**C["provenance"],"run":"toy-U"},"run")
test("Q14",C,"rows",C["rows"][1:],"coverage")
test("Q15",C,"rows",C["rows"]+[C["rows"][0]],"cover-duplicate")
test("Q16",C,"rows",[{**C["rows"][0],"n":4}]+C["rows"][1:],"row-domain")
test("Q17",C,"rows",[{**C["rows"][0],"degrees":[0,0,1]}]+C["rows"][1:],"row-observation")
test("Q18",T,"result",{"counts":{**T["result"]["counts"],"3":[1,3,3,0]}},"result")
test("Q19",M,"result",{"n":3,"mask":1},"result")
test("Q20",U,"note","out-of-schema","fields")
print("20/20 benign controls refused for expected category")
