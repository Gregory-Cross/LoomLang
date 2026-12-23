import json,itertools,random,subprocess,sys,time
sys.dont_write_bytecode=True
import blind as B
bits=B.bits
# 1 example
t=open(sys.path[0]+"/../blind/EXAMPLE.md",encoding="utf-8").read()
ln=json.loads([l for l in t.split("\n") if l.startswith('{"activation":1,"attempted_debit":[100,6]')][0])
o=B.run({"op":"divmod","x":"7","y":"3","W":100,"C":6,"stop":None})
def same(p,q,path=""):
    if p=="?":return []
    if type(p)==type(q)==dict:
        if p.keys()!=q.keys():return [path+" keys"]
        return sum((same(p[k],q[k],path+"/"+k) for k in p),[])
    if type(p)==type(q)==list and len(p)==len(q): return sum((same(u,v,path+"/%d"%i) for i,(u,v) in enumerate(zip(p,q))),[])
    q={"v7":"x","v3":"y"}.get(q,q) if isinstance(q,str) else q
    return [] if p==q else [path+": %r %r"%(p,q)]
print("example diffs",[d for k in o if k in ln for d in same(o[k],ln[k],k)],"compared",[k for k in o if k in ln])
# 2 division schedule, independent count incl. widths
def sched(n,d):
    a,b=bits(n),bits(d);BB=b+1;K=a-b+1;N=0
    s=n>>K;N+=BB;q=0;wq=0
    for k in range(K-1,-1,-1):
        s=2*s+(n>>k&1);N+=3*BB+1
        z=s>=d
        if z:s-=d
        q=2*q+z
    N+=b;return q,s,2*N+3
def members(S):
    return set(S[1]) if S[0]=="set" else set(range(S[1],S[2]+1)) if S[0]=="interval" else {S[1]}|set(range(S[2],S[3]+1))
M=64;cnt={};seen={};R={};bad=[]
ops=["mul","divmod","shl","shr","and","or","xor","add","sub"]
for x in range(M):
  for y in range(M):
    a,b=bits(x),bits(y)
    for op in ops:
        big=10**30
        o=B.run({"op":op,"x":str(x),"y":str(y),"W":big,"C":big,"stop":None})
        f={g["phase"]:g for g in o["fragments"]};pr=f["Quote"].get("e4_price") or f["Quote"]["natural_%s_price"%op]
        c=o["requested"][1];cnt[op]=cnt.get(op,0)+1
        if c>pr["R"]:bad.append((op,x,y,"c>R"))
        if op in B.NEW:
            w=o["requested"][0]
            if w!=a+b+pr["R"]+pr["T"]+pr["gamma"]:bad.append((op,x,y,"w"))
            # hard edges
            e=B.run({"op":op,"x":str(x),"y":str(y),"W":w,"C":c,"stop":None})
            if e["terminal_kind"]!="commit" or e["settled"]!=[0,0]:bad.append((op,x,y,"edge"))
            for W2,C2 in((w-1,c),(w,c-1)):
                e=B.run({"op":op,"x":str(x),"y":str(y),"W":W2,"C":C2,"stop":None})
                if e["terminal_kind"]!="refused" or e["settled"]!=[W2,C2]:bad.append((op,x,y,"below"))
        rr=o["value"]
        real=sum(bits(int(v)) for v in rr[1])+3 if isinstance(rr,list) else bits(int(rr))
        if op=="divmod" and y==0:real=3   # tuple of standing zero and dividend: only 3 cells are formed
        if real!=c:bad.append((op,x,y,"c real"))
        if op=="divmod":
            if y and pr["route"]=="divmod.funded":
                q,r,N=sched(x,y)
                if [str(q),str(r)]!=rr[1] or N!=pr["gamma"]:bad.append((op,x,y,"sched"))
            if pr["route"]!="divmod.funded":continue
        if b<=6: seen.setdefault((op,a,b),set()).add(c)
for (op,a,b),cs in seen.items():
    S=B.possible(op,a,b)
    if not cs<=members(S):bad.append((op,a,b,"S",cs,S))
    if cs!=members(S):R.setdefault(op,[]).append((a,b,sorted(members(S)-cs)[:4]))
    for C in range(0,75):
        D=B.image(S,C)
        if members(D)!={max(0,s-C) for s in members(S)}:bad.append((op,a,b,C,"D"))
print("bad",bad[:10],len(bad),"runs",cnt)
print("S not tight:",R)
# 3 certificate
n=0
for W in list(range(0,40)):
  for y in range(0,300):
    for x in (0,1,2,5):
      a,b=bits(x),bits(y);RR=a+2**b-1;w=a+b+RR+4*bits(2*(RR+2))+b+1+RR
      cert=b>=bits(W)+2
      if cert:
        n+=1
        assert w>2**(b-1)>W
        for C in (0,1,2,3,4,5,9,2**(b-1)+a-1,2**(b-1)+a,2**b+a-2,2**b+a-1):
          S0=B.possible("shl",a,b);S1=B.certified_S(a,b);D0=B.image(S0,C);D1=B.image(S1,C)
          assert D0[0]==D1[0] and [B.val(e) for e in D1[1:]]==list(D0[1:]) and B.sole(S1)==B.sole(S0),(x,y,C)
print("certified ok",n)
# 4 statuses/time
rnd=random.Random(1);L=[];pool=["tuple","none"]+[str(i) for i in range(10)]
for i in range(100000):
    p=lambda:rnd.choice(pool) if rnd.random()<.5 else str(rnd.getrandbits(rnd.randrange(1,40)))
    op=rnd.choice(ops+["compare"]);y=p()
    L.append(json.dumps({"op":op,"x":p(),"y":y,"W":rnd.randrange(0,400),"C":rnd.randrange(0,50),"stop":rnd.choice([None,None,"before-quote","hold","commit"])}))
t0=time.time();r=subprocess.run([sys.executable,"-B",sys.path[0]+"/blind.py"],input="\n".join(L),capture_output=True,text=True)
import collections
rs=[json.loads(l) for l in r.stdout.splitlines()];print(len(rs),r.stderr[-300:],"%.1fs"%(time.time()-t0),collections.Counter((q["terminal_kind"],q["phase"]) for q in rs))
