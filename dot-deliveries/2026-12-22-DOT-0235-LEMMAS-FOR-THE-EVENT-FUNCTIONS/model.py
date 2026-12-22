"""Independent finite, normalized E2 desk checks; no runtime, no C memory model."""
from collections import Counter
import hashlib
import json
import random
import platform

SEED = 23520261222
STATES = 20000
OPS = ("entry","literal","local","call","tuple","get","length","add","sub")
NONE = "option.0(empty)"
MASK = (1 << 32) - 1

def h(x):
    return max(1, x.bit_length()) if isinstance(x, int) else 1

def natural(x):
    return isinstance(x, int)

def source_key(x, name_of):
    if natural(x):
        return ("natural",x)
    if x == NONE:
        return ("case","option",0,name_of[()])
    return ("tuple",tuple(name_of[y] for y in x))

def size_scan(x,y,add,a,b):
    """Logical bit recurrence from N 54-74, recording bits only after work."""
    m=max(a,b)
    carry=0
    width=1
    reads=[]
    for i in range(m):
        av=(x >> i) & 1 if i<a else 0
        bv=(y >> i) & 1 if i<b else 0
        if i<a:
            reads.append((1,i,av))
        if i<b:
            reads.append((2,i,bv))
        if av^bv^carry:
            width=i+1
        carry=(av+bv+carry)>>1 if add else int(av<bv+carry)
    return ((m+carry) if add else (1 if carry else width)), tuple(reads)

def source_fill(x,y,add,width):
    """Only the healthy mathematical operation, in radix 2^32."""
    # These ordinary inputs fit comfortably. No pointer or allocator state.
    n=(width-1)//32+1
    data=[]
    carry=0
    if not add and x <= y:
        return 0
    for i in range(n):
        a=(x>>(32*i))&MASK
        b=(y>>(32*i))&MASK
        if add:
            v=a+b+carry
            carry=v>>32
        else:
            v=a-b-carry
            carry=int(v<0)
        data.append(v&MASK)
    # Higher subtraction digits outside measured width need not be materialized.
    z=sum(v<<(32*i) for i,v in enumerate(data))
    assert h(z)==width
    return z

def model_a(state,grant):
    op, args, table, prefix, visit, activation, formed, chosen = state
    W,C=grant
    name_of={v:n for v,n in table}
    index={source_key(v,name_of):n for v,n in table}
    arithmetic=op in ("add","sub") and all(map(natural,args))
    form=False
    paired=False
    phase=["Quote"]
    reads=()
    access=()
    result=None
    hit=None
    route=op
    wc=None
    dc=None
    if arithmetic:
        x,y=args
        a,b=h(x),h(y)
        m=max(a,b)
        p=0
        u=2*(a+b+2)
        while u:
            p+=1
            u >>= 1
        R=m+1 if op=="add" else a
        w=a+b+R+2*(m+1)+4*p
        phase.append("WorkCheck")
        if W<w:
            if op=="add":
                lo=m+1 if a==b and a>1 else m
                hi=m+1
            elif a>b and a-b>1:
                lo,hi=a-1,a
            else:
                lo=1
                hi=(a-1 if a==b and a>1 else a if a>b else 1)
            wc=(lo,hi)
            dc=(max(0,lo-C), max(0,hi-C))
            stop="work"
            c=None
        else:
            c,reads=size_scan(x,y,op=="add",a,b)
            wc=(c,c)
            dc=(max(0,c-C),)*2
            phase+=["WorkHold","SizePass"]
            if C<c:
                phase+=["ConstructionCheck","Release"]
                stop="construction"
            else:
                phase+=["FullHold"]
                result=source_fill(x,y,op=="add",c)
                form=True
                stop=None
    else:
        if op in ("entry","literal","local","call"):
            w,c=1,0
            result=args[0] if op!="call" else None
        elif op=="tuple":
            w,c=sum(map(h,args))+len(args)+1,len(args)+1
            paired=True
            result=tuple(args)
            form=True
        elif op=="get":
            t,i=args
            w,c=h(t)+h(i)+1,0
            route="wrong-kind" if not isinstance(t,tuple) or not natural(i) else "get-position"
        elif op=="length":
            t=args[0]
            if isinstance(t,tuple):
                route="length-tuple"
                result=len(t)
                c=h(result)
                w=c+1
                form=paired=True
            else:
                route="wrong-kind"
                w,c=h(t)+1,0
                result=NONE
        else:
            route="wrong-kind"
            w,c=h(args[0])+h(args[1])+1,0
            result=NONE
        wc=(c,c)
        dc=(max(0,c-C),)*2
        phase.append("PairCheck" if paired else "WorkCheck")
        if W<w:
            stop="work"
        elif C<c:
            stop="construction"
        else:
            stop=None
            phase.append("OneHold")
            if op=="get":
                if route=="wrong-kind":
                    result=NONE
                else:
                    t,i=args
                    read=bool(t) and h(i)<=h(len(t))
                    phase.append("PositionCheck")
                    if read:
                        access=(("index",i),)
                    if read and i<len(t):
                        route="in-range"
                        result=t[i]
                        access+=(("slot",i),)
                    else:
                        route="out-of-range"
                        result=NONE
        if op=="get" and route=="get-position" and stop:
            route="position-unreached"
    debit=(0,0)
    name=None
    bindings=()
    new_table=table
    if stop is None:
        phase+=["Stage","Commit"]
        debit=(w,c)
        prefix+=1
        if op in ("entry","call"):
            activation+=1
            bindings=tuple(name_of[v] for v in args)
        if op!="call":
            if form:
                k=source_key(result,name_of)
                hit=k in index
                if hit:
                    name=index[k]
                else:
                    formed+=1
                    name=f"F{formed}"
                    new_table=table+((result,name),)
            else:
                name=name_of[result]
    remaining=(W-debit[0],C-debit[1])
    sample=(debit,remaining) if chosen and stop is None else None
    return dict(op=op,route=route,work=w,width_domain=wc,deficit_domain=dc,
                deficit_w=max(0,w-W),phases=tuple(phase),digit_reads=reads,
                accesses=access,stop=stop,debit=debit,remaining=remaining,
                name=name,bindings=bindings,hit=hit,prefix=prefix,visit=visit+1,
                activation=activation,formed=formed,table=new_table,sample=sample)

def interval_from_extremes(a,b,add):
    amin=0 if a==1 else 2**(a-1)
    bmin=0 if b==1 else 2**(b-1)
    amax=2**a-1
    bmax=2**b-1
    if add:
        first,last=amin+bmin,amax+bmax
    else:
        first,last=max(0,amin-bmax),max(0,amax-bmin)
    return (max(1,len(bin(first))-2),max(1,len(bin(last))-2))

def model_b(state,grant):
    op,args,table,prefix,visit,activation,formed,chosen=state
    W,C=grant
    def bits(v):
        return len(format(v,"b")) if isinstance(v,int) else 1
    entries=dict(table)
    fresh_form=op=="tuple" or op=="length" and isinstance(args[0],tuple) or op in ("add","sub") and all(isinstance(z,int) for z in args)
    is_math=op in ("add","sub") and all(isinstance(z,int) for z in args)
    route=op
    selected=None
    accesses=()
    digits=()
    if op in ("entry","literal","local","call"):
        work,construction=1,0
        if op!="call":
            selected=args[0]
    elif op=="tuple":
        construction=len(args)+1
        work=construction+sum(bits(e) for e in args)
        selected=args
    elif op=="get":
        work=1+sum(bits(e) for e in args)
        construction=0
        if not isinstance(args[0],tuple) or not isinstance(args[1],int):
            route="wrong-kind"
            selected=NONE
        elif not W>=work:
            route="position-unreached"
        else:
            t,i=args
            # Header sufficiency is a separate predicate from mathematical membership.
            if len(t)>0 and i < 2**bits(len(t)):
                accesses=(("index",i),)
            if i<len(t):
                selected=t[i]
                route="in-range"
                accesses+=(("slot",i),)
            else:
                selected=NONE
                route="out-of-range"
    elif op=="length":
        t=args[0]
        if isinstance(t,tuple):
            route="length-tuple"
            selected=len(t)
            construction=bits(selected)
            work=construction+1
        else:
            route="wrong-kind"
            work,construction=1+bits(t),0
            selected=NONE
    elif is_math:
        left,right=args
        a,b=bits(left),bits(right)
        common=a+b+2*(max(a,b)+1)+4*bits(2*(a+b+2))
        work=common+(max(a,b)+1 if op=="add" else a)
        if W<work:
            construction=None
        else:
            selected=left+right if op=="add" else max(left-right,0)
            construction=bits(selected)
            ldigits=format(left,"b")[::-1]
            rdigits=format(right,"b")[::-1]
            digits=tuple((pos,i,int(s[i])) for i in range(max(a,b)) for pos,s in enumerate((ldigits,rdigits),1) if i<len(s))
    else:
        work,construction=1+sum(bits(v) for v in args),0
        route="wrong-kind"
        selected=NONE
    width_domain=interval_from_extremes(bits(args[0]),bits(args[1]),op=="add") if construction is None else (construction,construction)
    deficit_domain=tuple(max(0,v-C) for v in width_domain)
    enough_work=W>=work
    enough_c=construction is not None and C>=construction
    stop=None if enough_work and enough_c else "construction" if enough_work else "work"
    paired=op=="tuple" or route=="length-tuple"
    if not enough_work:
        phases=("Quote","PairCheck" if paired else "WorkCheck")
    elif not enough_c:
        phases=("Quote","WorkCheck","WorkHold","SizePass","ConstructionCheck","Release") if is_math else ("Quote","PairCheck")
    elif is_math:
        phases=("Quote","WorkCheck","WorkHold","SizePass","FullHold","Stage","Commit")
    else:
        phases=("Quote","PairCheck" if paired else "WorkCheck","OneHold")
        if op=="get" and route!="wrong-kind":
            phases+=("PositionCheck",)
        phases+=("Stage","Commit")
    hit=None;name=None;bindings=()
    if stop is None:
        if op=="entry" or op=="call":
            activation+=1
            bindings=tuple(entries[v] for v in args)
        if op!="call":
            if fresh_form:
                hit=selected in entries
                if not hit:
                    formed+=1
                    entries[selected]=f"F{formed}"
            name=entries[selected]
        debit=work,construction
        prefix+=1
    else:
        debit=0,0
    remaining=tuple(v-q for v,q in zip(grant,debit))
    return dict(op=op,route=route,work=work,width_domain=width_domain,deficit_domain=deficit_domain,
                deficit_w=max(0,work-W),phases=phases,digit_reads=digits,
                accesses=accesses,stop=stop,debit=debit,remaining=remaining,name=name,
                bindings=bindings,hit=hit,prefix=prefix,visit=visit+1,activation=activation,
                formed=formed,table=tuple(entries.items()),sample=(debit,remaining) if chosen and stop is None else None)

def make_state(rng,number):
    op=OPS[number%len(OPS)]
    full=op not in OPS[:5] or number%2==0
    table={}
    def pool(v):
        if v not in table: table[v]=f"P{len(table)+1}"
    nums=[0,1,2,3,5,7,rng.randrange(0,65536),rng.randrange(0,128),rng.randrange(0,128)]
    if number%4==0: nums=nums[1:]
    for x in nums:
        pool(x)
    if number%3!=0 or not full: pool(())
    if full and () not in table: table[()]="Bempty"
    if full: table[NONE]="Bnone"
    # Keep none out of the pool. Every pool compound's children are pool entries.
    for _ in range(3):
        choices=[v for v,n in table.items() if n.startswith("P")]
        pool(tuple(rng.choice(choices) for _ in range(rng.randrange(1,4))))
    formed=0
    for _ in range(3):
        v=rng.randrange(8,128) if full and rng.randrange(2) else tuple(rng.choice(tuple(table)) for _ in range(rng.randrange(1,4)))
        if v in table:
            continue
        formed+=1
        table[v]=f"F{formed}"
    naturals=[v for v in table if natural(v)]
    tuples=[v for v in table if isinstance(v,tuple)]
    compounds=[v for v in table if not natural(v)]
    anyval=list(table)
    if op=="entry" or op=="literal":
        args=(rng.choice([v for v,n in table.items() if n.startswith("P")]),)
    elif op=="local":
        args=(rng.choice(anyval),)
    elif op=="call":
        args=tuple(rng.choice(anyval) for _ in range(rng.randrange(1,5)))
    elif op=="tuple":
        k=rng.randrange(4)
        if number%4==0 and k:
            args=(rng.choice(anyval),)*k
        else: args=tuple(rng.choice(anyval) for _ in range(k))
    elif op=="get":
        if number%5==0: args=(rng.choice(naturals),rng.choice(anyval))
        elif number%5==1: args=(rng.choice(tuples),rng.choice(compounds))
        elif number%5==2: args=((),rng.choice(naturals))
        elif number%5==3: args=(rng.choice(tuples),max(naturals))
        else: args=(rng.choice([v for v in tuples if v]),1 if number%2==0 else (0 if 0 in table else 1))
    elif op=="length":
        args=(rng.choice(anyval if number%2 else tuples),)
    else:
        if number%5==0:
            args=(rng.choice(compounds),rng.choice(anyval))
        elif number%5==1:
            args=(rng.choice(naturals),rng.choice(compounds))
        elif number%5==2:
            x=rng.choice(naturals)
            args=(x,x)
        else: args=(rng.choice(naturals),rng.choice(naturals))
    if op=="entry":
        # Root entry has no prior paid or formed names. Keep only existing pool
        # and builtin keys and a true first activation.
        table={v:n for v,n in table.items() if not n.startswith("F")}
        formed=0
        prefix=visit=activation=0
    else:
        prefix=rng.randrange(max(5,formed),20)
        activation=rng.randrange(1,prefix+1)
        visit=rng.randrange(0,prefix+1)
    return op,args,tuple(table.items()),prefix,visit,activation,formed,number%3==0

def corrupt(row,which):
    # Toy record alternative predictions only: no runtime plants or hostile states.
    x=dict(row)
    if which=="repeat_contribution":
        x["work"]+=1
    elif which=="flat_wrong_kind":
        x["work"]=3
    elif which=="zero_width":
        x["width_domain"]=(0,0)
    elif which=="strict_affordability":
        x["stop"]="work"
    elif which=="construction_first":
        x["stop"]="construction"
    elif which=="unfunded_size":
        x["digit_reads"]=((1,0,0),)
    elif which=="charged_selection":
        x["debit"]=(x["debit"][0],1)
    elif which=="free_hit":
        x["debit"]=(0,0)
    elif which=="advance_hit":
        x["formed"]+=1
    elif which=="publish_on_cut":
        x["prefix"]+=1
    return x

def test():
    counts=Counter()
    arms=Counter()
    examples={}
    hash_all=hashlib.sha256()
    rng=random.Random(SEED)
    for i in range(STATES):
        st=make_state(rng,i)
        op,args,table,prefix,visit,activation,formed,chosen=st
        # Generating the three work and construction levels is separate from
        # either charged execution; mathematical B supplies a fully funded price.
        ample=model_b(st,(10000,10000))
        assert ample["stop"] is None
        w,c=ample["debit"]
        for W in (w-1,w,w+1):
            for C in sorted(set((max(0,c-1),c,c+1))):
                a,b=model_a(st,(W,C)),model_b(st,(W,C))
                if a!=b:
                    print("DISAGREEMENT",i,repr(st),(W,C),repr(a),repr(b),flush=True)
                    raise AssertionError("preserve disagreement")
                if a["stop"] is None:
                    assert a["prefix"]==prefix+1
                    assert a["formed"]==formed+int(a["hit"] is False)
                else:
                    assert a["debit"]==(0,0) and a["prefix"]==prefix and a["table"]==table
                    assert a["formed"]==formed and a["sample"] is None
                assert a["visit"]==visit+1
                counts[(op,a["route"],a["stop"] or "paid")]+=1
                arms["comparisons"]+=1
                if a["hit"] is True: arms["hits"]+=1
                if a["hit"] is False: arms["misses"]+=1
                if a["sample"] is not None: arms["selected_paid"]+=1
                if a["digit_reads"]: arms["funded_digit_scans"]+=1
                if a["stop"]=="work" and a["width_domain"][0]!=a["width_domain"][1]:
                    arms["unmeasured_width_nonsingleton"]+=1
                if len(a["accesses"])==1: arms["get_index_only"]+=1
                if len(a["accesses"])==2: arms["get_index_and_slot"]+=1
                if a["route"]=="out-of-range" and not a["accesses"] and a["stop"] is None: arms["get_header_only"]+=1
                hash_all.update(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()+b"\n")
                selectors={
                    "repeat_contribution":op=="tuple" and len(args)>=2 and args[0]==args[1] and a["stop"] is None,
                    "flat_wrong_kind":a["route"]=="wrong-kind" and a["work"]!=3,
                    "zero_width":op=="sub" and args[0]==args[1] and natural(args[0]) and a["stop"] is None,
                    "strict_affordability":a["stop"] is None and W==w,
                    "construction_first":a["stop"]=="work" and c>0 and C<c and op=="tuple",
                    "unfunded_size":a["stop"]=="work" and op in ("add","sub") and all(map(natural,args)),
                    "charged_selection":a["route"]=="in-range" and a["stop"] is None,
                    "free_hit":a["hit"] is True,
                    "advance_hit":a["hit"] is True,
                    "publish_on_cut":a["stop"] is not None,
                }
                for which,allowed in selectors.items():
                    if allowed and which not in examples:
                        bad=corrupt(b,which)
                        assert bad!=a
                        examples[which]={"state_index":i,"operation":op,"args":args,"grant":[W,C],"different_fields":[k for k in a if a[k]!=bad[k]],"expected":{k:a[k] for k in a if a[k]!=bad[k]},"alternative":{k:bad[k] for k in a if a[k]!=bad[k]}}
    assert len(examples)==10
    print("python",platform.python_version())
    print("seed",SEED,"generated_starts",STATES)
    print("arms",dict(sorted(arms.items())))
    for key,val in sorted(counts.items()): print(*key,val)
    print("normalized_ordered_record_sha256",hash_all.hexdigest())
    print("BENIGN_TOY_ALTERNATIVES",len(examples),"/10")
    with open("CONTROLS.json","w",encoding="utf8") as f:
        json.dump(examples,f,indent=2,sort_keys=True)
        f.write("\n")
    with open("COUNTS.json","w",encoding="utf8") as f:
        json.dump({"seed":SEED,"states":STATES,"arms":dict(arms),"by_route":[(*k,v) for k,v in sorted(counts.items())],"trace_sha256":hash_all.hexdigest()},f,indent=2)
        f.write("\n")

if __name__=="__main__":
    test()
