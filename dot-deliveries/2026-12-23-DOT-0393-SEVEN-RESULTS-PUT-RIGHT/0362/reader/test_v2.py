import json,hashlib
from reader_v2 import read
from reader import check
cases=json.load(open("v2_cases.json"))
def accepted(s):
    st,p=read(s.encode("utf-8"));assert st=="ADMITTED-SUBSET",(st,p)
    assert json.loads(p["canonical"])==p["ordered_tree"]
    assert p["sha256"]==hashlib.sha256(p["canonical"].encode()).hexdigest()
    return p
for c in cases["pairs"]:
    l,r=(accepted(c[k]) for k in ["left","right"])
    assert (l["ordered_tree"]==r["ordered_tree"])==c["same"],c["name"]
    assert (l["canonical"]==r["canonical"])==c["same"],c["name"]
    assert (l["sha256"]==r["sha256"])==c["same"],c["name"]
    print(c["name"],"SAME" if c["same"] else "DISTINCT")
for c in cases["rejections"]:
    raw=c["raw"].encode()
    status,reason=read(raw)
    assert status==c["status"] and (status,reason)==check(raw),(c["name"],status)
    print(c["name"],status)
for c in cases["exact"]:
    p=accepted(c["raw"]);t=p["ordered_tree"]
    for key in c["path"]:
        assert t[0]=="object"
        t=next(x[1] for x in t[1] if x[0]==key)
    assert t==c["tree"],(c["name"],t)
    print(c["name"],"EXACT")
print("PASS",sum(map(len,cases.values())),"frozen v2 controls")
