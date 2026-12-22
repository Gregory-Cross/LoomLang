"""Cross-check the separately authored frozen desk recipes by a root census.

Imports recipe inputs but never runs the author model, index, or fault variants.
Holder counts are recomputed directly from live roots and each reachable parent's
ordered outgoing positions, not by reproducing incremental retain/drop code.
Only the author-declared toy eviction route is modeled; E3 names are durable.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from full_content import EMPTY, NONE, ZERO, FullContent, contribution, bits, veq, childs

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from recipes import recipe


def normalize(k):
    if k[0] == "N":
        return k
    if k[0] == "T":
        return ("T", tuple(normalize(x) for x in k[1]))
    kind, declaration, ordinal, value = k
    count = {"order":3}.get(declaration,2)
    return (kind, declaration, count, ordinal, normalize(value))


def denote(k):
    if k[0] == "T":
        return ("T",tuple(denote(x) for x in k[1]))
    if k[0] == "C":
        return ("C", k[1], k[3], denote(k[4]))
    return k


def wire(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=True)+"\n").encode()


def logical(d):
    store = FullContent()
    names = {}
    pinned = []
    bindings = {}
    leases = {}
    maximum_nodes = 0
    maximum_owner = 0
    records = []
    paid = [0,0]
    steps = 0
    terminal = "complete-recipe"

    def get_name(value):
        return store.reference(value)[1]

    def current():
        counts = {}
        stack = [*pinned,*leases.values()]
        while stack:
            name = stack.pop()
            if name not in counts:
                counts[name] = 0
                stack.extend(get_name(ch) for ch in childs(names[name]))
            counts[name] += 1
        return counts

    def refresh():
        nonlocal maximum_nodes, maximum_owner
        counts = current()
        maximum_nodes = max(maximum_nodes,len(counts))
        maximum_owner = max(maximum_owner,max(counts.values(),default=0))
        return counts

    def fixed(label, value, name):
        if store.look(value) is not None:
            assert label in ("@empty-tuple","@none")
            name = get_name(value)
        else:
            store.seed(value,name)
            names[name] = value
            pinned.append(name)
        bindings[label] = name
        refresh()

    def transfer(alias, name):
        assert alias not in leases
        bindings[alias] = leases[alias] = name
        refresh()

    def charge(kind,debit,**rest):
        nonlocal steps
        steps += 1
        paid[0] += debit[0]
        paid[1] += debit[1]
        records.append({"kind":kind,"debit":list(debit),**rest})

    for label0, v0 in d["seed"]:
        value = normalize(v0)
        fixed(label0,value,("canonical","natural-zero") if veq(value,ZERO) else ("pool",label0))
    fixed("@empty-tuple",EMPTY,("builtin","empty-tuple"))
    fixed("@none",NONE,("builtin","none"))

    for op,*parts in d["ops"]:
        if op == "entry":
            transfer("@parameter",bindings[d["seed"][0][0]])
            charge("entry",(1,0))
            continue
        if op == "read":
            name=bindings[parts[0]]
            assert current()[name] > 0
            transfer(parts[1],name)
            charge("read",(1,0),name=list(name))
            continue
        if op == "drop":
            lab, = parts
            name=leases.pop(lab)
            assert bindings.pop(lab) == name
            counts = refresh()
            records.append({"kind":"drop","name":list(name),"owners":counts.get(name,0)})
            if d["lifetime"]=="evict":
                lost=[k for k in names if k not in counts]
                for k in lost:
                    value=names.pop(k)
                    item=store.reference(value)
                    del store.entries[item[0]]
            continue
        out, aliases, *attrs = parts
        inputs = [bindings[x] for x in aliases]
        vals = [names[x] for x in inputs]
        if op in ("tuple","cut"):
            value = ("T",tuple(vals))
            c = 1+len(vals)
            w = c+sum(contribution(x) for x in vals)
        elif op == "case":
            name0, j=attrs
            v, = vals
            value = normalize(("C",name0,j,denote(v)))
            c, w = 2, 2+contribution(v)
        elif op == "length":
            v, = vals
            assert v[0]=="T"
            value = ("N", len(v[1]))
            c = bits(value[1])
            w = 1+c
        elif op == "add":
            a,b = vals
            assert a[0]==b[0]=="N"
            x,y=a[1],b[1]
            p,q=bits(x),bits(y)
            m=max(p,q)
            w=p+q+(m+1)+4*bits(2*(p+q+2))+2*(m+1)
            value=("N",x+y)
            c=bits(x+y)
        else:
            raise ValueError(op)
        request=[w,c]
        if op=="cut":
            terminal="HostStopHold"
            records.append({"kind":op,"requested":request,"input":inputs,"phase":terminal,
                            "debit":[0,0],"next_ordinal":store.counter+1})
            break
        (_, name), interned=store.form(value)
        if not interned:
            names[name]=value
        transfer(out,name)
        charge(op,request,requested=request,input=inputs,phase="Commit",name=list(name),
               interned=interned,fresh_stage_backing=True,owners=current()[name],
               observed_content=denote(names[name]),next_ordinal=store.counter+1)

    return {"records":records,"paid_steps":steps,"paid":paid,"peak_live":maximum_nodes,
            "peak_holders_one":maximum_owner,"terminal":terminal,"formed_misses":store.counter}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--result",type=Path)
    p.add_argument("baseline",type=Path)
    a = p.parse_args()
    src=json.loads(a.baseline.read_bytes())["cases"]
    rows=[]
    for case in src:
        f,i=case["family"],case["n"]
        got=logical(recipe(f,i))
        records=got.pop("records")
        exp=dict(case["expected"])
        if "records" in exp:
            ref=exp.pop("records")
            actual=json.loads(wire(records))
            assert actual==ref,(f,i,[(k,a,b) for k,(a,b) in enumerate(zip(actual,ref)) if a!=b][:2])
        assert got==exp,(f,i,got,exp)
        actual_hash=hashlib.sha256(wire(records)).hexdigest()
        assert case["records_sha256"]==actual_hash and case["record_count"]==len(records),(f,i,case["record_count"],len(records))
        rows.append({"family":f,"n":i,"record_count":len(records),"records_sha256":actual_hash,**got})
    out={"traces":rows,"records_compared":sum(r["record_count"] for r in rows),
         "paid_compared":sum(r["paid_steps"] for r in rows),
         "scope":"model-only cross replay; routes, placement, fresh physical backing, and installed sinks not measured"}
    if a.result:
        a.result.write_bytes(wire(out))
    print("Independent root-census replay:",len(rows),"frozen recipe traces;",
          out["records_compared"],"records,",out["paid_compared"],"paid rows.")


if __name__ == "__main__":
    main()
