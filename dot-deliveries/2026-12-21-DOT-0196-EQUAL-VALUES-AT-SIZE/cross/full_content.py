"""Independent exact structural oracle for the written finite offer fragment.

No table-layout, hash, physical backing, serializer ABI, reader/gate, native
execution, or security claim. The oracle compares immutable full values by
a typed recursive function and finds them by linear enumeration. Catalogue
maps by written labels and explicit logical leases do not decide identity.
"""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path

MAX_DOCUMENT_BYTES = 800_000
MAX_WRITTEN_SITES = 4096
MAX_EVENTS = 8192
MAX_VALUE_DEPTH = 32
MAX_VALUE_OCCURRENCES = 8192
MAX_NAMES = 1024
MAX_CALLS = 64
MAX_ROOT_WALK = 30_000

BUILTIN_CHOICES = {"option": 2, "order": 3, "truth": 2}
EMPTY = ("T", ())
NONE = ("C", "option", 2, 0, EMPTY)
ZERO = ("N", 0)


class Unclassified(Exception):
    pass


class End(Exception):
    def __init__(self, mode, info):
        self.mode = mode
        self.info = info


class NoName:
    pass


def req(x, message):
    if not x:
        raise Unclassified(message)


def nat(x):
    return type(x) is int and x >= 0


def bits(n):
    req(nat(n), "not an exact natural")
    return max(1, n.bit_length())


def veq(a, b):
    """Treat each child occurrence, kind, tag, and ordered position as content."""
    if a[0] != b[0]:
        return False
    if a[0] == "N":
        return a[1] == b[1]
    if a[0] == "T":
        return len(a[1]) == len(b[1]) and all(veq(x, y) for x, y in zip(a[1], b[1]))
    if a[0] == "C":
        return a[1:4] == b[1:4] and veq(a[4], b[4])
    raise ValueError("outside oracle's value carrier")


def childs(v):
    if v[0] == "T":
        return v[1]
    if v[0] == "C":
        return (v[4],)
    return ()


def bound_value(v, depth=0):
    req(depth < MAX_VALUE_DEPTH, "CAPPED value depth")
    n = 1
    for c in childs(v):
        n += bound_value(c, depth + 1)
        req(n <= MAX_VALUE_OCCURRENCES, "CAPPED value unfolding")
    return n


def contribution(v):
    return bits(v[1]) if v[0] == "N" else 1


def shaped(v):
    """Recursive mathematical content, not a promised native rendering."""
    if v[0] == "N":
        return {"nat": v[1]}
    if v[0] == "T":
        return {"tuple": [shaped(x) for x in v[1]]}
    return {"case": [v[1], v[2], v[3], shaped(v[4])]}


def fname(name):
    return list(name)


class FullContent:
    """Logical durable ledger, not a model of actual payload backing."""
    def __init__(self):
        self.entries = []
        self.counter = 0

    def look(self, v):
        for i, (w, name) in enumerate(self.entries):
            if veq(v, w):
                return i, name
        return None

    def seed(self, v, name):
        req(self.look(v) is None, "non-unique seed content")
        req(len(self.entries) < MAX_NAMES, "CAPPED durable names")
        self.entries.append((v, tuple(name)))
        return self.look(v)

    def form(self, v):
        hit = self.look(v)
        if hit is not None:
            return hit, True
        self.counter += 1
        return self.seed(v, ("formed", self.counter)), False

    def reference(self, v):
        r = self.look(v)
        req(r is not None, "reference not in durable ledger")
        return r


class Leases:
    """Reference-liveness convention with pinned catalogue/builtin anchors."""
    def __init__(self, store, pinned):
        self.store = store
        self.pinned = list(pinned)
        self.current = {}
        self.lease_n = 0
        self.peak = 0
        self.peak_dynamic = 0
        self.step_peak()

    def live(self):
        # Index numbers are internal, not names used to compare content.
        reached = set()
        todo = [*self.pinned, *self.current.values()]
        while todo:
            v = todo.pop()
            index, _ = self.store.reference(v)
            if index not in reached:
                reached.add(index)
                todo.extend(childs(v))
        return reached

    def active(self, v):
        hit = self.store.look(v)
        return hit is not None and hit[0] in self.live()

    def step_peak(self):
        n = len(self.live())
        self.peak = max(n, self.peak)
        # Pinned already contains transitive rooted closure.
        self.peak_dynamic = max(n - len(self.pinned), self.peak_dynamic)

    def acquire(self, v, origin):
        self.store.reference(v)
        self.lease_n += 1
        i = self.lease_n
        self.current[i] = v
        self.step_peak()
        return Owned(i, v, origin)

    def drop(self, x):
        req(x.lease in self.current, "double drop in reference model")
        del self.current[x.lease]


@dataclass(frozen=True)
class Owned:
    lease: int
    value: tuple
    origin: int


def clean_obj(pairs):
    ret = {}
    for k, v in pairs:
        req(k not in ret, "duplicate object member")
        ret[k] = v
    return ret


def fail_number(x):
    raise Unclassified("non-natural JSON number: " + x)


def read_offer(path):
    req(path.is_file() and path.stat().st_size <= MAX_DOCUMENT_BYTES, "CAPPED offer bytes")
    raw = path.read_bytes()
    req(raw.endswith(b"\n"), "missing terminal LF")
    # This oracle only consumes author offers, so no full reader/diagnostic claim.
    d = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=clean_obj,
                   parse_float=fail_number, parse_constant=fail_number)
    return d


class Oracle:
    def __init__(self, offer):
        self.d = offer
        self.raw = offer["pool"]
        self.program = offer["program"]["definitions"]
        self.entry = offer["program"]["entry"]
        self.choose = dict(BUILTIN_CHOICES)
        decls = offer["declarations"]
        if isinstance(decls, dict):
            decls = list(decls.items())
        for key, count in decls:
            req(type(key) is str and key not in self.choose and nat(count), "unsupported declaration")
            self.choose[key] = count
        req(offer["context"]["descriptors"]["profile"] == "a3a-pair", "outside a3a-pair subset")
        req(len(offer["offered"]) == 1 and len(self.program[self.entry]["parameters"]) == 1,
            "not an admitted unary entry in this oracle")
        self.pool = {}
        for label in self.raw:
            self.resolve(label, ())
        self.validate_tree()
        # No bounded model initial capacity can be inferred from these roots.
        self.store = FullContent()
        r = set()
        roots = [offer["admissions"][offer["offered"][0]], *offer["builtin_pool"]]
        for f in self.program.values():
            roots.extend(v[1] for v in f["sites"].values() if v[0] == "literal")
        steps = 0
        while roots:
            label = roots.pop()
            steps += 1
            req(steps <= MAX_ROOT_WALK, "CAPPED rooted visits")
            if label in r:
                continue
            r.add(label)
            vv = self.pool[label]
            if vv[0] == "C":
                req(vv[1] in self.choose and self.choose[vv[1]] == vv[2] and vv[3] < vv[2],
                    "unsupported rooted case declaration")
                roots.append(self.raw[label][4])
            elif vv[0] == "T":
                roots.extend(self.raw[label][1])
        for label, v in self.pool.items():
            if v[0] == "N" or label in r:
                name = ("canonical","natural-zero") if veq(v,ZERO) else ("pool",label)
                self.store.seed(v, name)
        for v, n in ((EMPTY,("builtin","empty-tuple")),(NONE,("builtin","none"))):
            if self.store.look(v) is None:
                self.store.seed(v, n)
        self.leases = Leases(self.store, [v for v,name in self.store.entries])
        self.seed_count = len(self.store.entries)
        self.formations = []
        self.events = []
        self.structures = []
        self.visits = {}
        self.commits = 0
        self.current_activation = 1
        self.call_frames = 1
        self.used_suppliers = set()
        self.sample = None
        self.selection = tuple(offer["selection"])
        schedule = offer["context"]["schedule"]
        self.hook = None if schedule == "no-external-interruption" else schedule
        req(set(offer["grant"]) == {"W","C"}, "need both funded axes")
        self.grant = [offer["grant"][k] for k in ("W","C")]
        req(all(nat(v) for v in self.grant), "grant not natural")
        self.balance = self.grant.copy()

    def resolve(self, label, trail):
        req(len(trail) < MAX_VALUE_DEPTH and label not in trail, "unsupported cycle or catalogue depth")
        if label in self.pool:
            return self.pool[label]
        row = self.raw[label]
        if nat(row):
            v = ("N", row)
        else:
            req(isinstance(row,list) and bool(row), "catalogue entry outside source subset")
            t = (*trail, label)
            if row[0] == "natural":
                _, w, s = row
                req(nat(w) and 1<=w<=128 and len(s)==w and all(c in "01" for c in s)
                    and (w==1 or s[-1]=="1"), "invalid or unclassified binary natural")
                v = ("N", sum((c=="1") << i for i,c in enumerate(s)))
            elif row[0] == "tuple":
                v = ("T", tuple(self.resolve(ch,t) for ch in row[1]))
            else:
                req(row[0] == "case" and len(row)==5 and nat(row[2]) and nat(row[3]),
                    "unsupported catalogue tag")
                v = ("C", row[1],row[2],row[3],self.resolve(row[4],t))
        bound_value(v)
        req(not any(veq(v,other) for other in self.pool.values()), "duplicate catalogue contents")
        self.pool[label] = v
        return v

    def validate_tree(self):
        req(sum(len(f["sites"]) for f in self.program.values()) <= MAX_WRITTEN_SITES,
            "CAPPED written sites")
        # Define the exact closed fixture operations; rejected starts are not executed.
        allowed = {"literal","local","let","tuple","case","length","call"}
        for d, f in self.program.items():
            req("root" in f and "rules" not in f, "unclassified definition form")
            params = f["parameters"]
            sites = f["sites"]
            req(len(set(params)) == len(params) and not (set(params)&set(sites)), "invalid parameter")
            got = set()
            # An explicit stack avoids treating lexical let nesting as native call depth.
            todo = [(f["root"],frozenset(f"{d}.{p}" for p in params))]
            while todo:
                n,env = todo.pop()
                req(n not in got and n in sites and "." not in n, "invalid term tree")
                got.add(n)
                form = sites[n]
                op = form[0]
                req(op in allowed, "unsupported form "+op)
                if op=="let":
                    todo += [(form[1],env),(form[2],env|{f"{d}.{n}"})]
                elif op=="tuple":
                    todo.extend((ch,env) for ch in form[1])
                elif op=="case":
                    req(form[1] in self.choose and nat(form[2]) and form[2]<self.choose[form[1]], "invalid case")
                    todo.append((form[3],env))
                elif op=="local":
                    req(form[1] in env, "invalid lexical local")
                elif op=="literal":
                    req(form[1] in self.pool, "undefined literal")
                elif op=="length":
                    todo.append((form[1],env))
                elif op=="call":
                    callee,args = form[1:]
                    req(callee in self.program and 0 < len(args)==len(self.program[callee]["parameters"]),
                        "invalid call arity")
                    todo.extend((ch,env) for ch in args)
            req(got==set(sites), "unreachable written sites")
        for sel in [self.d["selection"], *([self.d["context"]["schedule"]["selection"]]
                                        if isinstance(self.d["context"]["schedule"],dict) else [])]:
            d,n,i=sel
            req(nat(i) and i>=1 and d in self.program and
                ((d==self.entry and n=="entry") or
                 (n in self.program[d]["sites"] and self.program[d]["sites"][n][0]!="let")),
                "selection is not a known priced visit")

    def name(self, v):
        return fname(self.store.reference(v)[1])

    def schedule_at(self, where, after):
        return self.hook is not None and tuple(self.hook["selection"])==where and self.hook["after"]==after

    def stop(self, e, after, pair):
        d,n,visit = e["occurrence"]
        info = {"after":after, "cause":self.hook["cause"],"phase":"HostStop","site":f"{d}.{n}",
                "definition":d,"occurrence":n,"visit":visit,"committed_prefix":self.commits,
                "committed_pair":[g-b for g,b in zip(self.grant,self.balance)],
                "outstanding_at_stop":pair}
        if after != "before-quote":
            info["scheduled_stage"] = "after_full_hold" if after=="hold" else "after_commit"
        e.setdefault("terminal",{})["stop"] = info
        e["released_full_hold"] = [pair] if after=="hold" else []
        raise End("scheduled",info)

    def pay(self, d, s, a, op, q, value=None, *, form=False, operands=(), binder=None):
        req(len(self.events)<MAX_EVENTS, "CAPPED reached events")
        k=d,s
        visit=self.visits.get(k,0)+1
        self.visits[k]=visit
        loc=(d,s,visit)
        e={"occurrence":list(loc),"site":f"{d}.{s}","activation":a,"kind":op,
          "available_before":self.balance.copy(),"prior_commits":self.commits,
          "operands":[{"name":self.name(x.value),"supplied_by":x.origin} for x in operands],
          "event_debit":[0,0],"available_after":self.balance.copy(),"terminal":{}}
        if binder is not None:
            e["binder"]=binder
        self.events.append(e)
        if self.schedule_at(loc,"before-quote"):
            e.update(requested=None,check=None,held_pair=[0,0])
            self.stop(e,"before-quote",[0,0])
        check={"kind":"WorkCheck" if q[1]==0 else "PairCheck",
               "work_affordable":self.balance[0]>=q[0],
               "work_deficit":max(q[0]-self.balance[0],0)}
        if check["kind"]=="PairCheck":
            check.update(construction_affordable=self.balance[1]>=q[1],
                         construction_deficit=max(q[1]-self.balance[1],0))
        if op=="call.ordinary":
            origins=[x.origin for x in operands]
            req(len(origins)==len(set(origins)) and not self.used_suppliers.intersection(origins),
                "supplier reuse violates bound call contract")
            self.used_suppliers.update(origins)
            e["ordered_assignments"]=origins
        e.update(requested=q,check=check,held_pair=[0,0],released_full_hold=[])
        if any(b<x for b,x in zip(self.balance,q)):
            axis="work" if self.balance[0]<q[0] else "construction"
            e["terminal"]["refused"]=axis
            raise End("cut",{"axis":axis})
        e["held_pair"] = q
        if self.schedule_at(loc,"hold"):
            self.stop(e,"hold",q)
        commit={"ordinal":self.commits+1}
        if form:
            live_before=self.leases.active(value)
            (_,name), interned=self.store.form(value)
            commit.update(name=fname(name),interned=interned,live_before=live_before,
                          child_names=[self.name(x) for x in childs(value)])
            self.formations.append({"site":e["site"],"visit":visit,"activation":a,
                                    "kind":op,"requested":q,"debit":q,"commit":commit})
        elif value is not None:
            commit["name"]=self.name(value)
        self.commits+=1
        self.balance=[b-x for b,x in zip(self.balance,q)]
        e.update(event_debit=q,available_after=self.balance.copy())
        e["terminal"]["commit"]=commit
        if self.selection==loc:
            self.sample=[q,self.balance.copy()]
        acquired=self.leases.acquire(value,self.commits) if value is not None else None
        if self.schedule_at(loc,"commit"):
            # Publication precedes interruption and any ordinary operand transfer/drop.
            if acquired is not None:
                self.leases.drop(acquired)
            self.stop(e,"commit",[0,0])
        return acquired

    def restrict_depth(self, d, n, env, a, current_depth=0, frames=1):
        req(current_depth < 700, "CAPPED lexical evaluation depth")
        req(frames <= MAX_CALLS, "CAPPED open calls")
        self.call_frames=max(frames,self.call_frames)
        row=self.program[d]["sites"][n]
        op=row[0]
        calc=lambda s,en=env: self.restrict_depth(d,s,en,a,current_depth+1,frames)
        if op=="literal":
            return self.pay(d,n,a,"literal.read",[1,0],self.pool[row[1]])
        if op=="local":
            return self.pay(d,n,a,"local.read",[1,0],env[row[1]].value,binder=row[1])
        if op=="let":
            x=calc(row[1])
            label=f"{d}.{n}"
            self.structures.append({"site":label,"kind":"let-extension","activation":a,
                                    "reference":self.name(x.value),"prior_commits":self.commits})
            try:
                return calc(row[2],{**env,label:x})
            finally:
                self.leases.drop(x)
        if op in ("tuple","case","length","call"):
            names=row[1] if op=="tuple" else [row[3]] if op=="case" else [row[1]] if op=="length" else row[2]
            xs=[]
            try:
                for c in names:
                    xs.append(calc(c))
                y=tuple(x.value for x in xs)
                if op=="tuple":
                    v=("T",y); bound_value(v)
                    j=len(y); q=[sum(contribution(x) for x in y)+j+1,j+1]
                    return self.pay(d,n,a,"tuple.form",q,v,form=True,operands=xs)
                if op=="case":
                    v=("C",row[1],self.choose[row[1]],row[2],y[0]); bound_value(v)
                    return self.pay(d,n,a,"case.form",[contribution(y[0])+2,2],v,form=True,operands=xs)
                if op=="length":
                    if y[0][0]=="T":
                        j=len(y[0][1]); b=bits(j)
                        return self.pay(d,n,a,"length.tuple",[1+b,b],("N",j),form=True,operands=xs)
                    return self.pay(d,n,a,"length.wrong-kind",[contribution(y[0])+1,0],NONE,operands=xs)
                callee=row[1]
                # These tests use no tail-recursive routines; the optional plain
                # form is conservative frame accounting, not an optimization.
                req(callee!=d,"self recursive calls outside bounded fixture oracle")
                self.pay(d,n,a,"call.ordinary",[1,0],operands=xs)
                producer=self.commits
                self.current_activation+=1
                f=self.program[callee]
                values={f"{callee}.{k}":x for k,x in zip(f["parameters"],xs)}
                ret=self.restrict_depth(callee,f["root"],values,self.current_activation,current_depth+1,frames+1)
                return Owned(ret.lease,ret.value,producer)
            finally:
                for x in reversed(xs):
                    self.leases.drop(x)
        raise Unclassified("outside reached source subset")

    def run(self):
        inp=self.pool[self.d["admissions"][self.d["offered"][0]]]
        p=self.program[self.entry]["parameters"][0]
        binding=f"{self.entry}.{p}"
        self.result=None
        try:
            arg=self.pay(self.entry,"entry",1,"top.entry",[1,0],inp,binder=binding)
            try:
                x=self.restrict_depth(self.entry,self.program[self.entry]["root"],{binding:arg},1)
                self.result=shaped(x.value)
                self.result_name=self.name(x.value)
                self.leases.drop(x)
            finally:
                self.leases.drop(arg)
            outcome="return"
            terminal={"value":self.result,"value_name":self.result_name}
        except End as e:
            outcome=e.mode
            terminal=e.info
        return {"batch":self.d["batch"],"start":self.d["start"],"grant":self.grant,
                "event_count":len(self.events),"commits":self.commits,
                "paid":[g-b for g,b in zip(self.grant,self.balance)],"available":self.balance,
                "outcome":outcome,"terminal":terminal,"linked":self.sample if self.sample is not None else [[0,0],self.balance],
                "formation_count":len(self.formations),"interned_count":sum(x["commit"]["interned"] for x in self.formations),
                "misses":self.store.counter,"seed_count":self.seed_count,
                "logical_live_peak_including_pins":self.leases.peak,"dynamic_live_peak":self.leases.peak_dynamic,
                "durable_name_count":len(self.store.entries),"open_calls_peak":self.call_frames,
                "events":self.events,"structures":self.structures,"formations":self.formations}


def write_json(value, indent=2):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,indent=indent)+"\n"


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("document",type=Path)
    a=arg.parse_args()
    print(write_json(Oracle(read_offer(a.document)).run()),end="")


if __name__=="__main__":
    main()
