import sys,json,collections,re
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
ed=lambda r:"E3" if r["profile"] in("a3a-pair","a3b-pair") else "E2" if str(r["profile"]).startswith("a2") else "E1/other"
for e in("E3","E2","E1/other"):
    x=[r for r in R if ed(r)==e];y=[r for r in x if "text" in r]
    print("==",e,len(x),"starts; writer refuses",len(x)-len(y),"compiled",len(y),"of them report-only",sum(r["report_only"] for r in y),"distinct texts",len({r["text"] for r in y}),"ACCEPT",sum(r["ok"] for r in y),"distinct accepted",len({r["text"] for r in y if r["ok"]}))
    print(" profiles",collections.Counter(str(r["profile"]) for r in y).most_common(12))
    print(" accepted by origin",collections.Counter(re.sub(r"/[^/]*$","",r["origin"]) if "/prices/" in r["origin"] or "gaps" in r["origin"] else r["origin"] for r in y if r["ok"]))
    print(" checker's reason",collections.Counter(re.sub(r"line \d+","line #",r["why"]) for r in y if not r["ok"]).most_common(25))
    print(" writer refusals",collections.Counter(re.sub(r"\d+","#",r["refused"])[:70] for r in x if "refused" in r).most_common(8))
    print(" every lack",collections.Counter(z for r in y for z in r["lacks"]).most_common(25))
    print(" sole lack",collections.Counter(r["lacks"][0] for r in y if len(r["lacks"])==1).most_common(12))
    print(" no lack but refused",[(r["origin"],r["why"],r["report_only"]) for r in y if not r["lacks"] and not r["ok"]][:12],sum(not r["lacks"] and not r["ok"] for r in y))
