"""Own count of the starts, records and digests that BUILD-ORDER.md cites. Reads files only. Doesn't use the author's scripts."""
import json,hashlib,re,sys
from pathlib import Path
from collections import Counter,defaultdict
D=Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/claude-0/-home-user-LoomLang/7933927d-7d18-5526-b92d-8afd20035cfc/scratchpad/F")
c=json.loads((D/"cases/checks.json").read_text())["starts"]
files=[p for p in (D/"cases/starts").rglob("*.json")]
print("starts in checks.json",len(c),"start files",len(files))
bad=0; ops=defaultdict(set); rules=set(); multi=[]
listed={v["file"] for v in c.values()}
print("files not listed",sorted(str(p.relative_to(D/"cases")) for p in files if p.relative_to(D/"cases").as_posix() not in listed))
for n,v in c.items():
    b=(D/"cases"/v["file"]).read_bytes()
    if hashlib.sha256(b).hexdigest()!=v["sha256"]: bad+=1;print("digest differs",n)
    d=json.loads(b)
    if d["start"]!=n: print("start name differs",n,d["start"])
    pr=d["context"]["descriptors"]["profile"]
    for f in d["program"]["definitions"].values():
        if "rules" in f: rules.add(n)
        for s in f["sites"].values():
            ops[n].add(s[1] if s[0]=="prim" else s[0])
    ops[n].add("profile:"+pr)
print("start digests wrong",bad)
fam=Counter()
for n in c:
    m=re.match(r"(and|or|xor|shl|shr|mul|divmod)-",n); fam[m[1] if m else "programs"]+=1
print("by name",dict(fam),"bitwise",fam["and"]+fam["or"]+fam["xor"])
stop=[n for n in c if "-stop-" in n]
print("with -stop-",len(stop),sorted(stop))
sched=[n for n,v in c.items() if type(json.loads((D/"cases"/v["file"]).read_bytes())["context"]["schedule"]) is dict]
print("with an object as schedule",len(sched),"not named stop",sorted(set(sched)-set(stop)))
r=sorted(p.name for p in (D/"cases/records").iterdir()); 
stems=Counter(re.sub(r"-(ordinary|linked-exact)\.jsonl$","",x) for x in r)
print("record files",len(r),"starts with records",len(stems),"each both",set(stems.values()))
wrong=0
for x in r:
    m=re.match(r"(.*)-(ordinary|linked-exact)\.jsonl$",x)
    if hashlib.sha256((D/"cases/records"/x).read_bytes()).hexdigest()!=c[m[1]]["record_sha256"].get(m[2]): wrong+=1;print("record digest differs",x)
print("record digests wrong",wrong)
print("profiles",Counter(o for v in ops.values() for o in v if o.startswith("profile")))
print("starts without records digests",[n for n,v in c.items() if len(v["record_sha256"])!=2])
print("starts with rules",sorted(rules))
print("programs:")
new={"mul","divmod","shl","shr","and","or","xor"}
for n in sorted(c):
    if not re.match(r"(and|or|xor|shl|shr|mul|divmod)-",n): print("  ",n,sorted(ops[n]&new),"rules" if n in rules else "","exit",c[n]["exit"])
