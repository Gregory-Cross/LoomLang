import sys,os,json
sys.path.insert(0,os.environ["BOTH"]); sys.set_int_max_str_digits(0)
import both
def base(name,sites,root,pool,W=2**80,C=2**80,profile="a4-pair"):
    return dict(batch="ENDS",start=name,context=dict(admission="A0",admission_map="M0",build="B0",descriptors=dict(canonical="K0",hash="H0",profile=profile),export="b",program="P"+name,schedule="no-external-interruption",scope="serial-root"),
        declarations=[],grant=dict(W=W,C=C),offered=["h0"],pool=pool,builtin_pool=[],selection=["d","entry",1],admissions={"h0":"x"},program=dict(entry="d",definitions={"d":dict(parameters=["x"],root=root,sites=sites)}))
def fifty(lo=13,hi=62,digits=2000):
    sites={};pool={"zero":0,"x":2**(digits-1)}
    bs=list(range(lo,hi+1))
    for k,b in enumerate(bs):
        nxt="l%d"%(k+1) if k+1<len(bs) else "c"
        sites["l%d"%k]=["let","s%d"%k,nxt]; sites["s%d"%k]=["prim","shl",["z%d"%k,"a%d"%k]]
        sites["z%d"%k]=["literal","zero"]; sites["a%d"%k]=["literal","p%d"%b]; pool["p%d"%b]=2**(b-1)
    sites["c"]=["prim","compare",["u","v"]]; sites["u"]=["local","d.x"]; sites["v"]=["local","d.x"]
    return base("fifty",sites,"l0",pool)
if __name__=="__main__":
    d=fifty()
    for o in both.OBSERVERS:
        for m in both.MODES:
            c=both.compiled(both.image(d,m),d,o); r=[json.loads(x) for x in c[1].splitlines()]
            last=r[-1]; print(o,m,"exit",c[0],"stderr",repr(c[2]),"lines",len(r),"last",last.get("event"),last.get("site"),"spent",last.get("committed_pair") )
        e=both.evaluated(d,o); er=e[1].splitlines(); print("evaluator exit",e[0],len(er),e[2][:80]); print(json.loads(er[-1]).get("projection")); print("prefix equal", e[1].startswith(c[1]))
        x=json.loads(er[len(r)]); print({k:x.get(k) for k in("event","site","latest_debit","attempted_debit","committed_pair","phase")}, "2^64-1-spent =",2**64-1-int(last["committed_pair"][0]))
