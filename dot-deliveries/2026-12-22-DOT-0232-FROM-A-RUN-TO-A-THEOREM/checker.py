"""Defensive fictional-result checker: no real provenance or Loom qualification."""
import json
from pathlib import Path

DIR=Path(__file__).resolve().parent
FIELDS=set("schema id question domain bound order kind scope end qualification manifest provenance rows result".split())
SPECS={
"C":("one-edge-count","count",(3,)),
"M":("first-triangle","minimum",(1,2,3)),
"U":("degree-sum","bounded-universal",(1,2,3)),
"T":("edge-count-table","table",(1,2,3))}
MANIFEST={"semantic":"toy-hand-argument-not-Loom","coverage":"finite-mask-proof",
          "machine":"UNVERIFIED","prose":"scoped-paper-only"}

def same(a,b):
    """Typed equality for this limited JSON format (bool is not an integer)."""
    return json.dumps(a,sort_keys=True,separators=(",",":")) == json.dumps(b,sort_keys=True,separators=(",",":"))

def evaluate(r):
    """Return a refusal reason, or desk-only consistency. Never establishes provenance."""
    if type(r) is not dict or set(r)!=FIELDS:
        return "fields"
    if r["schema"]!="toy-v1":
        return "schema"
    if type(r["id"]) is not str or r["id"] not in SPECS:
        return "id"
    question,kind,ns=SPECS[r["id"]]
    if r["question"]!=question:
        return "question"
    if r["domain"]!="labelled-simple-undirected":
        return "domain"
    if type(r["bound"]) is not int or r["bound"]!=3:
        return "bound"
    if r["order"]!="n-then-mask-lex-pairs":
        return "order"
    if r["kind"]!=kind:
        return "kind"
    if r["scope"]!="declared-finite-only":
        return "scope"
    if r["end"]!="complete-model":
        return "end"
    if r["qualification"]!="desk-only-external-unverified":
        return "qualification"
    if not same(r["manifest"],MANIFEST):
        return "manifest"
    p=r["provenance"]
    if type(p) is not dict or set(p)!={"producer","run","authenticated"} or p["producer"]!="fictional-model" or p["authenticated"] is not False:
        return "provenance"
    if p["run"]!="toy-"+r["id"]:
        return "run"
    rows=r["rows"]
    if type(rows) is not list or len(rows)>16:
        return "coverage"
    expected={(n,m) for n in ns for m in range(1<<(n*(n-1)//2))}
    seen=set()
    counts={n:[0]*(n*(n-1)//2+1) for n in ns}
    triangles=[]
    universal=True
    for row in rows:
        if type(row) is not dict or set(row)!={"n","mask","edges","degrees"}:
            return "row-domain"
        n,m=row["n"],row["mask"]
        if type(n) is not int or type(m) is not int or (n,m) not in expected:
            return "row-domain"
        if (n,m) in seen:
            return "cover-duplicate"
        seen.add((n,m))
        # Independent bit-to-edge observation, no generator imported.
        ds=[0]*n
        e=0
        b=1
        for i in range(n):
            for j in range(i+1,n):
                if m & b:
                    ds[i]+=1
                    ds[j]+=1
                    e+=1
                b <<= 1
        if not same(row["edges"],e) or not same(row["degrees"],ds):
            return "row-observation"
        counts[n][e]+=1
        if n==3 and ds==[2,2,2]:
            triangles.append((n,m))
        universal=universal and (sum(ds)==2*e)
    if seen!=expected:
        return "coverage"
    # Ordering is mathematical: minimum selection uses (n,mask), not row presentation.
    if kind=="count":
        answer={"count":counts[3][1]}
    elif kind=="minimum":
        n,m=min(triangles)
        answer={"n":n,"mask":m}
    elif kind=="bounded-universal":
        answer={"cases":len(expected),"holds":universal}
    else:
        answer={"counts":{str(n):v for n,v in counts.items()}}
    if not same(r["result"],answer):
        return "result"
    return "PASS-DESK-ONLY"

def unique_pairs(items):
    out={}
    for k,v in items:
        if k in out:
            raise ValueError("duplicate-key")
        out[k]=v
    return out

def read_examples():
    p=DIR/"EXAMPLES.json"
    if p.stat().st_size>1048576:
        raise ValueError("byte-limit")
    def no_constant(x):
        raise ValueError("non-JSON constant")
    data=json.loads(p.read_text(),object_pairs_hook=unique_pairs,parse_constant=no_constant)
    if type(data) is not list or len(data)!=4 or any(type(r) is not dict for r in data):
        raise ValueError("fixture-population")
    if [r.get("id") for r in data]!=list(SPECS):
        raise ValueError("fixture-identities")
    return data

if __name__ == "__main__":
    for record in read_examples():
        outcome=evaluate(record)
        print(record["id"],outcome)
        assert outcome=="PASS-DESK-ONLY"
    print("UNVERIFIED: actual Loom semantics, machine/build/runtime, independent source/prose correspondence, actual event authentication")
