"""Speed and memory, old against new: far.py CASE IMAGE... : best user+system seconds of N runs, most memory, digest of the record."""
import hashlib, json, os, subprocess, sys
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def doc(defs, pool, x="k0"):
    return dict(batch="r",start="s",context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a3b-pair"),export="b",program="P",schedule="no-external-interruption",scope="serial-root"),pool=dict({"k0":0,"k1":1},**pool),admissions={"h":x},offered=["h"],grant=dict(W=10**12,C=10**12),declarations=[],program=dict(entry="main",definitions=defs),selection=["main","s0",1],builtin_pool=[])
def lets(n, name):          # n nested let, 2n+1 sites
    s={name(2*j):["let",name(2*j+1),name(2*j+2)] for j in range(n)}; s.update({name(2*j+1):["literal","k0"] for j in range(n)}); s[name(2*n)]=["literal","k1"]
    return doc(dict(main=dict(parameters=["p"],root=name(0),sites=s)),{})
def loop(n):
    L=lambda x:["local","walk."+x]
    return doc(dict(main=dict(parameters=["p"],root="s0",sites=dict(s0=["call","walk",["a","b"]],a=["local","main.p"],b=["literal","k0"])),walk=dict(parameters=["i","s"],root="look",sites=dict(look=["case_of","t","order",[[1,"done"]],"again"],t=["prim","compare",["i1","z"]],i1=L("i"),z=["literal","k0"],done=L("s"),again=["call","walk",["less","more"]],less=["prim","sub",["i2","o"]],i2=L("i"),o=["literal","k1"],more=["prim","add",["s1","i3"]],s1=L("s"),i3=L("i")))),dict(n=n),"n")
c=sys.argv[1]
if c=="bucket": names=[l.strip() for l in open(S+"/w/names.txt")]; d=lets((len(names)-1)//2, lambda j:names[j])
elif c.startswith("lets"): d=lets(int(c[4:]), lambda j:"s%d"%j)
elif c.startswith("loop"): d=loop(int(c[4:]))
raw=json.dumps(d,separators=(",",":")).encode()
for img in sys.argv[2:]:
    best=1e9
    for _ in range(1 if c.startswith("loop") else 2):
        p=subprocess.Popen([S+"/im/%s/ref"%img,"r/s","ordinary","program-stdin",str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        p.stdin.write(raw); p.stdin.close(); h=hashlib.sha256(); n=0
        while b:=p.stdout.read(1<<20): h.update(b); n+=len(b)
        e=p.stderr.read()[:200]; _,st,ru=os.wait4(p.pid,0); best=min(best,ru.ru_utime+ru.ru_stime)
    print("%-12s %-12s %7.2f s %5d MB  exit %d  %d bytes %s %s"%(c,img,best,ru.ru_maxrss//1024,os.waitstatus_to_exitcode(st),n,h.hexdigest()[:12],e.decode()))
