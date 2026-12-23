"""What is alive under four definitions, at every formation of one run. A third small evaluator, by the author of the text, without grants.

  scope      held to the end of the scope, as in the text (L-b)
  last-read  a binding is held while a site that can still be reached in its activation reads it
  frame      a value is alive until the activation that formed it returns or jumps; a returned value goes to the caller
  ever       everything formed (that is C)
and scope-each: as scope, but a value counts once for every path that leads to it.
heights(document) gives for each the largest V, operands and result included."""
import sys, threading
sys.setrecursionlimit(10**6)
threading.stack_size(512 * 1024 * 1024)

bits = lambda n: max(1, n.bit_length())


class Val:
    __slots__ = ("kind", "x", "kids", "cost")
    def __init__(self, kind, x, kids, cost): self.kind, self.x, self.kids, self.cost = kind, x, kids, cost


def heights(document, each=True, check=None):
    out = []
    def go():
        try: out.append(_heights(document, each, check))
        except BaseException as e: out.append(e)
    t = threading.Thread(target=go); t.start(); t.join()
    if isinstance(out[0], BaseException): raise out[0]
    return out[0]


class Failed(Exception): pass


def _heights(document, each, check):
    defs, entry = document["program"]["definitions"], document["program"]["entry"]
    pool = {}
    def load(l):
        if l not in pool:
            e = document["pool"][l]
            pool[l] = Val("n", e, (), 0) if isinstance(e, int) else Val("t", None, tuple(map(load, e[1])), 0) if e[0] == "tuple" else \
                Val("c", (e[1], e[3]), (load(e[4]),), 0) if e[0] == "case" else Val("n", int("".join(map(str, e[2]))[::-1], 2), (), 0)
        return pool[l]
    empty = Val("t", None, (), 0)
    none = Val("c", ("option", 0), (empty,), 0)
    free = {}
    def reads(d, s):
        if (d, s) not in free:
            n = defs[d]["sites"][s]
            free[d, s] = {n[1]} if n[0] == "local" else set().union(*(reads(d, c) for c in children(n)))
        return free[d, s]
    def children(n):
        k = n[0]
        return [] if k in ("local", "literal") else [n[1], n[2]] if k in ("let", "get") else n[2] if k in ("call", "prim") else n[1] if k == "tuple" else \
            [n[3]] if k == "case" else [n[1]] if k == "length" else [n[1], *(b for _, b in n[3]), *([n[4]] if n[4] else [])]
    # one frame for every expression that waits: (obtained operands, environment, sites of it that are still to come)
    waiting, made = [], [[]]
    top = dict.fromkeys(["scope", "last-read", "frame", "ever"] + (["scope-each"] if each else []), 0)
    total, trace = 0, []
    def alive(roots, each=False):
        seen, sum_, todo = set(), 0, list(roots)
        while todo:
            v = todo.pop()
            if not each and id(v) in seen: continue
            seen.add(id(v))
            sum_ += v.cost
            todo += v.kids
        return sum_
    size = {}
    def paths(v):
        if id(v) not in size: size[id(v)] = (v, v.cost + sum(map(paths, v.kids)))
        return size[id(v)][1]
    def form(d, s, env, ops, v):
        nonlocal total
        scope = [*ops, *env.values()]
        last = list(ops)
        frame = [x for f in made for x in f]
        for held, e, d2, rest in waiting:
            scope += [*held, *e.values()]
            last += [*held, *(e[b] for r in rest for b in reads(d2, r) if b in e)]
        # one environment is shared by the frames of an activation: count its bindings once for scope-each
        now = {"scope": alive(scope), "last-read": alive(last), "frame": alive(frame), "ever": total}
        if each:
            roots, envs = list(ops), {id(env): env}
            for held, e, _, _ in waiting: roots += held; envs[id(e)] = e
            slots = {(b, id(v)): v for e in envs.values() for b, v in e.items()}
            now["scope-each"] = sum(map(paths, roots)) + sum(map(paths, slots.values()))
        for k in top: top[k] = max(top[k], now[k] + v.cost)
        trace.append(now["scope"])
        total += v.cost
        made[-1].append(v)
        return v
    num = lambda n: Val("n", n, (), bits(n))
    def ev(d, s, env, whole):
        n = defs[d]["sites"][s]
        k = n[0]
        if k == "local": return env[n[1]]
        if k == "literal": return load(n[1])
        if k == "let":
            waiting.append(((), env, d, [n[2]])); v = ev(d, n[1], env, False); waiting.pop()
            return ev(d, n[2], {**env, f"{d}.{s}": v}, whole)
        if k == "case_of":
            rest = [b for _, b in n[3]] + ([n[4]] if n[4] else [])
            waiting.append(((), env, d, rest)); v = ev(d, n[1], env, False); waiting.pop()
            count = {**{"option": 2, "order": 3, "truth": 2}, **dict(document["declarations"])}[n[2]]
            if v.kind != "c" or v.x[0] != n[2]: return none
            for i, (j, b) in enumerate(n[3]):
                if j == v.x[1]: return ev(d, b, {**env, f"{d}.{s}.b{i}": v.kids[0]}, whole)
            return ev(d, n[4], env, whole)
        kids, ops = children(n), []
        for i, c in enumerate(kids):
            waiting.append((tuple(ops), env, d, kids[i + 1:])); ops.append(ev(d, c, env, False)); waiting.pop()
        if k == "call":
            if whole and n[1] == d: return ("jump", ops)
            waiting.append(((), env, d, [])); v = invoke(n[1], ops); waiting.pop()
            return v
        if k == "tuple": return form(d, s, env, ops, Val("t", None, tuple(ops), 1 + len(ops)))
        if k == "case": return form(d, s, env, ops, Val("c", (n[1], n[2]), tuple(ops), 2))
        x, y = ops[0], ops[-1]
        if k == "length": return form(d, s, env, ops, num(len(x.kids))) if x.kind == "t" else none
        if k == "get": return x.kids[y.x] if x.kind == "t" and y.kind == "n" and y.x < len(x.kids) else none
        if x.kind != "n" or y.kind != "n": return none
        if n[1] == "add": return form(d, s, env, ops, num(x.x + y.x))
        if n[1] == "sub": return form(d, s, env, ops, num(max(0, x.x - y.x)))
        return form(d, s, env, ops, Val("c", ("order", 0 if x.x < y.x else 1 if x.x == y.x else 2), (empty,), 2))
    def match(q, v, got):
        if q[0] == "var": got.append((q[1], v)); return True
        if v.kind != "c" or v.x != (q[1], q[2]): return False
        return match(q[3][0], v.kids[0], got) if q[3] else v.kids[0].kind == "t" and not v.kids[0].kids
    def invoke(name, args):
        made.append([])
        while True:
            x = defs[name]
            env = {f"{name}.{p}": a for p, a in zip(x["parameters"], args)}
            if "rules" in x:
                for i, rule in enumerate(x["rules"]):
                    got = []
                    if all(match(q, a, got) for q, a in zip(rule["patterns"], args)):
                        env.update({f"{name}.r{i}.{v}": a for v, a in got}); root = rule["body"]; break
                else: raise Failed
            else: root = x["root"]
            v = ev(name, root, env, True)
            if not isinstance(v, tuple):
                made.pop(); made[-1].append(v); return v
            args = v[1]
            made[-1] = list(args)
    try: invoke(entry, [load(document["admissions"][document["offered"][0]])])
    except Failed: pass
    if check is not None: check.extend(trace)
    return top


if __name__ == "__main__":
    import examples as X
    print("| Program | Arguments | held to the end of the scope | held to the last read | until the activation ends | ever formed (C) | scope, counted per path |\n|---|---|---:|---:|---:|---:|---:|")
    for name, f, rows in X.TABLE:
        for x in rows:
            h = heights(f(*x))
            e = h["scope-each"]
            print(f"| {name} | {', '.join(map(str, x))} | {h['scope']} | {h['last-read']} | {h['frame']} | {h['ever']} | {e if e < 10**6 else 'about 2^%d' % (e.bit_length() - 1)} |", flush=True)
