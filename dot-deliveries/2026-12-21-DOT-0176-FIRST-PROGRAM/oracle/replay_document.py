"""Bounded independent replay of the proposed a3b-pair document subset.
Not a native evaluator or proof of document acceptance by any installed tool.
Only ordinary no-interruption starts and their linked Commit samples are modeled.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys

MAX_EVENTS = 250_000
MAX_EVAL = 600_000
MAX_SITES = 20_000
MAX_INPUT = 8_000_000
MAX_FRAMES = 64
NONE = ("case", "option", 2, 0, ())
PRICE = {"entry": (1, 0), "local": (1, 0), "literal": (1, 0), "call": (1, 0)}
STRUCTURAL = {"let", "case_of"}

class ScopeLimit(ValueError):
    pass

class AllowanceStop(Exception):
    def __init__(self, record):
        self.record = record

def exact_nat(n):
    return type(n) is int and n >= 0

def width(n):
    assert exact_nat(n)
    return max(1, n.bit_length())

def arg(v):
    return width(v) if exact_nat(v) else 1

def is_case(v):
    return type(v) is tuple and bool(v) and v[0] == "case"

def is_product(v):
    return type(v) is tuple and not is_case(v)

def written_nat(token):
    if not re.fullmatch(r"0|[1-9][0-9]*", token):
        raise ValueError("noncanonical natural")
    return int(token)

def outside(token):
    raise ValueError("unsupported JSON scalar: " + token)

def unique_members(pairs):
    out = {}
    for key, v in pairs:
        if key in out:
            raise ValueError("repeated JSON member: " + key)
        out[key] = v
    return out

def read_program(path):
    data = path.read_bytes()
    if len(data) > MAX_INPUT:
        raise ScopeLimit("document byte cap")
    s = data.decode("utf-8", errors="strict")
    opened = high = 0
    in_string = False
    for c in s:
        if c == '"':
            in_string = not in_string
        if in_string and c == "\\":
            raise ValueError("JSON escapes are not in the document reader")
        if not in_string and c in "[{":
            opened += 1
            high = max(opened, high)
            if opened > 64:
                raise ValueError("too many simultaneously open containers")
        if not in_string and c in "]}":
            opened -= 1
    d = json.loads(s, object_pairs_hook=unique_members, parse_int=written_nat,
                   parse_float=outside, parse_constant=outside)
    def scalar_types(x):
        if type(x) is dict:
            return all(scalar_types(v) for v in x.values())
        if type(x) is list:
            return all(scalar_types(v) for v in x)
        return x is None or type(x) is str or exact_nat(x)
    assert scalar_types(d), "booleans do not parse in the target subset"
    return d, high, len(data)

def name_ok(n):
    return type(n) is str and len(n) > 0 and "." not in n

class Machine:
    def __init__(self, doc):
        self.doc = doc
        self.program = doc["program"]
        self.defs = self.program["definitions"]
        self.entry = self.program["entry"]
        self.limit = tuple(doc["grant"][x] for x in "WC")
        self.spend = [0, 0]
        self.visits = Counter()
        self.commits = Counter()
        self.costs = {}
        self.selected = tuple(doc["selection"])
        self.selected_commit = None
        self.sources = set()
        self.num_good = self.calls_assigned = self.tail_reuses = self.evals = 0
        self.high_frame = 0
        self.activation = 0
        self.let_count = self.analysis_count = 0
        self.quotes = 0
        self.scope_check()
        self.pool = self.decode_pool()
        self.tree_check()

    def scope_check(self):
        doc = self.doc
        forbidden = {"admission_mode", "rule_mode", "guard_mode", "reading",
                     "statement", "result_maps", "fixture_key"}
        assert not forbidden.intersection(doc)
        assert set(doc) == {"program", "context", "admissions", "offered",
                            "pool", "builtin_pool", "declarations", "selection",
                            "grant", "start", "batch"}
        ctx = doc["context"]
        assert set(ctx) == {"admission", "admission_map", "build", "descriptors",
                            "export", "program", "schedule", "scope"}
        assert set(ctx["descriptors"]) == {"canonical", "hash", "profile"}
        assert ctx["descriptors"]["profile"] == "a3b-pair"
        assert ctx["export"] == "b" and ctx["scope"] == "serial-root"
        assert ctx["schedule"] == "no-external-interruption"
        assert set(doc["grant"]) == {"W","C"}
        assert all(exact_nat(x) for x in self.limit)
        assert len(doc["offered"]) == 1
        assert doc["offered"][0] in doc["admissions"]
        assert len(self.defs[self.entry]["parameters"]) == 1
        self.choices = {"option":2, "truth":2, "order":3}
        decl = doc["declarations"]
        for n, c in decl.items() if type(decl) is dict else decl:
            assert type(n) is str and n not in self.choices and exact_nat(c)
            self.choices[n] = c
        assert type(doc["builtin_pool"]) is list
        assert len(self.selected) == 3 and exact_nat(self.selected[2]) and self.selected[2] > 0
        assert self.selected[1] in self.defs[self.selected[0]]["sites"]
        op = self.defs[self.selected[0]]["sites"][self.selected[1]][0]
        assert op not in STRUCTURAL, "linked selection of structural site"

    def decode_pool(self):
        cat = self.doc["pool"]
        done = {}
        active = set()
        def load(k):
            if k in done:
                return done[k]
            assert k not in active, ("cyclic catalogue", k)
            active.add(k)
            node = cat[k]
            if exact_nat(node):
                val = node
            else:
                kind, *parts = node
                if kind == "natural":
                    n, digits = parts
                    assert exact_nat(n) and n == len(digits) and n > 0
                    assert set(digits) <= {"0","1"} and (n == 1 or digits[-1] == "1")
                    val = int(digits[::-1], 2)
                elif kind == "tuple":
                    fields, = parts
                    val = tuple(load(x) for x in fields)
                elif kind == "case":
                    choice, count, idx, payload = parts
                    assert self.choices[choice] == count and exact_nat(idx) and idx < count
                    val = ("case", choice, count, idx, load(payload))
                else:
                    raise ValueError(("unknown catalogue form", kind))
            assert val not in done.values(), ("same content has two labels", k)
            done[k] = val
            active.remove(k)
            return val
        for k in cat:
            load(k)
        assert all(k in done for k in self.doc["admissions"].values())
        assert all(k in done for k in self.doc["builtin_pool"])
        return done

    def tree_check(self):
        total = sum(len(x["sites"]) for x in self.defs.values())
        if total > MAX_SITES:
            raise ScopeLimit("site cap")
        for fn, a in self.defs.items():
            assert set(a) == {"parameters","root","sites"} and name_ok(fn)
            names = a["parameters"]
            sites = a["sites"]
            assert len(set(names)) == len(names)
            assert all(name_ok(n) and n not in sites for n in names)
            assert all(name_ok(s) for s in sites)
            seen = set()
            pending = [(a["root"], frozenset(fn+"."+n for n in names))]
            while pending:
                st, available = pending.pop()
                assert st not in seen, ("non-tree occurrence", fn, st)
                seen.add(st)
                op, *xs = sites[st]
                if op == "local":
                    n, = xs
                    assert n in available, ("unresolved local", fn, st, n)
                    children = []
                elif op == "literal":
                    k, = xs
                    assert k in self.pool
                    children = []
                elif op == "let":
                    i, b = xs
                    child_env = available | {fn+"."+st}
                    pending.extend([(b,child_env),(i,available)])
                    continue
                elif op == "case_of":
                    subject, choice, arms, otherwise = xs
                    declared = self.choices[choice]
                    ids = [x[0] for x in arms]
                    assert all(exact_nat(j) and j < declared for j in ids)
                    assert len(ids) == len(set(ids))
                    assert len(ids) == declared or otherwise is not None
                    for arm_pos, (_, b) in enumerate(arms):
                        v = fn+"."+st+".b"+str(arm_pos)
                        pending.append((b,available | {v}))
                    if otherwise is not None:
                        pending.append((otherwise,available))
                    children = [subject]
                elif op == "case":
                    choice, j, p = xs
                    assert exact_nat(j) and j < self.choices[choice]
                    children = [p]
                elif op == "tuple":
                    children, = xs
                elif op == "get":
                    assert len(xs) == 2
                    children = xs
                elif op == "call":
                    target, children = xs
                    assert len(children) > 0 and len(children) == len(self.defs[target]["parameters"])
                elif op == "prim":
                    prim, v = xs
                    if prim not in ("compare", "add"):
                        raise ScopeLimit(("unsupported primitive tariff", prim))
                    assert len(v) == 2
                    children = list(dict.fromkeys(v))
                else:
                    raise ScopeLimit(("unsupported form on the audited subset", op))
                for ch in children:
                    pending.append((ch,available))
            assert seen == set(sites), ("unreached written sites", fn, set(sites)-seen)

    def available(self):
        return tuple(g-s for g,s in zip(self.limit, self.spend, strict=True))

    def pay(self, fn, site, kind, w, c=None, sizing=None):
        self.quotes += 1
        if self.quotes > MAX_EVENTS:
            raise ScopeLimit("priced event cap")
        self.visits[(fn,site)] += 1
        address = fn, site, self.visits[(fn,site)]
        W,C = self.available()
        if W < w:
            deficit_c = (max(0,c-C),) if c is not None else tuple(sorted({max(0,z-C) for z in sizing[0]}))
            raise AllowanceStop({"axis":"work","address":address, "kind":kind,
                                 "before":(W,C), "work_quote":w, "size":c,
                                 "size_pass_reached":False, "deficit_W":w-W,
                                 "deficit_C_image":deficit_c})
        if c is None:
            c = sizing[1]()
        if C < c:
            raise AllowanceStop({"axis":"construction","address":address,"kind":kind,
                                 "before":(W,C),"work_quote":w,"size":c,
                                 "size_pass_reached":sizing is not None,
                                 "deficit_W":0,"deficit_C_image":(c-C,)})
        self.num_good += 1
        self.spend[0] += w
        self.spend[1] += c
        self.commits[kind] += 1
        wc = self.costs.setdefault(kind,[0,0])
        wc[0] += w
        wc[1] += c
        if address == self.selected:
            self.selected_commit = {"debit":(w,c),"available":self.available()}
        return self.num_good

    def open_activation(self, depth):
        if depth > MAX_FRAMES:
            raise ScopeLimit("logical replay exceeded card's compiled-frame cap")
        self.high_frame = max(depth,self.high_frame)
        self.activation += 1

    def bind(self, fn, vals):
        return {fn+"."+n:v for n,v in zip(self.defs[fn]["parameters"], vals, strict=True)}

    def ev(self, fn, site, env, depth, tail):
        def operand(st):
            return self.ev(fn, st, env, depth, False)
        first_tail_call = None
        while True:
            self.evals += 1
            if self.evals > MAX_EVAL:
                raise ScopeLimit("expression-entry cap")
            op,*xs = self.defs[fn]["sites"][site]
            if op == "let":
                initial, body = xs
                v,_ = operand(initial)
                self.let_count += 1
                env = env | {fn+"."+site:v}
                site = body
                continue
            if op == "case_of":
                subject,choice,arms,otherwise = xs
                self.analysis_count += 1
                v,_ = operand(subject)
                if not is_case(v) or v[1] != choice:
                    return NONE,first_tail_call
                arm = next(((i,b) for i,(j,b) in enumerate(arms) if j == v[3]),None)
                if arm is None:
                    site = otherwise
                else:
                    i,newsite = arm
                    env = env | {fn+"."+site+".b"+str(i):v[4]}
                    site = newsite
                continue
            if op == "local":
                c = self.pay(fn,site,op,*PRICE[op])
                return env[xs[0]], first_tail_call or c
            if op == "literal":
                c = self.pay(fn,site,op,*PRICE[op])
                return self.pool[xs[0]], first_tail_call or c
            if op == "tuple":
                vals = tuple(operand(s)[0] for s in xs[0])
                j = len(vals)
                c = self.pay(fn,site,op,1+j+sum(arg(v) for v in vals),1+j)
                return vals,first_tail_call or c
            if op == "case":
                choice,j,p = xs
                v,_ = operand(p)
                c = self.pay(fn,site,op,2+arg(v),2)
                return ("case",choice,self.choices[choice],j,v),first_tail_call or c
            if op == "get":
                product,_ = operand(xs[0])
                i,_ = operand(xs[1])
                c = self.pay(fn,site,op,1+arg(product)+arg(i),0)
                return (product[i] if is_product(product) and exact_nat(i) and i<len(product) else NONE), first_tail_call or c
            if op == "call":
                callee, params = xs
                vals,origins = zip(*(operand(s) for s in params),strict=True)
                assert all(o is not None and o <= self.num_good and o not in self.sources for o in origins)
                assert len(set(origins)) == len(origins), ("repeat earlier Commit", fn,site)
                self.sources.update(origins)
                self.calls_assigned += len(origins)
                c = self.pay(fn,site,op,*PRICE[op])
                new_env = self.bind(callee,vals)
                if tail and callee == fn:
                    self.open_activation(depth)
                    self.tail_reuses += 1
                    if first_tail_call is None:
                        first_tail_call = c
                    env = new_env
                    site = self.defs[fn]["root"]
                    continue
                self.open_activation(depth+1)
                v,_ = self.ev(callee,self.defs[callee]["root"],new_env,depth+1,True)
                return v,first_tail_call or c
            if op == "prim":
                prim,subs = xs
                x,_ = operand(subs[0])
                y,_ = operand(subs[1])
                if not exact_nat(x) or not exact_nat(y):
                    c = self.pay(fn,site,prim,arg(x)+arg(y)+1,0)
                    return NONE,first_tail_call or c
                a,b = width(x),width(y)
                p = width(2*(a+b+2))
                if prim == "compare":
                    c = self.pay(fn,site,prim,a+b+4+4*p+(2*a if a==b else 0),2)
                    j = 0 if x<y else 1 if x==y else 2
                    v = ("case","order",3,j,())
                    return v,first_tail_call or c
                if prim == "add":
                    m = max(a,b)
                    domain = (a+1,) if a==b and a>=2 else (m,m+1)
                    c = self.pay(fn,site,prim,a+b+3*(m+1)+4*p,sizing=(domain, lambda:width(x+y)))
                    return x+y,first_tail_call or c
                raise ScopeLimit(("unknown prim",prim))
            raise ScopeLimit(("cannot replay form",op))

    def run(self):
        v = None
        refusal = None
        try:
            self.pay(self.entry,"<top-entry>","entry",*PRICE["entry"])
            self.open_activation(1)
            key = self.doc["admissions"][self.doc["offered"][0]]
            value = self.pool[key]
            v,_ = self.ev(self.entry,self.defs[self.entry]["root"],
                          self.bind(self.entry,(value,)),1,True)
        except AllowanceStop as e:
            refusal = e.record
        assert self.calls_assigned <= self.num_good and self.num_good <= self.spend[0]
        assert tuple(sum(w[i] for w in self.costs.values()) for i in (0,1)) == tuple(self.spend)
        assert sum(self.commits.values()) == self.num_good
        return {"result":v, "allowance_stop":refusal,
                "work_C_debit":self.spend, "work_C_left":self.available(),
                "paid_commits":self.num_good,"attempts":self.quotes,
                "events_by_kind":dict(self.commits),"debit_by_kind":self.costs,
                "max_compiled_rule_frames":self.high_frame,
                "logical_activations":self.activation,"tail_frame_reuses":self.tail_reuses,
                "let_extensions":self.let_count,"analysis_entries":self.analysis_count,
                "call_positions_assigned":self.calls_assigned,
                "linked_exact":self.selected_commit or {"debit":(0,0),"available":self.available()}}

def main(argv):
    for filename in argv:
        d,h,n = read_program(Path(filename))
        oracle = Machine(d)
        print(json.dumps({"document":Path(filename).name,"bytes":n,"json_depth":h,
                          "catalogue_entries":len(oracle.pool),
                          "catalogue_naturals":sum(map(exact_nat,oracle.pool.values())),
                          "sites":sum(len(f["sites"]) for f in oracle.defs.values()),
                          **oracle.run()}, sort_keys=True))

if __name__ == "__main__":
    main(sys.argv[1:])
