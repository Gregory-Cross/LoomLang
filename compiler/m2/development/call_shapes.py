"""A-1b and A-1c shape cases. Mutations reach the named stage directly."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "machine"))
import calls as c


def fixture(profile="b3-pair"):
    return {"context": {"descriptors": {"profile": profile}}, "program": {
        "entry": "d0", "definitions": {
            "d0": {"parameters": ["p0"], "root": "r", "sites": {
                "x": ["local", "d0.p0"], "y": ["local", "d0.p0"], "r": ["call", "d1", ["x", "y"]]}},
            "d1": {"parameters": ["p0", "p1"], "root": "r", "sites": {"r": ["local", "d1.p1"]}},
        },
    }}


def nested_fixture():
    data = fixture("b13-pair")
    data["reading"] = "metered"
    definitions = data["program"]["definitions"]
    definitions["d1"] = {"parameters": ["p0"], "root": "r", "sites": {"r": ["local", "d1.p0"]}}
    definitions["d2"] = {"parameters": ["p0"], "root": "r", "sites": {"r": ["local", "d2.p0"]}}
    definitions["d0"]["sites"].update({"inner": ["call", "d1", ["x"]],
                                        "sub": ["prim", "sub", ["inner", "y"]],
                                        "r": ["call", "d2", ["sub"]]})
    return data


def reject(results, name, expected, function, *args):
    try:
        function(*args)
    except ValueError as fault:
        c.require(str(fault).startswith(expected), f"{name}: expected {expected}, got {fault}")
        results[name] = str(fault)
    else:
        raise ValueError(f"{name}: accepted")


def let_cases(results):
    data = nested_fixture()
    sites = data["program"]["definitions"]["d0"]["sites"]
    del sites["sub"]
    sites.update(binding=["let", "inner", "y"], y=["local", "d0.binding"],
                 r=["call", "d2", ["binding"]])
    source, manifest = c.emit(c.encode(data), "production")
    c.require(manifest["set_bound"] == 2 and manifest["position_bound"] == 2
              and manifest["bounds"]["d0"]["sets"] == 2 and not manifest["missing"],
              "nesting through let bounds")
    c.require(manifest["generated"] == c.digest(source), "let generated binding")
    results["nesting through let"] = manifest["bounds"]

    outside = deepcopy(data)
    outside["program"]["definitions"]["d0"]["sites"]["x"] = ["local", "d0.binding"]
    reject(results, "binder outside body", "Name foreign binder", c.resolve, c.read(outside))
    foreign = deepcopy(data)
    foreign["program"]["definitions"]["d1"]["sites"]["r"] = ["local", "d0.binding"]
    reject(results, "binder in another definition", "Name foreign binder", c.resolve, c.read(foreign))
    missing = deepcopy(data)
    del missing["program"]["definitions"]["d0"]["sites"]["y"]
    reject(results, "missing let child", "Read child", c.read, missing)


def release_cases(results, definitions, nodes, code, metadata, rows, bodies):
    callee = bodies[1]
    upper = callee.index("if(!a1_release(r,&f,1,false)) return false;")
    lower = callee.index("if(!a1_release(r,&f,0,false)) return false;")
    c.require(lower == upper + 1, "adjacent parameter releases")
    cases = {
        "exchanged": [callee[lower], callee[upper]],
        "repeated": [callee[upper], callee[upper], callee[lower]],
        "omitted": [callee[lower]],
        "wrong cell": [callee[upper].replace(",1,", ",2,"), callee[lower]],
        "cleanup on normal path": [callee[upper].replace(",false)", ",true)"), callee[lower]],
    }
    for name, releases in cases.items():
        mutated = (bodies[0], [*callee[:upper], *releases, *callee[lower+1:]])
        reject(results, "Print release " + name, "Print instructions", c.print_check,
               definitions, nodes, code, metadata, rows, mutated)
    release = callee[upper]
    for name, extra in (
        ("parenthesized release", [release.replace("a1_release", "(a1_release)")]),
        ("commented release", [release.replace("a1_release", "a1_release/**/")]),
        ("guarded release", ["if (0)"]),
        ("guarded duplicate", ["if (0)", release]),
        ("unknown statement", ["(void)0;"]),
    ):
        changed = deepcopy(bodies)
        changed[1][upper:upper] = extra
        reject(results, "Print " + name, "Print instructions outside sequence", c.print_check,
               definitions, nodes, code, metadata, rows, changed)
    for f, definition in enumerate(definitions):
        for j in range(3 if f else 2):
            changed = deepcopy(bodies)
            changed[f][j] += " /* changed */"
            reject(results, f"Print opening {f} line {j}", "Print opening", c.print_check,
                   definitions, nodes, code, metadata, rows, changed)
        changed = deepcopy(bodies)
        changed[f][1] = changed[f][1].replace(f"[{definition.cells}]", f"[{definition.cells + 1}]")
        reject(results, f"Print larger frame {f}", "Print opening", c.print_check,
               definitions, nodes, code, metadata, rows, changed)


def profile_cases(results, unary):
    from a1_emit import emit
    single = deepcopy(unary)
    single["program"]["entry"] = "d1"
    del single["program"]["definitions"]["d0"]
    binding = deepcopy(single)
    binding["program"]["definitions"]["d1"].update(
        root="b", sites={"b": ["let", "v", "u"], "v": ["local", "d1.q"], "u": ["local", "d1.b"]})
    unused = deepcopy(unary)
    unused["program"]["entry"] = "d1"
    for mode in ("development", "production"):
        for route, emitter in (("dispatch", emit), ("direct", c.emit)):
            for profile, form, base in (
                ("b4-pair", "call", unary), ("b4-pair", "let", binding),
                ("b8-pair", "let", binding), ("b4-pair", "unused call", unused),
                ("b13-pair", "call", unary), ("a1-add-pair", "call", unary),
                ("b13-pair", "single", single), ("a1-add-pair", "single", single),
            ):
                data = deepcopy(base)
                data["context"]["descriptors"]["profile"] = profile
                expected = (f"reading required for {profile}" if profile in ("b13-pair", "a1-add-pair")
                            else f"outside A-1: {profile} {form.split()[-1]}")
                reject(results, f"{mode} {route} {profile} bare {form}", expected,
                       emitter, c.encode(data), mode)
        # Check the compiler side of the reports. Runtime controls inspect the actual records.
        for profile, form, base, metered, missing in (
            ("b8-pair", "call", unary, False, [2]),
            ("b2-pair", "call", unary, False, [2]),
            ("b2-pair", "let", binding, False, [3]),
            ("b4-pair", "let", binding, True, [3]),
            ("b8-pair", "let", binding, True, [3]),
            ("b4-pair", "read", single, False, []),
            ("b8-pair", "read", single, False, []),
        ):
            data = deepcopy(base)
            data["context"]["descriptors"]["profile"] = profile
            if metered:
                data["reading"] = "metered"
            _, manifest = emit(c.encode(data), mode)
            name = f"{mode} {profile} {form} metered={metered}"
            c.require(manifest["missing"] == missing, name)
            results[name] = {"missing": missing}


def revision_cases(results):
    unary = fixture()
    d0, d1 = unary["program"]["definitions"].values()
    d0.update(parameters=["p"], sites={"a": ["local", "d0.p"], "r": ["call", "d1", ["a"]]})
    d1.update(parameters=["q"], root="u", sites={"u": ["local", "d1.q"]})
    profile_cases(results, unary)
    from a1_emit import emit
    for mode in ("development", "production"):
        for route in ("call", "single"):
            for case, fault in (("site", "reserved site"), ("formal", "reserved formal"),
                                ("collision", "formal equals site")):
                bad = deepcopy(unary)
                graph = bad["program"]
                if route == "single":
                    graph["entry"] = "d1"
                    del graph["definitions"]["d0"]
                fn = graph["definitions"]["d1"]
                if case == "site":
                    fn = graph["definitions"][graph["entry"]]
                    fn["sites"]["entry"] = fn["sites"].pop(fn["root"])
                    fn["root"] = "entry"
                else:
                    name = "entry" if case == "formal" else "u"
                    fn.update(parameters=[name], sites={"u": ["local", "d1." + name]})
                reject(results, f"{mode} {route} {case}", "Read " + fault, emit, c.encode(bad), mode)

    defs, nodes, _ = c.resolve(c.read(unary))
    code = c.lower(defs, nodes)
    metadata = ['static const char *const formals_1[]={"d1.q"};', 'static const size_t args_2[]={1};']
    rows = [c.row(defs, i, n) for i, n in enumerate(nodes)]
    bodies = [c.print_body(i, d, nodes, code[i], top=i == 0) for i, d in enumerate(defs)]
    c.print_check(defs, nodes, code, metadata, rows, bodies)
    results["O5 123"] = "accepted"
    at = bodies[0].index("{ cell pass[1]={frame[1]};") - 1
    for order, reason in (("132", "Print O5 copy"), ("231", "Print instructions outside sequence")):
        changed = deepcopy(bodies)
        changed[0][at:at+3] = [bodies[0][at+int(j)-1] for j in order]
        reject(results, "O5 " + order, reason, c.print_check, defs, nodes, code, metadata, rows, changed)
    changed = deepcopy(bodies)
    changed[0].insert(at+1, "/* separated */")
    reject(results, "O5 interrupted", "Print O5 copy", c.print_check, defs, nodes, code, metadata, rows, changed)
    duplicate = (*nodes[:2], replace(nodes[2], occ="entry"), nodes[3])
    collision = [c.row(defs, i, n) for i, n in enumerate(duplicate)]
    reject(results, "Print reserved site", "Print site identity", c.print_check,
           defs, duplicate, code, metadata, collision, bodies)

    # Relocate the callee temporary behind two slots. Keep the caller unary.
    drift = (defs[0], replace(defs[1], parameters=("d1.q", "d1.z")))
    shifted = (*nodes[:-1], replace(nodes[-1], destination=2))
    bad_code = (code[0], (("receive", 0), ("receive", 1), ("close", 0), ("step", 3),
                          ("return", 2), ("release", 1), ("release", 0)))
    bad_rows = [c.row(drift, i, n) for i, n in enumerate(shifted)]
    bad_meta = ['static const char *const formals_1[]={"d1.q","d1.z"};', metadata[1]]
    bad_bodies = [c.print_body(i, d, shifted, bad_code[i], top=i == 0) for i, d in enumerate(drift)]
    reject(results, "Lower arity", "Lower call arity", c.lower, drift, shifted)
    reject(results, "Lower verifier arity", "Lower call arity", c.verify_order, drift, shifted, bad_code)
    reject(results, "Form arity", "Form call arity", c.form, drift, shifted, bad_code,
           tuple(d.cells for d in drift))
    reject(results, "Print arity", "Print call arity", c.print_check,
           drift, shifted, bad_code, bad_meta, bad_rows, bad_bodies)
    # Even a matching extra receive in both the instructions and text must fail.
    extra = (code[0], (code[1][0], ("receive", 1), *code[1][1:]))
    altered = [bodies[0], c.print_body(1, defs[1], nodes, extra[1], top=False)]
    reject(results, "Print receive count", "Print transfer arity", c.print_check,
           defs, nodes, extra, metadata, rows, altered)


def decimal_cases(results):
    # A repeated read of slot 8 cannot substitute for the literal in slot 10.
    data = fixture()
    caller, callee = data["program"]["definitions"].values()
    args = [f"a{i}" for i in range(11)]
    sites = {key: ["local", "d0.p"] for key in args[:-1]}
    sites.update(a10=["literal", "v1"], r=["call", "d1", args])
    caller.update(parameters=["p"], sites=sites)
    callee.update(parameters=[f"q{i}" for i in range(11)], root="u", sites={"u": ["local", "d1.q10"]})
    defs, nodes, _ = c.resolve(c.read(data))
    code = c.lower(defs, nodes)
    rows = [c.row(defs, i, n) for i, n in enumerate(nodes)]
    bodies = [c.print_body(i, d, nodes, code[i], top=i == 0) for i, d in enumerate(defs)]
    emitted, _ = c.emit(c.encode(data), "production")
    metadata = [line for line in emitted.decode().splitlines()
                if line.startswith(("static const char *const formals_", "static const size_t args_"))]
    c.print_check(defs, nodes, code, metadata, rows, bodies)
    results["decimal pass+10"] = "accepted"
    cases = [
        (1, "release(r,&f,10,false)", "release(r,&f,010,false)"),
        (1, "release(r,&f,10,false)", "release(r,&f,8,false)"),
        (1, "size_t i=12;", "size_t i=012;"), (1, "size_t i=12;", "size_t i=10;"),
        (0, "i-->0;", "i-->00;"), (0, "i-->0;", "i-->1;"),
        (0, "SIZE_MAX,true", "SIZE_MAX,false"), (0, "SIZE_MAX,false", "SIZE_MAX,true"),
        (1, "pass+10", "pass+010"), (1, "pass+10", "pass+8"),
        (1, "pass+10", "pass++10"), (1, "pass+10", "pass+-10"),
        (1, "pass+10", "pass+10u"), (1, "pass+10", "pass+\u0661\u0660"),
        (1, "pass+0", "pass+00"), (1, "10,pass+10", "010,pass+10"),
        (1, "10,pass+10", "8,pass+10"), (1, "10,pass+10", "010,pass+010"),
        (0, "cell frame[13]", "cell frame[013]"), (1, "cell frame[12]", "cell frame[012]"),
        (0, "open(r,&f,12)", "open(r,&f,012)"), (0, "step(r,&f,10)", "step(r,&f,010)"),
        (0, "move(r,&f,12)", "move(r,&f,012)"), (1, "return(r,&f,11)", "return(r,&f,011)"),
        (0, "pass[11]", "pass[011]"), (0, "frame[10],", "frame[010],"),
        (0, "frame[10]=", "frame[010]="), (0, "frame[10]=", "frame[8]="),
        (0, "!definition_1(", "!definition_01("), (0, "&f,12,pass)", "&f,012,pass)"),
        (1, "bool definition_1(", "bool definition_01("),
    ]
    for f, old, new in cases:
        changed = deepcopy(bodies)
        c.require(sum(line.count(old) for line in changed[f]) == 1, "mutation target " + old)
        changed[f] = [line.replace(old, new) for line in changed[f]]
        reject(results, "decimal " + new, "Print ", c.print_check,
               defs, nodes, code, metadata, rows, changed)

    # These fields already compare against exact decimal strings.
    for site, field in ((10, 4), (10, 5), (10, 6), (10, 7), (12, 10), (13, 11), (13, 12)):
        changed = rows.copy()
        parts = changed[site].split(",")
        parts[field] = "0" + parts[field]
        changed[site] = ",".join(parts)
        reject(results, f"decimal node {field}", "Print roles", c.print_check,
               defs, nodes, code, metadata, changed, bodies)
    altered = [line.replace(",10,", ",010,") for line in metadata]
    c.require(altered != metadata, "argument vector mutation")
    reject(results, "decimal argument index", "Print call roles", c.print_check,
           defs, nodes, code, altered, rows, bodies)


def wrapper_order_cases(results):
    data = {"context": {"descriptors": {"profile": "b3-pair"}}, "program": {
        "entry": "d0", "definitions": {
            "d0": {"parameters": ["p"], "root": "x", "sites": {"x": ["local", "d0.p"]}},
            "d1": {"parameters": ["q"], "root": "r", "sites": {
                "y": ["local", "d1.q"], "r": ["call", "d0", ["y"]]}}}}}
    defs, nodes, _ = c.resolve(c.read(data))
    code = c.lower(defs, nodes)
    c.verify_order(defs, nodes, code)
    c.form(defs, nodes, code, tuple(d.cells for d in defs))
    metadata = ['static const char *const formals_0[]={"d0.p"};',
                'static const size_t args_3[]={2};']
    rows = [c.row(defs, i, n) for i, n in enumerate(nodes)]
    bodies = [c.print_body(i, d, nodes, code[i], top=i == 0) for i, d in enumerate(defs)]
    args = defs, nodes, code, metadata, rows, bodies
    ordinary = (("receive", 0), ("close", 0), ("step", 1), ("return", 1),
                ("release", 0), ("finish", 0), ("stop", 0), ("fault", 0),
                ("sweep", 2), ("abandon", 0), ("stopped_return", 0), ("end", 0))

    def pair(seq):
        return seq, c.print_body(0, defs[0], nodes, seq, top=False)

    c.print_check(*args, pair(ordinary))
    results["wrapper valid"] = "Print"
    reject(results, "wrapper absent", "Print entry wrapper", c.print_check, *args)
    omitted = ordinary[:4] + ordinary[5:]
    reject(results, "wrapper text omission", "Print instructions", c.print_check,
           *args, (ordinary, pair(omitted)[1]))
    for name, changed in {
        "omission": omitted,
        "duplicate": ordinary[:5] + ordinary[4:],
        "wrong cell": ordinary[:4] + (("release", 1),) + ordinary[5:],
        "late return": ordinary[:3] + ordinary[4:5] + ordinary[3:4] + ordinary[5:],
        "wrong result": ordinary[:3] + (("return", 0),) + ordinary[4:],
        "early close": ordinary[1::-1] + ordinary[2:],
        "missing receive": ordinary[1:],
        "missing step": ordinary[:2] + ordinary[3:],
        "short sweep": ordinary[:8] + (("sweep", 1),) + ordinary[9:],
        "missing abandon": ordinary[:9] + ordinary[10:],
        "extra end": ordinary + ordinary[-1:],
    }.items():
        reject(results, "wrapper " + name, "Print entry wrapper order",
               c.print_check, *args, pair(changed))

    # Only a nonentry definition can have two parameters on this route.
    binary = deepcopy(data)
    binary["program"]["definitions"]["d1"] = {
        "parameters": ["q", "s"], "root": "r", "sites": {"r": ["local", "d1.s"]}}
    other, tree, _ = c.resolve(c.read(binary))
    normal = c.lower(other, tree)
    c.verify_order(other, tree, normal)
    c.verify_wrapper_order(other[1], tree, normal[1])
    results["ordinary binary callee"] = "reverse releases"
    j = normal[1].index(("release", 1))
    swapped = normal[1][:j] + (("release", 0), ("release", 1)) + normal[1][j+2:]
    reject(results, "binary exchanged releases", "Print entry wrapper order",
           c.verify_wrapper_order, other[1], tree, swapped)
    reject(results, "ordinary exchanged releases", "Lower lexical or release order",
           c.verify_order, other, tree, (normal[0], swapped))
    del data["program"]["definitions"]["d1"]
    source, _ = c.emit(c.encode(data), "production")
    c.require(b"definition_0(" not in source, "unexpected wrapper")
    results["no wrapper"] = "root only"


def unary_program(**definitions):
    """Each definition takes p and is (root, sites)."""
    data = fixture("b13-pair")
    data["reading"] = "metered"
    data["program"]["definitions"] = {
        name: dict(parameters=["p"], root=root, sites=sites) for name, (root, sites) in definitions.items()}
    return data


def recursion_cases(results):
    read = ["local", "d0.p"]
    tail = unary_program(d0=("r", {"x": read, "r": ["call", "d0", ["x"]]}))
    body = unary_program(d0=("b", {"x": read, "b": ["let", "x", "r"], "y": ["local", "d0.b"], "r": ["call", "d0", ["y"]]}))
    value = unary_program(d0=("b", {"x": read, "r": ["call", "d0", ["x"]], "b": ["let", "r", "y"], "y": ["local", "d0.b"]}))
    operand = unary_program(d0=("s", {"x": read, "r": ["call", "d0", ["x"]], "y": read, "s": ["prim", "sub", ["r", "y"]]}))
    mixed = unary_program(d0=("r", {"x": read, "i": ["call", "d0", ["x"]], "r": ["call", "d0", ["i"]]}))
    other = unary_program(d0=("r", {"x": read, "r": ["call", "d1", ["x"]]}),
                          d1=("r", {"x": ["local", "d1.p"], "r": ["call", "d0", ["x"]]}))
    # Data, the jumps and calls in the text, T, the set bound.
    for name, data, jumps, calls, tickets, sets in (
            ("self tail call", tail, 1, 0, 4, 1), ("in a let's body", body, 1, 0, 6, 1),
            ("in a let's value", value, 0, 2, 64 * 5 + 1, 64), ("as an operand", operand, 0, 2, 64 * 5 + 1, 64),
            ("inner call beside the jump", mixed, 2, 2, 64 * 4 + 1, 128), ("tail call of another", other, 0, 3, 64 * 3 + 1, 64)):
        source, meta = c.emit(c.encode(data), "production")
        got = source.count(b"goto body;"), source.count(b",pass)) goto stop; }"), meta["T"], meta["set_bound"]
        c.require(got == (jumps, calls, tickets, sets), f"recursion {name}: {got}")
        results["recursion, " + name] = got

    # A cycle of sites is no recursion.
    looped = deepcopy(tail)
    looped["program"]["definitions"]["d0"]["sites"]["x"] = ["prim", "sub", ["r", "r"]]
    reject(results, "cyclic occurrence", "Read child", c.read, looped)

    # Sixty-four frames are the most that a chain can need.
    long = unary_program(**{f"d{k}": ("r", {"x": ["local", f"d{k}.p"], "r": ["call", f"d{k + 1}", ["x"]]}) for k in range(70)},
                         d70=("x", {"x": ["local", "d70.p"]}))
    bounds = c.storage(*c.resolve(c.read(long))[:2])
    c.require((bounds["T"], bounds["set_bound"]) == (64 * 3 + 1, 64), "long chain bounds")

    defs, nodes, _ = c.resolve(c.read(mixed))
    code, = c.lower(defs, nodes)
    inner, outer = (i for i, n in enumerate(nodes) if n.op == "call")
    c.verify_order(defs, nodes, (code,))
    at = code.index(("tail", outer))
    jump = code.index(("jump", outer))
    head = code.index(("body", 0))
    swapped = [*code]
    swapped[code.index(("step", inner))] = ("tail", inner)
    cases = {
        "ordinary call where the jump belongs": ((*code[:at], ("step", outer), *code[at+1:]), "Lower kind of edge"),
        "jump where an ordinary call belongs": (tuple(swapped), "Lower kind of edge"),
        "head before the entry": ((("body", 0), *code[:head], *code[head+1:]), "Lower jump head"),
        "head after the first read": ((*code[:head], *code[head+1:head+3], ("body", 0), *code[head+3:]), "Lower operation scope"),
        "no head": ((*code[:head], *code[head+1:]), "Lower operation scope"),
        "formal kept across the jump": ((*code[:jump-1], *code[jump:]), "Lower lexical or release order"),
        "release before the paid call": ((*code[:at], code[jump-1], code[at], *code[jump:]), "Lower misplaced release"),
        "a value after the jump": ((*code[:jump+1], ("move", nodes[outer].destination), *code[jump+1:]), "Lower result"),
    }
    for name, (changed, expected) in cases.items():
        reject(results, "jump, " + name, expected, c.verify_order, defs, nodes, (changed,))

    text = c.print_body(0, defs[0], nodes, code, top=True)
    check = lambda lines: c.verify_body(0, defs[0], nodes, code, lines, top=True)
    check(text)
    go, label = text.index("goto body;"), text.index("body:")
    paid = text.index(f"if(!a1_step(r,&f,{inner})) goto stop;")
    without = text[:label] + text[label+1:]
    for name, lines, expected in (
            ("to the stop", [*text[:go], "goto stop;", *text[go+1:]], "Print jump target"),
            ("missing", [*text[:go], *text[go+1:]], "Print jump target"),
            ("computed", [*text[:go], "goto *head;", *text[go+1:]], "Print jump target"),
            ("twice", [*text[:go], "goto body;", *text[go:]], "Print instructions outside sequence"),
            ("to a head before the entry", [*text[:2], "body:", *text[2:label], *text[label+1:]], "Print instructions"),
            ("to a head past the open", [*without[:label+1], "body:", *without[label+1:]], "Print instructions"),
            ("in place of the inner call", [*text[:paid], f"if(!a1_tail(r,&f,{inner})) goto stop;", *text[paid+1:]],
             "Print instructions outside sequence"),
            ("without its transfer", [*text[:go-1], *text[go:]], "Print instructions outside sequence")):
        reject(results, "jump text, " + name, expected, check, lines)


def wrapper_jump_cases(results):
    """The wrapper of an entry that jumps and is also called (A-1c on e0ab48a's wrapper check)."""
    read = ["local", "d0.p"]
    mixed = unary_program(d0=("r", {"x": read, "i": ["call", "d0", ["x"]], "r": ["call", "d0", ["i"]]}))
    defs, nodes, _ = c.resolve(c.read(mixed))
    entry = defs[0]
    inner, outer = (i for i, n in enumerate(nodes) if n.op == "call")
    wrapper = c.lower_body(0, entry, nodes, top=False)
    c.require(wrapper[:3] == (("receive", 0), ("close", 0), ("body", 0)) and ("pass", outer) not in wrapper
              and ("return", nodes[entry.root].destination) not in wrapper and ("finish", 0) not in wrapper,
              "wrapper with a jump: shape")
    c.verify_wrapper_order(entry, nodes, wrapper)
    results["wrapper with a jump"] = len(wrapper)
    at, jump, head = wrapper.index(("tail", outer)), wrapper.index(("jump", outer)), wrapper.index(("body", 0))
    for name, changed in {
        "no head": wrapper[:head] + wrapper[head + 1:],
        "an ordinary call in place of the jump": wrapper[:at] + (("step", outer), ("pass", outer)) + wrapper[at + 1:],
        "a pass after the tail": wrapper[:at + 1] + (("pass", outer),) + wrapper[at + 1:],
        "a return before the formals": wrapper[:jump - 1] + (("return", nodes[entry.root].destination),) + wrapper[jump - 1:],
        "no jump": wrapper[:jump] + wrapper[jump + 1:],
        "a finish after the jump": wrapper[:jump + 1] + (("finish", 0),) + wrapper[jump + 1:],
        "the inner call as the jump": tuple(("tail", inner) if x == ("step", inner) else x for x in wrapper if x != ("pass", inner)),
    }.items():
        reject(results, "wrapper jump, " + name, "Print entry wrapper order", c.verify_wrapper_order, entry, nodes, changed)
    source, _ = c.emit(c.encode(mixed), "production")
    c.require(b"definition_0(" in source and source.count(b"goto body;") == 2, "wrapper with a jump: printed")
    results["wrapper with a jump, printed"] = "definition_0 and root both jump"
    # The jump inside lets, and beside an operand's call: bindings and operands go before the formals.
    for name, data in (
            ("in a let's body", unary_program(d0=("b", {"x": read, "v": ["call", "d0", ["x"]], "b": ["let", "v", "r"],
                                                       "y": ["local", "d0.b"], "r": ["call", "d0", ["y"]]}))),
            ("in nested lets", unary_program(d0=("b", {"x": read, "v": ["call", "d0", ["x"]], "b": ["let", "v", "e"], "w": ["local", "d0.b"],
                                                      "e": ["let", "w", "r"], "y": ["local", "d0.e"], "r": ["call", "d0", ["y"]]}))),
            ("after an operand's call", unary_program(d0=("r", {"x": read, "y": read, "i": ["call", "d0", ["x"]],
                                                               "s": ["prim", "sub", ["i", "y"]], "r": ["call", "d0", ["s"]]})))):
        defs, nodes, _ = c.resolve(c.read(data))
        wrapper = c.lower_body(0, defs[0], nodes, top=False)
        c.verify_wrapper_order(defs[0], nodes, wrapper)
        source, _ = c.emit(c.encode(data), "production")
        c.require(source.count(b"goto body;") == 2, "wrapper with a jump " + name)
        results["wrapper with a jump, " + name] = len(wrapper)


def exercise():
    results = {}
    data = fixture()
    written = c.read(data)
    definitions, nodes, order = c.resolve(written)
    c.require(c.price(definitions, nodes, "b3-pair") == [], "Price b3 call row")
    code = c.lower(definitions, nodes)
    c.verify_order(definitions, nodes, code)
    counts = tuple(d.cells for d in definitions)
    c.form(definitions, nodes, code, counts)
    metadata = ['static const char *const formals_1[]={"d1.p0","d1.p1"};',
                'static const size_t args_3[]={1,2};']
    rows = [c.row(definitions, i, node) for i, node in enumerate(nodes)]
    bodies = [c.print_body(f, d, nodes, code[f], top=f == 0) for f, d in enumerate(definitions)]
    c.print_check(definitions, nodes, code, metadata, rows, bodies)
    results["positive stages"] = ["Read", "Name", "Price", "Lower", "Form", "Print"]

    bad = deepcopy(data)
    sites = bad["program"]["definitions"]["d0"]["sites"]
    sites["r"][0] = "unknown"
    reject(results, "unknown form", "Read form", c.read, bad)
    sites["r"] = ["call", "d1", ["x", "x"]]
    reject(results, "repeated child", "Read child", c.read, bad)
    sites["r"] = ["call", "d1", []]
    reject(results, "zero call arity", "Read zero call arity", c.read, bad)
    sites["r"] = ["call", "d1", ["x", "y"]]
    bad["program"]["definitions"]["d1"]["parameters"] = []
    reject(results, "zero definition arity", "Read zero arity", c.read, bad)
    bad["program"]["definitions"]["d1"]["parameters"] = ["p0", "p1"]
    bad["context"]["descriptors"]["profile"] = "b13-pair"
    reject(results, "b13 binary call", "Read unary call", c.read, bad)
    sites["r"] = ["prim", "sub", ["x", "y"]]
    reject(results, "b13 binary definition", "Read unary definition", c.read, bad)

    too_many_formals = replace(written[1], parameters=("p0", "p1", "p2"))
    reject(results, "wrong call arity", "Name call arity", c.resolve, (written[0], too_many_formals))
    unknown = replace(written[0], sites={**written[0].sites, "r": ["call", "missing", ["x", "y"]]})
    reject(results, "unknown callee", "Name unknown callee", c.resolve, (unknown, written[1]))
    foreign = replace(written[0], sites={**written[0].sites, "x": ["local", "d1.p0"]})
    reject(results, "foreign binder", "Name foreign binder", c.resolve, (foreign, written[1]))
    cycle = replace(written[1], sites={"r": ["call", "d0", ["x"]], "x": ["local", "d1.p0"]})
    looped = c.resolve((written[0], cycle))
    c.require(sorted(looped[2]) == [0, 1], "mutual cycle order")
    bounds = c.storage(*looped[:2])
    c.require((bounds["T"], bounds["set_bound"], bounds["position_bound"]) == (64 * 4 + 1, 64, 96), "mutual cycle bounds")
    results["mutual cycle"] = bounds["bounds"]

    root = definitions[0].root
    bad_nodes = (*nodes[:root], replace(nodes[root], args=(1, 1)), *nodes[root+1:])
    reject(results, "Price repeated role", "Price child", c.price, definitions, bad_nodes, "b3-pair")
    c.require(c.price(definitions, nodes, "b2-pair") == [root], "Price b2 missing call row")
    results["b2 missing call row"] = root
    misplaced = code[0].index(("release", 0))
    bad_code = ((code[0][misplaced], *code[0][:misplaced], *code[0][misplaced+1:]), code[1])
    reject(results, "misplaced release", "Lower misplaced release", c.verify_order, definitions, nodes, bad_code)
    reject(results, "wrong frame size", "Form cells", c.form, definitions, nodes, code, (counts[0], counts[1]-1))
    bad_body = (bodies[0], [line for line in bodies[1] if "a1_step" not in line])
    reject(results, "unprinted step", "Print instructions", c.print_check,
           definitions, nodes, code, metadata, rows, bad_body)

    bounds = c.storage(definitions, nodes)
    c.require(bounds["T"] == 8 and bounds["set_bound"] == 1 and bounds["position_bound"] == 2,
              "binary call bounds")
    nested = nested_fixture()
    source, manifest = c.emit(c.encode(nested), "production")
    c.require(manifest["T"] == 9 and manifest["set_bound"] == 2 and manifest["position_bound"] == 2
              and manifest["bounds"]["d0"]["sets"] == 2 and not manifest["missing"],
              "nesting through primitive bounds")
    c.require(manifest["generated"] == c.digest(source), "generated binding")
    results["nesting through primitive"] = manifest["bounds"]
    reject(results, "storage overflow", "Form storage bound overflow", c.checked_sum, c.ARRAY_LIMIT, 1)
    let_cases(results)
    release_cases(results, definitions, nodes, code, metadata, rows, bodies)
    revision_cases(results)
    decimal_cases(results)
    wrapper_order_cases(results)
    recursion_cases(results)
    wrapper_jump_cases(results)
    return results


if __name__ == "__main__":
    for name, result in exercise().items():
        print(name, result)
