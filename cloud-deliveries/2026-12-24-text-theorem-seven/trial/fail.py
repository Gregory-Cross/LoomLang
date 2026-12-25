"""fail.py: each single request for storage fails, and all from one on: exit 0 with another record?"""
import joint,lab,j1,os,subprocess,collections,concurrent.futures as cf,sys
def run(f,d,at,frm,ob="linked-exact"):
    r,w=os.pipe(); a,b=os.pipe(); wire=lab.a1_emit.prepare(lab.raw(d),ob)[1]
    e=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(b),LOOM_M2_CHALLENGE="0"*32,LD_PRELOAD=str(lab.HERE/"fail.so"),FAIL_AT=str(at)); 
    if frm: e["FAIL_FROM"]="1"
    p=subprocess.run([str(f)],input=wire,capture_output=True,pass_fds=(w,b),env=e,timeout=60)
    for x in (r,w,a,b): os.close(x)
    return p
seven=lab.doc(dict(main=lab.D("x","r",r=["tuple",["o%d"%i for i in range(8)]],**{k:v for i,o in enumerate(["mul","divmod","shl","shr","and","or","xor","compare"]) for k,v in {"o%d"%i:["prim",o,["a%d"%i,"b%d"%i]],"a%d"%i:lab.L("main.x"),"b%d"%i:lab.K("k")}.items()})),dict(k=35),2**40+9)
t=collections.Counter(); bad=[]
for n,d in j1.base+[("seven",seven),("plan at a commit",lab.plan(dict(j1.base)["two"],["pick","s",1],"commit")),("plan at a hold",lab.plan(dict(j1.base)["two"],["pick","s",1],"hold"))]:
    f=lab.image(d,harness=False); w=run(f,d,0,0); assert w.returncode==0,w.stderr; m=int(w.stderr.split(b"REQUESTS ")[1]); full=w.stdout
    with cf.ThreadPoolExecutor(4) as ex: Z=list(ex.map(lambda q:(q,run(f,d,*q)),[(i,k) for i in range(1,m+1) for k in (0,1)]))
    for q,z in Z:
        same=z.stdout==full; k="exit %d, record %s"%(z.returncode,"the same" if same else "broken off" if full.startswith(z.stdout) else "other"); t[k]+=1
        if z.returncode==0 and not same: bad.append((n,q))
    print(n,"requests",m,flush=True)
print(dict(t)); print("exit 0 with another record:",len(bad),bad[:6])
