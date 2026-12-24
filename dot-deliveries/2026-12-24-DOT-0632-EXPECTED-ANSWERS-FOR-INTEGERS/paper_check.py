"""Check paper arithmetic slices from the frozen old natural and candidate tables."""
from model import calculate, WIDTH as B

def old(op,x,y=None):
    a=B(x); b=B(y) if y is not None else 0
    m=max(a,b); s=a+b; p=B(2*(s+2))
    if op=="add": return s+3*(m+1)+4*p,B(x+y)
    if op=="sub": return s+a+4*p+2*(m+1),B(max(0,x-y))
    if op=="compare": return s+4+4*p+(2*m if a==b else 0),2
    if op=="mul": return s+s+(s+8*p)+a*b+2*s,B(x*y)
    if op=="div": 
        q,r=divmod(x,y); R=a+4; K=max(1,a-b+1); U=b+1
        return s+R+(U+K+8*p)+(U+K*(U+1)+b+R),3+B(q)+B(r)
    if op=="case": return a+2,2
    raise ValueError(op)

def new(op,x,y=None):
    args=[("N" if op=="int" else "I",x)]
    if y is not None: args.append(("I",y))
    _,w,c,_=calculate(op,args,"A",None)
    return w,c

def sum_pairs(xs): return tuple(map(sum,zip(*xs)))

def check(label, pairs, expected):
    got=sum_pairs(pairs)
    print(label, pairs, "total",got)
    assert got==expected,(label,got,expected)

a=2**63+2;b=a-1;z=a+1;P=a*a;Q=b*z
assert P-Q==1
check("GCD moved",[old("mul",a,a),old("mul",b,z),old("add",Q,1),old("compare",P,P)],(10716,383))
check("GCD signed",[new("imul",a,a),new("imul",b,-z),new("iadd",P,-Q),new("icmp",1,1)],(10650,260))
check("GCD conversions",[new("int",a),new("int",b),new("int",1)],(481,132))
check("GCD divide and compare old",[old("div",a,1),old("compare",0,0)],(550,70))
check("GCD divide and compare new",[new("idiv",a,1),new("icmp",0,0)],(1216,72))
check("double old",[old("add",3,3),old("compare",6,6)],(65,5))
check("double new",[new("iadd",3,3),new("icmp",6,6)],(101,6))
check("difference old",[old("compare",5,3),old("sub",5,3)],(57,4))
check("difference new",[new("isub",5,3)],(68,3))
check("shortest old",[old("add",0,3),old("add",3,0),old("add",0,2),old("add",2,1),old("compare",3,3)],(140,10))
check("shortest new",[new("iadd",-3,2),new("icmp",-1,-1)],(89,4))
check("Pell old",[old("mul",3,3),old("mul",2,2),old("mul",2,4),old("add",8,1),old("compare",9,9)],(251,17))
check("Pell new",[new("imul",3,3),new("imul",2,2),new("imul",2,4),new("isub",9,8),new("icmp",1,1)],(319,18))
check("polynomial old",[old("compare",3,3),old("sub",3,3),old("case",0)],(59,5))
check("polynomial new",[new("iadd",3,-4)],(68,2))
check("coerce 1",[new("int",2),new("iadd",2,-3)],(90,5))
check("coerce 2 old",[old("sub",2,5)],(31,1))
check("coerce 2 new",[new("int",2),new("int",5),new("isub",2,5)],(127,10))
check("coerce 3",[new("iadd",-2,1),new("nat",-1)],(64,2))
print("20/20 paper totals matched")
