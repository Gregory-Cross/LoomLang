import json,sys; sys.path.insert(0,"in/cloud-deliveries/2026-12-24-honest-rivals/rivals"); import loomkit as L
d=json.load(open("lean/examples/16-proth-prime/program.json")); D=d["program"]["definitions"]
print({k:v.get("parameters") for k,v in D.items()}); 
p4=json.load(open("s-goodfor/docs/start/edition-4/power-4.json")); print(list(p4["program"]["definitions"]), p4["program"]["entry"], {k:v for k,v in p4["pool"].items() if type(v) is int})
# entry taking a triple, calling pow of 16
D["go"]={"parameters":["t"],"root":"s0","sites":{"s0":["call","pow",["s1","s4","s7"]],"s1":["get","s2","s3"],"s2":["local","go.t"],"s3":["literal","z0"],"s4":["get","s5","s6"],"s5":["local","go.t"],"s6":["literal","z1"],"s7":["get","s8","s9"],"s8":["local","go.t"],"s9":["literal","z2"]}}
v=json.dumps(d["pool"]); print(v[:300])
def lab(n):
    for k,x in d["pool"].items():
        if x==n and type(x) is int: return k
    d["pool"][f"q{n}"]=n; return f"q{n}"
for s,n in (("s3",0),("s6",1),("s9",2)): D["go"]["sites"][s]=["literal",lab(n)]
d["program"]["entry"]="go"
print(L.run("loom-linux/evaluator",L.start(d,(6423337,14089501,11951133),"a4-pair")))
print(L.run("loom-linux/evaluator",p4))
b=lambda n:n.bit_length()
print(sum(4*j+4*b(2*(j+2)) for j in range(65,128)))
