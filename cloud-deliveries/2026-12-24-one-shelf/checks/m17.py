import sys, json, subprocess, random, concurrent.futures as F
S=sys.argv[1]; sys.path.insert(0,S+"/in/cloud-deliveries/2026-12-24-honest-rivals/rivals"); import loomkit as L
ev=S+"/loom-linux/evaluator"; X=S+"/lean/examples/17-binary-equations/"; doc=json.load(open(X+"program.json"))
num=lambda s:int("0"+s[::-1],2)
def job(a):
    n,claim=a; R=random.Random(n)
    if claim=="shelf": d=json.load(open(X+"equations-64.json"))
    else:
        x=[R.randrange(2) for _ in range(n)]; rows=[]
        for _ in range(n):
            r=[R.randrange(2) for _ in range(n)]; rows.append("".join(map(str,r))+"="+str(sum(p*q for p,q in zip(r,x))%2))
        d=json.loads(subprocess.run([sys.executable,X+"find.py",*rows],capture_output=True,text=True).stdout)
    f=f"/tmp/m17-{n}-{claim}.json"; json.dump(d,open(f,"w")); q=d["data"]["question"]; j=int(q["claim"]=="no solution")
    g=L.run(ev,L.start(doc,(q["unknowns"],tuple(num(r.replace("=","")) for r in q["equations"]),j,num(d["data"]["evidence"]["digits"])),"a4-pair"))
    subprocess.run([sys.executable,X+"one-by-one.py",f,f+".start"],check=True)
    h=L.run(ev,{**json.load(open(f+".start"))})
    k=("answer","work","construction","lines","bytes"); return n,claim,q["claim"],[g[x] for x in k],[h[x] for x in k]
with F.ThreadPoolExecutor(2) as p:
    for r in p.map(job,[(3,"sol"),(16,"sol"),(32,"sol"),(64,"sol"),(64,"shelf")]): print(*r)
