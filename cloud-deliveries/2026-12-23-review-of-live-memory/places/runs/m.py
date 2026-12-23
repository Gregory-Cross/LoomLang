"""0344's five starts that the image refuses, made into trees, then model against image."""
from h import *
import glob,importlib.util
P=glob.glob(S+"/dot/dot-deliveries/*/")[0]
sys.dont_write_bytecode=True
sp=importlib.util.spec_from_file_location("model",P+"model.py"); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
def tree(d):
    d=json.loads(json.dumps(d))
    for df in d["program"]["definitions"].values():
        old=df["sites"]; new={}; 
        def put(s):
            a=json.loads(json.dumps(old[s])); n=s
            while n in new: n+="_"
            new[n]=a; t=a[0]
            if t=="let": 
                assert n==s; a[1]=put(a[1]); a[2]=put(a[2])
            elif t=="case_of":
                assert n==s; a[1]=put(a[1]); a[3]=[[j,put(b)] for j,b in a[3]]; a[4]=a[4] and put(a[4])
            elif t in("call","prim"): a[2]=[put(x) for x in a[2]]
            elif t=="tuple": a[1]=[put(x) for x in a[1]]
            elif t=="case": a[3]=put(a[3])
            elif t=="length": a[1]=put(a[1])
            elif t=="get": a[1:]=[put(x) for x in a[1:]]
            return n
        if "root" in df: df["root"]=put(df["root"])
        else:
            for r in df["rules"]: r["body"]=put(r["body"])
        df["sites"]=new
    return d
for s in json.load(open(P+"extra_starts.json")):
    if s["id"] in list("ABCDJ"):
        d=tree(s["document"]); d.setdefault("declarations",[]); r=M.Model(d).run(); rc,ls,err,_=run(NEW,envelope(d))
        if rc: print(s["id"],rc,err); continue
        ev=[l for l in ls if "fragments" in l]
        a=[(f["values"],f["rooms"],f["growth"]) for l in ev for f in l["fragments"] if f["phase"]=="LiveCheck"]; b=[(f["values"],f["rooms"],f["growth"]) for e in r["events"] for f in e["fragments"] if isinstance(f,dict)]
        print(s["id"],"events",len(ev),len(r["events"]),"checks equal",a==b,len(a),"largest",ls[-1]["largest_alive"],r["peak"],"paid",ev[-1]["committed_pair"],r["paid"])
