"""The drawn faults that no document of edition 3's set sees (rows/ml-*.jsonl), planted, and which new documents see them"""
import json,os,sys,glob; S,D=os.environ["S"],os.environ["D"]; sys.path.insert(0,D+"/tools")
import lab,pickle,hashlib
rows=pickle.load(open(S+"/e3/rows.pkl","rb"))
docs=[(r[0],r[3],{o:(r[4][o][0],len(r[4][o][1].encode()),hashlib.sha256(r[4][o][1].encode()).hexdigest()) for o in r[4]}) for r in rows]
listed=lab.laid("e3gaps-"+hashlib.sha256(repr(docs).encode()).hexdigest()[:10],docs)      # judged by LOOM_EV without a fault: main and edition 4 agree here
done={}
out=S+"/e3/drawn.jsonl"
if os.path.exists(out): done={tuple(json.loads(l)["key"]):1 for l in open(out)}
f=open(out,"a")
for p in sorted(glob.glob(S+"/rows/ml-*.jsonl")):
    for l in open(p):
        try: r=json.loads(l)
        except ValueError: continue
        k=(r["cls"],r["file"],r["start"],r["end"],r["new"])
        if "out" in r or r["e3n"] or k in done or not (r["e4n"] or (r.get("reached") or {}).get("e3as4")): continue
        ev,why=lab.build(S+"/e3/drawnev",[(r["file"],r["start"],r["end"],r["new"])])
        s=sorted(lab.seen_by(ev,listed)) if ev else None
        done[k]=1; f.write(json.dumps(dict(key=k,line=r["line"],n=r["n"],old=r["old"],e4n=r["e4n"],e3as4n=r["e3as4n"],new=s))+"\n"); f.flush()
