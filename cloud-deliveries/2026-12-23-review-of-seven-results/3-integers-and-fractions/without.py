"""Each guard taken out in turn. Do the author's inputs notice by the answer alone? Do mine?
A guard is a case on compare(X,#one) or compare(X,#zero) with X a shape test, a length test or a status; taking it out puts the accepting branch in its place.
usage: without.py int|frac     prints one line per guard: how many rows notice, by the answer alone (every change shows in the price).
q_red and q_solvevalid are left out: their branches are a short cut and an internal test after solving, no shape guards."""
import copy, contextlib, io
from oracle import *
from claims_val import val_
from collections import Counter
import shapes
D=os.environ["LOOM_DATA"]
TESTS={"z_isnat","z_isint","z_order_eq","q_isnat","q_isint","q_order_eq","q_nat_eq","q_status","q_rawstatus","q_bezout","q_gcd","q_eqcore"}
def guards(doc):
    P=doc["pool"]
    for dn,d in doc["program"]["definitions"].items():
        S=d["sites"]; lets={dn+"."+s:n[1] for s,n in S.items() if n[0]=="let"}
        for s,n in S.items():
            if n[0]!="case_of" or n[2]!="order": continue
            c=S[n[1]]
            if c[:2]!=["prim","compare"]: continue
            x,y=(S[k] for k in c[2]); 
            if y[0]!="literal": continue
            what=x
            if x[0]=="local" and x[1] in lets: what=S[lets[x[1]]]
            if what[0]=="call" and what[1] in TESTS:
                arms=dict(n[3]); arg=S[what[2][0]]; t=arg[1].split(".",1)[1] if arg[0]=="local" else show_len(S,arg)
                yield dn,s,arms[1],f"{dn}: {what[1]}({t})"
            elif dn=="q_rawstatus" and x[0]=="local" and y[1]=="zero": yield dn,s,dict(n[3])[2],"q_rawstatus: zero denominator"
def show_len(S,a):
    if a[0]=="length": return "length"
    if a[0]=="prim" and S[a[2][0]][0]=="length": return "length, command "+S[S[a[2][0]][1]][1].rsplit(".b",1)[1]
    return "…"
def take_out(doc,dn,s,arm):
    x=copy.deepcopy(doc); d=x["program"]["definitions"][dn]; S=d["sites"]
    sub=lambda n:[sub(k) if type(k) is list else arm if k==s else k for k in n]
    for k in list(S):
        n=S[k]
        if n[0] not in("local","literal"): S[k]=sub(n)
    if d.get("root")==s: d["root"]=arm
    for r in d.get("rules",[]):
        if r["body"]==s: r["body"]=arm
    keep=set(); todo=[d["root"]] if "root" in d else [r["body"] for r in d["rules"]]   # drop the branches that are now loose
    flat=lambda n:[k for m in n for k in(flat(m) if type(m) is list else [m])]
    while todo:
        k=todo.pop()
        if k in S and k not in keep: keep.add(k); todo+=[] if S[k][0] in("local","literal") else [q for q in flat(S[k][1:]) if type(q) is str]
    d["sites"]={k:n for k,n in S.items() if k in keep}
    return x
def main():
    kind=sys.argv[1]; f={"int":"integer-F.json","frac":"fraction-F.json"}[kind]; full={"int":"integer","frac":"fraction"}[kind]; doc=load(f); rows=[]; tot=Counter()
    for n in("predictions","topup-predictions","confirm-predictions"):
        for l in open(f"{D}/{n}.jsonl"):
            r=json.loads(l)
            if r["kind"]==full and r.get("variant","F")=="F": rows.append((val_(r["cmd"]),show(val_(r["expected"])),(r["W"],r["C"],r["E"]),r.get("cohort")))
    M=Machine(doc,cap=300000); bad=0
    old=[]; names=dict(zip(["fromint","read","neg","add","sub","mul","cmp","inv","div","gcd","harmeach","harmfinal","checkadd","checkmul","solve"],range(15)))
    for l in open(D+"/historical-repriced.jsonl"):
        r=json.loads(l)
        if r["kind"]==full and "harm" not in r["op"]:
            v=cmd(r["op"],r["args"] if r["op"]=="fromnat" else [z(k) for k in r["args"]]) if kind=="int" else Case("qcmd",names[r["op"]],val_(r["payload"])); old.append((v,show(M.run(v)[0])))
    import glob
    reader=[(val_(r["cmd"]),r["expected"]) for g in sorted(glob.glob(os.environ["LOOM_0332"]+"/reader/MODEL-*.jsonl")) for r in map(json.loads,open(g)) if r["kind"]==full]
    reader=[(v,e if type(e) is str else str(e)) for v,e in reader]; print("author's older repriced rows",len(old),"reader's rows",len(reader),"different:",sum(show(M.run(v)[0])!=e for v,e in reader))
    for v,e,p,c in rows: a=M.run(v); bad+=show(a[0])!=e or a[1:]!=p
    print("author's rows",len(rows),"value or price other than mine:",bad)
    if kind=="int":
        E=Machine(load("integer-E.json")); U=Machine(load("integer-U.json"))
        for c in("right","wrong","envelope"):
            vs=[v for v,_,_,k in rows if k==c]; print("sum over the first",len(vs),c,{k:tuple(sum(m.run(v)[i] for v in vs) for i in(1,2,3)) for k,m in(("U",U),("E",E),("F",M)) if k!="U" or c=="right"})
    import further
    mine=[(v,str(e)) for _,v,e in further.FURTHER if kind=="frac"]+[(c,show(e)) for d,op,k,xs,c,e in shapes.cases() if d==f]
    def notice(m,L):
        n=0
        for v,e in L:
            try: g=show(m.run(v)[0])
            except Stop as s: g="stop"
            except (AssertionError,RecursionError): g="stop"
            n+=g!=e
        return n
    price=0; count=0; weak=[]
    dead={"div","check"} if kind=="frac" else set()
    changes=[(name,take_out(doc,dn,s,arm)) for dn,s,arm,name in guards(doc) if dn not in dead and dn not in("q_red","q_solvevalid")]
    # the payload test inside the row test, and the last rule of each shape test
    q="z" if kind=="int" else "q"
    for i,t in((0,"payload of zrow.0"),(1,"payload of zrow.1"),(2,"anything that is no row")):
        x=copy.deepcopy(doc); d=x["program"]["definitions"][q+"_isint"]; d["sites"][d["rules"][i]["body"]]=["literal","one"]; changes.append((f"{q}_isint: {t}",x))
    for t in(["z_order_nat","z_order_eq"] if kind=="int" else ["q_order_eq"]):
        x=copy.deepcopy(doc); d=x["program"]["definitions"][t]; d["sites"][d["rules"][-1]["body"]]=["literal","one"]; changes.append((t+": last rule",x))
    A=[(v,e) for v,e,_,_ in rows]
    for name,x in changes:
        m=Machine(x,cap=300000); a,o,r,b=(notice(m,L) for L in(A,old,reader,mine)); print(f"{name:40} new rows {a:4}  older rows {o:4}  reader {r:4}  mine {b:4}"+("" if a+o+r else "  NOT NOTICED by any delivered input")); count+=1
        if not a+o+r: weak.append(name)
    print("changes",count,"not noticed by the author's inputs:",len(weak),weak)
if __name__=="__main__": big(main)
