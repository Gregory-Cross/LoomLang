"""frozen.py TRIAL TREE [all|rules] : each start of edition 4's set that has an image, run on Linux with this tree's emitter and runtime, against the frozen exit and SHA-256 of the output (expected.tsv)"""
import os, sys, json, hashlib, collections, time; os.environ["TREE"]="e4"; from pathlib import Path; sys.path.insert(0,sys.argv[1]); import lab
E=Path(sys.argv[2])/"compiler/m2/editions/E4/tests"; which=sys.argv[3] if len(sys.argv)>3 else "rules"
names={l.split("\t")[-1]:l.split("\t")[0] for l in (E/"SET.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:]}
exp={(a,b):(int(c),e) for a,b,c,_,e in (l.split("\t") for l in (E/"expected.tsv").read_text().splitlines()[1:])}
n=collections.Counter(); t0=time.time()
for l in (E/"starts.jsonl").read_bytes().split(b"\n")[:-1]:
    k=names[hashlib.sha256(l+b"\n").hexdigest()]
    if which=="rules" and b'"rules"' not in l: continue
    try: f=lab.image(l+b"\n",harness=False)
    except (ValueError,SystemExit) as e: n["no image: "+str(e)[:60]]+=1; continue
    for o in ("ordinary","linked-exact"):
        z=lab.run(f,l+b"\n",o); same=(z.exit,hashlib.sha256(z.out).hexdigest())==exp[k,o]; n["equal, exit %d"%z.exit if same else "OTHER, exit %d for %d"%(z.exit,exp[k,o][0])]+=1
        p=z.last.get("projection") or {}
        if type(p) is dict and "failure" in p or not same or "no-rule" in k: print(k,o,"exit",z.exit,"equal" if same else "OTHER",z.err,json.dumps({a:b for a,b in p.items() if a in("failure","stop")},ensure_ascii=False)[:230])
print(dict(n),round(time.time()-t0))
