"""hand_compare.py TESTS HAND : the 40 answers written from the page against expected.tsv, the records and SET.tsv."""
import json,lzma,sys,csv
T,H=sys.argv[1:]; ex={}
for l in open(T+"/expected.tsv",encoding="utf-8").read().split("\n")[1:]:
    if l: n,o,e,b,h=l.split("\t"); ex[n,o]=int(e)
rec={(n,o):t for n,o,t in map(json.loads,lzma.open(T+"/records.jsonl.xz","rt",encoding="utf-8",newline="\n"))}
sec={r[0]:(r[4],r[5]) for r in (l.split("\t") for l in open(T+"/SET.tsv",encoding="utf-8").read().split("\n") if l)}
bad=0; n=0
for i in (0,1):
    for a in json.load(open(f"{H}/answers-{i}.json",encoding="utf-8")):
        n+=1; w=[]; name=a["name"]
        for o in ("ordinary","linked-exact"):
            if a["exit"][o]!=ex[name,o]: w.append(("exit",o,a["exit"][o],ex[name,o]))
        t=rec.get((name,"ordinary"),"")
        if ex[name,"ordinary"]==0:
            L=[json.loads(x) for x in t.splitlines()] if False else [json.loads(x) for x in t.split("\n")[:-1]]
            if a.get("lines") is not None and a["lines"]!=len(L): w.append(("lines",a["lines"],len(L)))
            ev=[x for x in L if x["kind"]=="private-event"]
            if ev and a.get("paid") is not None and a["paid"]!=ev[-1]["committed_pair"]: w.append(("paid",a["paid"],ev[-1]["committed_pair"]))
            if a.get("left") and ev and a["left"]!=ev[-1]["settled"]: w.append(("left",a["left"],ev[-1]["settled"]))
            p=L[-1]; end="report" if p["kind"]=="pre-entry" else json.dumps(p["projection"].get("stop") or p["projection"].get("result"),ensure_ascii=False)[:90]
        else: end="refused"
        bad+=bool(w); print("OK " if not w else "DIFF",name,"|",a["end"],str(a["value"])[:60],"|",end,"|",*w,"\n      hand:",a["section"],"\n      set: ",sec[name][0],"|",sec[name][1][:110])
print(n,"documents,",bad,"with a difference")
