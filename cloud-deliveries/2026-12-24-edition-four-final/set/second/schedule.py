"""The schedule of DIVISION-PRICE.md, taken step by step on digit cells, for all n >= 0, d > 0 with widths a >= b up to MAX.
python3 schedule.py [MAX]. Written from section 1 of each variant's page; no arithmetic on n or d but reading their digits."""
import sys, json, collections
P=__file__.rsplit("/",2)[0]+"/pages/"
MAX=int(sys.argv[1]) if len(sys.argv)>1 else 7
bits=lambda x:max(1,x.bit_length())
def digits(x,w): return [x>>i&1 for i in range(w)]                  # lowest first

class Sim:
    def __init__(s,n,d,signed,kept,wrong=None):
        s.a,s.b=bits(n),bits(d); s.n,s.d=digits(n,s.a),digits(d,s.b); s.signed,s.kept,s.wrong=signed,kept,wrong
        s.B,s.K=s.b+1,s.a-s.b+1; s.steps=s.done=0; s.reads=[]; s.cells=[]; s.q={}; s.r={}; s.values=[]; s.maxfield8=0
    def step(s,done=True): s.steps+=1; s.done+=done
    def rd(s,who,i): s.reads.append((who,i)); return (s.n if who==1 else s.d)[i]
    def signvalue(s): v=sum(x<<i for i,x in enumerate(s.buf)); return v-(1<<s.B) if s.signed and s.buf[-1] else v
    def size_or_pass(s,form):
        """(i),(ii),(iii); form: this pass forms the cells as well (draft and c1, second pass)"""
        B,b,K=s.B,s.b,s.K; s.buf=[None]*B; wq=s.wq if form else 0; wr=s.wr if form else 0; s.store=[None]*K
        for i in range(B-1,-1,-1): s.buf[i]=0 if i>=b-1 else s.rd(1,i+K); s.step()
        s.values.append(s.signvalue())
        for k in range(K-1,-1,-1):
            if s.signed:
                sub=s.buf[-1]==0; carry=1 if sub else 0; before=None
                for i in range(B):
                    came=s.rd(1,k) if i==0 else before
                    di=s.rd(2,i) if i<b else 0
                    if sub and not (s.wrong=="place b not turned" and i==b): di=1-di
                    total=came+di+carry; before=s.buf[i]; s.buf[i]=total&1; carry=total>>1; s.step()
                    s.maxfield8=max(s.maxfield8,(0 if sub else 1)*8+total*2+before)
                x=1 if s.buf[-1]==0 else 0; 
            else:
                for i in range(B-1,-1,-1): s.buf[i]=s.buf[i-1] if i else s.rd(1,k); s.step()
                rel="equal"
                for i in range(B-1,-1,-1):
                    y=s.rd(2,i) if i<b else 0; s.step()
                    if rel=="equal" and s.buf[i]!=y: rel="greater" if s.buf[i]>y else "less"
                borrow=0
                for i in range(B):
                    if rel!="less":
                        t=s.buf[i]-(s.rd(2,i) if i<b else 0)-borrow; s.buf[i]=t&1; borrow=t<0
                    s.step(rel!="less")
                x=0 if rel=="less" else 1
            if not form and not wq and (x or k==0): wq=k+1
            if form and k<wq: s.q[k]=x; s.cells.append(1)
            s.store[k]=x; s.step(); s.values.append(s.signvalue())
        if s.signed:
            s.endsign=sign=s.buf[-1]; carry=0
            for i in range(b):
                if sign and s.wrong!="not added back": t=s.buf[i]+s.rd(2,i)+carry; s.buf[i]=t&1; carry=t>>1
                x=s.buf[i]
                if not form and (x or i==0): wr=i+1
                if form and i<wr: s.r[i]=x; s.cells.append(1)
                s.step()
        else:
            for i in range(b-1,-1,-1):
                x=s.buf[i]
                if not form and not wr and (x or i==0): wr=i+1
                if form and i<wr: s.r[i]=x; s.cells.append(1)
                s.step()
        s.wq,s.wr=wq,wr
    def run(s):
        s.size_or_pass(False); s.size_steps=s.steps; s.pass_reads=list(s.reads)
        if s.kept:
            for k in range(s.K-1,-1,-1):
                if k<s.wq: s.q[k]=s.store[k]; s.cells.append(1)
                s.step()
            for i in range(s.b-1,-1,-1):
                if i<s.wr: s.r[i]=s.buf[i]; s.cells.append(1)
                s.step()
        else: s.size_or_pass(True)
        for _ in range(3): s.cells.append(1); s.step()
        return s
import re
def table_gamma(v,a,b):
    row=next(l for l in open(P+v+"/EDITION.md",encoding="utf8") if l.startswith("| `divmod.funded` | y > 0")); cell=row.split("|")[6].strip()
    e=re.sub(r"(\d)([KBb(])",r"\1*\2",cell).replace("K(","K*("); return eval(e,{"B":b+1,"K":max(1,a-b+1),"b":b,"R":a+4})
def descriptor(v,a,b): 
    r=json.load(open(P+v+"/descriptor.json"))["rows"]["divmod.funded"]; return eval(r["gamma"],{"a":a,"b":b,"R":a+4})
for v,(signed,kept) in {"draft":(0,0),"c1":(1,0),"c2":(0,1),"c12":(1,1)}.items():
    c=collections.Counter(); cache={}; f8=0; wrong=collections.Counter(); least=[]
    for n in range(2**MAX):
        for d in range(1,2**MAX):
            a,b=bits(n),bits(d)
            if a<b: continue
            s=Sim(n,d,signed,kept).run(); c["pairs"]+=1; K,B=s.K,s.B
            if (a,b) not in cache: cache[a,b]=(table_gamma(v,a,b),descriptor(v,a,b)); assert cache[a,b][0]==cache[a,b][1]
            g=cache[a,b][0]; assert s.steps==g,(v,n,d,s.steps,g)
            q=sum(x<<i for i,x in s.q.items()); r=sum(x<<i for i,x in s.r.items())
            assert (q,r)==divmod(n,d) and (s.wq,s.wr)==(bits(q),bits(r)) and sorted(s.q)==list(range(s.wq)) and sorted(s.r)==list(range(s.wr)),(v,n,d,q,r)
            assert len(s.cells)==3+s.wq+s.wr<=a+4
            if signed: assert all(-d<=x<d for x in s.values) and s.done==s.steps; c["sign 1 at the end"]+=s.endsign; assert s.endsign==1-(q&1)
            else: assert all(0<=x<d for x in s.values); assert s.steps-s.done==(1 if kept else 2)*B*(K-bin(q).count("1"))
            one=[i for w,i in s.pass_reads if w==1]; two=[i for w,i in s.pass_reads if w==2]
            assert one==list(range(a-1,-1,-1))
            if signed: assert two==list(range(b))*(K+s.endsign)
            else: assert collections.Counter(two)=={i:K+bin(q).count("1") for i in range(b)}
            assert s.reads==s.pass_reads*(1 if kept else 2)             # kept: the emission reads no operand
            f8=max(f8,s.maxfield8)
            if signed:
                for w in ("place b not turned","not added back"):
                    z=Sim(n,d,1,kept,w).run(); q=sum(x<<i for i,x in z.q.items()); r=sum(x<<i for i,x in z.r.items()); wrong[w]+=(q,r)!=divmod(n,d)
    print(v,dict(c),"widths",len(cache),"all: steps = gamma of the page and the descriptor; q, r, widths, cells, reads right.","field 8 at most",f8,"wrong readings that give a wrong answer:",dict(wrong))
