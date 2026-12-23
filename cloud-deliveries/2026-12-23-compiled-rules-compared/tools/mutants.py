"""python3 mutants.py OUT.jsonl FROM TO     what the compiler refuses in edition 3, against the evaluator.
Each start of gen.py gets one change (rarely two) in its program, choices, pool or context. Then there are four answers:
  the evaluator refuses the document (exit 2)   the compiler or the image must refuse too, with nothing printed
  the evaluator reports or runs (exit 0)        the image must print the same bytes
  the compiler refuses by a word of its own limits (LIMITS)   allowed, and counted by that word
  anything else                                 a difference"""
import collections, copy, json, random, sys, time
import rig, gen

LIMITS = ("a definition by rules that may not match not supported yet", "a case number beyond a machine word not supported yet", "so many copies of a shared operand not supported yet")


def constructors(d):
    """Every place [.., name, number, ..] of a constructor, head or analysis: (list, index of name, index of number or None)."""
    out = []
    for f in d["program"]["definitions"].values():
        for x in f["sites"].values():
            if x[0] == "case":
                out.append((x, 1, 2))
            elif x[0] == "case_of":
                out += [(x, 2, None), *((arm, None, 0) for arm in x[3])]
        for r in f.get("rules", ()):
            for p in r["patterns"]:
                while p[0] == "con":
                    out.append((p, 1, 2)); p = p[3][0] if p[3] else ["var", ""]
    return out


def mutate(d, r, kinds=None):
    """(name of the change, changed start) or None if this start has no place for it."""
    d = copy.deepcopy(d)
    P = d["program"]["definitions"]; entry = d["program"]["entry"]
    name = r.choice(list(P)); f = P[name]; sites = f["sites"]
    ruled = [n for n in P if "rules" in P[n]]
    s = r.choice(list(sites)); x = sites[s]
    pick = r.choice(kinds or KINDS)
    if pick == "local reads another name":
        x = r.choice([y for f in P.values() for y in f["sites"].values() if y[0] == "local"] or [None])
        names = [f"{n}.{p}" for n, f in P.items() for p in f["parameters"]] + [f"{n}.r{i}.{p[1]}" for n in ruled for i, q in enumerate(P[n]["rules"]) for p in q["patterns"] if p[0] == "var"] + [f"{n}.{o}" for n, f in P.items() for o in f["sites"]] + ["", "x", f"{name}.{s}.b0"]
        if not x: return None
        x[1] = r.choice(names)
    elif pick == "a site less":
        del sites[s]
    elif pick == "a site more":
        sites["extra"] = r.choice([["literal", next(iter(d["pool"]))], ["local", f"{name}.x"], ["tuple", []]])
    elif pick == "a child is another site":
        for i in range(1, len(x)):
            if isinstance(x[i], str) and x[0] in ("let", "case_of", "length", "get", "case") and x[i] in sites:
                x[i] = r.choice(list(sites)); break
            if isinstance(x[i], list) and x[i] and isinstance(x[i][0], str):
                x[i][r.randrange(len(x[i]))] = r.choice(list(sites)); break
        else: return None
    elif pick == "an argument more or less":
        x = r.choice([y for f in P.values() for y in f["sites"].values() if y[0] == "call"] or [None])
        if not x: return None
        x[2].pop() if r.random() < .6 else x[2].append(x[2][0])
    elif pick == "a call of another definition":
        x = r.choice([y for f in P.values() for y in f["sites"].values() if y[0] == "call"] or [None])
        if not x: return None
        x[1] = r.choice([*P, "nobody", entry])
    elif pick == "a head longer or shorter":
        if not ruled: return None
        q = r.choice(P[r.choice(ruled)]["rules"])["patterns"]
        q.pop() if q and r.random() < .5 else q.append(["var", "more"])
    elif pick == "one variable twice in a head":
        q = [q["patterns"] for n in ruled for q in P[n]["rules"] if sum("var" in json.dumps(p) for p in q["patterns"]) > 1]
        if not q: return None
        q = r.choice(q)
        ends = []
        for p in q:
            while p[0] == "con" and p[3]: p = p[3][0]
            if p[0] == "var": ends.append(p)
        if len(ends) < 2: return None
        ends[-1][1] = ends[0][1]
    elif pick == "a rule less":
        if not ruled: return None
        n = r.choice(ruled); g = P[n]; k = r.randrange(len(g["rules"])); del g["rules"][k]
        text = json.dumps(g["sites"])  # variables carry the rule's number
        for m in range(k + 1, len(g["rules"]) + 1):
            text = text.replace(json.dumps(f"{n}.r{m}.")[:-1], json.dumps(f"{n}.r{m-1}.")[:-1])
        g["sites"] = json.loads(text); prune(d)
    elif pick == "no head of variables only":
        if not ruled: return None
        for q in P[r.choice(ruled)]["rules"]:
            if q["patterns"] and all(p[0] == "var" for p in q["patterns"]):
                p = r.choice(q["patterns"]); p[:] = ["con", "option", r.randrange(2), [list(p)]]
    elif pick == "no rules at all":
        if not ruled: return None
        P[r.choice(ruled)]["rules"] = []; prune(d)
    elif pick in ("another choice name", "another number"):
        c = [y for y in constructors(d) if y[1 if pick == "another choice name" else 2] is not None]
        if not c: return None
        y, a, b = r.choice(c)
        if pick == "another choice name":
            y[a] = r.choice(["nowhere", "option", "order", "truth", "", *(n for n, _ in (d["declarations"].items() if isinstance(d["declarations"], dict) else d["declarations"]))])
        else:
            y[b] = r.choice([0, 1, 2, 3, 5, 100, 2**63, 2**64 - 1, 2**64, 2**65])
    elif pick == "an arm twice or less, or no else":
        c = [y for f in P.values() for y in f["sites"].values() if y[0] == "case_of" and (y[3] or y[4] is not None)]
        if not c: return None
        y = r.choice(c)
        if y[4] is not None and (not y[3] or r.random() < .6):
            sites_of = next(f["sites"] for f in P.values() if any(z is y for z in f["sites"].values()))
            y[4] = None; prune(d)
        elif len(y[3]) > 1 and r.random() < .5:
            y[3][-1][0] = y[3][0][0]
        else:
            y[3].pop(); prune(d)
    elif pick == "a declaration changed":
        pairs = [list(p) for p in (d["declarations"].items() if isinstance(d["declarations"], dict) else d["declarations"])]
        p = r.choice(pairs)
        way = r.randrange(6)
        if way == 0: pairs.remove(p)
        elif way == 1: p[1] = r.choice([0, 1, p[1] + 1])
        elif way == 2: pairs.append(list(p))
        elif way == 3: pairs.append(["option", 2])
        elif way == 4: p[0] = r.choice(["a.b", "", "a(", "x,y", "\u27e8"])
        else: pairs.append(["unused", 0])
        d["declarations"] = pairs
    elif pick == "a parameter name":
        n = r.choice(list(P)); q = P[n]["parameters"]
        if not q: return None
        q[-1] = r.choice(["", "entry", q[0], "a.b", next(iter(P[n]["sites"])), "new"])
    elif pick == "a variable name":
        q = [p for n in ruled for q in P[n]["rules"] for p in q["patterns"] if p[0] == "var"]
        if not q: return None
        r.choice(q)[1] = r.choice(["", "entry", "a.b", "b0", "new"])
    elif pick == "a definition without parameters":
        g = dict(parameters=[], rules=[dict(patterns=[], body=f"q{i}") for i in range(r.randrange(1, 4))]) if r.random() < .7 else dict(parameters=[], root="q0")
        k = len(g.get("rules", "1"))
        lit = lambda: ["literal", r.choice(list(d["pool"]))]
        g["sites"] = {f"q{i}": r.choice([lit(), ["tuple", [f"t{i}"]], ["let", f"t{i}", f"u{i}"], ["case_of", f"t{i}", "option", [[1, f"u{i}"]], None if r.random() < .3 else f"w{i}"], ["call", "zero", []]]) for i in range(k)}
        for i in range(k):
            g["sites"].update({f"t{i}": lit(), f"u{i}": ["local", f"zero.q{i}" + (".b0" if g["sites"][f"q{i}"][0] == "case_of" else "")], f"w{i}": lit()})
        P["zero"] = g; prune(d)
    elif pick == "a pool entry":
        k = r.choice(list(d["pool"])); v = d["pool"][k]
        d["pool"][k] = r.choice([v if type(v) is int else ["tuple", [k]], 7, ["tuple", ["gone"]], ["case", "nowhere", 2, 0, "e"], ["case", "option", 3, 1, "e"], ["case", "option", 2, 2, "e"], "v", ["tuple", []]])
    elif pick == "a member of the start":
        way = r.randrange(8)
        if way == 0: del d["grant"]["W"]
        elif way == 1: d["offered"] = ["other"]
        elif way == 2: d["context"]["export"] = "a"
        elif way == 3: d["context"]["schedule"] = dict(selection=[r.choice(list(P)), r.choice(list(sites)), r.choice([0, 1, 2])], after=r.choice(["hold", "before-quote", "commit", "later"]), cause="c")
        elif way == 4: d["selection"][1] = r.choice(list(sites))
        elif way == 5: d["selection"][2] = 0
        elif way == 6: d["builtin_pool"] = [r.choice([*d["pool"], "gone"])]
        else: d["context"]["descriptors"]["profile"] = r.choice(["a3a-pair", "a3c-pair"])
    elif pick == "rules and a root":
        if not ruled: return None
        P[ruled[0]]["root"] = next(iter(P[ruled[0]]["sites"]))
    elif pick == "the entry by rules":
        g = P[entry]
        P[entry] = dict(parameters=g["parameters"], rules=[dict(patterns=[["var", "x"]], body=g["root"])],
                        sites=json.loads(json.dumps(g["sites"]).replace(json.dumps(f"{entry}.{g['parameters'][0]}"), json.dumps(f"{entry}.r0.x"))))
    elif pick == "an operand is an analysis":
        n = r.choice(list(P)); g = P[n]
        g["sites"].update(zz0=["length", "zz1"], zz1=["case_of", "zz2", "option", [], "zz3"], zz2=["literal", next(iter(d["pool"]))], zz3=["literal", next(iter(d["pool"]))])
        if "root" in g: g["root"] = "zz0"
        else: r.choice(g["rules"] or [{}])["body"] = "zz0"
        prune(d)
    elif pick == "two readings of one spelling":
        if not ruled: return None
        n = r.choice(ruled); g = P[n]
        g["sites"].update(r0=["case_of", "zz1", "option", [[1, "zz2"]], "zz3"], zz1=["literal", next(iter(d["pool"]))], zz2=["local", f"{n}.r0.b0"], zz3=["literal", next(iter(d["pool"]))])
        g["rules"][0]["body"] = "r0"
        if g["rules"][0]["patterns"] and r.random() < .5:
            g["rules"][0]["patterns"][0] = ["var", "b0"]
        prune(d)
    return pick, d


def prune(d):
    import shrink
    pool, admissions = d["pool"], d["admissions"]
    shrink.tidy(d); d["pool"] = pool


KINDS = ("local reads another name", "a site less", "a site more", "a child is another site", "an argument more or less", "a call of another definition", "a head longer or shorter",
         "one variable twice in a head", "a rule less", "no head of variables only", "no rules at all", "another choice name", "another number", "an arm twice or less, or no else",
         "a declaration changed", "a parameter name", "a variable name", "a definition without parameters", "a pool entry", "a member of the start", "rules and a root", "the entry by rules",
         "an operand is an analysis", "two readings of one spelling", "another number", "another choice name", "a declaration changed", "a member of the start")


AGAIN = ("a rule less", "no rules at all", "the entry by rules", "a definition without parameters")  # from seed 3000 on


def made(seed):
    r = random.Random(f"mutant {seed}")
    while True:
        try:
            m = mutate(gen.start(seed, "plain" if seed % 3 else "middle"), r, AGAIN if seed >= 3000 else None)
        except KeyError:
            m = None
        if m:
            m[1]["start"] = f"mutant-{seed}"
            return m


def one(seed):
    pick, d = made(seed)
    try:
        faults, refs = rig.compare(rig.raw(d), modes=rig.MODES[seed % 2:][:1])
    except (KeyError, IndexError, TypeError, AttributeError, RecursionError, RuntimeError) as e:
        return dict(seed=seed, kind=pick, answer="DIFFERENCE", why="the compiler fails with " + repr(e)[:200])
    code, out, err = refs["ordinary"]
    words = [w for _, o, w in faults if o == "refused"]
    if words:
        answer = "both refuse" if code == 2 else "limit: " + words[0] if words[0] in LIMITS else "DIFFERENCE"
    elif faults:
        answer = "DIFFERENCE"
    else:
        answer = "both refuse, the image itself" if code == 2 else "same report" if b'"kind":"pre-entry"' in out or b'"kind":"pre-entry"' in refs["linked-exact"][1] else "same run"
    return dict(seed=seed, kind=pick, answer=answer, why=(words or [str(faults[:1])])[0][:200] if words or faults else "", said=err.decode(errors="replace")[:140],
                cause=json.loads(out)["report"]["cause"] if out.count(b"\n") == 1 and code == 0 and b'"pre-entry"' in out else "")


if __name__ == "__main__":
    t0, c = time.time(), collections.Counter()
    with rig.pool(3) as p, open(sys.argv[1], "a") as f:
        for row in p.map(one, range(int(sys.argv[2]), int(sys.argv[3])), chunksize=4):
            f.write(json.dumps(row) + "\n"); c[row["answer"]] += 1
            if row["answer"] == "DIFFERENCE" and c["DIFFERENCE"] < 40:
                print(row["seed"], row["kind"], "|", row["why"], "|", row["said"])
    print(dict(c), round(time.time() - t0), "s")
