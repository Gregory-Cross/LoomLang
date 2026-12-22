"""Finite law-driven observations and proposed inputs for the printer audit."""
from copy import deepcopy
import json
from pathlib import Path


E = {"option": 2, "order": 3, "truth": 2}
BASE = Path(__file__).resolve().parent


def fixture(start, pool, *, root="r", sites=None, offered="n", selected=("d", "r", 1),
            grant=None, profile="a3a-pair", declarations=(), schedule="no-external-interruption",
            definitions=None, builtin=()):
    if sites is None:
        sites = {"r": ["local", "d.x"]}
    return {
        "batch": "D19", "start": start,
        "context": {"admission": "A0", "admission_map": "A0", "build": "B0",
                    "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                    "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"},
        "pool": pool,
        "admissions": {"h": offered}, "offered": ["h"], "grant": {"W": 2, "C": 0} if grant is None else grant,
        "declarations": list(declarations),
        "program": {"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": root, "sites": sites},
                                                  **(definitions or {})}},
        "selection": list(selected),
        "builtin_pool": list(builtin),
    }


def paid(site, ref=None, interned=None):
    r = {"kind": "private-event", "site": site, "terminal": "commit"}
    if ref is not None:
        r["reference"] = ref
    if interned is not None:
        r["interned"] = interned
    return r


def returned(ref):
    return {"kind": "returned", "ref": ref}


def metered(f, outcome, final, sample=None, prefix=None, **overrides):
    """Supply the terminal semantic input explicitly; not a compiler run."""
    pool = deepcopy(f["pool"])
    admit = f["admissions"].get(f["offered"][0])
    pool.setdefault("@empty", ["tuple", []])
    pool.setdefault("@none", ["case", "option", 2, 0, "@empty"])
    names = {"@empty": ["builtin", "empty-tuple"], "@none": ["builtin", "none"]}
    for ref in pool:
        if type(pool[ref]) is int and pool[ref] == 0:
            names[ref] = ["canonical", "natural-zero"]
    context = dict(offered=f["offered"], choices={**E, **dict(f["declarations"])},
                   selection=f["selection"], entry=f["program"]["entry"], grant=f["grant"],
                   schedule=f["context"]["schedule"],
                   admitted_input=names.get(admit, ["pool", admit]))
    if any(type(v) is int and v == 0 for v in pool.values()):
        context["canonical_zero"] = ["canonical", "natural-zero"]
    if f["context"]["descriptors"]["profile"] == "a3b-pair":
        h = {}
        for name, spec in f["program"]["definitions"].items():
            if "rules" in spec:
                h[name] = ("all-variable-head" if any(all(p[0] == "var" for p in row["patterns"])
                                                     for row in spec["rules"]) else "coverage-unestablished")
        context["meaning_manifest"] = {
            "head_coverage": h, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in h.values() else [],
        }
    return {"batch": f["batch"], "start": f["start"], "pool": pool,
            "names": names, "context": context, "offered_ref": admit,
            "end": outcome, "final": final, "selected": sample,
            "prefix": [paid("d.entry"), paid("d.r")] if prefix is None else prefix, **overrides}


def deliberate():
    inputs, states = {}, {}
    def set_(f, *args, **kw):
        inputs[f["start"]] = f
        states[f["start"]] = metered(f, *args, **kw)
    set_(fixture("H01", {"n": 4294967296}, selected=("d", "entry", 1), grant={"W": 4, "C": 0}),
         returned("n"), [2, 0], [[1, 0], [3, 0]])
    set_(fixture("H02", {"n": 0, "v": 18446744073709551616}, sites={"r": ["literal", "v"]}),
         returned("v"), [0, 0], [[1, 0], [0, 0]])
    set_(fixture("H03", {"n": 5}, sites={"r": ["tuple", []]}, grant={"W": 2, "C": 1}),
         returned("@empty"), [0, 0], [[1, 1], [0, 0]],
         [paid("d.entry"), paid("d.r", ["builtin", "empty-tuple"], True)])
    set_(fixture("H04", {"n": ["tuple", ["c", "c"]], "c": ["case", "a", 2, 0, "q"], "q": 2},
                 declarations=[("a", 2)]), returned("n"), [0, 0], [[1, 0], [0, 0]])
    set_(fixture("H05", {"n": ["tuple", ["c0", "c1", "c2"]], "c0": ["case", "a", 2, 0, "q"],
                         "c1": ["case", "a", 2, 1, "q"], "c2": ["case", "b", 1, 0, "q"], "q": 5},
                 declarations=[("a", 2), ("b", 1)]), returned("n"), [0, 0], [[1, 0], [0, 0]])
    set_(fixture("H06", {"n": ["case", "a", 1, 0, "t"], "t": ["tuple", ["c"]],
                         "c": ["case", "a", 1, 0, "e"], "e": ["tuple", []]},
                 declarations=[("a", 1)], selected=("d", "r", 2), grant={"W": 5, "C": 0}),
         returned("n"), [3, 0])
    # The parameter name x cannot equal a site; the first child is named u.
    t = {"t": ["tuple", ["u", "y"]], "u": ["local", "d.x"], "y": ["literal", "n"]}
    f = fixture("H07", {"n": 5}, root="t", sites=t, selected=("d", "entry", 1), grant={"W": 5, "C": 3},
                schedule={"selection": ["d", "y", 1], "after": "hold", "cause": "memory"})
    set_(f, {"kind": "host-stop", "cause": "memory"}, [3, 3], [[1, 0], [4, 3]],
         [paid("d.entry"), paid("d.u"), {"kind": "private-event", "site": "d.y", "terminal": {"stop": "hold"},
                                         "committed_prefix": 2, "committed_pair": [2, 0],
                                         "outstanding_at_stop": [1, 0], "releases": 1}])
    f = fixture("H08", {"n": 5}, root="t", sites=t, selected=("d", "t", 1), grant={"W": 11, "C": 4})
    set_(f, {"kind": "cut", "axis": "work"}, [8, 4], None,
         [paid("d.entry"), paid("d.u"), paid("d.y"), {"kind": "private-event", "site": "d.t", "terminal": "cut"}])
    # Unequal field order, repeated case and its natural leaves. This is an acyclic DAG.
    set_(fixture("P01", {"n": ["tuple", ["c", "c"]], "c": ["case", "a", 2, 1, "q"], "q": ["tuple", ["m", "j"]],
                         "m": 7, "j": 9}, declarations=[("a", 2)]),
         returned("n"), [0, 0], [[1, 0], [0, 0]])
    # Native-width boundaries and logical names.
    set_(fixture("P02", {"n": 0}, selected=("d", "entry", 1)), returned("n"), [0, 0], [[1, 0], [1, 0]])
    set_(fixture("P03", {"n": 31, "empty": ["tuple", []]}, sites={"r": ["literal", "empty"]}),
         returned("empty"), [0, 0], [[1, 0], [0, 0]], [paid("d.entry"), paid("d.r", ["pool", "empty"])])
    n = "é" * 257 + "Ω"
    q = "é" * 256 + "e\u0301Ω"
    set_(fixture("P04", {n: ["tuple", ["c", "q"]], "c": ["case", n, 1, 0, "v"],
                         "q": ["case", q, 1, 0, "v"], "v": 0}, offered=n,
                 declarations=[(n, 1), (q, 1)]), returned(n), [0, 0], [[1, 0], [0, 0]])
    set_(fixture("P05", {"n": ["tuple", ["q"]], "q": 2, "v": 5}, sites={"r": ["literal", "v"]}),
         returned("v"), [0, 0], [[1, 0], [0, 0]])
    rule = {"parameters": ["u", "v", "w", "q"], "sites": {"b": ["literal", "s"]},
            "rules": [{"patterns": [["con", "b", 0, []], ["var", "A"], ["var", "B"], ["var", "C"]], "body": "b"}]}
    fs = {"r": ["call", "f", ["a", "b", "c", "d"]], "a": ["local", "d.x"], "b": ["local", "d.x"],
          "c": ["literal", "z"], "d": ["literal", "s"]}
    f = fixture("P06", {"n": ["case", "a", 1, 0, "s"], "s": 3, "z": (1 << 64) + 3},
                profile="a3b-pair", sites=fs, declarations=[("a", 1), ("b", 1)], definitions={"f": rule},
                grant={"W": 6, "C": 0})
    set_(f, {"kind": "failed", "definition": "f", "refs": ["n", "n", "z", "s"]},
         [0, 0], [[1, 0], [0, 0]], [paid("d.entry"), paid("d.a"), paid("d.b"), paid("d.c"), paid("d.d"),
                                     paid("d.r"), {"kind": "private-structure", "phase": "unmatched", "site": "d.r"}])
    f = fixture("P07", {"n": 5}, root="t", sites=t, selected=("d", "t", 1), grant={"W": 12, "C": 3},
                schedule={"selection": ["d", "t", 1], "after": "hold", "cause": "memory"})
    set_(f, {"kind": "host-stop", "cause": "memory"}, [9, 3], None,
         [paid("d.entry"), paid("d.u"), paid("d.y"), {"kind": "private-event", "site": "d.t", "terminal": {"stop": "hold"},
                                                      "committed_prefix": 3, "committed_pair": [3, 0],
                                                      "outstanding_at_stop": [9, 3], "releases": 1}],
         before_cleanup=[0, 0])
    f = deepcopy(f)
    f["start"] = "P08"
    f["context"]["schedule"]["after"] = "commit"
    set_(f, {"kind": "host-stop", "cause": "memory"}, [0, 0], [[9, 3], [0, 0]],
         [paid("d.entry"), paid("d.u"), paid("d.y"), {"kind": "private-event", "site": "d.t",
                                                     "terminal": {"commit": [9, 3], "stop": "commit"},
                                                     "committed_prefix": 4, "committed_pair": [12, 3],
                                                     "outstanding_at_stop": [0, 0], "releases": 0}])
    an = {"r": ["case_of", "s", "a", [], "a0"], "s": ["case_of", "v", "a", [], "a1"],
          "v": ["local", "d.x"], "a0": ["literal", "n"], "a1": ["literal", "n"]}
    f = fixture("P09", {"n": 1}, sites=an, profile="a3b-pair", declarations=[("a", 1)],
                schedule={"selection": ["d", "v", 1], "after": "before-quote", "cause": "memory"},
                selected=("d", "v", 1), grant={"W": 5, "C": 0})
    set_(f, {"kind": "host-stop", "cause": "memory"}, [4, 0], None,
         [paid("d.entry"), {"kind": "private-structure", "phase": "analysis-enter", "site": "d.r"},
          {"kind": "private-structure", "phase": "analysis-enter", "site": "d.s"},
          {"kind": "private-event", "site": "d.v", "terminal": {"stop": "before-quote"},
           "committed_prefix": 1, "committed_pair": [1, 0], "outstanding_at_stop": [0, 0], "releases": 0}],
         pending_cuts=["d.r", "d.s"])
    # An E3 document with one construction short at a (1,1) tuple formation.
    set_(fixture("P10", {"n": 1}, sites={"r": ["tuple", []]}, grant={"W": 2, "C": 0}),
         {"kind": "cut", "axis": "construction"}, [1, 0], None, [paid("d.entry"), {"kind": "private-event",
                                                                                  "site": "d.r", "terminal": "cut"}])
    # Same formed content twice; no seeded zero. Entry, let initializer (tuple(2)),
    # second tuple(2), forward. Both tuple events pay the same pair [4,2].
    fs = {"r": ["let", "a", "b"], "a": ["tuple", ["c"]], "b": ["tuple", ["e"]],
          "c": ["literal", "n"], "e": ["literal", "n"]}
    f = fixture("P11", {"n": 2}, sites=fs, selected=("d", "b", 1), grant={"W": 11, "C": 4})
    s = metered(f, returned("@v"), [0, 0], [[4, 2], [0, 0]],
                [paid("d.entry"), paid("d.c"), paid("d.a", ["formed", 1], False),
                 {"kind": "private-structure", "phase": "let-extension", "site": "d.r"},
                 paid("d.e"), paid("d.b", ["formed", 1], True)])
    s["pool"]["@v"] = ["tuple", ["n"]]
    s["names"]["@v"] = ["formed", 1]
    inputs["P11"], states["P11"] = f, s
    f = fixture("P12", {"n": 1, "m": 2}, sites={"r": ["prim", "sub", ["a", "b"]],
                                                 "a": ["literal", "n"], "b": ["literal", "m"]},
                grant={"W": 25, "C": 1})
    # 1+2+1+4*bits(2*(1+2+2))+2*3 = 26 work, plus three prior events = 29.
    f["grant"]["W"] = 29
    s = metered(f, returned("@v"), [0, 0], [[26, 1], [0, 0]],
                [paid("d.entry"), paid("d.a"), paid("d.b"), paid("d.r", ["formed", 1], False)])
    s["pool"]["@v"], s["names"]["@v"] = 0, ["formed", 1]
    inputs["P12"], states["P12"] = f, s
    # Distinguish UTF-16 code-unit key order from UTF-8. Distinct declaration names are valid.
    set_(fixture("P13", {"n": 1}, declarations=[("\U00010000", 1), ("\ue000", 1)]),
         returned("n"), [0, 0], [[1, 0], [0, 0]])
    return inputs, states


def preentries():
    inputs, states = {}, {}
    f0 = fixture("unused", {"n": 1})
    for i in range(1, 9):
        f = deepcopy(f0)
        f["start"] = start = "E" + str(i).zfill(2)
        selection = f["selection"]
        if i in (1, 2):
            del f["grant"]["C" if i == 1 else "W"]
            category, cause, loc, ext = "configuration", "missing-required-grant", {"kind": "export", "export": "b"}, {}
        elif i in (3, 4, 5):
            selection[:] = ["d", {3: "n", 4: "z", 5: "n"}[i], 0 if i == 3 else 1]
            category = "configuration" if i < 5 else "admission"
            cause = {3: "visit-zero", 4: "unknown-occurrence", 5: "structural-selection"}[i]
            loc, ext = {"kind": "selection", "selection": selection}, {}
            f["program"]["definitions"]["d"].update(root="n", sites=(
                {"n": ["let", "u", "v"], "u": ["local", "d.x"], "v": ["local", "d.n"]}
                if i == 5 else {"n": ["local", "d.x"]}
            ))
        elif i == 6:
            f["admissions"] = {}
            category, cause = "admission", "unadmitted-handle"
            loc, ext = {"kind": "handle", "admission_map": "A0", "offered": ["h"]}, {}
        else:
            category = "admission"
            cause = "duplicate-choice-declaration" if i == 7 else "built-in-choice-redeclared"
            f["declarations"] = [["a", 1], ["a", 2]] if i == 7 else [["truth", 2]]
            loc, ext = {"kind": "declaration", "declaration_position": int(i == 7)}, {"choice": "a" if i == 7 else "truth"}
        report = dict(category=category, cause=cause, detail=cause, phase="pre-entry",
                      subject=dict(kind="program", program="P"), locus=loc, **ext)
        inputs[start] = f
        states[start] = {"batch": "D19", "start": start, "end": {"kind": "pre-entry", "report": report}}
    f = deepcopy(inputs["E03"])
    del f["grant"]["W"]
    f["start"] = "E09"
    inputs["E09"], states["E09"] = f, {"batch": "D19", "start": "E09", "end": {"kind": "tool_error"}, "exit": 2}
    f = fixture("E10", {"n": ["case", "a", 1, 0, "t"], "t": ["tuple", ["n"]]}, declarations=[("a", 1)])
    inputs["E10"], states["E10"] = f, {"batch": "D19", "start": "E10", "end": {"kind": "tool_error"}, "exit": 2}
    return inputs, states


def transport(existing):
    states = {}
    for start, kind, receive in [("M01", "delivery", 64), ("M02", "storage", None),
                                 ("M03", "internal", None), ("M04", "delivery", "all")]:
        s = deepcopy(existing["P01"])
        s["start"], s["delivery"] = start, {"kind": kind}
        if type(receive) is int:
            s["delivery"]["receive"] = receive
        states[start] = s
    s = deepcopy(existing["P01"])
    s["start"] = "M05"
    # Generated/received output string controls only; the input grammar has no escapes.
    s["context"]["schedule"] = {"selection": ["d", "r", 1], "after": "commit", "cause": 'say "x" \\'}
    states["M05"] = s
    states["M06"] = {"batch": "D19", "start": "M06", "end": {"kind": "held"}}
    return states


def old_b6(source):
    """Narrow evaluator for the closed B6 catalogue only, never an E3 byte oracle.

    B6 G01–G38; G39 uses the copy rule of CASES-EARLY-LINKED.md lines 7–12.
    For the old refusal envelope only absence of projection is asserted here.
    """
    docs = json.loads((source / "reference/ocaml/b6-program-starts.json").read_text())
    g39 = deepcopy(docs[0])
    g39.update(start="G39", selection=["d0", "n3", 1])
    docs += [g39]
    states = {}
    for f in docs:
        sid = "B6/" + f["start"]
        decls = f["declarations"]
        counts, rejected = dict(E), False
        for key, val in decls:
            if key in counts:
                rejected = True
            counts[key] = val
        pool = deepcopy(f["pool"])
        definition = f["program"]["definitions"]["d0"]
        read_refs = [node[1] for node in definition["sites"].values() if node[0] == "literal"]
        off = f["admissions"].get(f["offered"][0])
        if off is None or set(f["grant"]) != {"W", "C"}:
            rejected = True
        else:
            read_refs.append(off)
        # Fixed finite B6 pool only; count bad roots even at an unreachable literal.
        def root_check(k, depth=0):
            if depth > 32:
                raise ValueError("CAPPED historical root")
            v = pool[k]
            if type(v) is int:
                return True
            if v[0] == "tuple":
                return all(root_check(a, depth + 1) for a in v[1])
            return v[0] == "case" and v[2] == counts.get(v[1]) and 0 <= v[3] < v[2] and root_check(v[4], depth + 1)
        if not all(root_check(k) for k in read_refs):
            rejected = True
        for node in definition["sites"].values():
            if node[0] == "case_of":
                nums = [a[0] for a in node[3]]
                count = counts.get(node[2], 0)
                if not count or any(not 0 <= i < count for i in nums) or len(nums) != len(set(nums)) or (
                    node[4] is None and len(nums) != count
                ):
                    rejected = True
            if node[0] == "case" and not 0 <= node[2] < counts.get(node[1], 0):
                rejected = True
        if rejected:
            states[sid] = {"batch": "B6", "start": f["start"], "end": {"kind": "held"}}
            continue
        balance = [f["grant"]["W"], f["grant"]["C"]]
        sample, track, visits = None, [], {}
        class Cut(Exception):
            pass
        def spend(site, w=1, c=0):
            nonlocal sample
            visit = visits.get(site, 0) + 1
            visits[site] = visit
            if w > balance[0] or c > balance[1]:
                track.append({"kind": "private-event", "site": "d0." + site, "terminal": "cut"})
                raise Cut("work" if w > balance[0] else "construction")
            balance[0] -= w
            balance[1] -= c
            track.append(paid("d0." + site))
            if f["selection"] == ["d0", site, visit]:
                sample = [[w, c], list(balance)]
        def go(site, env):
            node = definition["sites"][site]
            kind = node[0]
            if kind in ("literal", "local"):
                spend(site)
                return env[node[1]] if kind == "local" else node[1]
            if kind == "let":
                v = go(node[1], env)
                track.append({"kind": "private-structure", "phase": "let-extension", "site": "d0." + site})
                return go(node[2], {**env, ("d0." + site): v})
            if kind == "case":
                ref = go(node[3], env)
                v = pool[ref]
                if type(v) is not int:
                    raise ValueError("unexpected B6 formation payload")
                spend(site, max(v.bit_length(), 1) + 2, 2)
                val = ["case", node[1], counts[node[1]], node[2], ref]
                for key, value in pool.items():
                    if value == val:
                        return key
                k = "@new:" + site
                pool[k] = val
                return k
            if kind == "case_of":
                track.append({"kind": "private-structure", "phase": "analysis-enter", "site": "d0." + site})
                try:
                    v = pool[go(node[1], env)]
                except Cut:
                    track.append({"kind": "private-structure", "phase": "analysis-subject-cut", "site": "d0." + site})
                    raise
                track.append({"kind": "private-structure", "phase": "analysis-select", "site": "d0." + site})
                if type(v) is int or v[0] != "case" or v[1] != node[2] or v[2] != counts[node[2]]:
                    return "v6"
                for j, (ordinal, dest) in enumerate(node[3]):
                    if v[3] == ordinal:
                        return go(dest, {**env, "d0." + site + ".b" + str(j): v[4]})
                return go(node[4], env)
            raise ValueError(node)
        try:
            spend("entry")
            out = returned(go(definition["root"], {"d0.p0": off}))
        except Cut as e:
            out = {"kind": "cut", "axis": str(e)}
        ff = deepcopy(f)
        ff["pool"] = pool
        states[sid] = metered(ff, out, balance, sample, track)
    return states


def collect(inputs_root):
    p, q = deliberate()
    pre, rr = preentries()
    q.update(rr)
    q.update(transport(q))
    q.update(old_b6(inputs_root))
    return {**p, **pre}, q


def modes(state):
    """Only linked observer sees selection-only refusal ground, E3:102."""
    if state["start"] in ("E03", "E04", "E05", "E09"):
        return ("linked-exact",)
    return ("ordinary", "linked-exact")
