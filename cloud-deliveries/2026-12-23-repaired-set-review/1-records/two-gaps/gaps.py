"""gaps.py EVALUATOR-FOLDER SET-FOLDER WORK : plants two breaches of the decided rule for names, each for one kind of place, and asks the whole set and two new documents."""
import json,os,shutil,subprocess,sys
from pathlib import Path
src,tests,work=(Path(x).resolve() for x in sys.argv[1:4]); here=Path(__file__).resolve().parent
keep='(let f0 = fresh in let r0 = ref None in let h,r = Index.intern index %s ~fresh:(fun () -> let r = f0 () in r0 := Some r; r) in if h && (match r with %s) then true,r else if h then false,f0 () else false,r)'
F={"order-case-takes-a-document-value's-name":("let hit,result = if mixed then false,fresh () else","let hit,result = if mixed then %s else"%(keep%("(key,slots)","Pool _ -> true | _ -> false"))),
   "none-takes-the-builtin-name":("if mixed then false,fresh_name () else Index.intern index key","if mixed then (let fresh = fresh_name in %s) else Index.intern index key"%(keep%("key","Builtin_none -> true | _ -> false"))),
   "control-none-of-the-document-takes-its-name":("if mixed then false,fresh_name () else Index.intern index key","if mixed then (let fresh = fresh_name in %s) else Index.intern index key"%(keep%("key","Pool _ -> true | _ -> false")))}
M="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
base=dict(context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a3b-pair"),export="b",program="P",schedule="no-external-interruption",scope="serial-root"))
def doc(name,pool,sites,root,sel): return dict(batch="freeze",start=name,**base,pool=pool,admissions=dict(h="n"),offered=["h"],grant=dict(W=999,C=99),declarations=[],program=dict(entry="d",definitions=dict(d=dict(parameters=["p"],sites=sites,root=root))),selection=["d",sel,1],builtin_pool=[])
D={"an-order-of-compare-shares-no-name-with-a-literal":doc("order",dict(n=1,e=["tuple",[]],q=["case","order",3,1,"e"]),dict(x=["tuple",["l","c"]],l=["literal","q"],c=["prim","compare",["a","b"]],a=["local","d.p"],b=["local","d.p"]),"x","c"),
   "a-formed-none-shares-no-name-with-the-builtin":doc("none",dict(n=1),dict(x=["case","option",0,"e"],e=["tuple",[]]),"x","x")}
def ask(ref,raw,o):
    d=json.loads(raw); p=subprocess.run([ref,d["batch"]+"/"+d["start"],o,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=20); return p.returncode,p.stdout,p.stderr
raws={n:json.dumps(d,separators=(",",":")).encode() for n,d in D.items()}
for n,r in raws.items(): (work/"documents").mkdir(parents=True,exist_ok=True); (work/"documents"/(n+".json")).write_bytes(r+b"\n")
for n,r in raws.items():
    c,o,e=ask(src/"ref",r,"ordinary"); print(n,"exit",c,e.decode()[:200]); 
    for l in o.decode().splitlines():
        for f in json.loads(l).get("fragments",[]):
            if f["phase"]=="Stage" : print("   ",json.loads(l)["site"],f.get("reference"))
for n,(a,b) in F.items():
    w=work/"build"; shutil.rmtree(w,ignore_errors=True); shutil.copytree(src,w); t=(w/"program.ml").read_text(); assert t.count(a)==1,(n,t.count(a)); (w/"program.ml").write_text(t.replace(a,b))
    for m in M[M.index("program"):]:
        subprocess.run(["ocamlopt","-linscan","-open","Compat","-w","-a","-c",m+".ml"],cwd=w,check=True)
    subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in M]],cwd=w,check=True)
    p=subprocess.run([sys.executable,"-B",tests/"run.py","evaluator",w/"ref","-","decided"],capture_output=True,text=True)
    print(n,"| whole set: exit",p.returncode,[l.split()[1].strip(",") for l in p.stdout.splitlines() if l.startswith("FAILED ")][:6],"| new documents:",[k for k,r in raws.items() if ask(w/"ref",r,"ordinary")!=ask(src/"ref",r,"ordinary")])
