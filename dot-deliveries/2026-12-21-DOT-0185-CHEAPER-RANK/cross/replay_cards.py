"""Independent bound A3b document calculation; standard library, frozen fixtures only.

The output is not the installed program format or a native trace. See audit note.
"""
import argparse
import collections
from dataclasses import dataclass
import hashlib
import itertools
import json
import pathlib

# All written bodies in these card fixtures are in the following subset.
# A purchase is capped before a new paid-event attempt after this prefix length,
# and before an attempt to open frame frame_limit+1 (after the paid call).
CAP = 8_000_000
BIT_LIMIT = 128
NODE_LIMIT = 400_000
RECORD_LIMIT = 12_000_000


def duplicateless(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate JSON field")
        d[k] = v
    return d


def parse(doc_path):
    raw = pathlib.Path(doc_path).read_bytes()
    spec = json.loads(raw.decode("utf-8"), object_pairs_hook=duplicateless)
    return raw, spec


def bits(n):
    assert type(n) is int and n >= 0
    return max(1, n.bit_length())


def print_json(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


class AllowanceStop(Exception):
    pass


class ModelCap(Exception):
    pass


@dataclass(frozen=True, slots=True)
class DirectSelf:
    arguments: tuple
    arrival: int


class Values:
    def __init__(self):
        self.by_key = {}
        self.keys = []
        self.contrib = []
        self.empty = self.make("tuple", ())
        self.none = self.make("case", ("option", 0, self.empty))

    def make(self, k, d):
        key = (k, d)
        old = self.by_key.get(key)
        if old is not None:
            return old
        if len(self.keys) == NODE_LIMIT:
            raise ModelCap("value node ceiling")
        idx = len(self.keys)
        self.by_key[key] = idx
        self.keys.append(key)
        h = bits(d) if k == "natural" else 1
        if h > BIT_LIMIT:
            raise ModelCap("natural width ceiling")
        self.contrib.append(h)
        return idx

    def pair(self, idx):
        return self.keys[idx]

    def external(self, idx):
        k, x = self.keys[idx]
        if k == "natural":
            return x
        if k == "tuple":
            return tuple(self.external(ref) for ref in x)
        a, j, p = x
        return ("case", a, j, self.external(p))


class Machine:
    def __init__(self, doc, policy, limit=64):
        self.doc = doc
        self.grant = doc["grant"]["W"], doc["grant"]["C"]
        assert all(type(n) is int and n >= 0 for n in self.grant)
        ctx = doc["context"]
        assert ctx["descriptors"]["profile"] == "a3b-pair"
        assert ctx["scope"] == "serial-root"
        assert ctx["schedule"] == "no-external-interruption"
        assert ctx["export"] == "b"
        assert "admission_mode" not in doc and "rule_mode" not in doc
        assert "guard_mode" not in doc and not doc["builtin_pool"]
        assert len(doc["offered"]) == 1
        self.W, self.C = self.grant
        self.defs = doc["program"]["definitions"]
        self.entry = doc["program"]["entry"]
        assert self.entry in self.defs and len(self.defs[self.entry]["parameters"]) == 1
        self.selection = tuple(doc["selection"])
        self.frames = 0
        self.stack = []
        self.peak = 0
        self.policy = policy
        self.limit = limit
        self.activations = 0
        self.transfers = 0
        self.paid = 0
        self.rec = collections.Counter()
        self.events = collections.Counter()
        self.debits = collections.defaultdict(lambda: [0, 0])
        self.per_function_depth = collections.defaultdict(int)
        self.visits = collections.Counter()
        self.sample = None
        self.used = bytearray([0])
        self.assignment_count = 0
        self.snap = []
        self.v = Values()
        self.pool = {}
        for k, j in doc["pool"].items():
            assert type(j) is int and j >= 0, ("natural pool only", k)
            self.pool[k] = self.v.make("natural", j)
        assert len(self.pool) == len(set(self.pool.values()))
        self.choices = {"option": 2, "order": 3, "truth": 2}
        declarations = doc["declarations"]
        if isinstance(declarations, dict):
            declarations = declarations.items()
        for choice, n in declarations:
            assert choice not in self.choices and type(n) is int and n > 0
            self.choices[choice] = n
        self.first_cut = None
        self.trace = hashlib.sha256()
        self.trace_enabled = False
        self.validate()

    def validate(self):
        for f, body in self.defs.items():
            sites = body["sites"]
            params = body["parameters"]
            assert len(set(params)) == len(params) and not set(sites).intersection(params)
            assert all("." not in n for n in [f, *params, *sites])
            seen = set()
            def visit(o, env):
                assert o in sites and o not in seen, (f, o)
                seen.add(o)
                x = sites[o]
                k = x[0]
                if k == "local":
                    assert x[1] in env, (f, o, env)
                elif k == "literal":
                    assert x[1] in self.pool
                elif k == "let":
                    visit(x[1], env)
                    visit(x[2], env | {f + "." + o})
                elif k == "case_of":
                    visit(x[1], env)
                    numbers = [int(j) for j, _ in x[3]]
                    assert len(numbers) == len(set(numbers))
                    count = self.choices[x[2]]
                    assert all(0 <= j < count for j in numbers)
                    assert x[4] is not None or len(numbers) == count
                    for b, (_, arm) in enumerate(x[3]):
                        visit(arm, env | {f + "." + o + ".b" + str(b)})
                    if x[4] is not None:
                        visit(x[4], env)
                elif k == "case":
                    assert 0 <= x[2] < self.choices[x[1]]
                    visit(x[3], env)
                elif k == "tuple":
                    for child in x[1]:
                        visit(child, env)
                elif k == "call":
                    assert x[2] and len(x[2]) == len(self.defs[x[1]]["parameters"])
                    for child in x[2]:
                        visit(child, env)
                elif k == "get":
                    visit(x[1], env)
                    visit(x[2], env)
                elif k == "length":
                    visit(x[1], env)
                elif k == "prim":
                    assert x[1] in ("add", "sub", "compare") and len(x[2]) == 2
                    visit(x[2][0], env)
                    if x[2][1] != x[2][0]:
                        visit(x[2][1], env)
                else:
                    raise ValueError(("unsupported", f, o, k))
            visit(body["root"], {f + "." + x for x in params})
            assert seen == sites.keys(), (f, sorted(sites.keys() - seen))
        f, o, j = self.selection
        assert j > 0 and f in self.defs and o in self.defs[f]["sites"]
        assert self.defs[f]["sites"][o][0] not in ("let", "case_of")

    def reached(self, f, o):
        self.visits[f, o] += 1
        return self.visits[f, o]

    def snapshot(self):
        return [self.paid, self.grant[0] - self.W, self.grant[1] - self.C,
                self.rec["priced"] + self.rec["let_extension"] + self.rec["analysis_enter"] +
                self.rec["analysis_select"] + self.rec["analysis_subject_cut"]]

    def check_work(self, kind, f, o, j, act, w, shape):
        if self.W < w:
            self.refuse(kind, f, o, j, act, w, shape, phase="WorkCheck")

    def refuse(self, kind, f, o, j, act, w, shape, phase=None):
        # shape is an integer exact C width or a finite tuple of possible widths.
        candidates = (shape,) if isinstance(shape, int) else shape
        cd = sorted({max(0, d - self.C) for d in candidates})
        primary = "work" if self.W < w else "construction"
        if phase is None:
            phase = "WorkCheck" if kind in ("entry", "local", "literal", "call", "get") else "PairCheck"
        self.rec["priced"] += 1
        self.first_cut = {"axis": primary, "kind": kind, "site": [f, o], "visit": j,
                          "activation": act, "phase": phase, "before": [self.W, self.C],
                          "request_W": w, "request_C": candidates[0] if len(candidates) == 1 else None,
                          "request_C_image": list(candidates),
                          "deficit_W": max(0, w - self.W), "deficit_C_image": cd, "prefix": self.paid}
        raise AllowanceStop

    def pay(self, kind, f, o, j, act, w, c, phase=None):
        if self.paid >= CAP:
            raise ModelCap("paid event ceiling")
        if self.W < w or self.C < c:
            self.refuse(kind, f, o, j, act, w, c, phase)
        self.W -= w
        self.C -= c
        self.paid += 1
        self.rec["priced"] += 1
        self.events[kind] += 1
        pair = self.debits[kind]
        pair[0] += w
        pair[1] += c
        self.used.append(0)
        if (f, o, j) == self.selection:
            self.sample = {"debit": [w, c], "available": [self.W, self.C], "prefix": self.paid}
        if self.trace_enabled:
            line = [kind, f, o, j, act, w, c, self.W, self.C, self.frames]
            self.trace.update((print_json(line) + "\n").encode())
        return self.paid

    def next_activation(self):
        self.activations += 1
        return self.activations

    def invoke(self, f, args, act):
        if self.frames == self.limit:
            raise ModelCap("open frame ceiling")
        self.frames += 1
        self.peak = max(self.frames, self.peak)
        self.per_function_depth[f] = max(self.per_function_depth[f], self.frames)
        params = [f + "." + p for p in self.defs[f]["parameters"]]
        root = self.defs[f]["root"]
        try:
            while True:
                out = self.eval(f, root, dict(zip(params, args, strict=True)), act, True)
                if not isinstance(out, DirectSelf):
                    return out[0]
                args, act = out.arguments, out.arrival
        finally:
            self.frames -= 1

    def eval(self, f, o, env, act, tail):
        # Iterative local descent for unpriced forwarding structures.
        sites = self.defs[f]["sites"]
        while True:
            x = sites[o]
            k = x[0]
            if k == "let":
                ref, _ = self.eval(f, x[1], env, act, False)
                self.rec["let_extension"] += 1
                env = env | {f + "." + o: ref}
                o = x[2]
                continue
            j = self.reached(f, o)
            if k == "case_of":
                self.rec["analysis_enter"] += 1
                try:
                    subject, _ = self.eval(f, x[1], env, act, False)
                except AllowanceStop:
                    self.rec["analysis_subject_cut"] += 1
                    raise
                self.rec["analysis_select"] += 1
                kk, data = self.v.pair(subject)
                if kk != "case" or data[0] != x[2]:
                    return self.v.none, None
                _, tag, ref = data
                target = x[4]
                for b, (z, body) in enumerate(x[3]):
                    if tag == z:
                        target = body
                        env = env | {f + "." + o + ".b" + str(b): ref}
                        break
                assert target is not None
                # A deliberately narrower arm reuses only through let bodies.
                tail = tail and self.policy == "branch"
                o = target
                continue
            break

        if k == "literal":
            return self.pool[x[1]], self.pay(k, f, o, j, act, 1, 0)
        if k == "local":
            return env[x[1]], self.pay(k, f, o, j, act, 1, 0)
        if k == "call":
            args, witnesses = zip(*(self.eval(f, s, env, act, False) for s in x[2]))
            for ix in witnesses:
                assert ix is not None and 0 < ix <= self.paid and not self.used[ix], (f, o, j, witnesses)
                self.used[ix] = 1
                self.assignment_count += 1
            token = self.pay(k, f, o, j, act, 1, 0)
            into = x[1]
            arrival = self.next_activation()
            if into == f and tail and self.policy != "never":
                self.transfers += 1
                return DirectSelf(args, arrival)
            start = self.snapshot() if f == self.entry else None
            ans = self.invoke(into, args, arrival)
            if start is not None and into != f:
                self.snap.append((into, ans, start, self.snapshot()))
            return ans, token
        if k == "tuple":
            refs = tuple(self.eval(f, s, env, act, False)[0] for s in x[1])
            c = len(refs) + 1
            token = self.pay(k, f, o, j, act, sum(self.v.contrib[r] for r in refs) + c, c)
            return self.v.make("tuple", refs), token
        if k == "case":
            ref, _ = self.eval(f, x[3], env, act, False)
            token = self.pay(k, f, o, j, act, self.v.contrib[ref] + 2, 2)
            return self.v.make("case", (x[1], x[2], ref)), token
        if k == "length":
            arg, _ = self.eval(f, x[1], env, act, False)
            kind, z = self.v.pair(arg)
            if kind != "tuple":
                return self.v.none, self.pay(k, f, o, j, act, self.v.contrib[arg] + 1, 0)
            n = len(z)
            wid = bits(n)
            token = self.pay(k, f, o, j, act, 1 + wid, wid)
            return self.v.make("natural", n), token

        if k == "get":
            l, r = x[1:]
        else:
            assert k == "prim"
            k, (l, r) = x[1:]
        u, _ = self.eval(f, l, env, act, False)
        v, _ = self.eval(f, r, env, act, False)
        (uk, a), (vk, b) = self.v.pair(u), self.v.pair(v)
        ha, hb = self.v.contrib[u], self.v.contrib[v]
        if k == "get":
            token = self.pay(k, f, o, j, act, ha + hb + 1, 0)
            return (a[b] if uk == "tuple" and vk == "natural" and b < len(a) else self.v.none), token
        if uk != "natural" or vk != "natural":
            return self.v.none, self.pay(k, f, o, j, act, ha + hb + 1, 0)

        m, p = max(ha, hb), bits(2 * (ha + hb + 2))
        if k == "compare":
            w = ha + hb + 4 + 4 * p + (2 * ha if ha == hb else 0)
            token = self.pay(k, f, o, j, act, w, 2)
            tag = 0 if a < b else (1 if a == b else 2)
            return self.v.make("case", ("order", tag, self.v.empty)), token
        if k == "add":
            w = ha + hb + (m + 1) + 4 * p + 2 * (m + 1)
            ws = (ha + 1,) if ha == hb and ha >= 2 else (m, m + 1)
        else:
            assert k == "sub"
            w = ha + hb + ha + 4 * p + 2 * (m + 1)
            if ha < hb:
                ws = (1,)
            elif ha == hb:
                ws = tuple(range(1, max(1, ha - 1) + 1))
            elif ha == hb + 1:
                ws = tuple(range(1, ha + 1))
            else:
                ws = ha - 1, ha
        self.check_work(k, f, o, j, act, w, ws)
        z = a + b if k == "add" else max(0, a - b)
        token = self.pay(k, f, o, j, act, w, bits(z), "ConstructionCheck")
        return self.v.make("natural", z), token

    def run(self, hashed=False):
        self.trace_enabled = hashed
        handle = self.doc["offered"][0]
        value = self.pool[self.doc["admissions"][handle]]
        payload = None
        capped = None
        try:
            arrival = self.next_activation()
            self.pay("entry", self.entry, "[entry]", 1, arrival, 1, 0)
            out = self.invoke(self.entry, (value,), arrival)
            payload = self.v.external(out)
            state = "returned"
        except AllowanceStop:
            state = "allowance-stop"
        except ModelCap as e:
            capped = str(e)
            state = "CAPPED"
        assert self.frames == 0
        used = list(self.snapshot())
        assert used[0] == sum(self.events.values())
        assert used[1] == sum(d[0] for d in self.debits.values())
        assert used[2] == sum(d[1] for d in self.debits.values())
        if used[3] > RECORD_LIMIT:
            raise ModelCap("counted record ceiling")
        result = {
            "status": state, "capped": capped, "value": payload, "paid": self.paid,
            "debit": used[1:3], "available": [self.W, self.C],
            "records_of_defined_model": used[3], "record_kinds": dict(self.rec), "event_kinds": dict(self.events),
            "per_kind_debits": dict(self.debits), "frame_policy": self.policy, "frame_ceiling": self.limit,
            "max_open_frames": self.peak, "function_peaks": dict(self.per_function_depth),
            "logical_activations": self.activations, "self_tail_reuses": self.transfers,
            "call_positions": self.assignment_count, "first_cut": self.first_cut,
            "sample": self.sample or {"debit": [0, 0], "available": [self.W, self.C], "prefix": self.paid},
        }
        if hashed:
            result["audit_trace_sha256"] = self.trace.hexdigest()
        result["main_callee_boundaries"] = {name: {"callee_body_delta": [y-x for x, y in zip(before, after)],
                                                    "prefix_at_entry": before, "prefix_at_exit": after}
                                             for name, _, before, after in self.snap}
        return result


def edges_matching(t):
    # Enumerate the bounded census using sets of unordered edges, not the Loom list recursion.
    e = itertools.combinations(range(t), 2)
    assert t in {4, 6, 8}
    return tuple(p for p in itertools.combinations(e, t//2)
                 if len({v for edge in p for v in edge}) == t)


def matching_tour_edges(permutation):
    cycle = (0,) + permutation
    path = tuple(tuple(sorted((u, v))) for u, v in zip(cycle, (*cycle[1:], 0)))
    return tuple(sorted(path[::2])), tuple(sorted(path[1::2]))


def truth(t):
    matchings = edges_matching(t)
    bits_by_tour = set()
    tour_count = 0
    for p in itertools.permutations(range(1, t)):
        if p[0] > p[-1]:
            continue
        a, b = matching_tour_edges(p)
        tour_count += 1
        bits_by_tour.add((a,b))
        bits_by_tour.add((b,a))
    assert len(bits_by_tour) == 2*tour_count
    def connected(a, b):
        adj = [[] for _ in range(t)]
        for i, j in a+b:
            adj[i].append(j)
            adj[j].append(i)
        assert all(len(li) == 2 for li in adj)
        seen = {0}
        todo = [0]
        while todo:
            for v in adj[todo.pop()]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        return len(seen) == t
    values = [[int(connected(a, b)) for b in matchings] for a in matchings]
    assert all(values[i][j] == int((a,b) in bits_by_tour)
               for i, a in enumerate(matchings) for j, b in enumerate(matchings))
    mask = [sum(b << j for j, b in enumerate(row)) for row in values]
    span = {0}
    for u in mask:
        if u not in span:
            span |= {v ^ u for v in span}
            assert len(span) <= 256
    return matchings, values, len(span).bit_length()-1, tour_count


def unpack_seq(m, v, tag="seq"):
    first = set()
    out = []
    while True:
        k, p = m.v.pair(v)
        assert k == "case" and p[0] == tag, (k, p)
        _, i, tail = p
        if i == 0:
            assert tail == m.v.empty
            return out
        assert i == 1 and v not in first
        first.add(v)
        assert len(out) < NODE_LIMIT
        k, fields = m.v.pair(tail)
        assert k == "tuple" and len(fields) == 2
        item, v = fields
        out.append(item)


def natural(m, v):
    k, p = m.v.pair(v)
    assert k == "natural"
    return p


def bool_val(m, v):
    k, p = m.v.pair(v)
    if k == "natural":
        assert p in (0,1)
        return p
    assert k == "case" and p[0] == "bit" and p[1] in (0,1) and p[2] == m.v.empty
    return p[1]


def pairing_from_packed(m, v, t):
    kind, p = m.v.pair(v)
    assert kind == "tuple", (kind,p)
    # 0178 fast arm: (raw mates, tagged mates). A direct raw tuple is also accepted.
    if len(p) == 2 and m.v.pair(p[0])[0] == "tuple":
        mate_ref, other = p
        kind, q = m.v.pair(mate_ref)
        if kind == "tuple" and len(q) in {t,8}:
            all_mates = [natural(m, r) for r in q]
            mates = all_mates[:t]
            assert all(x == 0 for x in all_mates[t:])
            kind, fs = m.v.pair(other)
            assert kind == "tuple" and len(fs) == len(all_mates)
            for i, ref in enumerate(fs):
                kc, pc = m.v.pair(ref)
                assert kc == "case" and pc[0] == "landing"
                if all_mates[i] == 0:
                    assert pc[1] == 0 and pc[2] == m.v.empty
                else:
                    assert pc[1] == 1 and natural(m, pc[2]) == all_mates[i]
        else:
            raise ValueError("unsupported packed mates")
    else:
        assert len(p) == t
        mates = [natural(m, r) for r in p]
    assert all(0 <= y < t and x != y and mates[y] == x for x, y in enumerate(mates))
    return tuple((i,j) for i,j in enumerate(mates) if i < j)


def table_audit(m, t):
    groups = {k: v for k, v, _, _ in m.snap}
    if "pairings" not in groups or "matrix" not in groups:
        return {"status":"NOT RUN; precise matrix-return boundary not known"}
    try:
        actual_matches = [pairing_from_packed(m, ref, t) for ref in unpack_seq(m, groups["pairings"])]
        actual = [[bool_val(m, col) for col in unpack_seq(m, row)]
                  for row in unpack_seq(m, groups["matrix"])]
    except (AssertionError, ValueError) as e:
        return {"status":"NOT RUN; actual representation needs an independently decoded boundary",
                "shape":str(e)}
    reference_matches, check, rank, tours = truth(t)
    assert len(actual_matches) == len(reference_matches) == len(set(actual_matches))
    assert set(actual_matches) == set(reference_matches)
    locs = {a: i for i, a in enumerate(reference_matches)}
    order = [locs[a] for a in reversed(actual_matches)]
    reference = [[check[i][j] for j in order] for i in order]
    assert actual == reference, ("labeled matrix mismatch",t)
    return {"status":"matched", "pairings":len(order),"entries":len(order)**2,
            "rank":rank,"tours":tours,"row_weight":sum(actual[0]),
            "labeled_bits_sha256":hashlib.sha256(print_json([order,actual]).encode()).hexdigest()}


def run_doc(path, policy, mode, frame_ceiling, want_table, trace):
    raw, d = parse(path)
    root = d["pool"][d["admissions"][d["offered"][0]]]
    assert root in {4,6,8}
    variants = [("exact",0,0)] if mode == "normal" else ([("work-1",1,0),("construction-1",0,1)]
               if mode == "short" else [("exact",0,0),("work-1",1,0),("construction-1",0,1)])
    for title, dw, dc in variants:
        doc = d | {"grant":{"W":d["grant"]["W"]-dw,"C":d["grant"]["C"]-dc}}
        m = Machine(doc, policy, frame_ceiling)
        data = m.run(trace)
        data["subject"] = pathlib.Path(path).name
        data["t"] = root
        data["variant"] = title
        data["grant"] = [doc["grant"]["W"], doc["grant"]["C"]]
        data["document_bytes"] = len(raw)
        data["minified_ordinary_JSON_bytes"] = len(json.dumps(d,ensure_ascii=False,separators=(",",":")).encode("utf-8"))
        data["document_sha256"] = hashlib.sha256(raw).hexdigest()
        data["definitions_sha256"] = hashlib.sha256(print_json(d["program"]).encode()).hexdigest()
        if want_table and data["status"] == "returned":
            data["table"] = table_audit(m, root)
            if data["table"]["status"] == "matched":
                assert data["value"] == data["table"]["rank"]
        if mode in ("normal","both") and title == "exact" and policy == "branch":
            if data["status"] == "returned":
                assert data["available"] == [0,0], data
        if title in ("work-1","construction-1") and policy == "branch":
            assert data["status"] == "allowance-stop" and data["first_cut"]["axis"] == title.split("-")[0], data
        yield data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("documents", nargs="*")
    parser.add_argument("--policy", choices=("branch", "lets", "never"), default="branch")
    parser.add_argument("--mode", choices=("normal", "short", "both"), default="normal")
    parser.add_argument("--frames", type=int, default=64)
    parser.add_argument("--table", action="store_true")
    parser.add_argument("--trace-sha", action="store_true")
    parser.add_argument("--truth", action="store_true")
    a = parser.parse_args()
    assert 1 <= a.frames <= 512
    if a.truth:
        for t in [4,6,8]:
            ms,bits,rank,tours = truth(t)
            print(print_json({"t":t,"pairings":len(ms),"entries":len(ms)**2,"rank":rank,"tours":tours,
                              "weight":sum(bits[0]),"lex_table_sha256":hashlib.sha256(print_json(bits).encode()).hexdigest()}))
    for f in a.documents:
        for out in run_doc(f, a.policy, a.mode, a.frames, a.table, a.trace_sha):
            print(print_json(out), flush=True)


if __name__ == "__main__":
    main()
