from h import *
import glob
L=["local","main.p"]
an={"r":["prim","add",["k","a"]],"a":L,"k":["let","i","c"],"i":["literal","one"],"c":["case_of","s","option",[[1,"b"]],"e"],"s":["literal","some2"],"b":["local","main.c.b0"],"e":["literal","one"]}
show("K1 through a let",doc({"main":D("p","r",an)}))
bad=D("q","r",{"r":["length","c"],"c":["case_of","s","option",[[1,"b"]],"e"],"s":["local","f.q"],"b":["literal","one"],"e":["literal","one"]})
show("K2 in a definition nobody calls",doc({"main":D("p","a",{"a":L}),"f":bad}))
show("K3 through a call",doc({"main":D("p","r",{"r":["length","c"],"c":["call","f",["a"]],"a":L}),"f":D("q","c",{"c":["case_of","s","option",[[1,"b"]],"e"],"s":["local","f.q"],"b":["literal","one"],"e":["literal","one"]})}))
show("K4 ruled call refused by L in a subject",doc({"main":D("p","r",{"r":["case_of","c","option",[[1,"b"]],"e"],"c":["call","f",["a"]],"a":L,"b":["literal","one"],"e":["literal","one"]}),"f":D("q",rules=[([["var","x"]],"z")],sites={"z":["literal","one"]})},L=5))
# wrong count of the case: 0344's own starts against the image
P=glob.glob(S+"/dot/dot-deliveries/*/")[0]
import collections; tally=collections.Counter()
for a,b in (("starts.json","results.jsonl"),("extra_starts.json","extra_results.jsonl")):
    res={str(json.loads(l)["id"]):json.loads(l) for l in open(P+b)}
    for s in json.load(open(P+a)):
        d=json.loads(json.dumps(s["document"])); d.setdefault("declarations",[]); r=res[str(s["id"])]
        rc,ls,err,_=run(NEW,envelope(d))
        if rc or ls[-1]["kind"]!="public-projection": tally["not run"]+=1; print("  id",s["id"],rc,err.strip()[:120],r["outcome"]); continue
        ev=[l for l in ls if "fragments" in l]
        mine=[(l["definition"],l["occurrence"],l["visit"],[(f["values"],f["rooms"],f["growth"],f["deficit"]) for f in l["fragments"] if f["phase"]=="LiveCheck"]) for l in ev]
        his=[(*e["site"],[(f["values"],f["rooms"],f["growth"],f["deficit"]) for f in e["fragments"] if isinstance(f,dict)]) for e in r["events"]]
        p=ls[-1]["projection"]; out="return" if "result" in p else "no-rule" if "failure" in p else list(p["stop"].values())[0]
        ok=(mine==his, ls[-1]["largest_alive"]==r["peak"], ev[-1]["committed_pair"]==r["paid"])
        tally[(out==r["outcome"] or out,r["outcome"],ok)]+=1
        if not all(ok): print("  id",s["id"],out,r["outcome"],ok,[(x,y) for x,y in zip(mine,his) if x!=y][:2])
print(tally)
