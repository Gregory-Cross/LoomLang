"""Does the lowered tree keep every value of every form that the reader takes? No build, no image.
Run: python -B compiler/m2/development/form_values.py

From one program with all forms come many others, each with one value replaced, or two exchanged, or a name changed everywhere.
Those that the reader accepts, and all frozen programs, must have different trees if they are different programs. The order of the
members in the JSON text is no part of a program here: the tree leaves it out on purpose, and the record gets it from beside.
`EXPECTED` is written by hand, so a value that no accepted change reaches is a failure too."""

from dataclasses import replace
from itertools import combinations
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "machine"))
import calls as c

TWO = {name: dict(parameters=["q", "r"], root="s", sites=dict(s=["let", "t", "u"], t=["local", name + ".q"], u=["local", name + ".r"])) for name in "fg"}
OTHER = dict(parameters=["q"], root="s", sites=dict(s=["local", "o.q"]))
E2 = dict(entry="d", definitions=dict(
    d=dict(parameters=["p"], root="a", sites=dict(
        a=["let", "b", "e"], b=["tuple", ["b1", "b2"]], b1=["local", "d.p"], b2=["literal", "x"],
        e=["let", "e1", "g"], e1=["case", "truth", 0, "e2"], e2=["length", "e3"], e3=["local", "d.a"],
        g=["get", "h", "i"], h=["call", "f", ["h1", "h2"]], h1=["local", "d.e"], h2=["literal", "y"],
        i=["add", "j", "k"], j=["local", "d.p"], k=["sub", "k1", "k2"], k1=["literal", "x"], k2=["local", "d.a"])),
    **TWO, z=dict(parameters=[], root="s", sites=dict(s=["tuple", []])), o=OTHER))
A1 = dict(entry="d", definitions=dict(
    d=dict(parameters=["p"], root="a", sites=dict(
        a=["let", "b", "e"], b=["prim", "add", ["b1", "b2"]], b1=["local", "d.p"], b2=["literal", "x"],
        e=["let", "e1", "g"], e1=["prim", "sub", ["j", "k"]], j=["local", "d.a"], k=["literal", "y"],
        g=["call", "f", ["h1", "h2"]], h1=["local", "d.e"], h2=["local", "d.p"])),
    **TWO, o=OTHER))
ONE = {name: dict(parameters=["q"], root="s", sites=dict(s=["let", "t", "u"], t=["local", name + ".q"], u=["local", name + ".s"])) for name in "fg"}
UNARY = dict(entry="d", definitions=dict(
    d=dict(parameters=["p"], root="a", sites=dict(
        a=["let", "b", "g"], b=["prim", "add", ["b1", "b2"]], b1=["let", "v", "w"], v=["local", "d.p"], w=["literal", "y"],
        b2=["prim", "sub", ["j", "k"]], j=["local", "d.p"], k=["literal", "y"],
        g=["prim", "add", ["g1", "g2"]], g1=["call", "f", ["h"]], h=["local", "d.p"], g2=["local", "d.a"])),
    **ONE))
# The root isn't here: it is the one site that is nobody's child, so no other value fits it.
NAMES = {"entry", "definition's name", "parameter's name", "site's name", "parameters exchanged"}
WRITTEN = {"local 1", "literal 1", "let 1", "let 2", "call 1", "call 2 item"}
PRIM = WRITTEN | {"prim 1", "prim 2 item"}
FORMS = WRITTEN | {"tuple 1 item", "add 0", "sub 0", "add 1", "add 2", "sub 1", "sub 2", "get 1", "get 2", "length 1", "case 1", "case 2", "case 3"}
# E3 writes add and sub as A-1 does, and the rest as E2. Only a3b-pair has an analysis. Rules are not in the lowered tree yet. The patch
# that brings them (R) adds them here.
E3 = json.loads(json.dumps(E2))
E3["definitions"]["d"]["sites"].update(i=["prim", "add", ["j", "k"]], k=["prim", "sub", ["k1", "k2"]], k2=["prim", "compare", ["k3", "k4"]],
                                          k3=["literal", "y"], k4=["local", "d.a"])
E3_FORMS = PRIM | {"tuple 1 item", "get 1", "get 2", "length 1", "case 1", "case 2", "case 3"}
E3B = json.loads(json.dumps(E3))
E3B["definitions"]["d"]["sites"].update(b1=["case_of", "m0", "m", [[0, "m1"], [2, "m2"]], "m3"], m0=["local", "d.p"], m1=["local", "d.b1.b0"], m2=["literal", "x"],
                                          m3=["local", "d.p"])
E3B_FORMS = E3_FORMS | {"case_of 1", "case_of 2", "case_of 4", "case_of arm's number", "case_of arm's body"}
EXPECTED = {"a2-tuple-pair": (E2, NAMES | FORMS), "a2-pair": (E2, NAMES | FORMS),
            "a3a-pair": (E3, NAMES | E3_FORMS), "a3b-pair": (E3B, NAMES | E3B_FORMS),
            "a1-add-pair": (UNARY, NAMES - {"parameters exchanged"} | PRIM)}
OPERATIONS = ("local", "literal", "let", "call", "tuple", "add", "sub", "get", "length", "case", "prim", "compare")


def copy(x):
    return json.loads(json.dumps(x))


def text(x):
    """Equal for two programs that differ only in the order of their members."""
    return json.dumps(x, sort_keys=True)


def values(program):
    """Each single value: its kind, the list or object that holds it, its key there, and its definition."""
    yield "entry", program, "entry", None
    for name, d in program["definitions"].items():
        yield "root", d, "root", name
        for item in d["sites"].values():
            for i, x in enumerate(item):
                if item[0] == "case_of" and i == 3:
                    yield from ((f"case_of arm's {what}", arm, j, name) for arm in x for j, what in enumerate(("number", "body")))
                elif isinstance(x, list):
                    yield from ((f"{item[0]} {i} item", x, j, name) for j in range(len(x)))
                else:
                    yield f"{item[0]} {i}", item, i, name


def renamed(program):
    """Each name changed everywhere, so that only the name is another one."""
    def through(old, new, prefix, local):
        p = copy(program)
        for f, d in p["definitions"].items():
            inside = local in (None, f)
            for item in d["sites"].values():
                if item[0] == "local" and inside:
                    head, _, tail = item[1].partition(".")
                    item[1] = (new if prefix and head == old else head) + "." + (new + tail[len(old):] if not prefix and tail.split(".")[0] == old else tail)
        return p
    for f, d in program["definitions"].items():
        new = f + "1"  # it keeps its place among the sorted names
        p = through(f, new, True, f)
        p["definitions"] = {new if g == f else g: e for g, e in p["definitions"].items()}
        p["entry"] = new if p["entry"] == f else p["entry"]
        for e in p["definitions"].values():
            for item in e["sites"].values():
                if item[0] == "call" and item[1] == f:
                    item[1] = new
        yield "definition's name", p
        for old in d["parameters"]:
            p = through(old, old + "1", False, f)
            p["definitions"][f]["parameters"] = [old + "1" if x == old else x for x in d["parameters"]]
            yield "parameter's name", p
        for old in d["sites"]:
            p = through(old, old + "1", False, f)
            e = p["definitions"][f]
            swap = lambda x: old + "1" if x == old else x
            children = {"let": lambda i: [i[0], *map(swap, i[1:])], "add": lambda i: [i[0], *map(swap, i[1:])], "tuple": lambda i: [i[0], list(map(swap, i[1]))],
                        "case": lambda i: [*i[:3], swap(i[3])], "call": lambda i: [*i[:2], list(map(swap, i[2]))]}
            children.update(sub=children["add"], get=children["add"], length=children["add"], prim=children["call"],
                            case_of=lambda i: [i[0], swap(i[1]), i[2], [[j, swap(body)] for j, body in i[3]], swap(i[4])])
            e["sites"] = {swap(s): children.get(i[0], list)(i) for s, i in e["sites"].items()}
            e["root"] = swap(e["root"])
            yield "site's name", p
        if len(d["parameters"]) > 1:
            p = copy(program)
            p["definitions"][f]["parameters"].reverse()
            yield "parameters exchanged", p


def changes(program):
    """Pairs of the kinds that changed and the changed program. Most are no programs, and the reader refuses them."""
    yield from ((frozenset([kind]), p) for kind, p in renamed(program))
    count = len(list(values(program)))
    names = {x for d in program["definitions"].values() for x in d["sites"]} | set(program["definitions"])
    names |= {f"{f}.{x}" for f, d in program["definitions"].items() for x in (*d["parameters"], *d["sites"])}
    pool = [*sorted(names), "x", "y", "option", "truth", "order", 0, 1, 2, *OPERATIONS]
    for k in range(count):
        for value in pool:
            p = copy(program)
            kind, holder, key, _ = list(values(p))[k]
            if holder[key] != value:
                holder[key] = value
                yield frozenset([kind]), p
    where = [name for *_, name in values(program)]
    for k, m in combinations(range(count), 2):
        if where[k] == where[m]:
            p = copy(program)
            rows = list(values(p))
            (one, a, i, _), (two, b, j, _) = rows[k], rows[m]
            if a[i] != b[j]:
                a[i], b[j] = b[j], a[i]
                yield frozenset([one, two]), p


def start(program, profile, declarations=(("m", 3),)):
    """Only the reader of E3 looks at the pool and the choices: it wants an entry for each literal, and the list of declared choices."""
    return dict(program=program, pool=dict(x=1, y=2), context=dict(descriptors=dict(profile=profile)),
                **(dict(declarations=declarations if type(declarations) is dict else [list(x) for x in declarations]) if profile in c.E3_PROFILES else {}))


def tree(program, profile, pool=None, declarations=(("m", 3),)):
    try:
        definitions, nodes, _ = c.resolve(c.read(start(program, profile, declarations) | ({} if pool is None else dict(pool=pool))))
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return definitions, nodes


def collisions(trees, view=lambda definitions, nodes: (definitions, nodes)):
    """Pairs of different programs with one tree, as `view` shows it."""
    seen, found = {}, []
    for program, (definitions, nodes) in trees.items():
        key = hashlib.sha256(repr(view(definitions, nodes)).encode()).digest()
        if key in seen:
            found.append((seen[key], program))
        seen.setdefault(key, program)
    return found


def without(*fields):
    kind = c.Definition if fields[0] in ("name", "parameters") else c.Node
    blank = lambda rows: tuple(replace(row, **dict.fromkeys(fields)) for row in rows)
    return lambda definitions, nodes: (blank(definitions), nodes) if kind is c.Definition else (definitions, blank(nodes))


def check(profile, frozen):
    program, expected = EXPECTED[profile]
    trees, reached, declared = {text(program): tree(program, profile)}, set(), {}
    assert trees[text(program)], "the first program"
    tried = 0
    for kinds, changed in changes(program):
        tried += 1
        key = text(changed)
        if key not in trees:
            made = tree(changed, profile)
            if not made:
                continue
            trees[key] = made
        reached |= kinds
    accepted = len(trees)
    assert expected <= reached, ("no accepted change of", sorted(expected - reached))
    unknown = {k for k in reached - expected if not k.endswith(" 0")}
    assert not unknown, ("a value that the table doesn't list", sorted(unknown))
    for changed, declarations in frozen:
        made = tree(changed, profile, {x[1]: 0 for d in changed["definitions"].values() for x in d["sites"].values() if x[0] == "literal"}, declarations)
        if made:
            trees[text(changed)], declared[text(changed)] = made, text(declarations)
    lost = collisions(trees)
    assert not lost, ("two programs, one tree", lost[0])
    # The same comparison must see the loss of a field. The children are not in this list: their numbers and parents tell them too.
    needed = ["parameters", "occ", "op", "literal", "callee"]
    if "parameters exchanged" in expected:  # else the binder's site tells the binder
        needed.append("binding")
    if profile in c.E2_PROFILES | c.E3_PROFILES:  # a definition without parameters is named here alone
        needed += ["name", "choice"]
    if profile == "a3b-pair":
        needed.append("alternatives")
    for field in needed:
        # In E3 the numbers of a choice and of its case, `tag`, stand beside their names, so only the loss of both can show.
        assert collisions(trees, without(*(field, "tag") if field == "choice" else (field,))), ("nothing notices the loss of " + field)
    if profile in c.E3_PROFILES:
        # A choice's number is its place among the declarations, so it stands for the name only between programs with the same ones.
        groups = {}
        for key, made in trees.items():
            groups.setdefault(declared.get(key), {})[key] = made
        for field in ("choice", "tag"):
            assert not any(collisions(group, without(field)) for group in groups.values()), ("the other of choice and tag doesn't tell all programs apart without " + field)
    print(f"{profile}: {len(expected)} kinds of value, {tried} changes, {accepted} programs, {len(trees)} with the frozen ones, all trees different; "
          f"the loss of any of {len(needed)} parts of the tree is seen")


def frozen():
    found = {}
    for path in sorted((HERE.parent / "frozen").rglob("starts/*.json")):
        try:
            d = json.loads(path.read_bytes())
            found.setdefault(d["context"]["descriptors"]["profile"], []).append((d["program"], d.get("declarations", ())))
        except (ValueError, KeyError, TypeError):
            pass  # frozen as a malformed start
    return found


if __name__ == "__main__":
    programs = frozen()
    assert set(EXPECTED) - c.E3_PROFILES <= set(programs), "the frozen starts"
    for path in sorted(p for p in (HERE.parent / "editions/E3").glob("*/*.json") if p.parent.name != "tests"):  # the sealed test set has its own runner
        d = json.loads(path.read_bytes())
        programs.setdefault(d["context"]["descriptors"]["profile"], []).append((d["program"], d["declarations"]))
    for profile in EXPECTED:
        check(profile, programs.get(profile, []))