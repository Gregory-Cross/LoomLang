"""ends.py K/N LIMIT: images (gcc, the edition's flags) of the starts of edition 4's set whose text textcheck4 accepts, both observers, beside the frozen expected.tsv: exit, bytes, SHA-256."""
import sys,json,hashlib,os,collections,time
from pathlib import Path
S=Path(__file__).resolve().parents[1]; os.environ["TREE"]="e4"; sys.path.insert(0,str(S/"trial")); import lab
lab.WORK=S/'ends'/('work'+sys.argv[1][0]); lab.WORK.mkdir(exist_ok=True)
k,n=map(int,sys.argv[1].split("/")); end=time.time()+float(sys.argv[2])
T=S/"e4/compiler/m2/editions/E4/tests"; want={}
for l in (T/"expected.tsv").read_text().splitlines()[1:]: a=l.split("\t"); want[a[0],a[1]]=(int(a[2]),int(a[3]),a[4])
names=[l.split("\t")[0] for l in (T/"SET.tsv").read_text().splitlines()[1:]]
rows={}
for f in (S/"cover/o").glob("rows*.tsv"):
    for l in f.read_text().splitlines(): r=l.split("\t"); rows[r[0],r[1]]=r
starts=(T/"starts.jsonl").read_bytes().split(b"\n")[:-1]; assert len(starts)==843
ok=[i for i in range(len(starts)) if rows.get(("set4",str(i)),[0]*5)[4]=="accepted"]; c=collections.Counter()
for i in ok[k::n]:
    if time.time()>end: c["not reached"]+=1; continue
    raw=starts[i]+b"\n"; d=json.loads(starts[i]); new=rows["set4",str(i)][5]
    try: f=lab.image(raw)
    except (SystemExit,ValueError) as e: c["no image under its own profile" if isinstance(e,ValueError) else "image: "+str(e)[:80]]+=1; continue
    try: lab.a1_emit.prepare(raw,'ordinary')
    except ValueError: c['refused before the image']+=1; continue
    for o in ("ordinary","linked-exact"):
        w=want[d["start"],o]; z=lab.run(f,raw,o); got=(z.exit,len(z.out),hashlib.sha256(z.out).hexdigest())
        s="same" if got==w else "DIFFERENT"
        if s!="same": print(d["start"],o,got,w,flush=True)
        c[f"{s}, exit {w[0]}, {new}"+(", report" if b'"pre-entry"' in z.out[:200] else "")]+=1
    os.remove(f)
print(json.dumps(c,indent=0))
