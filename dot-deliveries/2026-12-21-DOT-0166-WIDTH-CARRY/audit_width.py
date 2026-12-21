"""Read only the exported packet; independently replay integer identities and quotients."""
from collections import Counter
import itertools
import json
from pathlib import Path
import sys

def dseq(x,b):
    out=[]
    while x:
        x,y=divmod(x,b)
        out.append(y)
    return out

def audit(path):
    data=json.loads(path.read_bytes())
    b=data["limb_radix"]
    assert b==1073741824 and data["host_max"]==4611686018427387903
    traces=dict(data["concrete_width_paths"])
    assert list(itertools.product(("x,0","0,x"),("add","sub","mul"))) == list(map(tuple,data["quote_order"]))
    seen_labels=set()
    values=set()
    widths=Counter()
    totals=Counter()
    quotes=0
    max_count=0
    for label, limbs, value, top_steps, tr, w, measured, invoices in data["concrete"]:
        assert label not in seen_labels; seen_labels.add(label)
        parts=label.split("-")
        n,k=int(parts[0][1:]),int(parts[1][1:])
        assert len(limbs)==n and len(invoices)==6
        number=int("".join(format(d,"030b") for d in reversed(limbs)) or "0",2)
        assert str(number)==value
        assert w==len(format(number,"b").lstrip("0"))
        assert top_steps==k and measured==(w or 1)
        assert dseq(number,b)==limbs
        if n:
            assert tr == str(n-1)+","+str(k)
            assert limbs[-1]==(1<<(k-1) if parts[2]=="min" else (1<<k)-1)
            for i, actual in enumerate(limbs[:-1]):
                assert actual=={"zero":0,"max":b-1,"alt0":((b-1) if i%2 else 0)}[parts[3]]
            assert w==30*(n-1)+k
            assert traces[tr]["width"]==dseq(w,b)
        else:
            assert tr is None and w==0
        values.add(number)
        widths[w]+=1
        for i,(orientation,op) in enumerate(data["quote_order"]):
            a,bb= (w or 1,1) if orientation=="x,0" else (1,w or 1)
            wmax=max(a,bb)
            if op=="add":
                A,R,T,W=a+bb,wmax+1,0,wmax
            elif op=="sub":
                A,R,T,W=a+bb,a,0,wmax
            else:
                A,R,T,W=a+bb,a+bb,0,a*bb
            total=A+R+T+W
            assert invoices[i]==[f"Arithmetic.{op}",A,R,T,W,total]
            totals[op]+=total
            quotes+=1
        max_count=max(max_count,n)
    assert widths=={i:6 for i in range(1,241)}|{0:1}
    assert len(seen_labels)==1441 and len(values)==data["unique_concrete_values"]==1240
    assert len(traces)==240
    assert data["zero_width_branch"]=={
        "input_limbs":[],"width_limbs":[],"of_nonnegative_int_called":False,
        "multiply_called":False,"add_called":False,"meter_part":1}

    symbolic=data["symbolic"]
    assert len(symbolic)==450
    symlabels=set()
    splits={j:Counter() for j in ("j1","j2")}
    shared={j:Counter() for j in ("j1","j2")}
    observed_carries={group:Counter() for group in ("threshold","shared")}
    for item in symbolic:
        r=item["trace"]
        m,k=r["m"],r["k"]
        j,d=item["j"],item["offset"]
        group=item["family"]
        label=(group,j,k,d,m);assert label not in symlabels;symlabels.add(label)
        if group=="threshold":
            assert j in (1,2) and d in (-2,-1,0,1,2) and m==(b**j-k)//30+d
            group_splits=splits
            levels=[j]
        else:
            assert group=="shared" and j is None and d is None and m in (0,1,b-1,b,b+1)
            group_splits=shared
            levels=[1,2]
        seen={}
        for lev in levels:
            # Quotient comparison by exact integer division, not limb-step assertions.
            threshold=b**lev
            kind=("below" if not divmod(30*m+k,threshold)[0] else "product_cross"
                  if divmod(30*m,threshold)[0] else "addition_only")
            key=f"j{lev}"
            seen[key]=kind
            group_splits[key][kind]+=1
        assert seen==item["windows"]
        out=observed_carries[group]
        out["multiply_terminal_carry"]+=bool(r["multiply_terminal_carry"])
        out["addition_terminal_carry"]+=bool(r["add_terminal_carry"])
        out["no_terminal_carry"]+=not(r["multiply_terminal_carry"] or r["add_terminal_carry"])
        out["multiply_any_digit_carry"]+=any(s[-1] for s in r["multiply_steps"])
        out["addition_any_digit_carry"]+=any(s[-1] for s in r["add_steps"])
    assert splits==data["threshold_partitions"]
    assert shared==data["shared_control_window_partitions"]
    assert observed_carries==data["symbolic_carry_counts"]

    for r in [*traces.values(),*(item["trace"] for item in symbolic)]:
        m,k=r["m"],r["k"]
        for input_key,x in (("of_nonnegative_int_m",m),("of_nonnegative_int_k",k)):
            ds,conv=r[input_key]
            assert ds==dseq(x,b)
            assert len(ds)==len(conv)
            for i,(remaining,digit,after) in enumerate(conv):
                assert remaining==x//(b**i) and (after,digit)==divmod(remaining,b)
        ml=dseq(m,b)
        pr=dseq(30*m,b)
        width=dseq(30*m+k,b)
        assert pr==r["product"] and width==r["width"]
        mul_steps=r["multiply_steps"]
        assert len(mul_steps)==len(ml)
        for i,(z,d,cin,part,lo,cout) in enumerate(mul_steps):
            assert z==i and d==ml[i]
            assert cin==((m%(b**i))*30)//(b**i)
            assert cout==((m%(b**(i+1)))*30)//(b**(i+1))
            assert part==d*30+cin and lo==pr[i] and (cout,lo)==divmod(part,b)
        assert r["multiply_terminal_carry"] == (30*m)//(b**len(ml))
        addlen=max(len(pr),1)
        assert len(r["add_steps"])==addlen
        for i,(z,ad,bd,cin,part,lo,cout) in enumerate(r["add_steps"]):
            low=b**i
            assert z==i and ad==(30*m//low)%b and bd==(k//low)%b
            assert cin==((30*m)%low+k%low)//low
            assert part==ad+bd+cin and (cout,lo)==divmod(part,b)
            assert lo==width[i]
        assert r["add_terminal_carry"] == (30*m+k)//(b**addlen)
        max_count=max(max_count,len(ml)+1,addlen+1)
    assert max_count==data["max_modeled_digits"]==8

    guards=data["zero_width_guards"]
    assert {(op,a,bb) for op,a,bb,error in guards} == {
        (op,a,bb) for op,(a,bb) in itertools.product(("add","sub","mul"),((0,1),(1,0),(0,0)))}
    assert all(x[3]=={"invalid_argument":"Meter.natural_bits requires positive measured widths"} for x in guards)
    assert quotes+len(guards)==data["quote_label_count"]==8655
    assert not data["first_differences"]["baseline"]
    changes={c["mutation"]:(c["expected"],c["changed"]) for c in data["first_differences"]["targeted_mutations"]}
    assert set(changes)=={"top_only","use_length","promote_zero_early","drop_multiply_carry","drop_add_carry",
                         "missing_meter_minimum","clamp_measured_zero","compensate_invoice","swap_widths"}
    assert changes["drop_multiply_carry"]==(b+27,27)
    assert changes["drop_add_carry"]==(b,0)
    assert changes["top_only"]==(31,1)
    assert changes["use_length"]==(1,31)
    assert changes["promote_zero_early"]==(0,1)
    assert changes["compensate_invoice"]==(["Arithmetic.add",2,2,0,1,5],["Arithmetic.add",2,1,0,2,5])
    assert changes["swap_widths"]==(["Arithmetic.sub",3,2,0,2,7],["Arithmetic.sub",3,1,0,2,6])
    assert all(a!=bb for a,bb in changes.values())
    print(f"PASS: {len(seen_labels)} concrete rows; {len(symlabels)} symbolic rows; "
          f"{quotes+len(guards)} quotation labels; {len(changes)} distinct planted witnesses.")
    print(f"Independent invoice sums by arithmetic operation: {dict(totals)}")


if __name__=="__main__":
    audit(Path(sys.argv[1]))
