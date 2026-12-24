"""The sentences that the next steps of the theorem will need: tuples, cases, get, length, let, analyses, calls, tail calls, rules. In the form of
those that are there. Memory gets: the frames under one another, the open argument sets, the open subjects, and the call that is paid but not entered.
In a cell stands (value, mark). The mark is the number of the payment that stands for the value, or None: the variable of an arm or a rule has none."""
import re, copy, os
TAIL_IN_ROOT = "TAIL_IN_ROOT" in os.environ  # textruns.py: the entry may jump too
from model import bits, h, EMPTY, NONE, nat, quote, pay

class Text:
    def __init__(self, text):
        from model import table
        self.rows = table(text)
        find = lambda p: {int(m[1]): m[2] for m in re.finditer(p, text)}
        self.choices = re.findall(r'\{"([^"]*)","\d+"\}', re.search(r"static const m1_choice choices\[\]=\{(.*)\};", text)[1])
        arms = find(r"static const arm arms_(\d+)\[\]=\{(.*)\};")
        tags = {k: [tuple(map(int, x)) for x in re.findall(r"\{(\d+),(\d+)u?\}", v)] for k, v in find(r"static const struct case_tag tags_(\d+)\[\]=\{(.*)\};").items()}
        heads = find(r"static const pattern heads_(\d+)\[\]=\{(.*)\};")
        for i, r in enumerate(self.rows):
            name = lambda x: int(x.split("_")[1])
            r["arms"] = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(\d+),\"", arms[name(r["arms"])])] if r["arms"] else []
            if r["heads"]:
                k = name(r["heads"])
                places = [(tags[k][int(o):int(o) + int(d)], None if n == "NULL" else int(c)) for o, d, c, n in re.findall(r"\{tags_\d+\+(\d+),(\d+),(\d+),(NULL|\"[^\"]*\")\}", heads[k])][:-1]
                r["heads"] = [places[j:j + r["choice"]] for j in range(0, len(places), r["choice"])]
        self.body = {r["definition"]: i for i, r in enumerate(self.rows) if i and not r["parent"]}
        self.frame = max(map(int, re.findall(r"^cell frame\[(\d+)\]", text, re.M)))
        self.sets = int((re.search(r"loom_a1_sets\[(\d+)\]", text) or [0, 0])[1]); self.subjects = int((re.search(r"loom_a1_subjects\[(\d+)\]", text) or [0, 0])[1])
        self.capacity = int(re.search(r"loom_a1_tickets\[(\d+)\]", text)[1])
    def place(self, i):
        """The place of an argument that the value of row i goes to, if it does: up through the bodies of lets and through analyses."""
        r = self.rows[i]
        while r["parent"] and (self.rows[r["parent"]]["op"] == "ANALYSIS" or (r["position"] == 2 and self.rows[r["parent"]]["op"] == "LET")): r = self.rows[r["parent"]]
        return (r["parent"], r["position"] - 1) if r["parent"] and self.rows[r["parent"]]["op"] == "CALL" else None

    def ordered(self, m, i):
        """Every tuple or case that waits for row i, in this frame or in a caller, has the values of its earlier fields in their cells: the line of an
        event says their widths."""
        for f in reversed(m.frames):
            r = self.rows[i]
            while r["parent"]:
                up = self.rows[r["parent"]]
                if up["op"] in ("TUPLE", "CASE") and any(f["cells"][self.rows[a]["dest"]] is None for a in up["args"][:r["position"] - 1]): return False
                r = up
            i = f["call"]
        return True

class State:
    def __init__(self, t, grant):
        self.frames, self.result, self.bal, self.trace = [dict(cells=[None] * t.frame, of=t.rows[0]["definition"], call=0, mark=None)], None, tuple(grant), []
        self.stop, self.record, self.sets, self.subjects, self.entering, self.limit = None, None, [], [], None, False
        self.tickets = 0
    def seen(self):
        return dict(cells=[[c and c[0] for c in f["cells"]] for f in self.frames], result=self.result and self.result[0], bal=self.bal, trace=self.trace,
                    stop=self.stop, record=self.record, sets=len(self.sets), open=len(self.subjects))

def event(t, m, i, offer):
    r = t.rows[i]; op = r["op"]; cells = m.frames[-1]["cells"]; site = (r["definition"], r["occ"])
    plain = lambda v: (1, 0, 0, 0, v)
    if op == "ENTRY": q = plain(offer["input"])
    elif op == "LOCAL":
        if cells[r["binding"]] is None: return None
        q = plain(cells[r["binding"]][0])
    elif op == "LITERAL": q = plain(offer["pool"][r["label"]])
    else:
        xs = [cells[t.rows[a]["dest"]] for a in r["args"] or []]
        if None in xs: return None
        xs = [x[0] for x in xs]
        if op == "CALL": q = plain(None)
        elif op in ("ADD", "SUB", "COMPARE"): q = quote(op, *xs)
        elif op == "TUPLE": n = len(xs) + 1; q = (sum(map(h, xs)) + n, n, n, n, ("t", *xs))
        elif op == "CASE": q = (h(xs[0]) + 2, 2, 2, 2, ("c", r["choice"], r["alternative"], xs[0]))
        elif op == "LENGTH":
            if xs[0][0] == "t": n = len(xs[0]) - 1; b = bits(n); q = (1 + b, b, b, b, nat(n))
            else: q = (h(xs[0]) + 1, 0, 0, 0, NONE)
        elif op == "GET":
            x, y = xs; inside = x[0] == "t" and y[0] == "n" and y[1] < len(x) - 1
            q = (h(x) + h(y) + 1, 0, 0, 0, x[1 + y[1]] if inside else NONE)
        else: return None
    return site, op, q, r["dest"]

def fits(pattern, v):
    """The value of the variable, True if the place has none, or None."""
    tags, cell = pattern
    for c, n in tags:
        if v[0] != "c" or (v[1], v[2]) != (c, n): return None
        v = v[3]
    return v if cell is not None else True if v == EMPTY else None

def says(t, offer, m0, call, i):
    """(name, answer, the state after, lines) or None. Only the states that a sentence supposes get an answer."""
    m = copy.deepcopy(m0); f = m.frames[-1]; cells = f["cells"]; rows = t.rows; k = len(m.frames) - 1
    ready = m.stop is None and m.record is None and not m.limit
    mine = lambda r: r["definition"] == f["of"] # the row belongs to the definition whose body runs in this frame
    if call == "abandon":
        if m.entering and m.stop is None: return None  # else the set of the call would go, which a1_close takes off unasked
        while m.sets and m.sets[-1][0] == k: m.sets.pop()
        return "p_abandon", -1, m, 0
    if call in ("release", "clean"):
        if m.entering and m.entering[0] != "tailed" and m.stop is None: return None
        if i >= t.frame or (cells[i] is None and call == "release"): return None
        cells[i] = None; return "p_" + call, 1, m, 0
    if f.get("over") and call != "pop": return None   # the frame has returned: only its cells are emptied still
    if not ready or (m.entering and m.entering[0] == "called" and call != "push") or (m.entering and m.entering[0] == "tailed" and call != "jump") or (m.entering and m.entering[0] == "entered" and call not in ("receive", "close")): return None
    if call in ("step", "tail"):
        r = rows[i]
        if (i == 0) != (not m.trace) or (i and not mine(r)): return None
        d = event(t, m, i, offer)
        if not d: return None
        site, op, q, dest = d
        if (op == "CALL") != (call == "tail") and call == "tail": return None
        if not t.ordered(m, i): return None
        if r["op"] == "LOCAL" and r["binder_site"] and rows[r["binder_site"]]["op"] == "RULES":
            a = i                                      # the variable of a rule: the parameter that it was taken from is still there
            while rows[a]["parent"] != r["binder_site"]: a = rows[a]["parent"]
            head = rows[r["binder_site"]]["heads"][rows[a]["position"] - 1]
            if any(c == r["binding"] and cells[j] is None for j, (_, c) in enumerate(head)): return None
        place = t.place(i); own = None
        if op != "CALL" and cells[dest] is not None: return None
        if op != "CALL" and t.capacity <= sum(c is not None for g in m.frames for c in g["cells"]) + (m.result is not None): return None # a ticket is free
        if place:
            for s in m.sets:
                if s[0] == k and s[1] == place[0]: own = s
            if not own: return None                    # the argument's call has its set open
        if op == "CALL":
            s = next((s for s in reversed(m.sets) if s[:2] == [k, i]), None)
            if not s or m.sets[-1] is not s: return None
            if [cells[rows[a]["dest"]][1] for a in r["args"]] != s[2] or None in s[2]: return None # each argument is what was paid last for its place
            if call == "tail" and ((k == 0 and not TAIL_IN_ROOT) or r["callee"] != f["of"]): return None
        p = pay(offer["schedule"], d, m.bal, m.trace)
        lines = 1
        name = "p_" + (op.lower() if op in ("TUPLE", "CASE", "GET", "LENGTH", "CALL") else "step") if call == "step" else "p_tail"
        if p[0] == "go": m.bal, m.trace, ok = p[1], p[2], 1
        else: m.stop, m.bal, m.trace, ok = p[1], p[2], p[3], 0; lines += len(m.subjects) + (op == "CALL" and m.stop[0] == "cut" and rows[t.body[r["callee"]]]["op"] == "RULES")
        if len(m.trace) > len(m0.trace):
            mark = len(m.trace)
            if own: own[2][place[1]] = mark
            if op != "CALL": cells[dest] = (q[4], mark)
            else: m.entering = ("called" if call == "step" else "tailed", i, mark)
        return name, ok, m, lines
    r = rows[i] if i < len(rows) else None
    if call == "move":
        if k or i >= t.frame or cells[i] is None or m.result is not None: return None
        m.result = cells[i]; cells[i] = None; return "p_move", 1, m, 0
    if call == "open":
        if r["op"] != "CALL" or not mine(r) or len(m.sets) == t.sets or any(s[:2] == [k, i] for s in m.sets): return None
        m.sets.append([k, i, [None] * r["arity"]]); return "p_open", 1, m, 0
    if call == "bind":
        if r["op"] != "LET" or not mine(r): return None
        a = rows[r["args"][0]]["dest"]
        if cells[a] is None or cells[r["binding"]] is not None: return None
        cells[r["binding"]], cells[a] = cells[a], None; return "p_bind", 1, m, 1
    if call == "enter":
        if r["op"] != "ANALYSIS" or not mine(r) or len(m.subjects) == t.subjects: return None
        m.subjects.append((k, i)); return "p_enter", 1, m, 1
    if call == "select":
        if r["op"] != "ANALYSIS" or not m.subjects or m.subjects[-1] != (k, i): return None
        a = rows[r["args"][0]]["dest"]
        if cells[a] is None: return None
        (v, mark), paths = cells[a], r["arity"] - 1
        if v[0] == "c" and v[1] == r["choice"]:
            n = next((n for n, (tag, _) in enumerate(r["arms"]) if tag == v[2]), r["alternative"])
            if n == paths: return None                 # the reader has seen that every case has a path
            new = (r["arms"][n][1], (v[3], None)) if n < r["alternative"] else None
        else: n, new = paths, (r["dest"], (NONE, mark))
        if new and (cells[new[0]] is not None or t.capacity <= sum(c is not None for g in m.frames for c in g["cells"]) + (m.result is not None)): return None
        if new: cells[new[0]] = new[1]
        cells[a] = None; m.subjects.pop(); return "p_select", n, m, 1
    if call == "push":                                 # the text's own lines, no function: the arguments leave their cells, and a frame begins
        if not m.entering or m.entering[:2] != ("called", i) or len(m.frames) == int(__import__('os').environ.get('LEVELS_MOST','8')): return None
        passed = [cells[rows[a]["dest"]] for a in r["args"]]
        for a in r["args"]: cells[rows[a]["dest"]] = None
        m.frames.append(dict(cells=[None] * t.frame, of=r["callee"], call=i, mark=m.entering[2], fresh=len(m.trace))); m.entering = ("entered", i, passed); return "(text)", -1, m, 0
    if call == "receive":
        if not m.entering or i >= len(m.entering[2]) or m.entering[2][i] is None or cells[i] is not None: return None
        cells[i] = m.entering[2][i]; m.entering[2][i] = None; return "p_receive", 1, m, 0
    if call == "close":
        if not m.entering or any(m.entering[2]): return None
        m.entering = None; m.sets.pop(); return "p_close", -1, m, 0
    if call == "jump":
        if not m.entering or m.entering[:2] != ("tailed", i) or any(cells[j] is not None for j in range(r["arity"])): return None
        moved = [rows[a]["dest"] for a in r["args"]]
        if any(cells[j] is None for j in moved): return None
        # the frame gets another number: whatever else it holds would be nobody's
        if sum(c is not None for c in cells) > len(moved) or any(s[0] == k for s in m.subjects) or any(s[0] == k for s in m.sets[:-1]): return None
        for j, a in enumerate(r["args"]): cells[j], cells[rows[a]["dest"]] = cells[rows[a]["dest"]], None
        m.sets.pop(); m.entering = None; f["fresh"] = len(m.trace); return "p_jump", 1, m, 0
    if call == "match":
        if r["op"] != "RULES" or not mine(r) or f.get("fresh") != len(m.trace) or any(cells[j] is None for j in range(r["choice"])): return None
        for n, head in enumerate(r["heads"]):
            got = [fits(p, cells[j][0]) for j, p in enumerate(head)]
            if None not in got: break
        else: return None
        for (_, c), v in zip(head, got):
            if c is not None:
                if cells[c] is not None: return None
                cells[c] = (v, None)
        if t.capacity < sum(c is not None for g in m.frames for c in g["cells"]): return None
        return "p_match", n, m, 1
    if call == "return":
        if not k or i >= t.frame or cells[i] is None or m.subjects and m.subjects[-1][0] == k or m.sets and m.sets[-1][0] == k: return None
        if i < rows[f["call"]]["arity"]: return None    # a parameter's ticket is marked as an argument, and a1_return keeps the mark
        up = m.frames[-2]["cells"]; dest = rows[f["call"]]["dest"]
        if up[dest] is not None: return None
        up[dest] = (cells[i][0], f["mark"]); cells[i] = None; f["over"] = True; return "p_return", 1, m, 0
    if call == "pop":                                  # the text's own: the frame ends, with nothing in it
        if not f.get("over") or any(cells): return None
        m.frames.pop(); return "(text)", -1, m, 0
    return None
