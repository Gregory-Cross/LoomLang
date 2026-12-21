"""Read the exported packet only. Independently validate the trace recurrences."""
from collections import Counter
import json
from pathlib import Path
import sys

p = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "RESIDUE.json").read_bytes())
assert len(p["sources"])==216 and len(p["rows"])==1080
families = Counter()
sources = {}
baseline = {}
for ident,triplet,suffix,raw,decode,validate,tokens in p["sources"]:
    assert ident not in sources and len(triplet)==3 and set(triplet)<={0,7,8}
    b = bytes.fromhex(raw)
    assert b[15:20] == ",".join(map(str,triplet)).encode()
    families[(suffix,tuple(triplet))]+=1
    assert 0 < len(b) <= p["limits"]["source_bytes"]
    prior=0
    for text,l,r in tokens:
        assert prior<=l<=r<=len(b)
        assert (text is None and l==r==len(b)) or b[l:r]==text.encode("ascii")
        prior=r
    assert len(tokens)<=p["limits"]["tokens_including_eof"]
    assert (validate=="complete")==bool(tokens and tokens[-1][0] is None)
    assert (decode=="failed")==b.endswith(bytes([255]))
    sources[ident]=(b,tokens,validate)
assert len(families)==216 and all(n==1 for n in families.values())

def replay(calls, text, tokens, contents, armed):
    seen=set(contents)
    for j,(value,pos,phase,la,forwarded,inserted) in enumerate(calls,1):
        assert phase=="parse" and text[pos:pos+1]==str(value).encode()
        i=next(i for i,t in enumerate(tokens) if t[1]==pos)
        assert la==tokens[i+1][:2]
        assert forwarded==(not armed or armed!=j)
        assert inserted==(forwarded and value not in seen)
        if forwarded:
            seen.add(value)
        else:
            assert j==len(calls)
    return seen

def check_reread(ref, initial):
    b=bytes.fromhex(p["reread_hex"])
    decode,validate,tokens,calls,cur,term,remain,activated=p["rereads"][ref]
    assert decode=="complete" and validate=="complete" and term[1]=="success" and not activated
    assert [e[0] for e in calls]==[9,8,7,0] and [e[1] for e in calls]==[15,17,19,21]
    assert replay(calls,b,tokens,initial,0)==set(remain)=={0,7,8,9}
    assert cur==[len(tokens)-1,tokens[-1]]
    return term,sum(e[-1] for e in calls)

for ident,cut,first,same,fresh in p["rows"]:
    if cut==0:
        assert ident not in baseline
        baseline[ident]=first
assert len(baseline)==216
agg=Counter()
cases=set()
terminals=Counter()
for ident,cut,first,same,fresh in p["rows"]:
    assert (ident,cut) not in cases and 0<=cut<=4
    cases.add((ident,cut))
    b,tokens,validate=sources[ident]
    calls,cur,term,remain,reached=first
    assert len(calls)<=p["limits"]["natural_attempts"]
    assert reached==(0<cut<=len(baseline[ident][0]))
    assert len(calls)==(cut if reached else len(baseline[ident][0]))
    assert (term[1]=="tool.host_memory")==reached
    if reached:
        assert term==["parse","tool.host_memory",None,{"phase":"parse"}]
    if cur is None:
        assert validate!="complete" and not calls
    else:
        assert validate=="complete" and cur[1]==tokens[cur[0]]
        if term[1]=="read.syntax":
            assert term[2]==[cur[1][1],1,cur[1][1]+1]
            assert term[3]["actual"]==(["end"] if cur[1][0] is None else ["token",cur[1][0]])
    assert replay(calls,b,tokens,(),cut)==set(remain)
    same_ast,same_n=check_reread(same,remain)
    fresh_ast,fresh_n=check_reread(fresh,())
    assert same_ast==fresh_ast
    agg["same_and_fresh_exact_ast"]+=1
    agg["same_insertions"]+=same_n
    agg["fresh_insertions"]+=fresh_n
    agg["first_attempts"]+=len(calls)
    agg["first_forwarded"]+=sum(e[-2] for e in calls)
    agg["first_insertions"]+=sum(e[-1] for e in calls)
    terminals[term[1]]+=1
assert dict(terminals)==p["first_terminal_counts"]
assert all(n==p["counts"][k] for k,n in agg.items())
assert len(p["minimal_mutant_witnesses"])==6
assert all(sum(m[k] for k in ("public_diff","internal_only_diff","unchanged"))==1080
           for m in p["mutations"].values())
print("PASS: 216 unique source labels; 1080 first-call prefixes, cutoff/retention and two reread projections; 6 changed-model totals.")
