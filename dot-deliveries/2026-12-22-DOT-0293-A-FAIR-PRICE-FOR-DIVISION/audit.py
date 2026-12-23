"""Independent formula and ledger verification; no call to check.py or Loom."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import hashlib,json
P=Path(__file__).resolve().parent
src=P/"WIDTH-CHECKS.jsonl"
if src.exists():
    lines=src.read_bytes().splitlines(keepends=True)
else:
    lines=[line for f in sorted(P.glob("WIDTH-CHECKS-*.jsonl")) for line in f.read_bytes().splitlines(keepends=True)]
assert len(lines)==4096
data=[json.loads(line) for line in lines]
seen=set();counts=Counter()
for z in data:
    a,b=z["a"],z["b"]
    assert 1<=a<=64 and 1<=b<=64 and (a,b) not in seen
    seen.add((a,b))
    n,d=z["witness"]
    assert (max(1,n.bit_length()),d.bit_length())==(a,b)
    p=(2*(a+b+2)).bit_length()
    if a>=b:
        k=a-b+1;B=b+1
        old=2*a+2*b+5+8*p + 8*a*B+2*(a+4)
        new=2*a+2*b+5+8*p + (6*B*k+2*k+4*B+1)
        N=6*B*k+2*k+4*B+1
        assert z["max_reserved"]==z["max_executed"]==N
        assert (n//d).bit_count()==k==z["max_subtractions"]
        s=a+b
        assert p<=Fraction(4)+Fraction(s-2,4)
        # Exact theorem margins: no reliance on endpoint-only measured maximum.
        q=2*s+5+8*p
        assert q<=4*s+33 and N>=5*s+13
        assert Fraction(new,N)<=Fraction(64,23)
        assert Fraction(new,N-2*k*B)<=Fraction(64,19)
        assert old-new==2*k*B+8*B*B-18*B+3>0
    else:
        old=new=a+b+3*(a+4)+8*p
        assert z["max_subtractions"]==0 and n<d
        assert z["max_reserved"]==z["max_executed"]==a+4
    assert (old,new)==(z["old_w"],z["new_w"])
    counts[z["arm"]]+=z["tests"]
assert len(seen)==64*64
cases=[json.loads(line) for line in (P/"CASE-REPLACEMENTS.jsonl").read_text().splitlines()]
for z in cases:
    n,d=z["n"],z["d"];a=max(1,n.bit_length());b=max(1,d.bit_length())
    if d==0:
        q,r=0,n;c=3;lo=hi=3
    else:
        q,r=divmod(n,d);c=3+max(1,q.bit_length())+max(1,r.bit_length())
        lo,hi=(a+4,a+4) if a<b or b==1 else (5,a+4)
    assert z["exact_c"]==c
    for k in ("old","new"):
        dct=z[k];W,C=dct["grant"];w=z[k+"_w"]
        if W<w:
            assert dct["end"]=="work" and dct["size_pass"] is False
            assert dct["demand"]==[lo,hi] and dct["deficit_c"]==[max(0,lo-C),max(0,hi-C)]
        elif C<c:
            assert dct["end"]=="construction" and dct["demand"]==[c,c]
        else:
            assert dct["end"]=="return" and dct["result"]==[q,r] and dct["debit"]==[w,c]
        assert [W-dct["debit"][0],C-dct["debit"][1]]==dct["remaining"]
summary=json.loads((P/"RESULTS.json").read_text())
assert summary["endpoint_pairs"]==sum(counts.values())==35910
assert summary["arms"]==dict(counts)
assert summary["small_pairs"]==4032 and summary["zero_controls"]==190
assert summary["counted_reserved_actions"]<summary["cap"]==60_000_000
assert len(cases)==summary["phase_cases"]==30
print("PASS independent ledger audit: 4096 distinct width pairs; all formulas, exact worst subtract witnesses; 30 old/new phase cases; aggregate bounds; no actual Loom")
# Split only a generated model output; preserve exact original concatenated bytes.
if src.exists():
    for i in range(0,len(lines),1024):
        f=P/f"WIDTH-CHECKS-{i//1024+1:02d}.jsonl"
        f.write_bytes(b"".join(lines[i:i+1024]))
        assert f.stat().st_size<250*1024
    assert b"".join(f.read_bytes() for f in sorted(P.glob("WIDTH-CHECKS-*.jsonl")))==src.read_bytes()
    print("Full original ledger SHA-256",hashlib.sha256(src.read_bytes()).hexdigest(),"; split into 4 exact contiguous 1024-line parts")
    src.unlink()
