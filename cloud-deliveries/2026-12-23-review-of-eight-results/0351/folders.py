"""folders.py EVALUATOR E3-FOLDER : paid total and linked pair of every start in prices/ and derived/ against checks.json."""
import json,subprocess,sys,pathlib
EV,R=sys.argv[1],pathlib.Path(sys.argv[2]); C=json.load(open(R/"checks.json")); ex=C["examples"]; dp=C["derived_predictions"]
for f in("prices","derived"):
    ok=0;bad=[]
    for p in sorted((R/f).glob("*.json")):
        b=p.read_bytes(); d=json.loads(b); r=subprocess.run([EV,d["batch"]+"/"+d["start"],"linked-exact","program-stdin",str(len(b))],input=b,capture_output=True,timeout=60)
        rows=[json.loads(l) for l in r.stdout.splitlines()]; paid=[sum(e["event_debit"][i] for e in rows if e["kind"]=="private-event") for i in(0,1)]
        w=ex.get(p.stem) or dp.get(p.stem); q=rows[-1].get("projection",{}) if rows else {}
        if w and paid==w["paid"] and (w.get("linked") is None or [q.get("selected_debit"),q.get("available")]==w["linked"]): ok+=1
        else: bad.append((p.name,paid,w and w["paid"],r.stderr[:80]))
    print(f,"ok",ok,"other",len(bad),bad[:5])
