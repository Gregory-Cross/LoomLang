"""Write a resolved start for the unchanged, supplied PROGRAM-FULL.json."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
def require(ok, message):
    if not ok: raise ValueError(message)
def integer(x): return type(x) is int
def vector(x, n): return type(x) is list and len(x) == n and all(map(integer,x))
def build(d):
    require(type(d) is dict and set(d) <= {"A","b","n","certificate","W","C"} and
            {"A","b","certificate"} <= set(d), "need A, b and certificate")
    A,b,c = d["A"],d["b"],d["certificate"]
    require(type(A) is list, "A must be a list of rows")
    m = len(A)
    require(m == 0 or type(A[0]) is list, "A row must be a list")
    n = d.get("n",len(A[0]) if m else 0)
    require(integer(n) and n >= 0 and all(vector(row,n) for row in A),
            "A must be rectangular with integer entries; n columns")
    require(vector(b,m), "b must have one integer for each row")
    require(type(c) is dict, "certificate must be an object")
    if set(c)=={"numerators","denominator"}:
        z,t = c["numerators"],c["denominator"]
        require(vector(z,n) and integer(t) and t>0,
                "need n integer numerators and positive integer denominator")
        tag = 0
        correct = all(sum(x*y for x,y in zip(row,z)) == t*r for row,r in zip(A,b))
    elif set(c)=={"multipliers"}:
        y = c["multipliers"]
        require(vector(y,m),"need m integer multipliers")
        tag = 1
        correct = all(sum(r[j]*v for r,v in zip(A,y))==0 for j in range(n)) and sum(v*w for v,w in zip(y,b))!=0
    else: raise ValueError("certificate needs numerators and denominator, or multipliers")
    W,C = d.get("W",10000000),d.get("C",10000000)
    require(all(integer(v) and v>=0 for v in (W,C)),"W and C must be nonnegative integers")
    pool,keys = {},{}
    def slot(row,label=None):
        k=json.dumps(row,separators=(",",":"),ensure_ascii=False)
        if k not in keys:
            label=label or f"v{len(pool):04d}"
            keys[k]=label;pool[label]=row
        return keys[k]
    def nat(x): return slot(x)
    def tup(xs): return slot(["tuple",list(xs)])
    def case(name,count,j,p): return slot(["case",name,count,j,p])
    def signed(x): return case("signed",2,int(x<0),nat(abs(x)))
    def vec(xs): return tup(signed(x) for x in xs)
    for i,name in enumerate(("zero","one","two","three","four","five")): slot(i,name)
    empty=slot(["tuple",[]],"empty")
    for name,count,j,label in (("option",2,0,"none"),("truth",2,0,"false"),
      ("truth",2,1,"true"),("solution",1,0,"solution"),("contradiction",1,0,"contradiction")):
        slot(["case",name,count,j,empty],label)
    mref,nref=nat(m),nat(n)
    aref,bref=tup(vec(row) for row in A),vec(b)
    cert=case("certificate",2,tag,tup([nat(t),vec(z)]) if tag==0 else vec(y))
    inp=tup([mref,nref,aref,bref,cert])
    doc={"batch":"linear","start":"check","context":{"admission":"demo","admission_map":"map",
      "build":"tutorial","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},
      "export":"b","program":"linear-certificate","scope":"serial-root",
      "schedule":"no-external-interruption"},"pool":pool,"admissions":{"H0":inp},
      "offered":["H0"],"grant":{"W":W,"C":C},"declarations":[["signed",2],["certificate",2],
      ["solution",1],["contradiction",1]],"program":json.loads((HERE/"PROGRAM-FULL.json").read_text()),
      "selection":["check","entry",1],"builtin_pool":["empty","none"]}
    return doc,correct
if __name__=="__main__":
    try:
        require(len(sys.argv)==3,"usage: python3 make-start.py input.json start.json")
        d=json.loads(pathlib.Path(sys.argv[1]).read_text())
        doc,correct=build(d)
        with open(sys.argv[2],"x",encoding="utf-8") as out: json.dump(doc,out,ensure_ascii=False);out.write("\n")
        print("Wrote start. Arithmetic preview:", "certificate equations hold" if correct else "these numbers are NOT a certificate for this system")
        print("This preview is not the Loom result. Run the reference evaluator.")
    except (OSError,ValueError,TypeError,KeyError) as e:
        print("Cannot write start:",e,file=sys.stderr);raise SystemExit(2)
