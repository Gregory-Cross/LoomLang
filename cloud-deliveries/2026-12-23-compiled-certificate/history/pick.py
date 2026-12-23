"""pick.py DOCS.jsonl OUT.jsonl : outcome kinds by the evaluator of all documents; ten varied ones, two of them again with small grants."""
import sys,json,os,collections
sys.path.insert(0,os.environ["S"]+"/rig");import rig
D=[json.loads(l) for l in open(sys.argv[1])];by=collections.defaultdict(list)
for d in D:
    c,o,e=rig.reference(rig.raw(d),"ordinary");last=json.loads(o.splitlines()[-1]) if o else {}
    r=last.get("projection",{});r=r.get("result","stop "+json.dumps({**r.get("stop",{}),**r.get("fault",{})}) if "stop" in r else str(sorted(r)))
    k=(c,"number" if type(r) is int else "tuple" if type(r) is not str else r)
    import re
    by[re.sub(r'\d+','#',str(k))].append(d)
for k,v in by.items():print(len(v),k,[d["start"] for d in v[:3]])
size=lambda d:len(d["program"]["definitions"]["d"]["sites"])
names=["leaf","sum","nested","tuple","index"]+[max(v,key=size)["start"] for v in sorted(by.values(),key=len)[:4]]
names.append(max(D,key=size)["start"]);names=list(dict.fromkeys(names))
out=[d for d in D if d["start"] in names][:10]
b=[d for d in D if d["start"]=="index"][0]
for w,c in((3,1000000),(1000000,1),(9,5)):out.append(dict(b,grant=dict(W=w,C=c)))
open(sys.argv[2],"w").write("".join(json.dumps(d,separators=(",",":"))+"\n" for d in out));print([d["start"] for d in out])
