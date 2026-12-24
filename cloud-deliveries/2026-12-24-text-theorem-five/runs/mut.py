"""mut.py: random changes in one place of three texts of edition 4 with drivers or new operations, asked of textcheck4. Seed 5."""
import random,subprocess,sys,re,collections
from pathlib import Path
S=Path(__file__).resolve().parents[1]; T=S/"e4/reference/lean/E4-text/texts"; O=S/"mut/o"; O.mkdir(exist_ok=True); r=random.Random(5); c=collections.Counter()
for n in ("turns","three","seven"):
    t=(T/f"{n}.c.txt").read_text(); L=t.split("\n"); L=L[:-1]; ask=[]; what={}
    for k in range(700):
        x=list(L); i=r.randrange(len(x)); kind=r.choice(["drop","double","swap","number","char","copy"])
        if kind=="drop": del x[i]
        elif kind=="double": x.insert(i,x[i])
        elif kind=="swap" and i+1<len(x): x[i],x[i+1]=x[i+1],x[i]
        elif kind=="number":
            m=list(re.finditer(r"\d+",x[i]))
            if m: m=r.choice(m); x[i]=x[i][:m.start()]+str(max(0,int(m[0])+r.choice([-1,1])))+x[i][m.end():]
        elif kind=="char" and x[i]: j=r.randrange(len(x[i])); x[i]=x[i][:j]+r.choice("019ab_(){};,&!")+x[i][j+1:]
        elif kind=="copy": x[i]=x[r.randrange(len(x))]
        u="\n".join(x)+"\n"
        if u==t: continue
        f=O/f"{n}{k}.c"; f.write_text(u); ask.append(f"{T/(n+'.json')} {f}\n"); what[str(f)]=(kind,L[i][:90],x[min(i,len(x)-1)][:90])
    l=O/n; l.write_text("".join(ask)); a=subprocess.run([S/"textcheck4",l],capture_output=True,text=True).stdout.splitlines()[:-1]
    for line in a:
        v,p=line.rsplit(" ",1); c[n,v]+=1
        if v=="accepted":
            k,b,d=what[p]; digest="image program" in b and re.sub(r'={"[0-9a-f]+"','',b)==re.sub(r'={"[0-9a-zA-Z_]+"','',d); c[n,"accepted: "+("digest" if digest else "larger or other: "+k+" "+b[:60]+" -> "+d[:60])]+=1
for k,v in sorted(c.items()): print(*k,v)
