"""A-3b, bodies with arms: shape cases for arms.py and for the four checks in calls.py that walk a body. No build, no image.
Run: python -B compiler/m2/development/arm_shapes.py

Each check gets wrong lowerings of two kinds. In the first the steps stand in the right order and only a mark between
paths has moved, so a walk that reads the steps as one line sees nothing. In the second the fault stands in a later path
only, so a walk along the first path sees nothing. `wrong` tests that each case is of the kind that it claims."""

from dataclasses import replace

from call_shapes import c, reject
import arms
from a1_emit import emit

MARKS = {"arm", "join"}
READ = ["local", "d0.p"]


def program(root, sites, parameters=("p",), name="d0"):
    return c.WrittenDefinition(name, tuple(parameters), root, sites)


# d0(p) = let b = p in case p of c.1(x) => add(x, b), c.0(y) => y, else => 1
CHOICE = program("b", {
    "v": READ, "b": ["let", "v", "a"], "s": READ, "a": ["case_of", "s", "c", [[1, "t"], [0, "u"]], "e"],
    "t": ["prim", "add", ["l", "m"]], "l": ["local", "d0.a.b0"], "m": ["local", "d0.b"],
    "u": ["local", "d0.a.b1"], "e": ["literal", "v1"]})
# The same body, with d0(b) in the second arm.
JUMP = replace(CHOICE, sites={**CHOICE.sites, "u": ["call", "d0", ["w"]], "w": ["local", "d0.b"]})


def compiled(*written):
    definitions, nodes, _ = c.resolve(written)
    code = c.lower(definitions, nodes)
    check(definitions, nodes, code)
    return definitions, nodes, code


def check(definitions, nodes, code):
    c.verify_order(definitions, nodes, code)
    c.form(definitions, nodes, code, tuple(d.cells for d in definitions))
    for f, definition in enumerate(definitions):
        c.verify_body(f, definition, nodes, code[f], c.print_body(f, definition, nodes, code[f], top=f == 0), top=f == 0)
    wrapper = c.lower_body(0, definitions[0], nodes, top=False)
    c.verify_definition(0, definitions[0], nodes, wrapper, top=False)
    c.verify_wrapper_order(definitions[0], nodes, wrapper)
    c.verify_body(0, definitions[0], nodes, wrapper, c.print_body(0, definitions[0], nodes, wrapper, top=False), top=False)
    return wrapper


def steps(code):
    """The straight reading: the steps alone, in their order."""
    return [step for step in code if step[0] not in MARKS]


def along(code, taken):
    """The steps on the path that takes path `taken` of the one analysis."""
    first, last = code.index(("arm", 0)), next(k for k, step in enumerate(code) if step[0] == "join")
    start = code.index(("arm", taken))
    end = next(k for k in range(start + 1, last + 1) if code[k][0] in MARKS)
    inside = code[start + 1:end]
    return code[:first] + inside + (() if inside[-1][0] == "jump" else code[last + 1:])


def lowering_cases(results):
    """The lowerings, written by hand from S3 lines 62 to 74 and 108. Cells: p, the variable b, one for the variables x and y, which exclude
    each other, then v, one for s and l, which comes when s is gone, m, and last the one cell of a, of its three paths and of the let."""
    definitions, nodes, (code,) = compiled(CHOICE)
    c.require([(nodes[i].occ, nodes[i].destination) for i in definitions[0].sites]
              == [("v", 3), ("s", 4), ("l", 4), ("m", 5), ("t", 6), ("u", 6), ("e", 6), ("a", 6), ("b", 6)]
              and definitions[0].cells == 7 and nodes[8].binders == (2, 2) and nodes[9].binding == 1, "cells of a choice")
    before = (("step", 0), ("step", 1), ("bind", 9), ("enter", 8), ("step", 2), ("select", 8))
    first = (("arm", 0), ("step", 3), ("step", 4), ("step", 5), ("release", 5), ("release", 4), ("release", 2))
    after = (("arm", 2), ("step", 7), ("join", 8), ("release", 1), ("move", 6), ("release", 0), *c.path_tail(definitions[0], True))
    c.require(code == (*before, *first, ("arm", 1), ("step", 6), ("release", 2), *after), "lowering of a choice")
    results["choice"] = f"{len(code)} steps"

    definitions, nodes, (code,) = compiled(JUMP)
    c.require(definitions[0].cells == 7 and [i for i in definitions[0].sites if c.self_tail(nodes, i)] == [7]
              and arms.tail_calls(0, definitions[0], nodes) == {7}, "cells and the tail call of a choice with a jump")
    before = (("step", 0), ("body", 0), ("step", 1), ("bind", 10), ("enter", 9), ("step", 2), ("select", 9))
    second = (("arm", 1), ("open", 7), ("step", 6), ("tail", 7), ("release", 2), ("release", 1), ("release", 0), ("jump", 7))
    after = (("arm", 2), ("step", 8), ("join", 9), ("release", 1), ("move", 6), ("release", 0), *c.path_tail(definitions[0], True))
    c.require(code == (*before, *first, *second, *after), "lowering of a choice with a jump")
    results["choice with a jump"] = f"{len(code)} steps"

    # A subject outside the choice comes back with none, so the normal ending stays when every written path jumps.
    all_jump = program("a", {"s": READ, "a": ["case_of", "s", "c", [[0, "f"], [1, "g"]], None], "f": ["call", "d0", ["x"]],
                             "x": ["local", "d0.a.b0"], "g": ["call", "d0", ["y"]], "y": ["local", "d0.a.b1"]})
    definitions, nodes, (code,) = compiled(all_jump)
    c.require(sum(action == "jump" for action, _ in code) == 2 and ("move", nodes[definitions[0].root].destination) in code
              and ("finish", 0) in code and code[code.index(("join", definitions[0].root)) - 1][0] == "jump", "two jumps")
    text = c.print_body(0, definitions[0], nodes, code, top=True)
    c.require(text.count("goto body;") == 2 and text.count("body:") == 1 and text.count("return M1_DONE;") == 1, "one head")
    results["every written path jumps"] = "two jumps, one head, one normal ending"

    # An analysis as a subject, one without an arm, and one without any path (a choice of no alternatives).
    nested = program("o", {"s": READ, "i": ["case_of", "s", "c", [], None], "o": ["case_of", "i", "c", [], "e"], "e": READ})
    definitions, nodes, (code,) = compiled(nested)
    c.require(code[1:9] == (("enter", 4), ("enter", 2), ("step", 1), ("select", 2), ("select", 4), ("arm", 0), ("step", 3), ("join", 4))
              and definitions[0].cells == 4, "nested subjects")
    results["nested subjects"] = f"{definitions[0].cells} cells"

    # The body of a let with an analysis as its value, one as an operand, and one below an argument of a call.
    helper = program("u", {"u": ["local", "h.x"]}, ("x",), "h")
    inner = {"s": READ, "a": ["case_of", "s", "c", [[0, "x"]], "f"], "x": ["local", "d0.a.b0"], "f": ["call", "d0", ["q"]], "q": READ}
    for name, root, more in (("a let's value", "b", {"b": ["let", "a", "r"], "r": ["local", "d0.b"]}),
                             ("an operand", "r", {"r": ["prim", "add", ["a", "z"]], "z": READ}),
                             ("an argument", "r", {"r": ["call", "h", ["a"]]}),
                             ("an argument of a jump", "r", {"r": ["call", "d0", ["a"]]})):
        definitions, nodes, (code, *_) = compiled(program(root, {**inner, **more}), helper)
        call = next(i for i in definitions[0].sites if nodes[i].occ == "f")
        c.require(("pass", call) in code and ("tail", call) not in code and not c.self_tail(nodes, call), "no tail call in " + name)
        results["a call in " + name] = "ordinary"


def order_cases(results):
    """A stop drops the temporaries from the last cell to the first. At every step that must be the last one filled first."""
    definitions, nodes, (code,) = compiled(CHOICE)
    for taken in (0, 1, 2):
        filled = []
        for action, i in along(code, taken):
            if action == "step":
                filled.append(nodes[i].destination if i else 0)
            elif action == "bind":
                filled.remove(nodes[nodes[i].args[0]].destination)
            elif action == "select":
                filled.remove(nodes[nodes[i].args[0]].destination)
            elif action in ("release", "move") and i in filled:
                filled.remove(i)
            temporaries = [cell for cell in filled if cell > 2]
            c.require(temporaries == sorted(temporaries), f"order of the temporaries on path {taken}")
    # With the cell of the first path's end as the join's, add(l, m) in a later path would be dropped after l and m.
    results["temporaries fill upwards on every path"] = 3


def wrong(results, name, kind, right, bad, expected, function, *args):
    c.require(bad != right, name + ": no change")
    if kind == "mark":
        c.require(steps(bad) == steps(right), name + ": the line of steps differs")
    else:
        c.require(along(bad, 0) == along(right, 0) and steps(bad) != steps(right), name + ": the first path differs")
    function(*args, right)
    reject(results, name, expected, function, *args, bad)


def moved(code, mark, by):
    at = code.index(mark)
    rest = code[:at] + code[at + 1:]
    return rest[:at + by] + (mark,) + rest[at + by:]


def without(code, step, after):
    at = code.index(step, code.index(after))
    return code[:at] + code[at + 1:]


def instead(code, step, new, after):
    at = code.index(step, code.index(after))
    return code[:at] + (new,) + code[at + 1:]


def exchanged(code, a, b, after):
    start = code.index(after)
    i, j = code.index(a, start), code.index(b, start)
    code = list(code)
    code[i], code[j] = b, a
    return tuple(code)


def check_cases(results):
    definitions, nodes, (code,) = compiled(CHOICE)
    entry, join = definitions[0], ("join", definitions[0].root - 1)
    order = lambda changed: c.verify_order(definitions, nodes, (changed,))
    form = lambda changed: c.form(definitions, nodes, (changed,), (entry.cells,))
    wrapper = c.lower_body(0, entry, nodes, top=False)
    wrapped = lambda changed: c.verify_wrapper_order(entry, nodes, changed)

    # The let's binder must go on every path. Here it goes on the last written one only.
    wrong(results, "Lower: a common release inside the last path", "mark", code, moved(code, join, 1), "Lower lexical or release order", order)
    wrong(results, "Lower: a path's release in the next path", "mark", code, moved(code, ("arm", 2), -1),
          "Lower lexical or release order", order)
    wrong(results, "Lower: the second arm keeps its binder", "path", code, without(code, ("release", 2), ("arm", 1)),
          "Lower lexical or release order", order)
    # The result of the last path only, and an ending that the other paths never reach.
    wrong(results, "Form: the common ending inside the last path", "mark", code, moved(code, join, 3), "Form result and parameter releases", form)
    wrong(results, "Form: a path that ends before its release", "mark", code, moved(code, ("arm", 2), -1), "Form path without its ending", form)
    wrong(results, "Form: a join before the last path's value", "mark", code, moved(code, join, -1), "Form path without its ending", form)
    wrong(results, "Form: a step before the first path", "mark", code, moved(code, ("arm", 0), 1), "Form path without its selection", form)
    wrong(results, "Form: the second arm keeps its binder", "path", code, without(code, ("release", 2), ("arm", 1)),
          "Form path without its ending", form)
    wrong(results, "Print wrapper: a common release inside the last path", "mark", wrapper, moved(wrapper, join, 1), "Print entry wrapper order", wrapped)
    wrong(results, "Print wrapper: the second arm keeps its binder", "path", wrapper, without(wrapper, ("release", 2), ("arm", 1)),
          "Print entry wrapper order", wrapped)

    # The second arm releases the variable of the let around it, which is still needed, and keeps its own.
    for name, right, expected, function in (("Lower", code, "Lower lexical or release order", order), ("Form", code, "Form path without its ending", form),
                                            ("Print wrapper", wrapper, "Print entry wrapper order", wrapped)):
        wrong(results, name + ": the second arm releases the let's binder", "path", right,
              instead(right, ("release", 2), ("release", 1), ("arm", 1)), expected, function)

    # The path marks themselves.
    for name, changed in {
        "two paths exchanged": tuple({("arm", 1): ("arm", 2), ("arm", 2): ("arm", 1)}.get(step, step) for step in code),
        "a path without its mark": without(code, ("arm", 1), ("arm", 0)),
        "no join": without(code, join, ("arm", 2)),
        "a join of the let": tuple(("join", entry.root) if step == join else step for step in code),
        "a return in a path": instead(code, ("release", 2), ("move", 6), ("arm", 1)),
        "no enter": without(code, ("enter", 8), code[0]),
        "enter after the subject": exchanged(code, ("enter", 8), ("step", 2), code[0]),
        "select before the subject": exchanged(code, ("step", 2), ("select", 8), code[0]),
        "a second selection": code[:6] + (("select", 8),) + code[6:],
        "a doubled first path": code[:7] + (("arm", 0),) + code[7:],
    }.items():
        reject(results, "Lower: " + name, "Lower", order, changed)

    # add(p, case p of c.0(x) => x): the left operand is no part of the subject.
    summed = program("r", {"r": ["prim", "add", ["z", "i"]], "z": READ, "s": READ, "i": ["case_of", "s", "c", [[0, "x"]], None],
                           "x": ["local", "d0.i.b0"]})
    graph = compiled(summed)
    reject(results, "Lower: enter before the left operand", "Lower call set", c.verify_order, graph[0], graph[1],
           (exchanged(graph[2][0], ("step", 1), ("enter", 4), ("step", 0)),))

    # One state where paths meet: an end that writes a cell of its own.
    own = tuple(replace(node, destination=7) if node.occ == "u" else node for node in nodes)
    larger = (replace(entry, surplus=entry.surplus + 1),)
    grown = c.lower(larger, own)
    first = [[step for step in along(x, 0) if step[0] != "sweep"] for x in (code, grown[0])]
    c.require(first[0] == first[1], "the first path writes the same cells")
    reject(results, "Lower: a path that ends in its own cell", "Lower paths meet in different states", c.verify_order, larger, own, grown)
    reject(results, "Form: a path that ends in its own cell", "Form join cell", c.form, larger, own, grown, (8,))
    # The cell of the join before the last temporary of a path. The states are right, only a stop would drop the two in the wrong order.
    swap = {6: 5, 5: 6}
    turned = tuple(replace(node, destination=swap.get(node.destination, node.destination)) for node in nodes)
    reject(results, "Lower: a join's cell below an operand", "Lower order of filling", c.verify_order, definitions, turned, c.lower(definitions, turned))
    reject(results, "Form: a join's cell below an operand", "Form destination", c.form, definitions, turned, c.lower(definitions, turned), (7,))


# add(p, let v = p in case (case p of c.1(x) => c.1(x), else => v) of c.0(y) => y, c.1(z) => add(z, v), else => let w = v in w)
DEEP = program("r", {
    "r": ["prim", "add", ["o", "l"]], "o": READ, "l": ["let", "i", "a"], "i": READ, "a": ["case_of", "b", "c", [[0, "y"], [1, "t"]], "w"],
    "b": ["case_of", "s", "c", [[1, "k"]], "v"], "s": READ, "k": ["case", "c", 1, "x"], "x": ["local", "d0.b.b0"], "v": ["local", "d0.l"],
    "y": ["local", "d0.a.b0"], "t": ["prim", "add", ["z", "u"]], "z": ["local", "d0.a.b1"], "u": ["local", "d0.l"],
    "w": ["let", "h", "g"], "h": ["local", "d0.l"], "g": ["local", "d0.w"]})


def sharing_cases(results):
    """Wrong plans: two owners that are there at one time get one cell, each time in another place where a plan could go wrong. Everything else
    is consistent, the reads too. The walk of the paths must refuse each by itself, and so must the comparison with the plan."""
    definitions, nodes, _ = c.resolve((DEEP,))
    entry, at = definitions[0], {nodes[i].occ: i for i in definitions[0].sites}
    cells = {occ: nodes[i].destination for occ, i in at.items()}
    # p, the let's variable, one for the inner arm's, then one for y, z and w, which exclude each other. The paths of a begin where s did.
    c.require((nodes[at["l"]].binding, nodes[at["b"]].binders, nodes[at["a"]].binders, nodes[at["w"]].binding) == (1, (2,), (3, 3), 3)
              and cells == dict(o=4, i=5, s=6, x=6, k=7, v=7, b=7, z=6, u=7, h=6, y=8, t=8, g=8, w=8, a=8, l=8, r=9) and entry.cells == 10, f"cells of the deep choice {cells}")

    def plan(new, variables={}):
        """The graph with other cells for the values of some sites, and for the variables of some lets and arms, with their reads."""
        found = list(nodes)
        for occ, cell in new.items():
            found[at[occ]] = replace(found[at[occ]], destination=cell)
        for (occ, k), cell in variables.items():
            node = found[at[occ]]
            found[at[occ]] = replace(node, binding=cell) if node.op == "let" else replace(node, binders=(*node.binders[:k], cell, *node.binders[k + 1:]))
            for i in entry.sites:
                if nodes[i].op == "local" and nodes[i].binder_site == at[occ] and (node.op == "let" or arms.arm_read(nodes, i) == k):
                    found[i] = replace(found[i], binding=cell)
        return tuple(found)

    join = ("y", "t", "g", "w", "a", "l")
    for name, (wrong, lower) in {
        "a path begins below an operand that waits outside": (plan(dict(z=4)), "Lower occupied destination"),
        "a path begins below the let around the choice": (plan({}, {("a", 0): 1}), "Lower occupied binder"),
        "a let in a path takes the outer let's cell": (plan({}, {("w", 0): 1}), "Lower O7"),
        "the inner choice of a subject begins below the outer operand": (plan(dict(s=4, x=4)), "Lower occupied destination"),
        "an arm's variable in the subject's cell": (plan({}, {("a", 0): 7}), "Lower variable in the subject's cell"),
        "the join in the subject's cell": (plan(dict.fromkeys(join, 7)), "Lower occupied destination"),
        "two operands of one path": (plan(dict(u=6)), "Lower occupied destination"),
        "the value after the choice in the join": (plan(dict(r=8)), "Lower occupied destination"),
        "the join in the cell of the operand outside": (plan(dict.fromkeys(join, 4)), "Lower occupied destination"),
    }.items():
        c.require(wrong != nodes, name + ": no change")
        code = c.lower(definitions, wrong, True)
        reject(results, "Lower, shared cells: " + name, lower, c.verify_order, definitions, wrong, code, True)
        reject(results, "Form, shared cells: " + name, "Form", c.form, definitions, wrong, code, (entry.cells,), True)
    # The walk alone finds nothing wrong with these: no two owners meet, and the order at a stop is right. They waste cells.
    for name, wrong in {"a path begins one cell higher": plan(dict(h=7)), "the arms have cells of their own": plan({}, {("a", 1): 2})}.items():
        code = c.lower(definitions, wrong, True)
        c.verify_order(definitions, wrong, code, True)
        reject(results, "Form, shared cells: " + name, "Form", c.form, definitions, wrong, code, (entry.cells,), True)
    # A read that takes what another variable left in the shared cell, or will put there. Only what the walk knows of the cell tells.
    for name, wrong in {"the second arm reads as the inner choice": {"z": dict(binder_site=at["b"], binding=3)}, "the second arm reads as the else's let": {"z": dict(binder_site=at["w"])},
                        "a read after the choice": {"o": dict(binder_site=at["a"], binding=1)}}.items():
        changed = list(nodes)
        for occ, members in wrong.items():
            changed[at[occ]] = replace(changed[at[occ]], **members)
        reject(results, "Lower, shared cells: " + name, "Lower read", c.verify_order, definitions, tuple(changed), c.lower(definitions, changed, True), True)
        reject(results, "Form, shared cells: " + name, "Form binder", c.form, definitions, tuple(changed), c.lower(definitions, changed, True), (entry.cells,), True)
        reject(results, "Source, shared cells: " + name, "Source name that is read", arms.check_source, (DEEP,), definitions, tuple(changed))
    # Branches cost nothing any more, and a name of a shared cell is no variable's.
    for k in (1, 10, 1000):
        many = program("a", {"s": READ, "a": ["case_of", "s", "c", [[j, f"t{j}"] for j in range(k)], None],
                             **{f"t{j}": ["prim", "add", [f"x{j}", f"y{j}"]] for j in range(k)}, **{f"x{j}": ["local", f"d0.a.b{j}"] for j in range(k)}, **{f"y{j}": READ for j in range(k)}})
        definitions, nodes, _ = compiled(many)
        c.require(definitions[0].cells == 5 and c.cell_names(definitions[0], nodes, False)[1] == ("d0.cell.1" if k > 1 else "d0.a.b0"), f"{k} branches")
    results["1, 10 and 1,000 branches"] = "5 cells"
    filling_cases(results)


def filling_cases(results):
    """Plans in which no two owners meet, and only the order at a stop is wrong: a cell is filled below a full one of its group. One plan for
    each step that fills a cell. The walk must refuse each by itself, and so must the comparison with the plan."""
    other = program("r", {"r": ["local", "d1.q"]}, ("q",), "d1")
    lets = program("a", {"a": ["let", "x", "b"], "x": READ, "b": ["let", "y", "s"], "y": READ, "s": ["prim", "add", ["l", "m"]], "l": ["local", "d0.a"], "m": ["local", "d0.b"]})
    ends = program("a", {"s": READ, "a": ["case_of", "s", "c", [[1, "x"], [0, "y"]], None], "x": ["local", "d0.a.b0"], "y": ["local", "d0.a.b1"]})
    sums = program("r", {"r": ["prim", "add", ["o", "k"]], "o": READ, "k": ["prim", "sub", ["x", "y"]], "x": READ, "y": READ})
    call = program("r", {"r": ["prim", "add", ["o", "k"]], "o": READ, "k": ["call", "d1", ["q"]], "q": READ})
    # name: the program, and the cells of its values and variables as they are and as they are planted
    for name, (written, values, variables, wrong) in {
        "the variable of an inner let": ((lets,), dict(x=3, y=4, l=5, m=6, s=7), dict(a=1, b=2), (dict(), dict(a=2, b=1))),
        "the variable of an arm": ((CHOICE,), dict(v=3, s=4, l=4, m=5, a=6), dict(b=1, a=2), (dict(), dict(b=2, a=1))),
        "the join, if the selection gives none": ((ends,), dict(s=2, x=3, y=3, a=3), dict(a=1), (dict(s=3, x=2, y=2, a=2), dict())),
        "a value": ((sums,), dict(o=1, x=2, y=3, k=4, r=5), dict(), (dict(x=3, y=2), dict())),
        "the value of a call": ((call, other), dict(o=1, q=2, k=3, r=4), dict(), (dict(o=2, q=3, k=1), dict()))}.items():
        definitions, nodes, code = compiled(*written)
        at = {nodes[i].occ: i for i in definitions[0].sites}
        held = lambda node: (node.binding,) if node.op == "let" else node.binders
        c.require(all(nodes[at[occ]].destination == cell for occ, cell in values.items()) and all(set(held(nodes[at[occ]])) == {cell} for occ, cell in variables.items()), name + ": the cells")
        changed = list(nodes)
        for occ, cell in wrong[0].items():
            changed[at[occ]] = replace(changed[at[occ]], destination=cell)
        for occ, cell in wrong[1].items():
            node = changed[at[occ]]
            changed[at[occ]] = replace(node, binding=cell) if node.op == "let" else replace(node, binders=(cell,) * len(node.binders))
            for i in definitions[0].sites:
                if nodes[i].op == "local" and nodes[i].binder_site == at[occ]:
                    changed[i] = replace(changed[i], binding=cell)
        code = c.lower(definitions, changed)
        reject(results, "Lower, order of filling: " + name, "Lower order of filling", c.verify_order, definitions, tuple(changed), code)
        reject(results, "Form, order of filling: " + name, "Form", c.form, definitions, tuple(changed), code, tuple(d.cells for d in definitions))


def jump_cases(results):
    definitions, nodes, (code,) = compiled(JUMP)
    entry = definitions[0]
    order = lambda changed: c.verify_order(definitions, nodes, (changed,))
    form = lambda changed: c.form(definitions, nodes, (changed,), (entry.cells,))
    wrapper = c.lower_body(0, entry, nodes, top=False)
    wrapped = lambda changed: c.verify_wrapper_order(entry, nodes, changed)
    tail = ("tail", 7)
    for name, change in {
        "a jump keeps the arm's binder": lambda x: without(x, ("release", 2), tail),
        "a jump keeps the let's binder": lambda x: without(x, ("release", 1), tail),
        "a jump keeps a formal": lambda x: without(x, ("release", 0), tail),
        "a jump releases the let's binder first": lambda x: exchanged(x, ("release", 2), ("release", 1), tail),
        "a jump releases the formal first": lambda x: exchanged(x, ("release", 1), ("release", 0), tail),
        "a path that goes on after its tail call": lambda x: without(x, ("jump", 7), tail),
    }.items():
        wrong(results, "Lower: " + name, "path", code, change(code), "Lower", order)
        wrong(results, "Form: " + name, "path", code, change(code), "Form jump and its releases", form)
        wrong(results, "Print wrapper: " + name, "path", wrapper, change(wrapper), "Print entry wrapper order", wrapped)
    ordinary = tuple(("step", 7) if step == tail else step for step in code)
    reject(results, "Lower: a tail call in an arm as an ordinary call", "Lower kind of edge", order, ordinary)
    reject(results, "Form: a tail call in an arm as an ordinary call", "Form jumps", form, ordinary)
    ending = code.index(("move", 6))
    reject(results, "Lower: no normal ending beside the jump", "Lower", order, code[:ending] + code[ending + 2:])
    reject(results, "Form: no normal ending beside the jump", "Form result", form, code[:ending] + code[ending + 2:])


def call_cases(results):
    """The text of a call: in a body with a choice the array has one cell more, which empties the others."""
    twice = program("a", {"s": READ, "a": ["case_of", "s", "c", [[1, "k"], [0, "m"]], None], "k": ["call", "d1", ["x", "y"]], "x": ["local", "d0.a.b0"], "y": READ,
                          "m": ["call", "d1", ["u", "w"]], "u": ["local", "d0.a.b1"], "w": READ})
    plain = program("k", {"k": ["call", "d1", ["x", "y"]], "x": READ, "y": READ})
    helper = program("r", {"r": ["local", "d1.b"]}, ("a", "b"), "d1")
    old, new = [["{ cell pass[2]={frame[%d],frame[%d]};", "frame[%d]=(cell){0};", "frame[%d]=(cell){0};"], ["{ cell pass[3]={frame[%d],frame[%d],{NULL,0,0}};", "frame[%d]=pass[2];", "frame[%d]=pass[2];"]]
    for name, written, form, count in (("with a choice", twice, new, 2), ("without a choice", plain, old, 1)):
        definitions, nodes, code = compiled(written, helper)
        body = c.print_body(0, definitions[0], nodes, code[0], top=True)
        at = [k for k, line in enumerate(body) if line.startswith("{ cell pass")]
        a, b = (nodes[i].destination for i in next(node for node in nodes if node.op == "call").args)
        right = [form[0] % (a, b), form[1] % a, form[2] % b]
        c.require(len(at) == count and all(body[k:k + 3] == right for k in at), "the text of a call " + name)
        other = old if form is new else new
        for fault, where, line, want in (
                ("the other text", slice(0, 3), [other[0] % (a, b), other[1] % a, other[2] % b], "Print O5 copy"), ("the other array", slice(0, 1), [other[0] % (a, b)], "Print O5 copy"),
                ("the other emptying", slice(1, 2), [other[1] % a], "Print O5 clear"), ("a full cell empties", slice(1, 2), ["frame[%d]=pass[1];" % a], "Print O5 clear"),
                ("one cell is not emptied", slice(2, 3), [], "Print O5 clear"), ("a cell beyond the array empties", slice(2, 3), ["frame[%d]=pass[3];" % b], "Print O5 clear")):
            wrong, k = list(body), at[-1]
            wrong[k:k + 3] = [*body[k:k + 3][:where.start], *line, *body[k:k + 3][where.stop:]]
            reject(results, f"Print, a call {name}: {fault}", want, c.verify_body, 0, definitions[0], nodes, code[0], wrong, True)


def text_cases(results):
    definitions, nodes, (code,) = compiled(CHOICE)
    entry = definitions[0]
    text = c.print_body(0, entry, nodes, code, top=True)
    verify = lambda lines: c.verify_body(0, entry, nodes, code, lines, top=True)
    verify(text)
    c.require(text[2] == "int b;" and [line for line in text if "b" in line and ("if(b" in line or "b=" in line)][:4]
              == ["b=a1_select(r,&f,8); if(b<0) goto stop;", "if(b==0) {", "} else if(b==1) {", "} else if(b==2) {"], "text of the paths")
    brace = len(text) - 1 - text[::-1].index("}", 1)
    select, first, second = (text.index(line) for line in ("b=a1_select(r,&f,8); if(b<0) goto stop;", "if(b==0) {", "} else if(b==1) {"))
    c.require(first == select + 1, "the paths follow the selection")
    release = text.index("if(!a1_release(r,&f,2,false)) return M1_INVALID;", second)
    plain = lambda lines: [line for line in lines if line != "}" and "if(b==" not in line]

    def put(at, *lines, drop=1):
        return [*text[:at], *lines, *text[at + drop:]]

    late = [*text[:brace], text[brace + 1], "}", *text[brace + 2:]]
    c.require(plain(late) == plain(text) and late != text, "the late brace changes no other line")
    reject(results, "Print: the closing brace one line late", "Print instructions", verify, late)
    early = [*text[:brace - 1], "}", text[brace - 1], *text[brace + 1:]]
    c.require(plain(early) == plain(text) and early != text, "the early brace changes no other line")
    reject(results, "Print: the closing brace one line early", "Print instructions", verify, early)
    changed = put(release, "if(!a1_release(r,&f,1,false)) return M1_INVALID;")
    c.require(changed[:second] == text[:second] and changed[brace:] == text[brace:], "the first path is unchanged")
    reject(results, "Print: the second arm releases the let's binder", "Print instructions", verify, changed)
    for name, lines in {
        "separate ifs": put(second, "}", "if(b==1) {"),
        "a repeated number": put(second, "} else if(b==0) {"),
        "an octal number": put(second, "} else if(b==01) {"),
        "a plain else": put(second, "} else {"),
        "an assignment for a comparison": put(second, "} else if(b=1) {"),
        "no brace": put(brace),
        "a selection whose stop is ignored": put(select, "b=a1_select(r,&f,8);"),
        "a selection of another site": put(select, "b=a1_select(r,&f,9); if(b<0) goto stop;"),
        "a selection into another variable": put(select, "c=a1_select(r,&f,8); if(c<0) goto stop;"),
        "a path before the selection": [*text[:select], text[first], text[select], *text[first + 1:]],
        "no variable": put(2),
        "a set variable": put(2, "int b=0;"),
        "a second variable": put(2, "int b;", "int b;"),
        "no enter": put(text.index("if(!a1_enter(r,&f,8)) goto stop;")),
    }.items():
        reject(results, "Print: " + name, "Print", verify, lines)
    # A body without an analysis has no variable, and none of these lines belongs to its grammar.
    straight = program("s", {"s": READ})
    definitions, nodes, (code,) = compiled(straight)
    text = c.print_body(0, definitions[0], nodes, code, top=True)
    c.require("int b;" not in text, "no variable without an analysis")
    for line in ("int b;", "if(!a1_enter(r,&f,1)) goto stop;", "if(b==0) {"):
        reject(results, "Print: straight body with " + line, "Print instructions outside sequence",
               lambda lines: c.verify_body(0, definitions[0], nodes, code, lines, top=True), [*text[:3], line, *text[3:]])


def nullary_cases(results):
    """A definition without parameters names its unused argument before the variable of its analysis. Only E2 has such."""
    entry = program("s", {"s": READ})
    nullary = program("a", {"s": ["literal", "v1"], "a": ["case_of", "s", "c", [[0, "t"]], "e"], "t": ["local", "z.a.b0"],
                            "e": ["literal", "v1"]}, (), "z")
    definitions, nodes, _ = c.resolve((entry, nullary))
    code = c.lower(definitions, nodes, True)
    c.verify_order(definitions, nodes, code, True)
    c.form(definitions, nodes, code, tuple(d.cells for d in definitions), True)
    text = c.print_body(1, definitions[1], nodes, code[1], top=False)
    verify = lambda lines: c.verify_body(1, definitions[1], nodes, code[1], lines, top=False)
    verify(text)
    at = text.index("int b;")
    c.require(text[at - 1] == c.UNUSED and text.count(c.UNUSED) == text.count("int b;") == 1, "opening of a body without parameters")
    results["an analysis without parameters"] = f"{len(text)} lines"
    for name, lines in {"the two opening lines swapped": [*text[:at - 1], text[at], text[at - 1], *text[at + 1:]],
                        "no line for the unused argument": text[:at - 1] + text[at:],
                        "no variable without parameters": text[:at] + text[at + 1:]}.items():
        reject(results, "Print: " + name, "Print opening", verify, lines)


def name_cases(results):
    def sites(**changes):
        return (replace(CHOICE, sites={**CHOICE.sites, **changes}),)

    for name, changes in {
        "a binder in another arm": dict(u=["local", "d0.a.b0"]), "an arm's binder in the else": dict(e=["local", "d0.a.b1"]),
        "an arm's binder in the subject": dict(s=["local", "d0.a.b0"]), "an arm's binder in the let's value": dict(v=["local", "d0.a.b0"]),
        "a binder for the else": dict(e=["local", "d0.a.b2"]), "the analysis itself as a binder": dict(u=["local", "d0.a"]),
    }.items():
        reject(results, "Name: " + name, "Name foreign binder", c.resolve, sites(**changes))
    for name, item in {"no else": ["case_of", "s", "c", [[1, "t"], [0, "u"]]], "arms that are no list": ["case_of", "s", "c", "t", "e"],
                       "an arm of one part": ["case_of", "s", "c", [["t"], [0, "u"]], "e"]}.items():
        reject(results, "Name: " + name, "Name analysis form", c.resolve, sites(a=item))
    reject(results, "Name: one body for two arms", "Name repeated or cyclic occurrence", c.resolve, sites(a=["case_of", "s", "c", [[1, "t"], [0, "t"]], "e"]))
    reject(results, "Name: a body that is no site", "Name child", c.resolve, sites(a=["case_of", "s", "c", [[1, "t"], [0, "z"]], "e"]))
    # A read names the analysis, and its place tells the arm. The alternative's number stands in the node only.
    definitions, nodes, _ = compiled(CHOICE)
    turned = compiled(*sites(a=["case_of", "s", "c", [[0, "t"], [1, "u"]], "e"]))
    c.require(turned[1:] == (tuple(replace(n, alternatives=(0, 1)) if n.alternatives else n for n in nodes), c.lower(definitions, nodes)),
              "the lowering does not depend on the alternatives' numbers")
    for name, occ, members in (("a read of the arm's binder in the subject", "s", dict(binding=2, binder_site=8)),
                               ("a read of the let's cell through the analysis", "u", dict(binding=1))):
        read = next(i for i, node in enumerate(nodes) if node.occ == occ)
        reject(results, "Form: " + name, "Form binder", c.form, definitions, (*nodes[:read], replace(nodes[read], **members), *nodes[read + 1:]),
               c.lower(definitions, nodes), (definitions[0].cells,))


def source_cases(results):
    """Graphs of another program than the written one. Those marked True are sound in themselves, so the checks of the
    code accept them: only the comparison with the source refuses them."""
    definitions, nodes, _ = compiled(CHOICE)
    entry = definitions[0]
    at = {nodes[i].occ: i for i in entry.sites}
    a, subject, first, second, other = at["a"], at["s"], at["t"], at["u"], at["e"]

    def graph(changes, surplus=0, up=0):
        """The graph with some nodes changed, and room for `up` more binders below the temporaries."""
        found = list(nodes)
        for i, members in changes.items():
            found[i] = replace(found[i], **members)
        found = [replace(n, destination=n.destination + up) if n.occ != "entry" else n for n in found]
        return (replace(entry, surplus=entry.surplus + surplus),), tuple(found)

    turned = {a: dict(args=(subject, second, first, other)), first: dict(position=3), second: dict(position=2)}
    # What a Name makes that visits the arms from the last to the first: everything is numbered in that order.
    backwards = replace(CHOICE, sites={**CHOICE.sites, "a": ["case_of", "s", "c", [[0, "u"], [1, "t"]], "e"],
                                       "l": ["local", "d0.a.b1"], "u": ["local", "d0.a.b0"]})
    visited = c._resolve((backwards,), None)[:2]
    numbered = visited[0], tuple(replace(n, alternatives=(1, 0)) if n.alternatives else n for n in visited[1])
    for name, (changed, expected, sound) in {
        "the arms visited in another order": (visited, "Source order of the paths", True),
        "the arms visited in another order, their numbers not": (numbered, "Source order of the paths", True),
        "the arms exchanged in the node only": (graph(turned), "Source order of the paths", False),
        "the else as the second arm": (graph({a: dict(args=(subject, first, other, second)), other: dict(position=3), second: dict(position=4)}),
                                       "Source order of the paths", False),
        "the numbers exchanged": (graph({a: dict(alternatives=(0, 1))}), "Source alternatives", True),
        "a number of no arm": (graph({a: dict(alternatives=(1, 2))}), "Source alternatives", True),
        "one number too few": (graph({a: dict(alternatives=(1,))}), "Source alternatives", True),
        "a number for the else": (graph({a: dict(alternatives=(1, 0, 2))}), "Source alternatives", True),
        "a number on a let": (graph({entry.root: dict(alternatives=(0,))}), "Source alternatives", True),
        "a binder for the else": (graph({a: dict(binders=(2, 2, 2))}), "Source binder for each arm", True),
        "no binder for the second arm": (graph({a: dict(binders=(2,))}), "Source binder for each arm", False),
        "one cell for the let's name and an arm's": (graph({entry.root: dict(binding=2), at["m"]: dict(binding=2)}), "Source cells of the names", False),
        "the let's name read as the arm's": (graph({at["m"]: dict(binding=2, binder_site=a)}), "Source name that is read", True),
        "the arm's name read as the let's": (graph({at["l"]: dict(binding=1, binder_site=entry.root)}), "Source name that is read", True),
        "the arm's name read as the formal's": (graph({second: dict(binding=0, binder_site=0)}), "Source name that is read", True),
        "the let's cell read as the arm's": (graph({second: dict(binding=1)}), "Source name that is read", False),
        "the right cell read at another site": (graph({second: dict(binder_site=entry.root)}), "Source name that is read", False),
        "a let for the analysis": (graph({a: dict(op="let", binders=(), alternatives=())}), "Source analysis", False),
        "a site with another name": (graph({other: dict(occ="z")}), "Source sites", True),
        "a site of another definition": (graph({other: dict(definition=1)}), "Source sites", False),
        "another root": (((replace(entry, root=a),), nodes), "Source sites", False),
        "no definition": (((), nodes), "Source definitions", False),
    }.items():
        c.require(changed != (definitions, nodes), name + ": no change")
        reject(results, "Source: " + name, expected, arms.check_source, (CHOICE,), *changed)
        try:
            check(*changed, c.lower(*changed))
            accepted = True
        except (ValueError, LookupError):
            accepted = False
        c.require(accepted == sound, f"{name}: the checks of the code " + ("accept it" if accepted else "refuse it"))
    arms.check_source((CHOICE,), definitions, nodes)
    # Another numbering of the cells is no fault here: a cell for each arm, with its read. Form knows the plan, and refuses this one.
    arms.check_source((CHOICE,), *graph({a: dict(binders=(2, 3)), second: dict(binding=3)}, 1, 1))
    # Name calls the comparison. With a Name that turns the paths round, no graph comes out.
    right = c._resolve
    try:
        c._resolve = lambda written, trace: (*numbered, (0,))
        reject(results, "Source: Name calls the comparison", "Source order of the paths", c.resolve, (CHOICE,))
    finally:
        c._resolve = right


def bound_cases(results):
    """Tickets for the cells of the largest path. The sets are those of the deepest path, not of all paths together."""
    helper = program("u", {"u": ["local", "h.x"]}, ("x",), "h")
    calls = program("a", {"s": READ, "a": ["case_of", "s", "c", [[0, "f"], [1, "g"]], "e"], "f": ["call", "h", ["x"]],
                          "x": ["local", "d0.a.b0"], "g": ["call", "h", ["k"]], "k": ["call", "h", ["y"]],
                          "y": ["local", "d0.a.b1"], "e": READ})
    definitions, nodes, _ = compiled(calls, helper)
    bounds = c.storage(definitions, nodes)
    # p, one for both variables, one for s, x and y, one for k, and the one cell of a, f, g and e. Then the helper's x and u, and the projection.
    c.require((definitions[0].cells, bounds["T"], bounds["set_bound"], bounds["position_bound"]) == (5, 5 + 2 + 1, 2, 2), "bounds of paths")
    c.require(c.cell_names(definitions[0], nodes, top=False) == ["d0.p", "d0.cell.1", "d0.t1", "d0.t2", "d0.t3"],
              "names of the cells")
    results["bounds of paths"] = bounds["bounds"]
    definitions, nodes, _ = compiled(JUMP)
    bounds = c.storage(definitions, nodes)
    c.require((bounds["T"], bounds["set_bound"]) == (8, 1), "a jump in an arm needs no second frame")
    results["bounds of a jump in an arm"] = bounds["T"]
    # A subject is open until its selection. So an analysis in a subject adds one, and one in a path adds none.
    one = ["case_of", "s", "c", [], "e"]
    leaf = {"s": READ, "e": READ, "a": one}
    called = lambda x: program("a", {"a": ["case_of", "s", "c", [], "e"], "s": ["local", "h.x"], "e": x, **({"y": ["local", "h.x"]} if x[0] == "call" else {})}, ("x",), "h")
    seen = {}
    for name, written in {
        "no analysis": (program("s", {"s": READ}),), "one": (program("a", leaf),),
        "one in the subject": (program("b", {**leaf, "b": ["case_of", "a", "c", [], "f"], "f": READ}),),
        "one in the path": (program("b", {**leaf, "b": ["case_of", "t", "c", [], "a"], "t": READ}),),
        "in a call in the subject": (program("b", {"b": ["case_of", "k", "c", [], "e"], "k": ["call", "h", ["s"]], "s": READ, "e": READ}), called(["local", "h.x"])),
        "in a call in the path": (program("b", {"b": ["case_of", "s", "c", [], "k"], "k": ["call", "h", ["e"]], "s": READ, "e": READ}), called(["local", "h.x"])),
        "a call of itself in the subject": (program("b", {"b": ["case_of", "k", "c", [], "e"], "k": ["call", "d0", ["s"]], "s": READ, "e": READ}),),
    }.items():
        definitions, nodes, _ = compiled(*written)
        seen[name] = c.subjects(definitions, nodes)
    # The bound of a call in a path is one too large: it is the sum over the frames, wherever the call stands.
    c.require(seen == {"no analysis": 0, "one": 1, "one in the subject": 2, "one in the path": 1, "in a call in the subject": 2,
                       "in a call in the path": 2, "a call of itself in the subject": c.DEPTH}, f"open subjects: {seen}")
    results["open subjects"] = seen


def refusal_cases(results):
    """Only a3b-pair runs an analysis, also with a jump out of an arm. The older editions give a tool error on every route, never a
    report. Profile a3a-pair has no row for an analysis, so there each one is a ground, and the image that says so never runs."""
    def start(written, profile, reading=None):
        data = {"context": {"descriptors": {"profile": profile}}, "program": {"entry": "d0", "definitions": {
            w.name: {"parameters": list(w.parameters), "root": w.root, "sites": w.sites} for w in written}}}
        if c.a2_subject.edition_name(profile) == "E3":  # its whole envelope, so that only the image is refused. It has no member "reading".
            data["context"].update(export="b", scope="serial-root", schedule="no-external-interruption", program="X", build="B",
                                   admission="A", admission_map="M")
            data["context"]["descriptors"].update(canonical="K0", hash="H0")
            count = max([j + 1 for w in written for x in w.sites.values() if x[0] == "case_of" for j, _ in x[3]], default=1)
            data.update(batch="X", start="X", pool={"v1": 1}, admissions={}, offered=["h"], grant={}, declarations=[["c", count]], selection=[],
                        builtin_pool=[])
        if c.a2_subject.edition_name(profile) == "E2":  # the same for this edition, which has no reading
            data["context"].update(export="b", scope="serial-root", schedule="no-external-interruption")
            data.update(batch="X", start="X", pool={}, admissions={}, offered=["h"], grant={}, declarations={}, selection=[])
            reading = None
        return c.encode(data if reading is None else {**data, "reading": reading})

    alone = program("a", {"s": READ, "a": ["case_of", "s", "c", [[0, "x"]], None], "x": ["local", "d0.a.b0"]})
    unused = program("a", {"s": ["local", "h.p"], "a": ["case_of", "s", "c", [], "e"], "e": ["local", "h.p"]}, name="h")
    for case, written in (("alone", (alone,)), ("in a let", (CHOICE,)), ("with a jump", (JUMP,)),
                          ("in an unused definition", (program("s", {"s": READ}), unused))):
        for profile in ("b2-pair", "b3-pair", "b4-pair", "b8-pair", "b13-pair", "a1-add-pair", "a2-pair", "a3a-pair", "a3b-pair"):
            for reading in (None, "metered"):
                for mode in c.MODES:
                    for route in (emit, c.emit):
                        e3 = c.a2_subject.edition_name(profile) == "E3"
                        reports = profile == "a3a-pair" and not reading
                        runs = profile == "a3b-pair" and not reading
                        document = start(written, profile, reading)
                        try:
                            made = route(document, mode)[1]
                        except ValueError as fault:
                            wanted = "E3 members" if e3 else "analysis not supported yet"
                            c.require(not reports and not runs and str(fault) == wanted, f"{case} {profile}: {fault}")
                        else:
                            wanted = c.digest(c.a2_subject.record(c.decode(document))) if runs else "none: the program has a ground, so its image only reports"
                            c.require((reports or runs) and made["export"] == wanted, f"{case} {profile}: an image")
    results["refused"] = "4 programs, 9 profiles, 2 readings, 2 modes, 2 routes; with a3a-pair and no reading, an image that only reports; with a3b-pair, four images"
    # A second line of defence, for a graph that did not come through emit.
    definitions, nodes, _ = compiled(CHOICE)
    reject(results, "Price: an analysis", "Price definition and operation", c.price, definitions, nodes, "a1-add-pair")
    # The same scan says nothing about a document of another shape. The reader refuses it as before.
    for name, broken in {"definitions as a list": [], "a definition as a list": {"d0": []}, "sites as a list": {"d0": {"sites": [["case_of"]]}},
                         "no definitions": None, "a site as text": {"d0": {"sites": {"a": "case_of"}}}}.items():
        c.require(not arms.written({"definitions": broken}), name)
    c.require(not arms.written(None) and not arms.written({}), "no program")
    results["other shapes"] = "left to the reader"


def exercise():
    results = {}
    for cases in (lowering_cases, order_cases, check_cases, sharing_cases, call_cases, jump_cases, text_cases, nullary_cases, name_cases, source_cases, bound_cases, refusal_cases):
        cases(results)
    return results


if __name__ == "__main__":
    for name, result in exercise().items():
        print(name, result)
