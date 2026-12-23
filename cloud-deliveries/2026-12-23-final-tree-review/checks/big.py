"""big.py OP : one operation on long numbers, evaluator against image, with the time of each."""
import sys,os,time,random
sys.path.insert(0, os.environ["LOOM_CHECKS"]); sys.set_int_max_str_digits(0)
import both
op=sys.argv[1]; rng=random.Random(op)
def doc(x,y,n): return dict(batch="RV",start=n,context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a4-pair"),export="b",program="P",schedule="no-external-interruption",scope="serial-root"),
  pool=dict(x=x,**({"y":y} if x!=y else {})),builtin_pool=[],admissions=dict(h="x"),offered=["h"],grant=dict(W=10**12,C=10**12),declarations=[],selection=["d","entry",1],program=dict(entry="d",definitions=dict(d=dict(parameters=["p"],root="r",sites=dict(r=["prim",op,["a","b"]],a=["local","d.p"],b=["literal","y" if x!=y else "x"])))))
for a,b in ((2000,1000),(8000,4000),(20000,10000)):
    x=rng.getrandbits(a)|1<<a-1; y=(rng.getrandbits(b)|1<<b-1) if op not in("shl","shr") else a//2
    d=doc(x,y,"%s%d"%(op,a)); t=time.time(); e=both.evaluated(d,"ordinary",25); t1=time.time()
    im=both.image(d,"production"); t2=time.time(); c=both.compiled(im,d,"ordinary",25); t3=time.time()
    print(op,a,b,"evaluator",e[0],"%.2fs"%(t1-t),"image %.2fs"%(t3-t2), both.difference(e,c)[:200] or "equal", flush=True)
