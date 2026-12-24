"""What do the braces of a choice mean? Each text with scripted answers, in C and by `Machine.line` in Lean: the same calls, the same status?
usage: braces.py TREE LEANFOLDER OUT SCRIPTS TEXT..."""
import sys,random,subprocess,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
TREE,LEAN,OUT,N=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),int(sys.argv[4]); HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(TREE/"compiler/m2/development"),str(TREE/"compiler/m2/machine")]; import a1_offer
FLAGS=[f for f in a1_offer.FLAGS if not str(f).startswith(("-W","-S","-o","-c","-f","-m","-O"))]
def one(job):
    text,cc,change=job; R=random.Random(text); name=Path(text).stem+cc.replace(" ","")+("x" if change else ""); t=Path(text).read_text()
    if change: assert t.count(change[0])==1; t=t.replace(*change)
    (OUT/(name+".c")).write_text(t)
    subprocess.run([*cc.split(),"-w",*FLAGS,"-I",str(TREE/"compiler/m2/runtime"),"-DLOOM_A1","-DLOOM_A2","-DLOOM_A3",f'-DTEXT="{OUT}/{name}.c"',str(HERE/"braces.c"),"-Wl,--unresolved-symbols=ignore-all","-o",str(OUT/name)],check=True)
    # mostly 1 (true; path 0); a stop now and then; digits up to 6 where a select may take them
    def script():
        s=[R.choice("111111111111111112345") for _ in range(400)]
        if R.random()<.5: s=[c if c in "145" else "1" for c in s]
        if R.random()<.5: s[R.randrange(60)]=R.choice("023")
        return "".join(s)
    s="".join(script()+"\n" for _ in range(N))
    c=subprocess.run([str(OUT/name)],input=s,capture_output=True,text=True).stdout.splitlines()
    l=subprocess.run(["lake","env","lean","--run",str(HERE/"Braces.lean"),text],cwd=LEAN,input=s,capture_output=True,text=True); l=l.stdout.splitlines() or [l.stderr[:300]]
    bad=[i for i in range(max(len(c),len(l))) if c[i:i+1]!=l[i:i+1]]
    return f"{name}: {len(c)} scripts, {len(set(c))} ways, ends {dict(collections.Counter(x.rsplit(';',1)[1] for x in c))}, different: {len(bad)}"
jobs=[(t,cc,None) for t in sys.argv[5:] for cc in ("gcc -O0","gcc -O2")]+[(t,"gcc -O0",("} else if(b==1) {","} if(b<=1) {")) for t in sys.argv[6:7]]
with ThreadPoolExecutor(3) as e: print("\n".join(e.map(one,jobs)))
