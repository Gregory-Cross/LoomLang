"""New supplementary desk controls of the model, not repository execution."""
from model import *
# Expectation derived by hand using the listed page invoices, before running.
p="a2-pair"
controls=[
("unused",let("z",local("x"),literal(1)),(3,0),["entry","local","literal"],(0,0),1,None),
("unused-cut",let("z",local("x"),literal(1)),(1,0),["entry","local"],(0,0),None,"work"),
("repeat",let("z",local("x"),("tuple",None,local("z"),local("z"))),(13,3),
 ["entry","local","local","local","tuple"],(0,0),(7,7),None),
("repeat-cut",let("z",local("x"),("tuple",None,local("z"),local("z"))),(4,3),
 ["entry","local","local","local","tuple"],(0,3),None,"work"),
("arrival-cut",("tuple",None,literal(1),literal(2)),(2,0),["entry","literal","literal"],(0,0),None,"work"),
("get",("get",None,("tuple",None,literal(7)),literal(0)),(12,2),
 ["entry","literal","tuple","literal","get"],(1,0),7,None),
("length",("length",None,("tuple",None)),(4,2),["entry","tuple","length"],(0,0),0,None),
("wrong-kind",("get",None,literal(7),literal(0)),(8,0),["entry","literal","literal","get"],(0,0),NONE,None),
("forward",call("g",[local("x")]),(14,3),["entry","local","call","local","local","call","local","local","local","tuple"],
 (None,None),None,"work"),
]
# The forwarding case's exact budget deliberately reaches f's tuple quote. Eight
# earlier unit-price events? Entry, top local, call g, g's two locals, call f,
# f init, f body locals twice => nine paid, W=5 left, tuple quote=9. Cut.
controls[-1]=(*controls[-1][:4],(5,3),None,"work")
for label,expr,grant,kinds,remaining,value,cut in controls:
    out=direct(program(expr,p),p,grant)
    assert [r["op"] for r in out["trace"]]==kinds,(label,out)
    assert out["final"]==remaining,(label,out)
    assert out["ordinary"].get("value")==value,(label,out)
    assert out["ordinary"].get("stop")==cut,(label,out)
    assert out==plan_eval(program(expr,p),p,grant)
    print(label,kinds,remaining,value,cut)
print("all 9 hand-derived controls matched")
