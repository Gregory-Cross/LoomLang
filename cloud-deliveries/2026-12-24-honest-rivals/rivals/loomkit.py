"""Small kit: write programs as nested tuples, make starts, run an evaluator and count. Own work, no code of the three deliveries.

Values: int, tuple of values, or Case(name, index, content)."""
import json, os, subprocess, time
from collections import namedtuple
Case = namedtuple("Case", "name index content")
BUILT = {"order": 3, "truth": 2, "option": 2}

class Pool:
    def __init__(self, start=None, counts=()):
        self.pool = dict(start or {}); self.counts = {**BUILT, **dict(counts)}; self.names = {}
        def read(k):
            v = self.pool[k]
            return v if type(v) is int else tuple(map(read, v[1])) if v[0] == "tuple" else Case(v[1], v[3], read(v[4]))
        def key(v): return ("n", v) if type(v) is int else ("c", v.name, v.index, key(v.content)) if type(v) is Case else ("t", *map(key, v))
        for k in list(self.pool): self.names[self._flat(key(read(k)))] = k
    def _flat(self, k): return repr(k)
    def add(self, v):
        # bottom up without Python recursion on long chains; equal values share one label
        done = {}; stack = [v]
        while stack:
            x = stack[-1]
            if id(x) in done: stack.pop(); continue
            kids = () if type(x) is int else (x.content,) if type(x) is Case else x
            wait = [c for c in kids if id(c) not in done]
            if wait: stack += wait; continue
            stack.pop()
            if type(x) is int: row = x
            elif type(x) is Case: row = ["case", x.name, self.counts[x.name], x.index, done[id(x.content)]]
            else: row = ["tuple", [done[id(c)] for c in x]]
            k = json.dumps(row)
            if k not in self.rows: self.rows[k] = f"i{len(self.pool)}"; self.pool[self.rows[k]] = row
            done[id(x)] = self.rows[k]
        return done[id(v)]
    @property
    def rows(self):
        if not hasattr(self, "_rows"): self._rows = {json.dumps(v): k for k, v in self.pool.items()}
        return self._rows

def program(defs, counts, entry="main"):
    """defs: name -> (params, body) or name -> [(patterns, body), …]. Body: 'x' reads a name, an int or ('lit', value) a literal,
    (op, a, b) for the operations, ('call', f, …), ('get', t, i), ('len', t), ('tup', …), ('mk', choice, index, content),
    ('of', subject, choice, {index: body}, otherwise), ('let', name, value, body). In a branch, '@' reads its content."""
    P = Pool({}, counts); out = {}
    OPS = {"add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor"}
    for name, d in defs.items():
        sites = {}
        def go(e, env):
            s = f"s{len(sites)}"; sites[s] = None
            if type(e) is str: r = ["local", env[e]]
            elif type(e) is int: r = ["literal", P.add(e)]
            elif e[0] == "lit": r = ["literal", P.add(e[1])]
            elif e[0] in OPS: r = ["prim", e[0], [go(e[1], env), go(e[2], env)]]
            elif e[0] == "call": r = ["call", e[1], [go(x, env) for x in e[2:]]]
            elif e[0] == "get": r = ["get", go(e[1], env), go(e[2], env)]
            elif e[0] == "len": r = ["length", go(e[1], env)]
            elif e[0] == "tup": r = ["tuple", [go(x, env) for x in e[1:]]]
            elif e[0] == "mk": r = ["case", e[1], e[2], go(e[3], env)]
            elif e[0] == "let": r = ["let", go(e[2], env), go(e[3], {**env, e[1]: f"{name}.{s}"})]
            elif e[0] == "of":
                r = ["case_of", go(e[1], env), e[2], [[i, go(b, {**env, "@": f"{name}.{s}.b{n}"})] for n, (i, b) in enumerate(e[3].items())],
                     None if len(e) < 5 or e[4] is None else go(e[4], env)]
            else: raise ValueError(e)
            sites[s] = r; return s
        if type(d) is tuple:
            root = go(d[1], {p: f"{name}.{p}" for p in d[0]}); out[name] = {"parameters": d[0], "root": root, "sites": sites}
        else:
            rules = []
            for n, (pats, body) in enumerate(d):
                env = {}
                def pat(p):
                    if type(p) is str: env[p] = f"{name}.r{n}.{p}"; return ["var", p]
                    return ["con", p[0], p[1], [] if len(p) == 2 else [pat(p[2])]]
                ps = [pat(p) for p in pats]; rules.append({"patterns": ps, "body": go(body, env)})
            out[name] = {"parameters": [f"p{i}" for i in range(len(d[0][0]))], "rules": rules, "sites": sites}
    return {"declarations": [[k, n] for k, n in dict(counts).items()], "builtin_pool": [], "pool": P.pool, "program": {"entry": entry, "definitions": out}}

def start(doc, value, profile, W=10**15, C=10**15, name="run"):
    p = Pool(doc["pool"], doc["declarations"]); label = p.add(value); d = doc["program"]["definitions"][doc["program"]["entry"]]
    return {"batch": "good-for", "start": name, "context": {"admission": "A0", "admission_map": "M0", "build": "B0",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
            "pool": p.pool, "admissions": {"input": label}, "offered": ["input"], "grant": {"W": W, "C": C}, "selection": [doc["program"]["entry"], d["root"], 1],
            "declarations": doc["declarations"], "builtin_pool": doc["builtin_pool"], "program": doc["program"]}

def run(evaluator, doc, seconds=120):
    """answer, work, construction, bytes and lines of the record, seconds. The record is counted, not kept."""
    raw = json.dumps(doc, separators=(",", ":")).encode()
    if len(raw) > 8_000_000: return {"answer": "start too long", "start_bytes": len(raw)}
    r, w = os.pipe(); t = time.monotonic()
    p = subprocess.Popen(["timeout", str(seconds), evaluator, doc["batch"] + "/" + doc["start"], "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=w, stderr=subprocess.PIPE)
    os.close(w)
    import threading
    def feed():
        try: p.stdin.write(raw); p.stdin.close()
        except BrokenPipeError: pass
    threading.Thread(target=feed).start()
    size = lines = 0; tail = b""
    while True:
        b = os.read(r, 1 << 20)
        if not b: break
        size += len(b); lines += b.count(b"\n"); tail = (tail + b)[-400_000:]
    os.close(r); err = p.stderr.read().decode(errors="replace"); p.wait(); took = time.monotonic() - t
    if p.returncode == 124: return {"answer": f"no answer in {seconds} s", "bytes": size, "seconds": round(took, 2)}
    if p.returncode: return {"answer": "refused: " + err.strip()[:200], "exit": p.returncode}
    rows = [json.loads(x) for x in tail.split(b"\n")[1 if size > len(tail) else 0:] if x]
    end = rows[-1].get("projection", rows[-1].get("report")); paid = next((x["committed_pair"] for x in reversed(rows) if "committed_pair" in x), [0, 0])
    ans = end.get("result", None) if "result" in end else "Stopped: " + str(end["stop"].get("axis")) if "stop" in end else "No rule fits" if "failure" in end else json.dumps(end)
    return {"answer": ans, "work": paid[0], "construction": paid[1], "bytes": size, "lines": lines, "seconds": round(took, 2), "start_bytes": len(raw)}
