"""Frozen ordinary arithmetic/functional model; no compiler, proof kernel or native C."""
from itertools import product
from pathlib import Path
import json

B=2**32
R=10**9
S=2**96
Q=23850053418134191015272426711
MASK=2**256-1
P=Path(__file__).resolve().parent

def trace(k, upper):
    """Return rows with all moderate integer premises; huge exponents symbolic."""
    rows=[]
    m,e,j=1,0,0
    for i,c in enumerate(bin(k)[2:],1):
        bit=int(c)
        raw=m*m*10**bit
        s=max(0,raw.bit_length()-256)
        # Fixed algorithm: if the rounded-up mantissa needs 257 bits,
        # move one more bit into the exponent, not more precision.
        n=(raw+(1<<s)-1)//(1<<s) if upper else raw>>s
        if upper and n>MASK:
            s+=1
            n=(raw+(1<<s)-1)//(1<<s)
        assert 0<n<=MASK
        if upper:
            assert raw<=n*(2**s)
        else:
            assert n*(2**s)<=raw
        row=dict(i=i,k=j,e=e,m=m,j=j+j+bit,f=e+e+s,n=n,s=s,bit=bit)
        rows.append(row)
        j,e,m=row["j"],row["f"],row["n"]
    assert j==k and e<=S
    shift=S-e
    # S is 96 bits; the final shift must remain a small mantissa comparison.
    assert 0<=shift<=256
    assert (m<=2**shift if upper else 2**shift<=m)
    return rows,dict(k=k,m=m,e=e,s=shift,target=S)

def generate(upper):
    k=Q-1 if upper else Q
    name="rationalLowerPower" if upper else "rationalUpperPower"
    rows,close=trace(k,upper)
    operator = "≤"
    def prop(k,e,m):
        if upper:return f"10^{k} {operator} {m}*2^{e}"
        return f"{m}*2^{e} {operator} 10^{k}"
    row_lemma="upperRow" if upper else "lowerRow"
    close_lemma="upperClose" if upper else "lowerClose"
    result = "10^(Q-1) ≤ 2^S" if upper else "2^S ≤ 10^Q"
    out=[f"-- {len(rows)} fixed mantissa interval steps for k={k}.",
         f"theorem {name} : {result} := by",
         f"  have z0 : {prop(0,0,1)} := by decide"]
    for row in rows:
        i=row.pop("i")
        args=" ".join(f"({kk}:={vv})" for kk,vv in row.items())
        out.append(f"  have z{i} : {prop(row['j'],row['f'],row['n'])} :=")
        # Decidable premises use only equality of indices and shifts of
        # at most 257 bits, never the actual powers of exponent k/e.
        out.append(f"    {row_lemma} {args}")
        out.append(f"      (by decide) (by decide) (by decide) z{i-1}")
        row["i"]=i
    args=" ".join(f"({kk}:={vv})" for kk,vv in close.items())
    out.append(f"  exact {close_lemma} {args} (by decide) (by decide) z{len(rows)}")
    return "\n".join(out)+"\n",rows,close

lower,lrows,lclose=generate(False)
upper,urows,uclose=generate(True)
# Write the certificate fragment in author scratch then splice into the final file.
(P.parent/"certificate.lean.fragment").write_text(lower+"\n"+upper)
(P/"POWER-ROWS.json").write_text(json.dumps({"precision":256,"B":B,"Q":Q,"S":S,
                           "lower":lrows,"upper":urows,"lower_close":lclose,
                           "upper_close":uclose},indent=2)+"\n")
print("power row counts",len(lrows),len(urows))
print("lower endpoint",json.dumps(lclose,sort_keys=True))
print("upper endpoint",json.dumps(uclose,sort_keys=True))
print("max mantissa bit length",max(row["n"].bit_length() for row in lrows+urows))
print("finite small row checks passed; giant powers NOT evaluated")

def value(xs):
    return sum(x*B**i for i,x in enumerate(xs))

def div_words(xs):
    q=[0]*len(xs)
    r=0
    for i in range(len(xs)-1,-1,-1):
        v=r*B+xs[i]
        assert 0<=v<R*B<2**62<2**64
        q[i],r=divmod(v,R)
        assert q[i]<B and r<R
    return q,r

def pad(k,n):
    if k==0:
        return []
    return pad(k-1,n//10)+[n%10]

def natural_fuel(f,n):
    assert n<10**f
    if f==0:
        assert n==0
        return [0]
    if n<10:
        return [n]
    return natural_fuel(f-1,n//10)+[n%10]

def natural(n):
    return natural_fuel(9,n)

def encode_fuel(f,xs):
    assert value(xs)<R**f
    if f==0:
        assert value(xs)==0
        return [0]
    q,r=div_words(xs)
    if value(q)==0:
        return natural(r)
    return encode_fuel(f-1,q)+pad(9,r)

def encode(xs):
    return encode_fuel(2*len(xs)+1,xs)

def read(ds):
    n=0
    for d in ds:n=10*n+d
    return n

def words(n):
    if n==0:return [0]
    xs=[]
    while n:
        n,r=divmod(n,B);xs.append(r)
    return xs

def upper_digits(b):
    return b*Q//S+1

def check(xs):
    n=value(xs)
    q,r=div_words(xs)
    assert len(q)==len(xs)
    assert (value(q),r)==divmod(n,R)
    ds=encode(xs)
    assert read(ds)==n
    assert ds and all(0<=d<10 for d in ds)
    assert ds==[0] or ds[0]!=0
    assert "".join(map(str,ds))==str(n)
    b=max(n.bit_length(),1)
    d=len(ds);u=upper_digits(b)
    assert d<=u<=d+1
    assert d<=max(1,10*len(xs))
    return d,u

tests=[0,1,9,10,999999999,1000000000,1000000001,4294967295,4294967296,1000000000000000001]
for n in tests:
    d,u=check(words(n))
    print("named",n,words(n),encode(words(n)),d,u)
count=0;max_slack=0
for length in range(5):
    for xs in product([0,1,9,10,999999999,1000000000,4294967295],repeat=length):
        d,u=check(xs)
        max_slack=max(max_slack,u-d)
        count+=1
assert count==2801
print("exhaustive word-list panel",count,"pass; largest slack",max_slack)
for b in [1,2,3,32,33,64,65,2**32-1,2**32,2**63-1,2**63,2**64-2,2**64-1]:
    u=upper_digits(b)
    assert 1<=u<=2**63
    assert b*Q<B**5
    assert b*Q<u*S
    if u>=3:assert (u-2)*S<=(b-1)*(Q-1)
    print("symbolic width",b,"U",u,"pass")
def omit_padding(xs):
    q,r=div_words(xs)
    if value(q)==0:return natural(r)
    return omit_padding(q)+natural(r)
def omit_inner_zero_group(xs):
    q,r=div_words(xs)
    if value(q)==0:return natural(r)
    return omit_inner_zero_group(q)+(pad(9,r) if r else [])
for n in [10**9,10**9+1]:
    assert read(omit_padding(words(n)))!=n
    print("omit pad separator",n,read(omit_padding(words(n))))
n=10**18+1
assert read(omit_inner_zero_group(words(n)))!=n
print("omit inner zero separator",n,read(omit_inner_zero_group(words(n))))
print("MODEL PASS; no Lean/C/native/installed run")
