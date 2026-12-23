"""Bounded ordinary arithmetic reference-action model. Never runs Loom or native code."""
from pathlib import Path
import json, hashlib
from fractions import Fraction
from itertools import product
from collections import Counter

P=Path(__file__).resolve().parent
CAP=60_000_000
counted=0

def beta(n):
    assert n>=0
    return max(1,n.bit_length())

def prices(a,b):
    B=b+1;K=max(1,a-b+1);L=min(a,b);R=3+K+L;p=beta(2*(a+b+2));alpha=a+b
    if a<b:
        T=8*p
        old=new=alpha+R+T+2*R
        return dict(a=a,b=b,B=B,K=K,L=L,R=R,p=p,T=T,alpha=alpha,old_w=old,new_w=new,
                    old_gamma=2*R,new_gamma=2*R,arm="short")
    T=B+8*p
    old_gamma=8*a*B+2*R
    new_gamma=2*B+2*K*(3*B+1)+2*L+3
    old=alpha+R+T+old_gamma;new=alpha+R+T+new_gamma
    return dict(a=a,b=b,B=B,K=K,L=L,R=R,p=p,T=T,alpha=alpha,old_w=old,new_w=new,
                old_gamma=old_gamma,new_gamma=new_gamma,arm="funded")

def reserve(n):
    global counted
    counted += n
    if counted>CAP:
        raise RuntimeError("CAP REACHED: no pass claim")

def pass_model(n,d,a,b,emit):
    """Count reference slots and executed bits, not Python instructions or host time."""
    B=b+1;K=a-b+1
    # Direct load b-1 high-order dividend digits into low positions, padded to B.
    s=[]
    slots=actual=0
    for i in range(B):
        s.append((n>>(K+i))&1 if i<b-1 else 0)
        slots+=1;actual+=1
    assert sum(x<<i for i,x in enumerate(s))<d
    # Read divisor bit i via the stipulated accessor, not a second buffer.
    qw=0;q=0;yes=0
    for j in reversed(range(K)):
        for i in reversed(range(1,B)):
            s[i]=s[i-1]
            slots+=1;actual+=1
        s[0]=(n>>j)&1;slots+=1;actual+=1
        cmp=0
        for i in reversed(range(B)):
            if cmp==0 and s[i]!=((d>>i)&1):
                cmp=1 if s[i]>((d>>i)&1) else -1
            slots+=1;actual+=1
        choose=cmp>=0
        if choose:
            borrow=0
            for i in range(B):
                delta=s[i]-((d>>i)&1)-borrow
                s[i]=delta&1
                borrow=int(delta<0)
                slots+=1;actual+=1
            assert borrow==0
            yes+=1
        else:
            slots+=B
        if choose and qw==0:
            qw=j+1
        if emit and choose:
            q|=1<<j
        slots+=1;actual+=1
    assert s[-1]==0
    rw=0;r=0
    for i in reversed(range(b)):
        if s[i] and rw==0:
            rw=i+1
        if emit and s[i]:
            r|=1<<i
        slots+=1;actual+=1
    if emit:
        # Tuple header and ordered slot actions. Zero widths are handled in the
        # last quotient/remainder visit, not a hidden extra loop.
        for _ in range(3):
            slots+=1;actual+=1
    reserve(slots)
    assert slots==B+K*(3*B+1)+b+(3 if emit else 0)
    assert actual==slots-B*(K-yes)
    return (q,r) if emit else None,max(1,qw),max(1,rw),slots,actual,yes

def ordinary(n,d):
    a=beta(n);b=beta(d)
    row=prices(a,b)
    if a<b:
        # One digit emitted for q=0, a for r=n, plus tuple header/slots.
        q,r=0,n;c=a+4
        slots=actual=c
        reserve(slots)
        yes=0
        assert c==3+beta(q)+beta(r)
    else:
        _,qw,rw,s1,a1,y1=pass_model(n,d,a,b,False)
        pair,qw2,rw2,s2,a2,y2=pass_model(n,d,a,b,True)
        q,r=pair
        c=3+qw+rw
        slots=s1+s2;actual=a1+a2;yes=y1
        assert (qw,rw)==(qw2,rw2)==(beta(q),beta(r))
        assert y1==y2==q.bit_count()
        assert slots==row["new_gamma"] and actual==slots-2*row["B"]*(row["K"]-yes)
        assert row["new_w"]<=row["old_w"] and row["new_gamma"]<=row["old_gamma"]
    assert (q,r)==divmod(n,d) and n==q*d+r and 0<=r<d and 5<=c<=row["R"]
    assert slots<=row["new_gamma"]
    if a<b or b==1: assert c==a+4
    return dict(row,n=n,d=d,q=q,r=r,c=c,slots=slots,executed=actual,subtractions=yes)

def endpoints(a,positive=False):
    lo=1 if a==1 and positive else 0 if a==1 else 1<<(a-1)
    hi=(1<<a)-1
    return sorted({lo,min(lo+1,hi),hi})

def zero_row(n):
    return dict(n=n,d=0,q=0,r=n,a=beta(n),b=1,c=3,old_w=beta(n)+5,new_w=beta(n)+5,arm="zero")

def decision(row,W,C,variant):
    w=row[variant+"_w"]
    c=row["c"]
    arm=row["arm"]
    if W<w:
        if arm in ("zero","short") or row["b"]==1:
            low=high=c
        else:
            low,high=5,row["R"]
        D=[max(0,low-C),max(0,high-C)]
        return dict(grant=[W,C],end="work",debit=[0,0],remaining=[W,C],phase="WorkCheck" if arm=="funded" else "PairCheck",size_pass=False,requested_w=w,demand=[low,high],deficit_w=w-W,deficit_c=D,construction_status="sufficient" if D[1]==0 else "short" if D[0]>0 else "undetermined",payload_read=False,symbolic_binding="max(0,3+bits(q)+bits(r)-C)" if arm=="funded" else None)
    measured=arm=="funded"
    if C<c:
        return dict(grant=[W,C],end="construction",debit=[0,0],remaining=[W,C],phase="ConstructionCheck" if measured else "PairCheck",size_pass=measured,requested_w=w,demand=[c,c],deficit_w=0,deficit_c=[c-C,c-C],payload_read=measured)
    return dict(grant=[W,C],end="return",result=[row["q"],row["r"]],debit=[w,c],remaining=[W-w,C-c],phase="Commit",size_pass=measured,requested_w=w,demand=[c,c],payload_read=arm!="zero")

def main():
    inp=json.loads((P/"INPUT_BINDINGS.json").read_text())
    root=P.parent/"inputs"
    for x in inp["files"]:
        actual=hashlib.sha256((root/x["path"]).read_bytes()).hexdigest()
        assert actual==x["sha256"]
        print("input",x["path"],actual)
    width_records=[]
    endpoint_count=0;maximums=[Fraction(0),Fraction(0)];maxloc=[None,None];arms=Counter()
    for a in range(1,65):
        for b in range(1,65):
            rows=[ordinary(n,d) for n,d in product(endpoints(a),endpoints(b,True))]
            assert all((x["a"],x["b"])==(a,b) for x in rows)
            endpoint_count+=len(rows);arms[rows[0]["arm"]]+=len(rows)
            rr=rows[0]
            for x in rows:
                if x["arm"]=="funded":
                    for i,den in enumerate((x["slots"],x["executed"])):
                        f=Fraction(x["new_w"],den)
                        if f>maximums[i]:
                            maximums[i]=f;maxloc[i]=[a,b,x["n"],x["d"]]
            witness=max(rows,key=lambda r:r["subtractions"])
            if a>=b: assert witness["subtractions"]==rr["K"]
            else: assert witness["subtractions"]==0
            width_records.append(dict(a=a,b=b,arm=rr["arm"],tests=len(rows),old_w=rr["old_w"],new_w=rr["new_w"],max_executed=max(x["executed"] for x in rows),max_reserved=max(x["slots"] for x in rows),max_subtractions=witness["subtractions"],witness=[witness["n"],witness["d"]]))
    assert maximums==[Fraction(64,23),Fraction(64,19)]
    # Every small natural pair, independently of the width panel.
    small=0
    for n,d in product(range(64),range(1,64)):
        ordinary(n,d)
        small+=1
    zeros=0
    for a in range(1,65):
        for n in endpoints(a):
            z=zero_row(n);assert z["a"]==a and z["q"]==0 and z["r"]==n and z["c"]==3
            zeros+=1
    phases=[]
    for k,(n,d) in enumerate([(0,0),(5,0),(0,1),(1,1),(0,2),(5,7),(7,5),(15,4),(31,2),(32,31)],1):
        row=zero_row(n) if d==0 else ordinary(n,d)
        for j,(label,w_delta,c_delta) in enumerate((("work",-1,-row["c"]),("construction",0,-1),("return",0,0)),1):
            obs=dict(case=f"E{k:02d}-{j}",n=n,d=d,arm=row["arm"],exact_c=row["c"],old_w=row["old_w"],new_w=row["new_w"])
            for variant in ("old","new"):
                W=row[variant+"_w"]+w_delta;C=row["c"]+c_delta
                de=decision(row,W,C,variant);assert de["end"]==label
                if label!="return": assert de["debit"]==[0,0] and de["grant"]==de["remaining"]
                if label=="work": assert not de["payload_read"] and not de["size_pass"]
                else:
                    assert de["size_pass"]==(row["arm"]=="funded")
                obs[variant]=de
            phases.append(obs)
    examples=[prices(a,b) for a,b in [(100,100),(100,99),(100,50),(100,1),(1000,999)]]
    (P/"WIDTH-CHECKS.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in width_records))
    (P/"CASE-REPLACEMENTS.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in phases))
    summary=dict(width_pairs=len(width_records),endpoint_pairs=endpoint_count,arms=arms,small_pairs=small,zero_controls=zeros,phase_cases=len(phases),counted_reserved_actions=counted,cap=CAP,max_funded_ratio=[str(x) for x in maximums],ratio_locations=maxloc,examples=examples)
    (P/"RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    print("PASS arithmetic, widths, counted sweeps, endpoint maxima, refusal/commit controls; NOT RUN actual Loom/physical/native.")

if __name__=="__main__":
    main()
