import re,subprocess,sys
from pathlib import Path
S=Path(sys.argv[1]); T=S/"tree"
pages=[p for p in subprocess.run(["git","ls-files"],cwd=T,capture_output=True,text=True).stdout.split("\n") if p.endswith((".md",".html")) and "cloud-deliveries" not in p]
def names(f,k="T"): return {l[2:].strip() for l in open(S/"t"/f) if l.startswith(k)}
folders={"E3":("E3.names","reference/lean/E3/"),"E4":("E4.names","reference/lean/E4/"),"E3-shelf":("E3s.names","reference/lean/E3-shelf/"),"E4-shelf":("E4s.names","reference/lean/E4-shelf/")}
prev=set()
for f,(nf,d) in folders.items():
    th=names(nf); kept={l.split()[0] for l in open(T/d/"checks/fingerprints.txt").read().splitlines()[1:]}
    if "shelf" in f: th-=names("E3.names" if f=="E3-shelf" else "E4.names")
    bad=kept-names(nf); print("==",f,len(th),"theorems",len(kept),"kept; kept but no theorem in the main file:",bad)
    suf={}
    for n in th:
        ps=n.split(".")
        for i in range(len(ps)): suf.setdefault(".".join(ps[i:]),set()).add(n)
    for p in pages:
        if p.startswith("reference/lean/") and not p.startswith(d): continue
        own=p.startswith(d); txt=(T/p).read_text(encoding="utf-8",errors="replace")
        for tok in sorted(set(re.findall(r"(?:`|<code>)([A-Za-z_][\w.']*)(?:`|</code>)",txt))):
            hit=suf.get(tok,set())
            if hit and not hit & kept and (own or "." in tok or "_" in tok): print("  ",p,tok,"->",sorted(hit)[:4])
            elif hit and len(hit)>1 and hit-kept and own: print("  ?",p,tok,"kept",sorted(hit&kept),"not kept",sorted(hit-kept)[:3])
