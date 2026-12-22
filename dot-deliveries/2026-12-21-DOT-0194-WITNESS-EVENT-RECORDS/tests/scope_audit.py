"""Independent authored-offer screen: written trees, binder scope and E3 B14.

NOT an admission parser and not an E3 descriptor or private-wire validator.
Stops after at most 192 written sites per offer and 16 definitions; deliberately
examines *unused* rule definitions as required by EDITION:15. This script never
imports writer.py or repository code.
"""
import argparse
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def attest(offer):
    defs = offer["program"]["definitions"]
    entry = offer["program"]["entry"]
    if len(defs) > 16 or sum(len(d["sites"]) for d in defs.values()) > 192:
        return ["CAPPED written graph"]
    errors = []
    choices = dict(option=2,order=3,truth=2)
    decl = offer["declarations"]
    choices.update(decl if isinstance(decl,dict) else dict(decl))
    profile=offer["context"]["descriptors"]["profile"]
    if profile not in ("a3a-pair","a3b-pair"):
        return ["unsupported profile"]

    def vars_(p):
        if p[0]=="var":
            return [p[1]]
        if p[0]=="con" and p[1] in choices and 0 <= p[2] < choices[p[1]] and len(p[3])<=1:
            return [a for q in p[3] for a in vars_(q)]
        raise ValueError(f"invalid pattern {p}")

    for name,d in defs.items():
        sites=d["sites"]
        seen=set()
        params=set(d["parameters"])
        if len(params)!=len(d["parameters"]):
            errors.append(f"{name}: duplicate parameter")
        if params.intersection(sites):
            errors.append(f"{name}: parameter collides with written site")
        def walk(n, scope):
            if n not in sites:
                errors.append(f"{name}.{n}: missing child")
                return
            if n in seen:
                errors.append(f"{name}.{n}: duplicate site reach in written tree or cycle")
                return
            seen.add(n)
            v=sites[n]
            op=v[0]
            if op=="local":
                if v[1] not in scope:
                    errors.append(f"{name}.{n}: local {v[1]} outside {{{', '.join(sorted(scope))}}}")
            elif op=="literal":
                if v[1] not in offer["pool"]:
                    errors.append(f"{name}.{n}: unresolved literal")
            elif op=="let":
                walk(v[1],scope)
                walk(v[2],scope|{f"{name}.{n}"})
            elif op=="call":
                if v[1] not in defs or len(v[2]) != len(defs[v[1]]["parameters"]) or not v[2]:
                    errors.append(f"{name}.{n}: unresolved call or arity mismatch")
                for x in v[2]:
                    walk(x,scope)
            elif op=="tuple":
                for x in v[1]: walk(x,scope)
            elif op=="case":
                if v[1] not in choices or not 0 <= v[2] < choices.get(v[1],0):
                    errors.append(f"{name}.{n}: unresolved constructor or range")
                walk(v[3],scope)
            elif op=="case_of":
                if profile=="a3a-pair":
                    errors.append(f"{name}.{n}: analysis unavailable in profile")
                walk(v[1],scope)
                marks=[num for num,_ in v[3]]
                count=choices.get(v[2],0)
                if not count or any(not 0<=m<count for m in marks) or len(set(marks))!=len(marks) or (
                    v[4] is None and len(marks)!=count):
                    errors.append(f"{name}.{n}: invalid written analysis coverage or tag")
                for i,(_, b) in enumerate(v[3]): walk(b,scope|{f"{name}.{n}.b{i}"})
                if v[4] is not None: walk(v[4],scope)
            elif op=="prim":
                for x in dict.fromkeys(v[2]): walk(x,scope) # E3:15 permits same child in two positions
            elif op in ("get","length"):
                for x in v[1:]: walk(x,scope)
            else:
                errors.append(f"{name}.{n}: unsupported written form")
        if "rules" in d:
            if profile=="a3a-pair" or not d["rules"]:
                errors.append(f"{name}: ruled definition unavailable/empty")
            for i,r in enumerate(d["rules"]):
                try:
                    vs=[a for p in r["patterns"] for a in vars_(p)]
                except ValueError as ex:
                    errors.append(f"{name}.r{i}: {ex}")
                    continue
                if len(r["patterns"]) != len(params) or len(set(vs)) != len(vs):
                    errors.append(f"{name}.r{i}: wrong rule arity or duplicate binder")
                walk(r["body"],{f"{name}.r{i}.{a}" for a in vs})
        elif "root" in d:
            walk(d["root"],{name+"."+p for p in params})
        else:
            errors.append(f"{name}: missing root/rules")
        for n in set(sites)-seen:
            errors.append(f"{name}.{n}: disconnected site")
    if errors:
        return sorted(errors)

    schedule=offer["context"]["schedule"]
    if schedule!="no-external-interruption":
        d,n,v=schedule["selection"]
        node=defs.get(d,{}).get("sites",{}).get(n,())
        if not (n=="entry" and d==entry or node and node[0] not in ("let","case_of")) or v<1 or (
            schedule["after"] not in ("before-quote","hold","commit")):
            errors.append("invalid priced schedule target")

    def children(v):
        op=v[0]
        if op in ("call","prim"): return v[2]
        if op=="tuple": return v[1]
        if op=="case": return [v[3]]
        if op=="case_of": return [v[1],*[b for _,b in v[3]],*([v[4]] if v[4] is not None else [])]
        if op in ("let","get","length"): return v[1:]
        return ()

    def w_live(d,root):
        seen=set()
        pending=[root]
        while pending:
            n=pending.pop()
            if n in seen: continue
            seen.add(n)
            v=d["sites"][n]
            yield n,v
            pending.extend(children(v))

    pending=[entry]
    done=set()
    while pending:
        f=pending.pop()
        if f in done:
            continue
        done.add(f)
        d=defs[f]
        roots=[]
        if "rules" in d:
            for r in d["rules"]:
                roots.append(r["body"])
                if all(p[0]=="var" for p in r["patterns"]):
                    break
        else: roots.append(d["root"])
        for root in roots:
            for n,v in w_live(d,root):
                if v[0]=="call": pending.append(v[1])
                if v[0] not in ("prim","get","length"): continue
                for x in children(v):
                    u=d["sites"][x]
                    while u[0]=="let":
                        x=u[2]
                        u=d["sites"][x]
                    if u[0]=="case_of":
                        errors.append(f"{f}.{n}: B14 visible analysis operand at {x}")
    return sorted(errors)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    index=json.loads((ROOT/"BASELINE.json").read_bytes())
    assert len(index)<=500
    results={"observer_cases":len(index),"valid_for_this_screen":0,"bad":[]}
    for item in index:
        x=ROOT/item["offer_file"]
        bad=attest(json.loads(x.read_bytes()))
        if not bad:
            results["valid_for_this_screen"]+=1
        else:
            results["bad"].append({"name":item["name"],"file":item["offer_file"],"findings":bad})
    out=ROOT/"SCOPE-AUDIT.json"
    b=(json.dumps(results,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    if args.check:
        assert out.read_bytes()==b
    else:
        out.write_bytes(b)
    print(results)


if __name__=="__main__":
    main()
