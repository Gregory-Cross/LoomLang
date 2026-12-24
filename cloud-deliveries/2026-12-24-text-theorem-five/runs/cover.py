"""cover.py TREE4 CHECKER OUT K/N: every start of edition 4's set, every one of edition 3's own documents and of the shelf under the profile a4-pair (part K of N):
emits the text and asks the checker. One line each: set, name, digest of the text, bytes, verdict."""
import sys,json,subprocess,hashlib
from pathlib import Path
tree,checker,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]); k,n=map(int,sys.argv[4].split("/"))
sys.path.insert(0,str(tree/"compiler/m2/machine")); sys.dont_write_bytecode=True
import a1_emit
m=tree/"compiler/m2/editions"; docs=[]
for i,l in enumerate((m/"E4/tests/starts.jsonl").read_bytes().split(b"\n")[:-1]): docs.append(("set4",str(i),l))
for d in ("tests/documents","mixed","prices","gaps","derived"):
    for p in sorted((m/"E3"/d).glob("*.json")): docs.append(("e3",d+"/"+p.stem,p.read_bytes()))
for p in sorted((tree/"examples").glob("*/program.json")):
    for q in sorted(p.parent.glob("input-*.json"))[:1]: docs.append(("shelf",p.parent.name,(p,q)))
out.mkdir(parents=True,exist_ok=True); rows=[]; ask=[]
for s,name,text in docs[k::n]:
    try:
        if s=="shelf":
            sys.path.insert(0,str(tree/"examples")); import run as shelf
            row=next(r for r in json.loads((tree/"examples/catalogue.json").read_text()) if r["name"]==name)
            d,_,_=shelf.make_start(json.loads(text[0].read_bytes()),row["kind"],json.loads(text[1].read_bytes()),"a4-pair"); d=json.loads(d) if isinstance(d,(bytes,str)) else d
        else: d=json.loads(text)
        if isinstance(d.get("start"),dict): d=d["start"]
        c=d["context"]["descriptors"]
        if c["profile"] in ("a3a-pair","a3b-pair"): c["profile"]="a4-pair"
        ops={x[1] for f in d["program"]["definitions"].values() for x in f["sites"].values() if x[0]=="prim"}
        new=bool(ops-{"add","sub","compare"}); ruled=any("rules" in f for f in d["program"]["definitions"].values())
        raw=(json.dumps(d,separators=(",",":"),ensure_ascii=False)+"\n").encode()
        r=a1_emit.emit(raw,"production"); t=r[0] if isinstance(r,tuple) else r
        t=t if isinstance(t,bytes) else t.encode()
    except Exception as e:
        rows.append([s,name,"-","0","no text: "+type(e).__name__+" "+str(e)[:60].replace("\t"," ")]); continue
    h=hashlib.sha256(t).hexdigest()[:16]; a,b=out/(h+".json"),out/(h+".c")
    if not b.exists(): b.write_bytes(t); a.write_bytes(raw)
    rows.append([s,name,h,str(len(t)),None,("new" if new else "old")+(" hand" if b"a1_hand" in t else "")+(" report" if b"root faults" in t or b"m1_status root(" not in t else "")+(" rules" if ruled else "")]); ask.append((a,b))
l=out/f"list{k}"; l.write_text("".join(f"{a} {b}\n" for a,b in dict.fromkeys(ask)))
ans=subprocess.run([checker,str(l)],capture_output=True,text=True); v={}
for line in ans.stdout.splitlines()[:-1]: w,p=line.rsplit(" ",1); v[Path(p).stem]=w
for r in rows:
    if r[4] is None: r[4]=v.get(r[2],"no answer")
(out/f"rows{k}.tsv").write_text("".join("\t".join(r)+"\n" for r in rows)); print(k,len(rows),ans.returncode,ans.stderr[-300:])
