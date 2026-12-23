import json,sys
r=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
b=[6,2]; prices=[[1,0],[1,0],[(2).bit_length()+1+1,1+1]]
assert len(r)==4 and [e["event"] for e in r[:-1]]==["entry","local","tuple"]
for e,p in zip(r[:-1],prices):
    assert e["balances_before"]==b and e["event_debit"]==p
    assert e["requested"]==p
    b=[x-y for x,y in zip(b,p)]
    assert e["settled"]==b
assert r[-1]["projection"]["available"]==b and r[-1]["projection"]["selected_debit"]==prices[-1]
