"""Desk-only checks for the sealed 26 + 12 E3 example fragments.

The inputs are exact well-formed offers in this docket. This does not attempt
general document admission, native trace bytes, physical reads or cleanup.
"""
import json
from collections import Counter
from pathlib import Path

BUILTINS = {"option": 2, "order": 3, "truth": 2}


def wire(v):
    # Docket uses the string subset admitted in E3: no control chars or
    # exceptional escapes. E3-d 110 requires sorted keys and a single LF.
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)+"\n"


def report(o, who):
    notes = []
    c = o["context"]
    p = o["pool"]
    fs = o["program"]["definitions"]
    root = o["program"]["entry"]
    pf = c["descriptors"]["profile"]

    def add(category, cause, locus, **kw):
        notes.append({"category": category, "cause": cause, "detail": cause,
                      "phase": "pre-entry", "subject": {"kind": "program", "program": c["program"]},
                      "locus": locus, **kw})

    def cfg(cause, kind, **kw):
        add("configuration", cause, {"kind": kind, **kw})

    def loc(cause, kind, fields, **kw):
        add("admission", cause, {"kind": kind, **fields}, **kw)

    def no_row(op, fields):
        add("profile", "missing-operation-row", fields, operation=op, profile=pf)

    if not {"W", "C"} <= set(o["grant"]):
        cfg("missing-required-grant", "export", export=c["export"])
    if who == "linked-exact":
        d, s, visit = o["selection"]
        if visit == 0:
            cfg("visit-zero", "selection", selection=o["selection"])
        found = fs.get(d)
        if found is None or s != "entry" and s not in found["sites"]:
            cfg("unknown-occurrence", "selection", selection=o["selection"])
        elif s == "entry" and d != root or s != "entry" and found["sites"][s][0] in ("let","case_of"):
            loc("structural-selection", "selection", {"selection": o["selection"]})

    for h in o["offered"]:
        if h not in o["admissions"]:
            loc("unadmitted-handle", "handle", {"admission_map": c["admission_map"], "offered": o["offered"]})

    decl = o["declarations"]
    counts = dict(BUILTINS)
    multiple = {x for x,n in Counter(name for name,_ in decl).items() if n > 1} | (
        set(BUILTINS) & {x for x,_ in decl})
    for i,(name,n) in enumerate(decl):
        record = {"declaration_position": i}
        if name in BUILTINS:
            loc("built-in-choice-redeclared", "declaration", record, choice=name)
        elif name in counts:
            loc("duplicate-choice-declaration", "declaration", record, choice=name)
        else:
            counts[name] = n

    def walk(path, kind, root_fields):
        key = path[-1]
        v = p[key]
        if type(v) is int or v[0] == "natural":
            return
        if v[0] == "tuple":
            for q in v[1]:
                walk(path+[q], kind, root_fields)
            return
        assert v[0] == "case"
        _, name,n,i,q = v
        meta = {"alternative": i, "catalogue_reference": key, "choice": name,
                "count": n, "path": path}
        if name not in multiple and counts.get(name) != n:
            loc("choice-descriptor-outside-program", kind, root_fields, **meta)
        if not 0 <= i < n:
            loc("root-case-number-out-of-range", kind, root_fields, **meta)
        walk(path+[q], kind, root_fields)

    for h in o["offered"]:
        if h in o["admissions"]:
            q = o["admissions"][h]
            walk([q], "input", {"handle": h, "reference": q})
    for q in o.get("builtin_pool", []):
        walk([q], "builtin", {"reference": q})
    for d,f in fs.items():
        for s,t in f["sites"].items():
            fields = {"definition":d, "occurrence":s}
            if t[0] == "literal":
                q = t[1]
                walk([q], "literal", {**fields, "reference":q, "site":d+"."+s})
            elif t[0] == "case":
                _, name,i,_ = t
                if name not in counts:
                    loc("undeclared-choice", "constructor", fields, choice=name, alternative=i)
                elif name not in multiple and not 0 <= i < counts[name]:
                    loc("case-number-out-of-range","constructor",fields,choice=name,alternative=i,
                        count=counts[name])
            elif t[0] == "case_of":
                _, _, name,branches,other = t
                if pf == "a3a-pair":
                    no_row("analysis", {"kind": "occurrence", **fields})
                if name not in counts:
                    loc("undeclared-analysis-choice", "occurrence", fields, choice=name)
                prev = set()
                count = counts.get(name) if name not in multiple else None
                for pos,(i,_) in enumerate(branches):
                    extra = {"choice":name,"position":pos,"alternative":i}
                    if count is not None:
                        extra["count"] = count
                    if i in prev:
                        loc("duplicate-branch-number", "occurrence", fields, **extra)
                    if count is not None and not 0 <= i < count:
                        loc("branch-number-out-of-range", "occurrence", fields, **extra)
                    prev.add(i)
                if count is not None and other is None and set(range(count)) - prev:
                    loc("incomplete-case-coverage", "occurrence", fields)

        if "rules" not in f:
            continue
        if pf == "a3a-pair":
            no_row("rule-selection", {"kind":"definition", "definition":d})
        if not f["rules"]:
            loc("empty-rule-definition", "definition", {"definition":d})
        for r,h in enumerate(f["rules"]):
            fields = {"definition":d,"rule":r}
            k,j = len(f["parameters"]),len(h["patterns"])
            if k != j:
                loc("rule-head-arity","rule-head",fields,expected=k,observed=j)
            seen = set()
            for parameter, pat in enumerate(h["patterns"], 1):
                level = 0
                while True:
                    at = {**fields, "parameter_position":parameter, "payload_depth":level}
                    if pat[0] == "var":
                        x = pat[1]
                        if x in seen:
                            loc("duplicate-pattern-variable","rule-head",at,variable=x)
                        seen.add(x)
                        break
                    _, name,ordinal,children = pat
                    if name not in counts:
                        loc("undeclared-pattern-choice","rule-head",at,choice=name)
                    elif name not in multiple and not 0 <= ordinal < counts[name]:
                        loc("pattern-alternative-out-of-range","rule-head",at,choice=name,
                            alternative=ordinal,count=counts[name])
                    if not children:
                        break
                    assert len(children) == 1
                    level += 1
                    pat = children[0]
    assert len(notes) == 1, (o["start"],notes)
    return wire({"batch":o["batch"], "start":o["start"],"observer":who,"kind":"pre-entry",
                 "report":notes[0]})


def stopped(o, who):
    fs = o["program"]["definitions"]
    hook = o["context"]["schedule"]
    d,n,visit = hook["selection"]
    assert o["program"]["entry"] == d and fs[d]["root"] == n and visit == 1
    sites = fs[d]["sites"]
    parent = sites[n]
    if parent[0] == "call":
        args = parent[2]
        request = [1, 0]
    elif parent[0] == "tuple":
        args = parent[1]
        children = [o["pool"][sites[a][1]] for a in args]
        assert all(type(x) is int or x[0] in ("tuple", "case") for x in children)
        h = sum(max(1, x.bit_length()) if type(x) is int else 1 for x in children)
        request = [h+len(args)+1,len(args)+1]
    else:
        assert parent[:2] == ["prim", "add"]
        args = parent[2]
        x,y = (o["pool"][sites[a][1]] for a in args)
        a,b = max(1,x.bit_length()),max(1,y.bit_length())
        m = max(a,b)
        p = (2*(a+b+2)).bit_length()
        request = [a+b+3*(m+1)+4*p,max(1,(x+y).bit_length())]
    assert all(sites[a][0] in ("local","literal") for a in args)
    before = 1 + len(args)
    phase = hook["after"]
    committed = phase == "commit"
    paid = [before + (request[0] if committed else 0), request[1] if committed else 0]
    snapshot = request if phase == "hold" else [0, 0]
    terminal = {"after":phase,"cause":hook["cause"],"phase":"HostStop","site":d+"."+n,
                "definition":d,"occurrence":n,"visit":visit,"committed_prefix":before+committed,
                "committed_pair":paid,"outstanding_at_stop":snapshot}
    if phase != "before-quote":
        terminal["scheduled_stage"] = "after_commit" if committed else "after_full_hold"
    projection = {"stop":{"cause":hook["cause"]},"later_readable_state":{},"public_actions":[]}
    assert who == "linked-exact" and o["selection"] == hook["selection"]
    projection["available"] = [o["grant"]["W"]-paid[0],o["grant"]["C"]-paid[1]]
    projection["selected_debit"] = request if committed else [0,0]
    full_projection = {"batch":o["batch"],"kind":"public-projection","observer":who,"start":o["start"],
                       "private_projection_accesses":[],"projection":projection}
    return {"terminal_stop":terminal, "expected_projection_line":wire(full_projection),
            "terminal_keys":["commit","stop"] if committed else ["stop"],
            "full_hold_released":[request] if phase == "hold" else [],"rule_selection_lines":0}


def main():
    here = Path(__file__).resolve().parent
    data = json.loads((here.parents[1]/"inputs/compiler/m2/editions/E3/byte-cases.json").read_text())
    for row in data["reports"]:
        assert row["exit"] == 0 and report(row["offer"], row["observer"]) == row["expected_line"], row["offer"]["start"]
    for row in data["interruptions"]:
        computed = stopped(row["offer"], row["observer"])
        assert all(computed[k] == row[k] for k in computed), row["offer"]["start"]
    print(json.dumps({"status":"desk fragments reproduced, no private captures",
                      "exact-proposed-report-fragments":len(data["reports"]),
                      "exact-proposed-interruption-fragments":len(data["interruptions"]),
                      "ruled-call-scheduled-controls":3}, sort_keys=True))


if __name__ == "__main__":
    main()
