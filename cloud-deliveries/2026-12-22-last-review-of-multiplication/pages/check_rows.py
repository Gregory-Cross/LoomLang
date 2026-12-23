"""descriptor-rows.json against table E4-b of EDITION.md. The table is written out again here from the text of EDITION.md. The descriptor's
formulas are read as text and evaluated. usage: check_rows.py [--plant]"""
import json,re,sys
from pathlib import Path
D=json.loads((Path(__file__).resolve().parent.parent/"F/descriptor-rows.json").read_text(encoding="utf8"))
if "--plant" in sys.argv: D["rows"]["or.natural"]["price"][0]=D["rows"]["or.natural"]["price"][0].replace("2(m+1)","2(m+2)")
bits=lambda x:max(1,x.bit_length())
def py(t):
    t=t.replace("^","**").replace("ab","a*b"); t=re.sub(r"(\d)([A-Za-z(])",r"\1*\2",t); t=re.sub(r"\b([Kp])\(",r"\1*(",t); return t
def table(row,x,y):                      # EDITION.md, E4-b: w = a+b+R+T+gamma, and c
    a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
    if row=="mul.natural": R=a+b;T=8*p;g=2*(a*b+R);c=bits(x*y)
    elif row=="divmod.zero": R=3;T=0;g=1;c=3
    elif row=="divmod.short": R=a+4;T=8*p;g=2*R;c=a+4
    elif row=="divmod.funded":
        B=b+1;K=a-b+1;R=a+4;T=b+1+8*p;g=2*B+2*K*(3*B+1)+2*b+3;c=3+bits(x//y)+bits(x%y)
    elif row=="shl.natural": R=a+2**b-1;T=4*bits(2*(R+2));g=b+1+R;c=1 if x==0 else a+y;assert c==bits(x<<y)
    elif row=="shr.natural":
        near=b<=bits(a);L=0 if b==1 else 2**(b-1);R=max(1,a-L) if near else 1;T=4*bits(2*(a+2));g=b+R if near else 1;c=max(1,a-y);assert c==bits(x>>y)
    else:
        f={"and":x&y,"or":x|y,"xor":x^y}[row.split(".")[0]];R=min(a,b) if row[:3]=="and" else m;T=4*p;g=2*(m+1);c=bits(f)
    return a+b+R+T+g,c
def descriptor(row,x,y):
    w,c=D["rows"][row]["price"]; a,b=bits(x),bits(y)
    e=dict(a=a,b=b,m=max(a,b),p=bits(2*(a+b+2)),x=x,y=y,bits=bits,min=min,max=max)
    if row.startswith("divmod") and y: e.update(q=x//y,r=x%y)
    w=w.split(". ")[0]
    if row=="shr.natural":
        body,rest=w.split(" with ")
        assert rest=="(R,s)=(1,0) if b>bits(a), else (max(1,a-L),b), L=2^(b-1), L=0 at b=1"
        L=0 if b==1 else 2**(b-1); e["R"],e["s"]=(1,0) if b>bits(a) else (max(1,a-L),b)
    else:
        body,*defs=re.split(r", (?=[A-Z]=)",w)
        for d in reversed(defs):
            k,v=d.split("=",1); e[k]=eval(py(v),e)
    c=c.replace("x and y","x&y").replace("x or y","x|y").replace("x xor y","x^y").replace("bits(xy)","bits(x*y)")
    c=(1 if x==0 else a+y) if c=="a+y, or 1 if x=0" else eval(c if "&" in c or "|" in c or "^" in c else py(c),e)
    return eval(py(body),e),c
want={"mul":["natural","wrong-kind"],"divmod":["zero","short","funded","wrong-kind"],**{o:["natural","wrong-kind"] for o in ("shl","shr","and","or","xor")}}
bad=0
def need(t,l):
    global bad
    if not t: bad+=1; print("DIFFERENT",l)
need(D["prerequisites"]=={o:[o+"."+r for r in v] for o,v in want.items()},"prerequisites")
need(set(D["rows"])=={o+"."+r for o,v in want.items() for r in v} and len(D["rows"])==16,"rows")
steps={"divmod.zero":"paired","divmod.short":"paired"}
page=dict(mul="MUL.md",shl="SHIFT.md",shr="SHIFT.md",**dict.fromkeys(("and","or","xor"),"BITWISE.md"))
for r,v in D["rows"].items():
    wrong=r.endswith("wrong-kind")
    need(v["steps"]==("work only" if wrong else steps.get(r,"sized")),r+" steps")
    need(v["page"]==("WRONG-KIND.md" if wrong else {"divmod.zero":"DIVMOD-ZERO.md","divmod.short":"DIVMOD.md","divmod.funded":"division/DIVISION-PRICE.md"}.get(r) or page[r.split(".")[0]]),r+" page")
    if wrong: need(v["price"]==["h(x)+h(y)+1","0"] and v["when"]=="an operand is no number",r+" price")
n=0
for r in D["rows"]:
    if r.endswith("wrong-kind"): continue
    before=bad; k=0
    for x in [*range(0,40),*range(60,70),255,256,1<<20]:
        for y in [*range(0,40),63,64]:
            a,b=bits(x),bits(y)
            if r=="divmod.zero" and y or r=="divmod.short" and (not y or a>=b) or r=="divmod.funded" and (not y or a<b): continue
            k+=1
            if table(r,x,y)!=descriptor(r,x,y):
                bad+=1; print("DIFFERENT",r,x,y,table(r,x,y),descriptor(r,x,y)); break
        if bad!=before: break
    n+=k; print(r,k,"pairs",D["rows"][r]["when"])
print("pairs",n,"FAULTS",bad); sys.exit(bool(bad))
