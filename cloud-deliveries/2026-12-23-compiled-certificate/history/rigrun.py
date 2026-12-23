"""rigrun.py DOCS.jsonl : rig.compare on each (LOOM_REPO, LOOM_WORK, LOOM_EVALUATOR); prints counts of agreeing runs and faults, and exits by kind."""
import sys,os,json,collections,time
sys.path.insert(0,os.environ["S"]+"/rig");import rig
t=time.time();ok=0;bad=[];codes=collections.Counter()
for l in open(sys.argv[1]):
    d=json.loads(l)
    try:f,refs=rig.compare(rig.raw(d))
    except RuntimeError as e:bad.append((d["start"],"C compiler: "+str(e)[:300]));continue
    codes.update(str(r[0]) for r in refs.values())
    ok+=4-(len([x for x in f if x[1]!="refused"])+2*len([x for x in f if x[1]=="refused"]))
    bad+=[(d["start"],*x) for x in f]
print(os.environ["LOOM_REPO"].split("/")[-1],"runs equal",ok,"faults",len(bad),"evaluator exits",dict(codes),round(time.time()-t),"s",bad[:3])
