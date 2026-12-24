"""Rename only choice-valued document fields; leave labels, references, naturals and member order alone."""
import copy,json,pathlib,sys,hashlib
def rename(d):
    x=copy.deepcopy(d);n="planar";m="long-planar-label"
    def swap(s):return m if s==n else n if s==m else s
    if isinstance(x["declarations"],list):
        x["declarations"]=[[swap(c),k] for c,k in x["declarations"]]
    else:x["declarations"]={swap(c):k for c,k in x["declarations"].items()}
    for entry in x["pool"].values():
        if isinstance(entry,list) and entry[0]=="case":entry[1]=swap(entry[1])
    def pat(p):
        if p[0]=="con":
            p[1]=swap(p[1])
            for child in p[3]:pat(child)
    for de in x["program"]["definitions"].values():
        for node in de["sites"].values():
            if node[0]=="case":node[1]=swap(node[1])
            elif node[0]=="case_of":node[2]=swap(node[2])
        for rule in de.get("rules",[]):
            for p in rule["patterns"]:pat(p)
    return x
def full(rule=False):
    pool={"two":2,"one":1,"inner":["case","planar",3,1,"two"],"arg":["case","planar",3,0,"inner"]}
    defs={"m":{"parameters":["x"],"root":"out","sites":{
        "out":["case_of","subject","planar",[[0,"yes"]],"other"],
        "subject":["local","m.x"],"yes":["local","m.out.b0"],"other":["literal","one"]}}}
    if rule:
        defs={"m":{"parameters":["x"],"root":"out","sites":{"out":["call","aux",["arg"]],"arg":["local","m.x"]}},
              "aux":{"parameters":["x"],"rules":[{"patterns":[["con","planar",0,[["var","v"]]]],"body":"onebody"},{"patterns":[["var","w"]],"body":"otherbody"}],"sites":{"onebody":["local","aux.r0.v"],"otherbody":["literal","one"]}}}
    return {"batch":"choice","start":"rules" if rule else "analysis","context":{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},
            "pool":pool,"admissions":{"input":"arg"},"offered":["input"],"grant":{"W":100,"C":100},"declarations":[["planar",3]],"builtin_pool":[],"selection":["m","entry",1],"program":{"entry":"m","definitions":defs}}
def write(path,x):
    b=(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    path.write_bytes(b)
    print(path.name,len(b),hashlib.sha256(b).hexdigest())
if __name__=="__main__":
    d=pathlib.Path(sys.argv[1]);d.mkdir(exist_ok=True)
    orig=pathlib.Path(sys.argv[2]).read_bytes()
    (d/"planar-before.json").write_bytes(orig)
    print("planar-before.json",len(orig),hashlib.sha256(orig).hexdigest())
    write(d/"planar-after.json",rename(json.loads(orig)))
    for label,rule in [("analysis",False),("rules",True)]:
        x=full(rule);write(d/f"{label}-before.json",x);write(d/f"{label}-after.json",rename(x))
