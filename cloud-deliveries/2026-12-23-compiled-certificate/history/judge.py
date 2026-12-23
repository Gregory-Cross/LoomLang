"""judge.py CHECKER.py DOCS.jsonl TEXTS.json... : counts of the checker's answers per writer."""
import sys,json,importlib.util,collections,re
spec=importlib.util.spec_from_file_location("ck",sys.argv[1]);ck=importlib.util.module_from_spec(spec);spec.loader.exec_module(ck)
docs=[json.loads(l) for l in open(sys.argv[2])]
for f in sys.argv[3:]:
    c=collections.Counter();why=collections.Counter()
    for d,r in zip(docs,json.load(open(f)),strict=True):
        if "production" not in r:c["writer refused"]+=1;why[r["production_refused"]]+=1;continue
        c["compiled"]+=1
        c["modes differ" if r.get("development")!=r["production"] else "modes same"]+=1
        ok,w=ck.check(d,r["production"].encode());c["ACCEPT" if ok else "REFUSE"]+=1
        why[re.sub(r"\d+","#",w)]+=1
    print(f.split("/")[-1],dict(c),why.most_common(4))
