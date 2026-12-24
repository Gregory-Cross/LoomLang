import sys,re,collections
from pathlib import Path
O=Path(sys.argv[1]); c=collections.Counter(); d=collections.Counter(); seen=set()
for f in sorted(O.glob("rows*.tsv")):
    for l in f.read_text().splitlines():
        r=l.split("\t")
        if r[2]=="-": c[r[0],"no text"]+=1; continue
        t=(O/(r[2]+".c")).read_text(); im=re.search(r"static const image program=.*",t)[0]
        g=re.search(r",written,\d+,(\d+),4,",im); assert g
        if "status root(run" not in t or g[1]!="0": v="only a report"
        elif "live primitive operand" in im: v="refused by the screen"
        elif r[4]=="accepted": v="accepted"
        elif "rules" in r[4]: v="rules"
        elif re.search(r"\\[0-3][0-7]{2}",t.replace(im,"")) : v="names in octal"
        else: v=r[4]
        c[r[0],v]+=1; key=(r[0],r[2])
        if key not in seen: seen.add(key); d[r[0],v]+=1; d[r[0],v,r[5]]+=1
        if v not in("only a report","accepted","rules","refused by the screen"): print(v,r[:3],r[4])
for k in sorted(c): print(*k,"documents",c[k],"texts",d[k],{x[2]:n for x,n in d.items() if len(x)==3 and x[:2]==k})
