# own systems by the recipe of RUN.md
import json,subprocess,sys
R=sys.argv[1]
def go(A,b,cert):
    d=json.load(open(R+"docs/start/no-solution.json")); p=d["pool"]; back={json.dumps(v):k for k,v in p.items()}
    def put(v):
        k=json.dumps(v)
        if k not in back: back[k]=f"my{len(p)}"; p[back[k]]=v
        return back[k]
    n=lambda x:put(["case","signed",2,int(x<0),put(abs(x))]); t=lambda xs:put(["tuple",xs])
    c=put(["case","certificate",2,1,t([n(x) for x in cert])]) if isinstance(cert,list) else put(["case","certificate",2,0,t([put(cert[1]),t([n(x) for x in cert[0]])])])
    p["system and certificate"]=["tuple",[put(len(A)),put(len(A[0])),t([t([n(x) for x in r]) for r in A]),t([n(x) for x in b]),c]]
    json.dump(d,open("/tmp/o.json","w")); q=subprocess.run(["python3",R+"reference/ocaml/linux-quickstart.py",sys.argv[2],"run","/tmp/o.json"],capture_output=True,text=True); return (q.stdout or q.stderr).splitlines()[0]
print(go([[1,1],[1,-2]],[1,0],([2,1],3)),"| wrong:",go([[1,1],[1,-2]],[1,0],([2,2],3)))
print(go([[1,-3],[-2,6],[1,1]],[2,5,0],[2,1,0]),"| wrong:",go([[1,-3],[-2,6],[1,1]],[2,5,0],[1,1,0]))
print("zero denominator",go([[1,1],[1,-2]],[1,0],([0,0],0)))
