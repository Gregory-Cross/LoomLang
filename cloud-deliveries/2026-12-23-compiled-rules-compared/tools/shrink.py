"""Make a start with a fault smaller while the fault stays.  from shrink import shrink; shrink(document, test)
`test(document)` is True if the fault is still there. Each round tries: a definition less, a rule less, a site replaced by one of its children or by a
literal, a field, arm or else less, a parameter that nothing needs less, a pool entry or declaration less."""
import copy, json


def children(x):
    k = x[0]
    if k in ("local", "literal"):
        return []
    if k == "case_of":
        return [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] is not None else [])]
    return list(x[1] if k == "tuple" else x[2] if k in ("call", "prim") else x[3:] if k == "case" else x[1:])


def tidy(d):
    """Sites that no body reaches go, and so do pool entries that nothing names."""
    for f in d["program"]["definitions"].values():
        found, waiting = set(), [f["root"]] if "root" in f else [r["body"] for r in f["rules"]]
        while waiting:
            s = waiting.pop()
            if s not in found and s in f["sites"]:
                found.add(s); waiting += children(f["sites"][s])
        f["sites"] = {k: v for k, v in f["sites"].items() if k in found}
    used, waiting = set(), [*d["admissions"].values(), *d["builtin_pool"], *(x[1] for f in d["program"]["definitions"].values() for x in f["sites"].values() if x[0] == "literal")]
    while waiting:
        p = waiting.pop()
        if p not in used and p in d["pool"]:
            used.add(p); v = d["pool"][p]
            waiting += [] if type(v) is int else v[1] if v[0] == "tuple" else [v[4]]
    d["pool"] = {k: v for k, v in d["pool"].items() if k in used}
    return d


def smaller(d):
    P = lambda x: x["program"]["definitions"]
    for name in list(P(d)):
        if name != d["program"]["entry"]:
            e = copy.deepcopy(d); del P(e)[name]; yield e
    if d["builtin_pool"]:
        yield dict(copy.deepcopy(d), builtin_pool=[])
    for k in range(len(d["declarations"])):
        pairs = [list(p) for p in (d["declarations"].items() if isinstance(d["declarations"], dict) else d["declarations"])]
        yield dict(copy.deepcopy(d), declarations=pairs[:k] + pairs[k + 1:])
    for name, f in P(d).items():
        for k in range(len(f.get("rules", ()))):
            e = copy.deepcopy(d); g = P(e)[name]; del g["rules"][k]  # variables carry the rule's number in their names
            text = json.dumps(g["sites"])
            for n in range(k + 1, len(f["rules"])):
                text = text.replace(f'"{name}.r{n}.', f'"{name}.r{n-1}.')
            g["sites"] = json.loads(text); yield e
        for r, rule in enumerate(f.get("rules", ())):
            for j, p in enumerate(rule["patterns"]):
                if p[0] == "con":
                    e = copy.deepcopy(d); P(e)[name]["rules"][r]["patterns"][j] = p[3][0] if p[3] else ["var", "zz%d" % j]; yield e
        for j in range(len(f["parameters"])):
            if name == d["program"]["entry"]:
                continue
            e = copy.deepcopy(d); del P(e)[name]["parameters"][j]
            for r in P(e)[name].get("rules", ()):
                if j < len(r["patterns"]):
                    del r["patterns"][j]
            for g in P(e).values():
                for x in g["sites"].values():
                    if x[0] == "call" and x[1] == name:
                        del x[2][j]
            yield e
        for s, x in f["sites"].items():
            ch = children(x)
            for c in ch:
                e = copy.deepcopy(d); g = P(e)[name]; g["sites"][s] = g["sites"][c]
                if c != s:
                    yield e
            if x[0] != "literal":
                for p in d["pool"]:
                    if type(d["pool"][p]) is int or d["pool"][p][0] == "tuple":
                        e = copy.deepcopy(d); P(e)[name]["sites"][s] = ["literal", p]; yield e; break
            if x[0] == "tuple":
                for k in range(len(x[1])):
                    e = copy.deepcopy(d); del P(e)[name]["sites"][s][1][k]; yield e
            if x[0] == "case_of":
                for k in range(len(x[3])):
                    if k == len(x[3]) - 1:
                        e = copy.deepcopy(d); del P(e)[name]["sites"][s][3][k]; yield e
                if x[4] is not None:
                    e = copy.deepcopy(d); P(e)[name]["sites"][s][4] = None; yield e


def size(d):
    return len(json.dumps(d))


def shrink(d, test, most=4000):
    d, tries = tidy(copy.deepcopy(d)), 0
    if not test(d):
        raise ValueError("the fault isn't there")
    again = True
    while again and tries < most:
        again = False
        for e in smaller(d):
            tries += 1
            e = tidy(e)
            if size(e) < size(d) and test(e):
                d, again = e, True
                break
    return d
