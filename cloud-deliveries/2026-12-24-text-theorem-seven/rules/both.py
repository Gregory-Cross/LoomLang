"""both.py TRIAL TREE OUT : the 18 documents of E4-text with several inputs, allowances and stops: exit and digest of each run, to compare two trees"""
import os, sys, json, hashlib, copy; os.environ["TREE"]="e4"; from pathlib import Path; sys.path.insert(0,sys.argv[1]); import lab
T=Path(sys.argv[2])/"reference/lean/E4-text/texts"; out=[]
for f in sorted(T.glob("*.json")):
    if f.stem=="gap": continue
    d=json.loads(f.read_bytes()); im=lab.image(f.read_bytes(),harness=False); vs=[("own",d)]
    try: vs+=[(str(v),e) for v,e in lab.inputs(f.stem,d)]
    except Exception: pass
    for name,e in vs:
        try: z=lab.run(im,e)
        except ValueError: continue # this input's label is a literal's too
        ls=[json.loads(x) for x in z.out.splitlines()]; n=sum(x.get("kind")=="private-event" for x in ls)
        cases=[("whole",e)]+[("W%d"%w,lab.grant(e,w)) for w in (0,1,2,3,5,8,n,2*n,40)]
        for x in [x for x in ls if x.get("kind")=="private-event"][:6]: cases+=[("%s %s"%(x["site"],a),lab.plan(e,[x["definition"],x["occurrence"],x.get("visit",1)],a)) for a in ("before-quote","hold","commit")]
        for c,g in cases:
            for o in ("ordinary","linked-exact"):
                z=lab.run(im,g,o); q=z.last.get("projection") or {}; out.append(" ".join([f.stem,name,c,o,str(z.exit),hashlib.sha256(z.out).hexdigest()[:20],",".join(sorted(q)) if type(q) is dict else "-",";".join(z.err)]))
Path(sys.argv[3]).write_text("\n".join(out)+"\n"); print(len(out))
