"""The report's price statements, recomputed by my evaluator. The delivered data rows are read from the opened archives (LOOM_DATA)."""
from oracle import *
from collections import Counter
D=os.environ["LOOM_DATA"]
from claims_val import val_
def main():
    R=open(os.path.join(os.environ["LOOM_0332"],"REPORT.md")).read()
    I={k:Machine(load("integer-%s.json"%k)) for k in "OUEF"}; F={k:Machine(load("fraction-%s.json"%k)) for k in "OMF"}
    # harmonic table, all rows, and all n between
    rows=[[tuple(map(int,c.split(","))) for c in l.strip("| \n").split("|")] for l in R.splitlines() if re.match(r"\| \d+ \| \d+,\d+ \|",l)]; bad=0
    for (n,),*c in rows: bad+=c!=[F[v].run(cmd(o,[n]))[1:3] for v in "OF" for o in("q_harmeach","q_harmfinal")]
    print("harmonic table rows",len(rows),"n =",[r[0][0] for r in rows],"different",bad)
    w=[];c=[];ow=[]
    for n in range(41):
        a,b=(F["F"].run(cmd(o,[n]))[1:3] for o in("q_harmeach","q_harmfinal")); w.append(b[0]<a[0]); c.append((b[1]>a[1])-(b[1]<a[1])); a,b=(F["O"].run(cmd(o,[n]))[1:3] for o in("q_harmeach","q_harmfinal")); ow.append(b[0]<a[0])
    print("final-only less work for all n in 1..40:",all(w[1:]),"n=0:",w[0],"; less construction from n=2 on:",all(x==-1 for x in c[2:]),"n=0,1:",c[:2],"; old library: final-only less work for n in",[n for n in range(41) if ow[n]])
    for n in(3,10): print("reference n=%d"%n,[reference(load("fraction-F.json"),cmd(o,[n]))[1:3] for o in("q_harmeach","q_harmfinal")])
    # the 1901 repriced rows
    n=bad=0; sums={}; both={}
    for l in open(D+"/historical-repriced.jsonl"):
        r=json.loads(l)
        if r["kind"]=="integer":
            v=cmd(r["op"],r["args"] if r["op"]=="fromnat" else [z(x) for x in r["args"]]); M=I
        else: names={"fromint":0,"read":1,"neg":2,"add":3,"sub":4,"mul":5,"cmp":6,"inv":7,"div":8,"gcd":9,"harmeach":10,"harmfinal":11,"checkadd":12,"checkmul":13,"solve":14}; v=Case("qcmd",names[r["op"]],val_(r["payload"])); M=F
        for k,p in r["prices"].items():
            n+=1; g=M[k].run(v)[1:]; bad+=list(g)!=p
            if r["kind"]=="integer" and r["cohort"]=="small": s=sums.setdefault((r["op"],k),[0,0]); s[0]+=g[0]; s[1]+=g[1]
        if r["kind"]=="integer" and r["op"] in("div","check") and r["cohort"] in("small","long"): both.setdefault((r["cohort"],*r["args"][:2]),{})[r["op"]]=(I["O"].run(v),I["F"].run(v))
    print("repriced rows x variants",n,"different",bad)
    t=[[c.strip() for c in l.strip("|\n").split("|")] for l in R.splitlines() if re.match(r"\| (neg|size|add|sub|cmp|mul|div) \|\d",l)]
    print("summary table, old/U/F columns that agree:",sum([int(x) for x in c.split(",")]==sums[r[0],k] for r in t for c,k in zip(r[2:],"OUF")),"of",3*len(t))
    for j,name in enumerate(("old","F")):
        c=Counter()
        for (co,*_),x in both.items():
            v,d=x["check"][j],x["div"][j]; c[co,"both less"]+=v[1]<d[1] and v[2]<d[2]
            for i,ax in((1,"W"),(2,"C")): c[co,ax+(" less" if v[i]<d[i] else " equal" if v[i]==d[i] else " more")]+=1
        print("check against div,",name,{" ".join(k):v for k,v in sorted(c.items())})
    g=[]
    for h_ in range(1,13):
        for x in {2**(h_-1),2**h_-1,(2**(h_-1)+2**h_)//2}: a,b=I["F"].run(cmd("div",[z(x),z(x)])),I["F"].run(cmd("check",list(map(z,(x,x,1,0))))); g.append((h_,a[1]-b[1],a[2]-b[2]))
    print("a=b=n, saving (width, work, construction):",sorted(set(g)))
    # factor in common
    c=Counter(); 
    for l in json.load(open(D+"/common-factor-extra.json")):
        p=val_(l["payload"]); q=val_(["tuple"]+l["claim"]); k={"add":(3,12),"mul":(5,13)}[l["op"]]
        for v in "OF":
            a,b=F[v].run(Case("qcmd",k[0],p)),F[v].run(Case("qcmd",k[1],p+q)); assert b[0]==1 and [[*a[1:]],[*b[1:]]]==l["prices"][v]
            c[v,"rows"]+=1; c[v,"check less work"]+=b[1]<a[1]; c[v,"check less on both"]+=b[1]<a[1] and b[2]<a[2]
    print("common factor rows 3/5, 13/21, 55/89:",{" ".join(k):v for k,v in c.items()})
    c=Counter()
    for h_ in(2,4,8,16,32,64,128):
        d=2**(h_-1)
        for o,xs in(("add",[fr(Q(1,d)),fr(Q(d-1,d))]),("mul",[fr(Q(d)),fr(Q(1,d))])):
            a,b=F["F"].run(cmd("q_"+o,xs)),F["F"].run(cmd("q_check"+o,xs+[(z(1),1),z(0),z(1)])); assert b[0]==1; c["rows"]+=1; c["check less work"]+=b[1]<a[1]; c["less construction"]+=b[2]<a[2]
    print("common factor, value 1:",dict(c))
    # envelope price of the report: H2 and H5, by difference between F and M
    print("envelope price F-M for add and solve:",[tuple(p-q for p,q in zip(*(F[k].run(cmd(o,x))[1:3] for k in "FM"))) for o,x in(("q_add",[fr(Q(1,2)),fr(Q(1,3))]),("q_solve",[fr(Q(i)) for i in(1,2,3,4,5,6)]),("q_checkadd",[fr(Q(1)),fr(Q(1)),fr(Q(2)),z(0),z(1)]))])
    for h_ in range(5,129):
        a,b=3,2**(h_-1); o,f=(I[k].run(cmd("mul",[z(a),z(b)])) for k in "OF"); assert f[1]<o[1] and f[2]<o[2]
    print("3*2^(h-1), F cheaper than old on both for every h=5..128: yes")
    # what the ordinary user pays for the guards
    e=[I[k].run(cmd("add",[z(2),z(3)]))[1:3] for k in "OF"]; print("add(2,3) old and F:",e)
if __name__=="__main__": big(main)
