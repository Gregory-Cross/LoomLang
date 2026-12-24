"""long_starts.py FOLDER [ROUNDS] : the two long starts of edition 4. One divides in each round (a linear congruence, with a rule that binds three variables), one never divides."""
import json,sys
from pathlib import Path
L=lambda v:["literal",v]; P=lambda v:["local",v]
def start(name,pool,defs,n,W,C):
    return dict(batch="long4",start=name,context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a4-pair"),export="b",program="P",schedule="no-external-interruption",scope="serial-root"),
        pool=dict(pool,n=n),admissions=dict(h="n"),offered=["h"],builtin_pool=[],grant=dict(W=W,C=C),declarations=[],program=dict(entry="d",definitions=defs),selection=["d","r",1])
def main(folder,rounds):
    W,C=10**12,10**10
    entry=dict(parameters=["p"],root="r",sites=dict(r=["call","go",["k","x","s"]],k=P("d.p"),x=L("seed"),s=L("seed")))
    test=dict(t=["case_of","c","order",[[1,"e"]],"m"],c=["prim","compare",["k1","z"]],k1=P("go.k"),z=L("zero"),e=P("go.s"))
    down=dict(kd=["prim","sub",["k2","one"]],k2=P("go.k"),one=L("one"))
    G=lambda v:P("go.r0."+v)
    divide=dict(d=entry,go=dict(parameters=["k","x","s"],rules=[dict(patterns=[["var","kk"],["var","xx"],["var","ss"]],body="t")],
        sites=dict(t=["case_of","c","order",[[1,"e"]],"m"],c=["prim","compare",["k1","z"]],k1=G("kk"),z=L("zero"),e=G("ss"),kd=["prim","sub",["k2","one"]],k2=G("kk"),one=L("one"),
            m=["let","q","j"],q=["prim","divmod",["a","mod"]],mod=L("mod"),a=["prim","add",["xa","c0"]],c0=L("c"),xa=["prim","mul",["x2","mu"]],x2=G("xx"),mu=L("mul"),
            j=["call","go",["kd","g1","y"]],g1=["get","q1","i1"],q1=P("go.m"),i1=L("one"),y=["prim","xor",["s3","g0"]],s3=G("ss"),g0=["get","q0","i0"],q0=P("go.m"),i0=L("zero"))))
    pool=dict(zero=0,one=1,seed=20261223,mod=2**61-1,mul=6364136223846793005,c=1442695040888963407)
    shift=dict(d=entry,go=dict(parameters=["k","x","s"],root="t",sites=dict(test,**down,m=["let","u","m2"],
        u=["prim","and",["w","mask"]],mask=L("mask"),w=["prim","xor",["x3","l"]],x3=P("go.x"),l=["prim","shl",["x4","five"]],x4=P("go.x"),five=L("five"),
        m2=["call","go",["kd","v","s4"]],v=["prim","xor",["u1","rr"]],u1=P("go.m"),rr=["prim","shr",["u2","seven"]],u2=P("go.m"),seven=L("seven"),
        s4=["prim","or",["s5","pr"]],s5=P("go.s"),pr=["prim","mul",["u3","one2"]],u3=P("go.m"),one2=L("three"))))
    pool2=dict(zero=0,one=1,seed=20261223,mask=2**64-1,five=5,seven=7,three=3)
    for name,p,d in (("divides",pool,divide),("never-divides",pool2,shift)):
        (Path(folder)/(name+".json")).write_bytes((json.dumps(start(name,p,d,rounds,W,C),separators=(",",":"))+"\n").encode())
main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2000)
