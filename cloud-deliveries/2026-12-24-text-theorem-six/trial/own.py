"""own.py K/N : the set's documents that are reported or refused by the program itself, and every fifth other one, as images: run, report or refusal beside the frozen answer"""
import time; from begins import *
T=S/"e4/compiler/m2/editions/E4/tests"; names={l.split("\t")[-1]:l.split("\t")[0] for l in (T/"SET.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:]}
ex={(a,b):(int(c),h) for a,b,c,_,h in (l.split("\t") for l in (T/"expected.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:])}
frozen={(n,o):shape(t.encode(),ex[n,o][0]) for n,o,t in map(json.loads,lzma.open(T/"records.jsonl.xz","rt",encoding="utf-8"))}
k=collections.Counter(); w=[]; part,of=map(int,sys.argv[1].split("/"))
for i,l in enumerate((T/"starts.jsonl").read_bytes().split(b"\n")[:-1]):
    n=names[hashlib.sha256(l+b"\n").hexdigest()]
    if (i%of!=part) or not (n.startswith(("report","screen","ground")) or i%5==0): continue
    try: f=image(l+b"\n",harness=False)
    except ValueError: k["no image: "+str(sorted({frozen[n,o] for o in OBS}))]+=1; continue
    plain="cell frame[" not in bundle(l+b"\n",64)["program.c"].decode()
    try: a1_emit.prepare(l+b"\n","ordinary")
    except ValueError: k["no offer: "+str(sorted({frozen[n,o] for o in OBS}))]+=1; continue
    for o in OBS:
        z=run(f,l+b"\n",o); s=shape(z.out,z.exit); k["%s, frozen %s%s"%(s,frozen[n,o],", image without functions" if plain else "")]+=1
        if s!=frozen[n,o] or (z.exit==0 and hashlib.sha256(z.out).hexdigest()!=ex[n,o][1]): w.append((n,o,s,z.err[-1:]))
print(sys.argv[1],dict(k),"other than frozen",len(w),w[:3])
