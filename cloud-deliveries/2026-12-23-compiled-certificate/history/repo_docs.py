"""repo_docs.py REPO OUT.jsonl : every start (a dict with program and context.descriptors.profile) in tracked json/jsonl files, once each by content; {origin, doc}."""
import sys,json,subprocess,collections
repo,out=sys.argv[1:3]
files=subprocess.run(["git","-C",repo,"ls-tree","-r","--name-only","93fdc26"],capture_output=True,text=True).stdout.split("\n")
seen={};half=collections.Counter();bad=[];raw_count=collections.Counter()
def walk(x,f):
    if type(x) is dict:
        if "program" in x and type(x.get("context")) is dict:
            try:p=x["context"]["descriptors"]["profile"]
            except(KeyError,TypeError):p=None
            if p and type(x["program"]) is dict:
                k=json.dumps(x,sort_keys=False);raw_count[f]+=1;seen.setdefault(k,f);return
            half[f]+=1
        elif type(x.get("program")) is dict:half[f]+=1
        for v in x.values():walk(v,f)
    elif type(x) is list:
        for v in x:walk(v,f)
    elif type(x) is str and '"program"' in x:
        for part in x.split("\n"):
            try:walk(json.loads(part),f)
            except ValueError:pass
for f in files:
    if not f.endswith((".json",".jsonl")):continue
    t=subprocess.run(["git","-C",repo,"show","93fdc26:"+f],capture_output=True).stdout
    try:walk(json.loads(t),f)
    except ValueError:
        for l in t.splitlines():
            try:walk(json.loads(l),f)
            except ValueError:bad.append(f)
with open(out,"w") as o:
    for k,f in seen.items():o.write(json.dumps(dict(origin=f,doc=json.loads(k)))+"\n")
print(sum(raw_count.values()),"starts,",len(seen),"distinct");print("no full start:",sum(half.values()),half.most_common(12));print("unread",collections.Counter(bad).most_common(4))
c=collections.Counter((f.rsplit("/",1)[0] if "derived" in f or "gaps" in f or "mixed" in f or "prices" in f else f,json.loads(k)["context"]["descriptors"]["profile"]if type(json.loads(k)["context"]["descriptors"]["profile"])is str else"?") for k,f in seen.items())
for k,v in sorted(c.items()):print("  ",v,*k)
