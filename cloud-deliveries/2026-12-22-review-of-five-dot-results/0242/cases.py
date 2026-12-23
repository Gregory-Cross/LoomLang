"""Smallest starts of the review, written as E3 programs. The entry is d with parameter p."""
POOL = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "n0": 0, "n1": 1, "n3": 3, "n7": 7,
        "a0": ["case", "a", 2, 0, "e"], "a17": ["case", "a", 2, 1, "n7"], "aa": ["case", "a", 2, 1, "a17"]}
HEAD_A0, HEAD_NONE = ["con", "a", 0, []], ["con", "option", 0, []]
V = lambda x: ["var", x]


def ruled(parameters, *rules):
    """Rules as (patterns, body, sites)."""
    sites = {}
    for _, _, more in rules:
        sites.update(more)
    return dict(parameters=parameters, sites=sites, rules=[dict(patterns=p, body=b) for p, b, _ in rules])


def start(name, given, grant, sites, root="r", select=("d", "entry", 1), **definitions):
    return dict(batch="V", start=name, context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(
        canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict(POOL), admissions=dict(h0=given), offered=["h0"], grant=dict(W=grant[0], C=grant[1]), declarations=[["a", 2]],
        builtin_pool=["e", "none"], selection=list(select),
        program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites), **definitions)))


def cases():
    p = ["local", "d.p"]
    one = ruled(["x"], ([HEAD_A0], "o", {"o": ["literal", "n1"]}))
    two = ruled(["x", "y"], ([HEAD_A0, V("u")], "o", {"o": ["local", "f.r0.u"]}))
    wrap = lambda payload: {"w": ["case", "a", 1, "wp"], "wp": payload}
    # Expected end: ("f", arguments) for a failure, and what is paid.
    yield start("one", "n0", (3, 0), {"r": ["call", "f", ["q"]], "q": p}, f=one), ("f", [0])
    yield start("one-short", "n0", (2, 0), {"r": ["call", "f", ["q"]], "q": p}, f=one), "work"
    yield start("same-twice", "n7", (4, 0), {"r": ["call", "f", ["q", "s"]], "q": p, "s": p}, f=two), ("f", [7, 7])
    # S3 K7b-5: the vector is the only holder of a block that the run made.
    yield start("fresh-twice", "n7", (10, 2), {"r": ["let", "w", "c"], **wrap(p), "c": ["call", "f", ["q", "s"]],
                "q": ["local", "d.r"], "s": ["local", "d.r"]}, f=two), ("f", ["a.1(7)", "a.1(7)"])
    # The argument is a field of a subject that nothing else holds, and itself made by the run.
    yield start("field-of-subject", "n7", (15, 4), {"r": ["case_of", "w", "a", [[1, "c"]], "z"], "w": ["case", "a", 1, "v"],
                "v": ["tuple", ["vp"]], "vp": p, "c": ["call", "f", ["q", "s"]], "q": ["local", "d.r.b0"], "s": ["local", "d.r.b0"],
                "z": ["literal", "n1"]}, f=two), ("f", ["⟨7⟩", "⟨7⟩"])
    # The failure is in argument 2 of g while argument 1, a fresh block, is held.
    yield start("second-argument", "n7", (9, 2), {"r": ["call", "g", ["w", "c"]], **wrap(p), "c": ["call", "f", ["q"]], "q": p}, f=one,
                g=dict(parameters=["x", "y"], root="o", sites={"o": ["local", "g.x"]})), ("f", [7])
    # Two self tail calls peel a.1(a.1(7)): the third head test fails on 7, not on the first argument.
    peel = ruled(["x"], ([["con", "a", 1, [V("u")]]], "t", {"t": ["call", "f", ["q"]], "q": ["local", "f.r0.u"]}))
    yield start("peel", "aa", (7, 0), {"r": ["call", "f", ["q"]], "q": p}, f=peel), ("f", [7])
    # The same jump, but the old parameter is the only holder of the wrapper and the new argument is its payload, made by the run.
    yield start("peel-fresh", "n7", (13, 4), {"r": ["call", "f", ["w"]], "w": ["case", "a", 1, "v"], "v": ["tuple", ["q"]], "q": p}, f=peel), ("f", ["⟨7⟩"])
    # The jump stands under a let and an arm in a rule: three binders and a parameter go before the move.
    nest = ruled(["x"], ([V("u")], "l", {"l": ["let", "m", "k"], "m": ["case", "a", 1, "mu"], "mu": ["literal", "n7"],
                 "k": ["case_of", "kl", "a", [[1, "t"]], "ze"], "kl": ["local", "f.l"], "t": ["call", "g", ["q", "s"]],
                 "q": ["local", "f.k.b0"], "s": ["local", "f.l"], "ze": ["literal", "n1"]}))
    yield start("nested-binders", "n7", (13, 2), {"r": ["call", "f", ["q"]], "q": p}, f=nest,
                g=ruled(["x", "y"], ([HEAD_A0, V("u")], "o", {"o": ["local", "g.r0.u"]}))), ("g", [7, "a.1(7)"])
    jumps = ruled(["x", "y"], ([V("u"), HEAD_NONE], "l", {"l": ["let", "m", "k"], "m": ["case", "a", 1, "mu"], "mu": ["literal", "n7"],
                  "k": ["case_of", "kl", "a", [[1, "t"]], "ze"], "kl": ["local", "f.l"], "t": ["call", "f", ["q", "s"]],
                  "q": ["local", "f.k.b0"], "s": ["local", "f.l"], "ze": ["literal", "n1"]}))
    yield start("jump-under-binders", "n7", (14, 2), {"r": ["call", "f", ["q", "z"]], "q": p, "z": ["literal", "none"]}, f=jumps), \
        ("f", [7, "a.1(7)"])
    # Order and completeness of heads. The first complete head is rule 1. Rule 0 binds at position 1 and fails at position 2.
    order = ruled(["x", "y"], ([V("u"), HEAD_A0], "o", {"o": ["literal", "n1"]}), ([V("u"), V("v")], "k", {"k": ["literal", "n3"]}),
                  ([V("u"), V("v")], "l", {"l": ["literal", "n7"]}))
    yield start("second-rule", "n7", (5, 0), {"r": ["call", "f", ["q", "s"]], "q": p, "s": p}, f=order), 3
    late = ruled(["x", "y"], ([V("u"), HEAD_A0], "o", {"o": ["literal", "n1"]}), ([HEAD_A0, V("v")], "k", {"k": ["literal", "n3"]}))
    yield start("two-rules-fail", "a17", (4, 0), {"r": ["call", "f", ["q", "s"]], "q": p, "s": p}, f=late), ("f", ["a.1(7)", "a.1(7)"])
    # A constructor head without a subpattern wants the empty tuple below the tag.
    yield start("tag-but-payload", "a17", (3, 0), {"r": ["call", "f", ["q"]], "q": p},
                f=ruled(["x"], ([["con", "a", 1, []]], "o", {"o": ["literal", "n1"]}))), ("f", ["a.1(7)"])
    # Two open subjects and an outer rule: the failure passes them all, without a cut line.
    yield start("open-subjects", "n7", (5, 0), {"r": ["call", "g", ["q"]], "q": p}, f=one, g=ruled(["x"], ([V("u")], "s1", {
                "s1": ["case_of", "s2", "a", [], "z1"], "s2": ["case_of", "c", "a", [], "z2"], "c": ["call", "f", ["b"]],
                "b": ["local", "g.r0.u"], "z1": ["literal", "n1"], "z2": ["literal", "n1"]}))), ("f", [7])
    # As one, with the failing call selected: the sample stays through the failure.
    yield start("selected-call", "n0", (9, 0), {"r": ["call", "f", ["q"]], "q": p}, f=one, select=("d", "r", 1)), ("f", [0])
