"""What the sentences say, as a computation. Written from Assumed.lean, Price.lean and Run.lean (pay) alone, not from the runtime."""
import re
def bits(n): return max(1, n.bit_length())
def h(v): return bits(v[1]) if v[0] == "n" else 1
EMPTY = ("t",)
NONE = ("c", 0, 0, EMPTY)
def nat(n): return ("n", n)

def quote(op, x, y):
    """work, construction, lo, hi, value"""
    if x[0] != "n" or y[0] != "n": return h(x) + h(y) + 1, 0, 0, 0, NONE
    x, y = x[1], y[1]; a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
    if op == "ADD":
        return a + b + m + 1 + 4 * p + 2 * (m + 1), bits(x + y), a + 1 if a == b and a >= 2 else m, m + 1, nat(x + y)
    if op == "SUB":
        d = max(x - y, 0)
        return a + b + a + 4 * p + 2 * (m + 1), bits(d), 1 if a <= b + 1 else a - 1, 1 if a < b else max(1, a - 1) if a == b else a, nat(d)
    return a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2, 2, 2, ("c", 1, 0 if x < y else 1 if x == y else 2, EMPTY)

COLUMNS = "occ place label op left right parent position definition callee arity binding dest args formals binder_site choice alternative arms heads".split()
def table(text):
    """The rows of a text, with the arrays that they name. Names here have no comma and no quotation mark."""
    arrays = {m[1]: [int(x) for x in m[2].split(",") if x] for m in re.finditer(r"static const size_t (args_\d+)\[\]=\{([\d,]*)\};", text)}
    block = text[text.index("static const node nodes[]={\n") + 28:]
    rows = []
    for line in block[:block.index("\n};")].split("\n"):
        r = dict(zip(COLUMNS, line[1:-2].split(",")))
        for k, v in r.items():
            r[k] = v[1:-1] if v[0] == '"' else None if v == "NULL" else int(v.rstrip("u")) if v.rstrip("u").isdigit() else v
        r["args"] = arrays.get(r["args"])
        rows.append(r)
    return rows

class Memory:
    """What the theorem looks at. `ended`: the end that a refused event said."""
    def __init__(self, cells, result=None, bal=None, trace=(), stop=None, record=None, fault=False, short=False, limit=False):
        self.cells, self.result, self.bal, self.trace, self.stop, self.record = list(cells), result, tuple(bal), list(trace), stop, record
        self.fault, self.short, self.limit = fault, short, limit
    def but(self, **k):
        m = Memory(self.cells, self.result, self.bal, self.trace, self.stop, self.record, self.fault, self.short, self.limit)
        for a, b in k.items(): setattr(m, a, b)
        return m
    def put(self, i, v):
        c = list(self.cells); c[i] = v
        return c
    def ready(self): return self.stop is None and self.record is None and not (self.fault or self.short or self.limit)
    def said(self): return dict(bal=self.bal, trace=self.trace, stop=self.stop, record=self.record, fault=self.fault, short=self.short, limit=self.limit)
    def all(self): return dict(self.said(), cells=self.cells, result=self.result)

def due(rows, offer, cells, i):
    """site, operation, (work, cons, lo, hi, value), cell"""
    r = rows[i]; op = r["op"]; site = (r["definition"], r["occ"])
    if op == "ENTRY": q = (1, 0, 0, 0, offer["input"])
    elif op == "LOCAL":
        v = cells[r["binding"]]
        if v is None: return None
        q = (1, 0, 0, 0, v)
    elif op == "LITERAL": q = (1, 0, 0, 0, offer["pool"][r["label"]])
    else:
        x, y = (cells[rows[a]["dest"]] for a in r["args"])
        if x is None or y is None: return None
        q = quote(op, x, y)
    return site, op, q, r["dest"]

def pay(schedule, d, bal, trace):
    """("go", balance, trace) or ("stop", end, balance, trace)"""
    site, op, (w, c, lo, hi, _), _ = d
    visit = sum(e[0] == site for e in trace) + 1
    plan = schedule if schedule and tuple(schedule["selection"][:2]) == site and schedule["selection"][2] == visit else None
    halt = lambda after, out, b, t: ("stop", ("interrupted", after, plan["cause"], site, visit, out), b, t)
    event = (site, visit, op.lower(), w, c)
    if plan and plan["after"] == "before-quote": return halt("before-quote", (0, 0), bal, trace)
    if bal[0] < w: return "stop", ("cut", site, visit, "work", w, lo, hi, bal), bal, trace
    if bal[1] < c: return "stop", ("cut", site, visit, "construction", w, c, c, bal), bal, trace
    if plan and plan["after"] == "hold": return halt("hold", (w, c), bal, trace)
    after = (bal[0] - w, bal[1] - c)
    if plan: return halt("commit", (0, 0), after, [event] + trace)
    return "go", after, [event] + trace

def supposed(rows, offer, m, call, i, once=False, n=None):
    """The sentence for this call in the memory m: (name, what it says), or None if none supposes this state.
    What it says: `answer`, the members that are said, and `escape`, if a limit may excuse the call. `once`: with the entry's order added."""
    if call == "step":
        if not m.ready() or i >= len(rows): return None
        d = due(rows, offer, m.cells, i)
        if not d or m.cells[d[3]] is not None or (once and (i == 0) != (not m.trace)): return None
        p = pay(offer["schedule"], d, m.bal, m.trace)
        if p[0] == "go": return "r_step", 1, m.but(cells=m.put(d[3], d[2][4]), bal=p[1], trace=p[2]).all(), "false"
        return "r_step", 0, m.but(stop=p[1], bal=p[2], trace=p[3]).said(), "false"
    if call == "release" and not m.fault and i < len(m.cells) and m.cells[i] is not None: return "r_release", 1, m.but(cells=m.put(i, None)).all(), None
    if call == "give" and not m.fault and m.result is not None: return "r_releaseResult", 1, m.but(result=None).all(), None
    if call == "clean" and not m.fault: return "r_clean", 1, m.said(), None
    if call == "abandon": return "r_abandon", -1, m.said(), None
    if call == "move" and not m.fault and i < len(m.cells) and m.cells[i] is not None and m.result is None:
        return "r_move", 1, m.but(cells=m.put(i, None), result=m.cells[i]).all(), None
    if call == "project":
        if m.ready() and m.result is not None: return "r_project", 1, m.but(record=(("returned", m.result), m.bal, m.trace)).all(), "any"
        if m.stop and m.record is None and not (m.fault or m.short or m.limit): return "r_projectStop", 1, dict(record=(m.stop, m.bal, m.trace), limit=False), "any"
    return None
