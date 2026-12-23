#!/usr/bin/env python3
"""same_program.py LEAN_DUMP DOCUMENTS   Are the two terms of the theorems the two documents that run?

LEAN_DUMP is the output of Dump.lean (its last line, a wrong program, is optional). DOCUMENTS has one start per line. The
document is resolved here by the rules of PROGRAM-INPUT.md and EDITION.md: a local is counted from the innermost binder
outward, then parameters in written order; a branch binds the payload. Then single edits are planted in the documents,
one by one, at every place where a site can be changed; each must change the text. Exit 1 on a miss."""
import copy, json, sys

BUILT_IN = {"option": 2, "order": 3, "truth": 2}


def term(doc):
    pool, p = doc["pool"], doc["program"]
    names = list(p["definitions"])

    def value(label):
        v = pool[label]
        if isinstance(v, int):
            return str(v)
        if v[0] == "tuple":
            return "<" + " ".join(map(value, v[1])) + ">"
        return f"{v[1]}/{v[2]}.{v[3]}({value(v[4])})"

    def body(name):
        d, used = p["definitions"][name], []

        def go(o, scope):
            used.append(o)
            s, at = d["sites"][o], f"{name}.{o}"
            k = s[0]
            if k == "local":
                return f"[local {at} {scope.index(s[1])}]"
            if k == "literal":
                return f"[literal {at} {value(s[1])}]"
            if k == "call":
                return f"[call {at} {names.index(s[1])} {' '.join(go(c, scope) for c in s[2])}]"
            if k == "prim":
                return f"[prim {at} {s[1]} {' '.join(go(c, scope) for c in s[2])}]"
            if k in ("length", "get"):
                return f"[{k} {at} {' '.join(go(c, scope) for c in s[1:])}]"
            if k == "case_of":
                head, _, choice, arms, other = go(s[1], scope), 0, s[2], s[3], s[4]
                inner = " ".join(f"({j} {go(b, [f'{at}.b{n}', *scope])})" for n, (j, b) in enumerate(arms))
                return f"[case_of {at} {head} {choice}/{BUILT_IN[choice]} {inner} else {go(other, scope) if other else '-'}]"
            raise SystemExit("a form that neither program has: " + k)
        text = go(d["root"], [f"{name}.{x}" for x in d["parameters"]])
        assert sorted(used) == sorted(d["sites"]), "a site is used twice or never"
        return f"({name} {len(d['parameters'])} {text})"
    return f"declared {doc['declarations']} entry {names.index(p['entry'])} " + " ".join(map(body, names))


def edits(doc):
    """Every program that differs from this one in one written thing (where it still can be read)."""
    for name, d in doc["program"]["definitions"].items():
        for o, s in d["sites"].items():
            def new(site):
                e = copy.deepcopy(doc)
                e["program"]["definitions"][name]["sites"][o] = site
                return e
            if s[0] == "local":
                for x in d["parameters"]:
                    if f"{name}.{x}" != s[1]:
                        yield f"{name}.{o}: another variable", new(["local", f"{name}.{x}"])
            if s[0] == "literal":
                for l, v in doc["pool"].items():
                    if l != s[1]:
                        yield f"{name}.{o}: another literal", new(["literal", l])
            if s[0] == "prim":
                yield f"{name}.{o}: operands exchanged", new([s[0], s[1], s[2][::-1]])
                yield f"{name}.{o}: another operation", new([s[0], {"add": "sub", "sub": "compare", "compare": "add"}[s[1]], s[2]])
            if s[0] == "get":
                yield f"{name}.{o}: tuple and position exchanged", new([s[0], s[2], s[1]])
            if s[0] == "call":
                if len(s[2]) > 1:
                    yield f"{name}.{o}: arguments in another order", new([s[0], s[1], s[2][::-1]])
                for other in doc["program"]["definitions"]:
                    if other != s[1]:
                        yield f"{name}.{o}: another definition called", new([s[0], other, s[2]])
            if s[0] == "case_of":
                a = copy.deepcopy(s); a[3][0][0] = 2
                yield f"{name}.{o}: another branch number", new(a)
                b = copy.deepcopy(s); b[3][0][1], b[4] = b[4], b[3][0][1]
                yield f"{name}.{o}: branch and else exchanged", new(b)


lean = open(sys.argv[1]).read().splitlines()
docs = [json.loads(l) for l in open(sys.argv[2])]
bad = 0
for i, (doc, text) in enumerate(zip(docs, lean)):
    same = term(doc) == text
    bad += not same
    print(("same" if same else "DIFFERENT"), doc["program"]["entry"], f"{len(text)} characters")
    print("   ", term(doc))
    seen = missed = 0
    for title, e in edits(doc):
        seen += 1
        if term(e) == text:
            missed += 1
            print("    MISSED", title)
    print(f"    planted edits noticed {seen - missed} of {seen}")
    bad += missed or not seen
if len(lean) > 2:
    other = term(docs[0]) != lean[2]
    print("a wrong Lean term beside the right document:", "noticed" if other else "MISSED")
    bad += not other
sys.exit(1 if bad else 0)
