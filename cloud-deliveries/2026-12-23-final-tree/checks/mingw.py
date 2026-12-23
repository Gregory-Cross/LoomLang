"""mingw.py TREE WORK: every C file of the tree through x86_64-w64-mingw32-gcc.
1. The seven units of whole images, linked to an .exe: one program of each profile in both modes, with the project's flags (c_forms.FLAGS).
2. The other C files, each by itself."""
import sys,json,subprocess,re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
tree,work=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(); work.mkdir(parents=True)
M=tree/"compiler/m2"; sys.dont_write_bytecode=True; sys.path[:0]=[str(M/"machine"),str(M/"development"),str(M)]
import a1_bundle
src=(M/"development/c_forms.py").read_text(); FLAGS=eval(re.search(r"^FLAGS = (\(.*?\))",src,re.M|re.S)[1])
CC="x86_64-w64-mingw32-gcc"
def cc(cwd,*a): 
    p=subprocess.run([CC,*a],cwd=cwd,capture_output=True,text=True); return "" if p.returncode==0 else (p.stderr.strip().splitlines() or ["?"])[0][:300]
found={}
def walk(x):
    if isinstance(x,dict):
        if "program" in x and "context" in x and isinstance(x["context"],dict): yield x
        else:
            for y in x.values(): yield from walk(y)
    elif isinstance(x,list):
        for y in x: yield from walk(y)
    elif isinstance(x,str) and x[:1]=="{" and '"program"' in x:
        try: yield from walk(json.loads(x))
        except ValueError: pass
sys.set_int_max_str_digits(0)
files=[f for f in sorted(M.rglob("*.json*")) if f.suffix in(".json",".jsonl")]
for f in files:
    for line in ([f.read_text(encoding="utf-8",errors="replace")] if f.suffix==".json" else f.read_text(encoding="utf-8",errors="replace").splitlines()):
        try: d=json.loads(line)
        except ValueError: continue
        for s in walk(d):
            try: p=s["context"]["descriptors"]["profile"]
            except (KeyError,TypeError): continue
            key=(p,"divmod" in json.dumps(s["program"])) if p=="a4-pair" else (p,)
            if len(found.get(key,()))>=2: continue
            raw=(json.dumps(s,ensure_ascii=False,separators=(",",":"))+"\n").encode()
            try: u={m:a1_bundle.bundle(raw,m,None,160 if m=="development" else 0)[0] for m in("production","development")}
            except Exception: continue
            found.setdefault(key,[]).append(u)
jobs=[(k,i,m,u) for k,l in found.items() for i,both in enumerate(l) for m,u in both.items()]
def image(j):
    k,i,m,u=j; at=work/("-".join(map(str,k))+f"-{i}-{m}"); at.mkdir(); bad=[]
    for n,b in u.items(): (at/n).write_bytes(b)
    cs=[n for n in u if n.endswith(".c")]
    for n in cs:
        e=cc(at,*FLAGS,"-c",n,"-o",n[:-2]+".o")
        if e: bad.append(n+": "+e)
    if not bad:
        e=cc(at,*[n[:-2]+".o" for n in cs],"-o","image.exe"); bad+=["link: "+e] if e else []
    return k,i,m,len(cs),bad
bad=0
for k,i,m,n,b in ThreadPoolExecutor(3).map(image,jobs): bad+=bool(b); print(*k,i,m,n,"units",("ok, linked" if not b else b))
print("images",len(jobs),"broken",bad)
for f in sorted(tree.rglob("*.c")):
    r=f.relative_to(tree)
    e=[cc(f.parent,"-std=c11","-Wall","-Wextra",*x,"-I",".","-I",str(M/"runtime"),"-I",str(tree/"compiler/m1/runtime"),"-c",f.name,"-o",str(work/"x.o")) for x in ([],["-DLOOM_A1=1","-DA1_DEPTH=64","-DA1_DEVELOPMENT=0","-DA1_FILL=0"])]
    print(r,"ok" if "" in e else "alone: "+e[0])
