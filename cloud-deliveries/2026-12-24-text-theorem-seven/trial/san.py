"""san.py: every unit with the address and the undefined-behaviour sanitizer, on odd cases; and clang -O3 beside gcc on the text"""
import joint,j2,j3,j4,lab,sys,os,re,tempfile,subprocess,collections,concurrent.futures as cf
from pathlib import Path
C=list(j3.cases())+[c for c in j2.cases() if c[0].startswith(("case number","W ","C ","words","fault res"))]
seen=set(); P=[]
for n,d,q in C:
    k=(lab.json.dumps(d["program"]),q)
    if k in seen and not n.startswith(("one block, plan","case number")): continue
    try: lab.bundle(d,q)
    except Exception: continue
    seen.add(k); P.append((n,d,q))
P+=j4.cases(77,60); keep={}
def build(k,u,opt):
    if k in keep: return keep[k]
    t=Path(tempfile.mkdtemp(dir=lab.WORK))
    for n,b in u.items(): (t/n).write_bytes(b)
    q=subprocess.run([*opt,"-isystem",lab.SHIM,*(n for n in u if n.endswith(".c")),"-o","x"],cwd=t,capture_output=True,text=True); assert not q.returncode,q.stderr[-900:]
    keep[k]=t/"x"; return keep[k]
os.environ["ASAN_OPTIONS"]="detect_leaks=1"; runs=collections.Counter(); bad=[]
def job(c):
    n,d,q=c; u=lab.bundle(d,q); k=(u["program.c"],q); base=lab.run(lab.image(d,q,harness=False),d); r=[]
    for name,opt in (("sanitizers",["gcc",*lab.c_forms.FLAGS,"-fsanitize=address,undefined","-O1"]),("gcc -O3",["gcc",*lab.c_forms.FLAGS,"-O3","-w"]),("clang -O2",["clang",*lab.c_forms.FLAGS,"-isystem","/usr/lib/gcc/x86_64-linux-gnu/13/include","-O2","-w"])):
        z=lab.run(build((name,)+k,u,opt),d); rep=[l for l in z.err if "Sanitizer" in l or "runtime error" in l]; r.append((name,(z.exit,z.out)==(base.exit,base.out),rep[:1]))
    return n,r
A=int(sys.argv[1]); P=P[A::4][:int(sys.argv[2])]
with cf.ThreadPoolExecutor(1) as ex:
    for n,r in ex.map(job,P):
        for name,same,rep in r:
            runs[name]+=1
            if not same or rep: bad.append((n,name,same,rep))
print(dict(runs),"different or reported",len(bad),str(bad[:3])[:500])
