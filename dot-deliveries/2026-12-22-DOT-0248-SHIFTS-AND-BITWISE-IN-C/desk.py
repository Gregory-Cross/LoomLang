"""Frozen ordinary natural-number model; no C execution or physical claims."""
import json
import random
from collections import Counter

WORD = 32
MASK = (1 << WORD) - 1
WIDE = (1 << 64) - 1

def bits(v):
    return max(1, v.bit_length())

def pack(v):
    return tuple((v >> (32*j)) & MASK for j in range((bits(v)-1)//32+1))

def unpack(x):
    # Independent value evaluation of a word vector, not the candidate algorithm.
    return sum(v * (1 << (32*j)) for j, v in enumerate(x))

# C16-24
def space(c, S):
    if not c:
        return None
    k = (c - 1)//32 + 1
    assert 1 <= k <= (1 << S)-1
    if k > ((1 << S)-1)//4 or k > ((1 << (S-1))-1)//4:
        return None
    return k

# C26-31: conditional reads and explicit 32-/64-bit ranges.
def limb(x, i, cnt):
    cnt['limb_calls'] += 1
    if i < len(x):
        assert 0 <= i
        cnt['limb_reads'] += 1
        return x[i]
    return 0

def bit(x, i, cnt, tag):
    assert 0 <= i//32 < len(x)
    cnt[tag] += 1
    return (x[i//32] >> (i%32)) & 1

# C32-36
def bits_size(a, cnt):
    s = 0
    while a:
        a >>= 1
        s += 1
        cnt['header_steps'] += 1
    return s if s else 1

# C40-53. Returns success and out if written, never truncated value on failure.
def decode(n, b, S, cnt):
    mx = (1 << S)-1
    v = 0
    fits = True
    i = b
    while i:
        i -= 1
        k = bit(n, i, cnt, 'amount_reads')
        if fits:
            if v > (mx-k)//2:
                fits = False
                cnt['amount_overflows'] += 1
            else:
                v = v*2+k
                assert 0 <= v <= mx
                cnt['amount_updates'] += 1
    return (fits, v if fits else None)

# C56-67
def size_left(x, a, n, b, S, cnt):
    fits, out = decode(n, b, S, cnt)
    d = out if fits else 0
    if a == 1:
        cnt['left_zero_tests'] += 1
        if not x[0]:
            return (1, 0, True)
    if not fits or d > ((1 << S)-1)-a:
        return None
    return (a+d, d, False)

# C69-79
def size_right(a, n, b, S, cnt):
    if b > bits_size(a, cnt):
        cnt['right_header_bypasses'] += 1
        return (1, 0, True)
    fits, out = decode(n, b, S, cnt)
    if not fits:
        return None
    d = out
    if d >= a:
        return (1, 0, True)
    return (a-d, d, False)

# C83-102
def left(z, x, p, S, cnt):
    c, d, zero_fill = p
    cap = space(c, S)
    if cap is None or len(z) != cap:
        return False
    if zero_fill:
        z[0] = 0
        cnt['emit_stores'] += 1
        cnt['zero_fills'] += 1
        return True
    q = d//32
    r = d%32
    for j in range(cap):
        v = 0
        cnt['emit_iterations'] += 1
        if j >= q:
            k = j-q
            v = limb(x, k, cnt) << r
            if r and k:
                assert 0 < 32-r < 32
                v |= limb(x, k-1, cnt) >> (32-r)
        assert 0 <= v <= WIDE
        z[j] = v & MASK
        cnt['emit_stores'] += 1
    return True

# C104-121
def right(z, x, p, S, cnt):
    c, d, zero_fill = p
    cap = space(c, S)
    if cap is None or len(z) != cap:
        return False
    if zero_fill:
        z[0] = 0
        cnt['emit_stores'] += 1
        cnt['zero_fills'] += 1
        return True
    q = d//32
    r = d%32
    for j in range(cap):
        k = q+j
        assert 0 <= k < len(x)
        v = x[k] >> r
        cnt['right_direct_reads'] += 1
        cnt['emit_iterations'] += 1
        if r and k+1 < len(x):
            assert 0 < 32-r < 32
            v |= x[k+1] << (32-r)
            cnt['right_direct_reads'] += 1
        assert 0 <= v <= WIDE
        z[j] = v & MASK
        cnt['emit_stores'] += 1
    return True

# C124-128
def apply(op, a, b):
    if op == 'and':
        return a & b
    if op == 'or':
        return a | b
    assert op == 'xor'
    return a ^ b

# C131-150 (the public wrappers fix op).
def size_binary(op, x, a, y, b, cnt):
    width = min(a,b) if op == 'and' else max(a,b)
    i = width
    while i:
        i -= 1
        cnt['size_columns'] += 1
        u = bit(x,i,cnt,'size_slot1_reads') if i<a else 0
        v = bit(y,i,cnt,'size_slot2_reads') if i<b else 0
        if apply(op,u,v):
            return i+1
    return 1

# C153-169 (same wrapper grouping).
def binary(op, z, x, y, c, S, cnt):
    cap = space(c,S)
    if cap is None or len(z)!=cap:
        return False
    for j in range(cap):
        z[j] = apply(op,limb(x,j,cnt),limb(y,j,cnt))
        cnt['emit_iterations'] += 1
        cnt['emit_stores'] += 1
    return True

def check_result(z,pred,c):
    assert len(z)==(c-1)//32+1
    assert all(0<=v<=MASK for v in z)
    assert tuple(z)==pack(pred)
    assert unpack(z)==pred and c==bits(pred)

def fixtures():
    # Canonical complete length pair coverage, selected extreme patterns,
    # not a claim to enumerate all values or all word combinations.
    rng = random.Random(248)
    A=(0,1,0x80000000,0x7fffffff,0x55555555,0xaaaaaaaa,MASK-1,MASK)
    panels={}
    for m in range(1,7):
        xs=set()
        def add(ws):
            ws=tuple(ws)
            if m==1 or ws[-1]!=0:
                assert len(ws)==m
                xs.add(ws)
        for v in A:
            add((v,)*m)
            for i in range(m):
                ws=[0]*(m-1)+[1]
                ws[i]=v
                add(ws)
                ws=[MASK]*m
                ws[i]=v
                add(ws)
            for w in A:
                add(tuple(v if i%2==0 else w for i in range(m)))
        for _ in range(32):
            ws=[rng.getrandbits(32) for _ in range(m)]
            if not ws[-1]:
                ws[-1]=1
            add(ws)
        panels[m]=sorted(xs)
    return panels

def add_count(total,c):
    total.update(c)
    total['cases']+=1

def run():
    panels=fixtures()
    report={'panel_sizes':{m:len(xs) for m,xs in panels.items()},'targets':{}}
    for S in (32,64):
        sh={'left':Counter(),'right':Counter()}
        bi={op:Counter() for op in ('and','or','xor')}
        lengths={'left':Counter(),'right':Counter(),'and':Counter(),'or':Counter(),'xor':Counter()}
        for m,xs in panels.items():
            for x in xs:
                X=unpack(x)
                a=bits(X)
                for d in range(131):
                    n=pack(d)
                    b=bits(d)
                    for direction,size,emit,oracle in (
                        ('left',lambda c:size_left(x,a,n,b,S,c),left,X<<d),
                        ('right',lambda c:size_right(a,n,b,S,c),right,X>>d)):
                        c=Counter()
                        p=size(c)
                        assert p is not None and p[0]==bits(oracle)
                        cap=space(p[0],S)
                        assert cap is not None
                        z=[0]*cap
                        assert emit(z,x,p,S,c)
                        check_result(z,oracle,p[0])
                        assert c['emit_stores']==cap
                        assert c['emit_iterations']==(0 if p[2] else cap)
                        if direction=='left':
                            assert c['amount_reads']==c['amount_updates']==b
                            assert c['left_zero_tests']==int(a==1)
                            if p[2]:
                                assert X==0 and c['limb_reads']==0
                            else:
                                q,r=divmod(d,32)
                                g=cap-q
                                assert c['limb_calls']==g+int(bool(r))*(g-1)
                                assert c['limb_reads']==m+int(bool(r))*(g-1)
                        else:
                            bypass=b>bits(a)
                            assert c['header_steps']==bits(a)
                            assert c['amount_reads']==c['amount_updates']==(0 if bypass else b)
                            assert c['right_header_bypasses']==int(bypass)
                            if p[2]:
                                assert d>=a and c['right_direct_reads']==0
                            else:
                                q,r=divmod(d,32)
                                assert c['right_direct_reads']==cap+int(bool(r))*min(cap,m-q-1)
                        c['zero_results']+=int(oracle==0)
                        c['aligned_amounts']+=int(d%32==0)
                        c['zero_operands']+=int(X==0)
                        c['overshifts']+=int(d>=a)
                        add_count(sh[direction],c)
                        lengths[direction][str(m)]+=1
        for m,xs in panels.items():
            for n,ys in panels.items():
                for x in xs:
                    X=unpack(x)
                    a=bits(X)
                    for y in ys:
                        Y=unpack(y)
                        b=bits(Y)
                        for op,pred in (('and',X&Y),('or',X|Y),('xor',X^Y)):
                            c=Counter()
                            w=size_binary(op,x,a,y,b,c)
                            assert w==bits(pred)
                            cap=space(w,S)
                            assert cap is not None
                            z=[0]*cap
                            assert binary(op,z,x,y,w,S,c)
                            check_result(z,pred,w)
                            R=min(a,b) if op=='and' else max(a,b)
                            assert c['size_columns']==R-w+1
                            assert c['size_slot1_reads']==max(0,min(a,R)-w+1)
                            assert c['size_slot2_reads']==max(0,min(b,R)-w+1)
                            assert c['emit_stores']==c['emit_iterations']==cap
                            assert c['limb_calls']==2*cap
                            assert c['limb_reads']==min(cap,m)+min(cap,n)
                            c['zero_results']+=int(pred==0)
                            c['same_values']+=int(X==Y)
                            add_count(bi[op],c)
                            lengths[op][str(m)+','+str(n)]+=1
        # Long amounts are size/edge classification ONLY; never form a large
        # shifted value or allocate its result array. Zero output may be emitted.
        big=Counter()
        controls=[]
        xm=(1<<S)-1
        amounts=sorted({2**32-1,2**32,2**32+1,2**64-1,2**64,2**64+1,
                        2**96+5,xm-193,xm-192,xm-191,xm-1,xm,xm+1})
        for X in (0,1,5,(1<<191)+3):
            a=bits(X)
            x=pack(X)
            for d in amounts:
                n=pack(d)
                b=bits(d)
                c=Counter()
                p=size_left(x,a,n,b,S,c)
                assert c['amount_reads']==b
                assert c['amount_updates']==min(b,S)
                assert c['amount_overflows']==int(b>S)
                if X==0:
                    assert p==(1,0,True)
                    z=[0]
                    assert left(z,x,p,S,c) and z==[0]
                    kind='zero-left'
                elif a+d<=xm:
                    assert p==(a+d,d,False)
                    kind='representable-width-only'
                else:
                    assert p is None
                    kind='host-width-limit'
                cr=Counter()
                pr=size_right(a,n,b,S,cr)
                assert pr==(1,0,True) and cr['amount_reads']==0
                z=[0]
                assert right(z,x,pr,S,cr) and z==[0]
                big[kind]+=1
                big['right-header-zero']+=1
                big['amount_digits']+=c['amount_reads']
                big['amount_updates']+=c['amount_updates']
                big['overflow-detections']+=c['amount_overflows']
                controls.append({'X':str(X),'a':a,'n':str(d),'b':b,'left':kind,
                                 'left_c':None if p is None else str(p[0]),
                                 'left_plan_only_words':None if p is None else space(p[0],S),
                                 'right_c':pr[0]})
        report['targets'][str(S)]={'shifts':sh,'bitwise':bi,'length_counts':lengths,
                                  'large_amount_counts':big,'large_amount_cases':controls}
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':
    run()
