import json,subprocess,os,sys
S=sys.argv[1]; EV=S+"/ev/evaluator"; K=S+"/blind/kit"
def run(d,o="ordinary"):
    b=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    q=subprocess.run([EV,d["batch"]+"/"+d["start"],o,"program-stdin",str(len(b))],input=b,capture_output=True); return b,q.returncode,q.stdout,q.stderr
def doc(start,pool,defs,sched="no-external-interruption"):
    return dict(batch="B",start=start,context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a4-pair"),export="b",program="P",schedule=sched,scope="serial-root"),pool=pool,admissions=dict(h="x"),offered=["h"],builtin_pool=[],grant=dict(W=4000,C=200),declarations=[],program=dict(entry="d",definitions=defs),selection=["d","n",1])
D1=dict(d=dict(parameters=["p"],root="n",sites=dict(n=["prim","divmod",["a","b"]],a=["local","d.p"],b=["literal","y"])))
def chain(n):
    defs={}
    names=["d"]+["f%d"%i for i in range(1,n+1)]
    for i,x in enumerate(names):
        if i<n: defs[x]=dict(parameters=["p"],root="n",sites=dict(n=["prim","add",["c","b"]],c=["call",names[i+1],["a"]],a=["local",x+".p"],b=["literal","y"]))
        else: defs[x]=dict(parameters=["p"],root="n",sites=dict(n=["local",x+".p"]))
    return defs
def own(d,sel,cause):
    e=json.loads(json.dumps(d)); e["context"]["schedule"]=dict(selection=sel,after="hold",cause=cause)
    _,c,o,_e=run(e); assert c==0,_e
    a=json.dumps(e["context"]["schedule"],ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    assert a in o; return o.replace(b'"schedule":'+a,b'"schedule":"no-external-interruption"')
A=doc("a",dict(x=13,y=3),D1); Cc=doc("c",dict(x=13,y=3),chain(3)); R=json.loads(json.dumps(A)); R["start"]="r"; R["program"]["definitions"]["d"]["sites"]["b"]=["literal","nowhere"]
for n,d in (("A",A),("C",Cc),("R",R)):
    b,c,o,e=run(d); print(n,c,len(o),o.count(b"\n"),e[:120]); open(f"{K}/document-{n}.json","wb").write(b); open(f"{K}/expected-{n}.jsonl","wb").write(o)
a=run(A)[2]; c=run(Cc)[2]; al=a.splitlines(True); 
mg=own(A,["d","n",1],"memory guard"); sg=own(Cc,["f1","c",1],"stack guard")
assert mg.startswith(b"".join(al[:3])) 
i=next(i for i,(x,y) in enumerate(zip(sg.splitlines(),c.splitlines())) if x!=y); print("stack stop at line",i+1,"of",c.count(b"\n"),"stop stream",sg.count(b"\n"))
cut=lambda k,n:b"".join(al[:k])+al[k][:n]
w=bytearray(cut(2,500)); j=bytes(w).rfind(b'"balances_before":['); j=bytes(w).rfind(b"[",0,j+20)+1; w[j]=ord("7") if w[j]!=ord("7") else ord("6")
sl=sg.splitlines(True); bad=list(sl); bad[1]=bad[1].replace(b'"commit_ordinal":2',b'"commit_ordinal":3',1); assert bad[1]!=sl[1]
runs={1:("A",cut(2,700),"no exit code: the operating system ended it (signal 11)",""),
2:("A",bytes(w),"3","no room\n"),
3:("A",b"","2",""),
4:("R",b"","2","out of memory\n"),
5:("A",mg,"3",""),
6:("C",b"".join(bad),"3",""),
7:("C",b"".join(sl[:i+1]),"0",""),
8:("A",a,"1",""),
9:("A",b"".join(mg.splitlines(True)[:3])+mg.splitlines(True)[3][:900],"no exit code: the operating system ended it (signal 9)",""),
10:("A",b"".join(al[:4]),"0","")}
rows=["| Run | Document | Exit | Standard output | Standard error |","|---|---|---|---|---|"]
for n,(d,o,x,e) in runs.items():
    open(f"{K}/run-{n}.stdout","wb").write(o); rows.append(f"| {n} | document-{d}.json | {x} | run-{n}.stdout, {len(o)} bytes | {('`'+e.strip()+'`') if e else 'empty'} |")
own_=b'"cause"'
open(K+"/RUNS.md","w").write("""# Ten runs

Each run was one start of a compiled program for the observer `ordinary`. `document-*.json` is the input, `expected-*.jsonl` the expected record that was frozen beforehand (empty if the page refuses the document). The program that ran document-C can have at most 2 calls open.

"""+"\n".join(rows)+"\n")
