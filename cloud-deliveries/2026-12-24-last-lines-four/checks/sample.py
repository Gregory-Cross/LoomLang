import json,random,csv,lzma,sys,os
S=sys.argv[1]; F=S+"/fin/compiler/m2/editions/E4/tests/"; O=S+"/fore/compiler/m2/editions/E4/tests/"
def name(l):
    try: return json.loads(l)["start"]
    except ValueError: import re; return re.findall('"start":"([^"]*)"',l)[-1]
st={name(l):l for l in open(F+"starts.jsonl",encoding="utf-8",newline="\n")}; old={name(l) for l in open(O+"starts.jsonl",encoding="utf-8",newline="\n")}
new=[n for n in st if n not in old]; print(len(st),len(old),len(new))
rng=random.Random(1224); fam={}
for n in new: fam.setdefault(n.split("-")[0],[]).append(n)
print({k:len(v) for k,v in fam.items()})
pick=[rng.choice(v) for k,v in sorted(fam.items()) if len(v)>=5]; rest=[n for n in new if n not in pick]; rng.shuffle(rest); pick=(pick+rest)[:40]; rng.shuffle(pick)
os.makedirs(S+"/hand",exist_ok=True)
for i in (0,1):
    with open(f"{S}/hand/starts-{i}.jsonl","w",encoding="utf-8",newline="\n") as f: f.writelines(st[n] for n in pick[i::2])
print(pick)
