"""Independent finite source-interpreter check of the three sealed Loom offers.

No imported project code. The JSONL hashed by this script is this script's
compact *paper* encoding; it is neither the older author encoding nor E3
wire bytes. It is streamed to accumulators, never materialized.
"""
from array import array
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys
from time import perf_counter

CAP_RECORDS = 3_000_000
CAP_VALUES = 120_000
DEF_CAP = 1024
sys.setrecursionlimit(12_000)


def encoded(x):
    return (json.dumps(x, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


class Cut(Exception):
    def __init__(self, axis):
        self.axis = axis


class Capped(Exception):
    pass


class Sink:
    def __init__(self, expected=None):
        self.count = 0
        self.sizes = Counter()
        self.hist = Counter()
        self.total = 0
        self.long = [0, None, None]
        self.hash = sha256()
        self.end = None
        self.deciles = {}
        self.checkpoints = set() if expected is None else {(i * expected + 9) // 10 for i in range(1, 10)}
        self.expected = expected

    def put(self, label, fields, public_contract=None):
        if self.count == CAP_RECORDS:
            raise Capped("paper records")
        x = [label, *fields]
        b = encoded(x)
        self.hash.update(b)
        self.hist[label] += 1
        self.sizes[label] += len(b)
        self.total += len(b)
        self.count += 1
        if self.count in self.checkpoints:
            self.deciles[str(self.count)] = self.total
        if len(b) > self.long[0]:
            self.long = [len(b), self.count, label]
        self.end = x

    def finish(self, public):
        b = encoded(public)
        h = self.hash.copy()
        h.update(b)
        long = self.long if self.long[0] > len(b) else [len(b), self.count + 1, "projection"]
        return {
            "records_by_kind": dict(self.hist, projection=1),
            "bytes_by_kind": dict(self.sizes, projection=len(b)),
            "bytes": self.total + len(b),
            "longest": long,
            "sha256": h.hexdigest(),
            "last_record": public,
            "tenth_bytes_by_record": (
                dict(self.deciles, **{str(self.count + 1): self.total + len(b)})
                if self.expected == self.count + 1 else None
            ),
        }


class Values:
    """Durable content identity; transient reachability counted separately."""
    def __init__(self, sink):
        self.sink = sink
        self.keys = []
        self.idx = {}
        self.labels = []
        self.refs = []
        self.starts = array("I")
        self.last = array("I")
        self.next = 1
        self.live = Counter()
        self.high = Counter()
        self.miss = Counter()
        self.hit = Counter()
        self.made = set()
        self.active_high = (0, None, None)
        self.arity = 0
        self.max_nat = 0
        self.birth_lengths = (0, None)
        self.no_free_slots = 0

    def add(self, key, label=None):
        if key in self.idx:
            return self.idx[key], False
        if len(self.keys) == CAP_VALUES:
            raise Capped("durable value ids")
        if label is None:
            label = ["formed", self.next]
            self.next += 1
        i = len(self.keys)
        self.idx[key] = i
        self.keys.append(key)
        self.labels.append(label)
        self.refs.append(0)
        self.starts.append(self.sink.count)
        self.last.append(self.sink.count)
        sz = len(encoded(label)) - 1
        if sz > self.birth_lengths[0]:
            self.birth_lengths = (sz, label)
        if key[0] == "N":
            self.max_nat = max(self.max_nat, key[1])
        if key[0] == "T":
            self.arity = max(self.arity, len(key) - 1)
        self.no_free_slots += len(self.edges(i))
        return i, True

    def kind(self, key):
        return key[0]

    def edges(self, i):
        key = self.keys[i]
        if key[0] == "T":
            return key[1:]
        if key[0] == "C":
            return key[-1:]
        return ()

    def use(self, i):
        self.last[i] = self.sink.count

    def retain(self, i):
        self.use(i)
        prev = self.refs[i]
        n = prev + 1
        self.refs[i] = n
        if n > self.active_high[0]:
            self.active_high = (n, self.labels[i], self.sink.count)
        if not prev:
            k = self.keys[i][0]
            self.live[k] += 1
            self.high[k] = max(self.high[k], self.live[k])
            nc = self.live["T"] + self.live["C"]
            self.high["compound"] = max(nc, self.high["compound"])
            self.high["all"] = max(nc + self.live["N"], self.high["all"])
            for child in self.edges(i):
                self.retain(child)
        return i

    def release(self, i):
        assert self.refs[i] > 0
        self.refs[i] -= 1
        if not self.refs[i]:
            self.live[self.keys[i][0]] -= 1
            for child in reversed(self.edges(i)):
                self.release(child)

    def make(self, key):
        acc, new = self.add(key)
        self.made.add(acc)
        (self.miss if new else self.hit)[key[0]] += 1
        return self.retain(acc), new

    def a(self, i):
        x = self.keys[i]
        return max(1, x[1].bit_length()) if x[0] == "N" else 1

    def interval_peak(self, keep):
        # Earliest last-touched object/edge ledger with no salvage from durable
        # cache until its final observed touch. This is a separately declared
        # offline lower-retention model, not guaranteed legal machine storage.
        last = self.last[:]
        end = self.sink.count
        for i in keep:
            last[i] = end
        for i in reversed(range(len(last))):
            for j in self.edges(i):
                assert j < i
                last[j] = max(last[j], last[i])
        bumps = array("i", [0]) * (end + 2)
        for i, x in enumerate(self.keys):
            if x[0] in ("T", "C"):
                bumps[self.starts[i]] += 1
                bumps[last[i] + 1] -= 1
        p = run = 0
        for jump in bumps:
            run += jump
            p = max(p, run)
        return p

    def summarize(self, keep):
        by_made = Counter(self.keys[x][0] for x in self.made)
        return {
            "formation_hits": dict(self.hit),
            "formation_misses": dict(self.miss),
            "distinct_committed_formation_results": dict(by_made),
            "distinct_if_no_free_including_seed": dict(Counter(x[0] for x in self.keys)),
            "outgoing_slots_of_all_distinct_objects": self.no_free_slots,
            "live_source_slots_peak_objects": dict(self.high),
            "offline_last_observed_touch_peak_compounds": self.interval_peak(keep),
            "maximum_holders_of_one_value": self.active_high,
            "maximum_arity_of_tuple": self.arity,
            "largest_reached_natural_including_catalogue": self.max_nat,
            "largest_compact_logical_name": self.birth_lengths,
            "live_end_before_final_projection_released": dict(self.live),
        }


class Transfer:
    __slots__ = ("args",)
    def __init__(self, args):
        self.args = args


class Interpreter:
    def __init__(self, d, change, expected, tail_policy, sink=Sink):
        self.d = d
        self.defs = d["program"]["definitions"]
        self.root = d["program"]["entry"]
        self.selected = tuple(d["selection"])
        self.ample = (d["grant"]["W"] - (change == "W"), d["grant"]["C"] - (change == "C"))
        assert min(self.ample) >= 0
        assert d["context"]["descriptors"]["profile"] == "a3b-pair"
        assert d["context"]["schedule"] == "no-external-interruption" and not d["builtin_pool"]
        assert len(d["offered"]) == 1
        self.W, self.C = self.ample
        self.sink = sink(expected)
        self.v = Values(self.sink)
        self.seed = []
        self.labels = {}
        for label, n in d["pool"].items():
            assert type(n) is int and n >= 0
            name = ["canonical", "natural-zero"] if n == 0 else ["pool", label]
            idx, created = self.v.add(("N", n), name)
            assert created
            self.labels[label] = idx
            self.seed.append(self.v.retain(idx))
        empty, created = self.v.add(("T",), ["builtin", "empty-tuple"])
        assert created
        self.seed.append(self.v.retain(empty))
        self.empty = empty
        self.none, created = self.v.add(("C", "option", 0, empty), ["builtin", "none"])
        assert created
        self.seed.append(self.v.retain(self.none))
        self.paid = Counter()
        self.visits = Counter()
        self.acts = 1
        self.depth_peak = 0
        self.shadow_frames = {"let-only":(0,None,None),"off":(0,None,None)}
        self.tail = Counter()
        self.tpolicy = tail_policy
        self.sample = None
        self.first_stop = None
        self.unserved = 0
        self.producer_consumed = set()
        self.npay = 0

    def pay(self, op, frame, site, q, produced=None, *, known=None, evidence=(), sized=False):
        f, k, depth = frame[:3]
        here = f, site
        self.visits[here] += 1
        n = self.visits[here]
        w, c = q
        if self.W < w or self.C < c:
            axis = "work" if self.W < w else "construction"
            self.first_stop = {
                "operation": op, "site": [f, site], "visit": n,
                "activation": k, "depth": depth,
                "request": q, "before": [self.W, self.C],
                "deficit": [max(0,w-self.W), max(0,c-self.C)],
                "axis": axis, "paid_prefix": self.npay,
            }
            legacy = dict(evidence)
            if sized:
                legacy["sizing"] = "work-held"
                legacy["released"] = [w,0]
            self.sink.put("refusal", [op, f, site, n, k, depth, w, c, self.W, self.C, axis], legacy)
            raise Cut(axis)
        self.W -= w
        self.C -= c
        self.paid[op] += 1
        self.npay += 1
        kknown = known() if callable(known) else known
        legacy = dict(evidence)
        legacy["ordinal"] = self.npay
        if kknown is not None:
            legacy["result_ref"] = self.v.labels[kknown]
        if sized:
            legacy["sizing"] = "work-held"
        # Each ledger names the price and settled pair. Content is a durable
        # identity; rendering or logical name is not part of this encoding.
        if produced is None:
            self.sink.put(op, [f, site, n, k, depth, w, c, self.W, self.C], legacy)
        else:
            out, hit = self.v.make(produced)
            legacy["result_ref"] = self.v.labels[out]
            self.sink.put(op, [f, site, n, k, depth, w, c, self.W, self.C, out, not hit], legacy)
            if self.selected == (f,site,n):
                self.sample = [list(q), [self.W, self.C]]
            return out
        if self.selected == (f,site,n):
            self.sample = [list(q), [self.W, self.C]]
        return kknown

    def body(self, f, args, active, depth, shadow=(0,0)):
        # body() takes ownership of each parameter slot. Caller arguments
        # become the new parameter slots, not extra copied value roots.
        if depth > DEF_CAP:
            for i, _ in reversed(args):
                self.v.release(i)
            raise Capped("logical open frame cap")
        self.depth_peak = max(self.depth_peak, depth)
        defs = self.defs[f]
        names = [f + "." + p for p in defs["parameters"]]
        sites = defs["sites"]
        let_extra, off_extra = shadow
        while True:
            env = dict(zip(names, (x[0] for x in args), strict=True))
            frame = (f, active, depth, let_extra, off_extra)
            if self.tpolicy == "branch":
                for name,extra in (("let-only",let_extra),("off",off_extra)):
                    if depth+extra > self.shadow_frames[name][0]:
                        self.shadow_frames[name] = (depth+extra,f,active)
            try:
                x = self.evaluate(frame, defs["root"], sites, env, 1)
            finally:
                for i, _ in reversed(args):
                    self.v.release(i)
            if isinstance(x, Transfer):
                args, active, provenance = x.args
                # Without this source-level reuse the suspended ancestor
                # would stay open until this entire tail result came back.
                if provenance == 2:
                    let_extra += 1
                off_extra += 1
            else:
                return x

    def evaluate(self, frame, site, sites, env, tail):
        f, k, depth, let_extra, off_extra = frame
        node = sites[site]
        tag = node[0]
        if tag in ("literal", "local"):
            i = self.labels[node[1]] if tag == "literal" else env[node[1]]
            self.pay(tag, frame, site, (1,0), known=i,
                     evidence={("pool_reference" if tag=="literal" else "binder"):node[1]})
            return self.v.retain(i), self.npay
        if tag == "let":
            i, prod = self.evaluate(frame, node[1], sites, env, 0)
            binder = f + "." + site
            self.sink.put("let-extension", [f, site, k, i, prod, self.npay])
            assert binder not in env
            env[binder] = i
            try:
                return self.evaluate(frame, node[2], sites, env, tail)
            finally:
                del env[binder]
                self.v.release(i)
        if tag == "case_of":
            subj, choice, cases, fallback = node[1:]
            key = f,site
            self.visits[key] += 1
            visit = self.visits[key]
            self.sink.put("analysis-enter", [f,site,visit,k])
            try:
                i, ticket = self.evaluate(frame, subj, sites, env, 0)
            except Cut:
                self.sink.put("analysis-subject-cut",[f,site,visit,k])
                raise
            r = self.v.keys[i]
            self.v.use(i)
            if r[0] != "C" or r[1] != choice:
                self.sink.put("analysis-select", [f,site,visit,k,i,"outside",None], {"subject_commit":ticket})
                z = self.v.retain(self.none)
                self.v.release(i)
                return z, None
            which = next((j for j,(o, _) in enumerate(cases) if o == r[2]), None)
            if which is None:
                self.sink.put("analysis-select", [f,site,visit,k,i,"else",None], {"subject_commit":ticket})
                self.v.release(i)
                assert fallback is not None
                return self.evaluate(frame, fallback, sites, env, 2 if tail and self.tpolicy == "branch" else 0)
            binder = f + "." + site + ".b" + str(which)
            p = self.v.retain(r[3])
            self.sink.put("analysis-select", [f,site,visit,k,i,"match",which,p],
                          {"subject_commit":ticket,"binder":binder})
            self.v.release(i)
            assert binder not in env
            env[binder] = p
            try:
                return self.evaluate(frame, cases[which][1], sites, env, 2 if tail and self.tpolicy == "branch" else 0)
            finally:
                del env[binder]
                self.v.release(p)
        children = (node[1] if tag == "tuple" else node[2] if tag in ("call", "prim") else
                    node[3:4] if tag == "case" else node[1:] if tag == "get" else None)
        assert children is not None, tag
        es = []
        try:
            for c in children:
                es.append(self.evaluate(frame,c,sites,env,0))
            rs = tuple(x[0] for x in es)
            for i in rs:
                self.v.use(i)
            if tag == "call":
                assert len(es)==len(self.defs[node[1]]["parameters"])
                tickets = [p for _,p in es]
                assert len(set(tickets)) == len(tickets) and all(0 < p <= self.npay for p in tickets)
                assert not self.producer_consumed.intersection(tickets)
                self.producer_consumed.update(tickets)
                reuses = bool(tail and node[1] == f and self.tpolicy != "off")
                self.pay(tag, frame, site, (1,0), evidence={
                    "target":node[1], "witnesses":tickets, "direct_tail_self":reuses})
                prod = self.npay
                old_args = es
                es = []
                self.acts += 1
                a = self.acts
                if node[1] == f:
                    lane = ("branch-tail" if tail == 2 else "root-or-let-tail" if tail == 1 else "not-tail")
                    if self.tpolicy == "off":
                        lane += ":retained"
                    self.tail[lane] += 1
                    if tail and self.tpolicy != "off":
                        return Transfer((old_args,a,tail))
                r, _ = self.body(node[1], old_args, a, depth+1,(let_extra,off_extra))
                return r, prod
            if tag == "get":
                t,i = (self.v.keys[x] for x in rs)
                def got():
                    return t[i[1]+1] if t[0]=="T" and i[0]=="N" and i[1] < len(t)-1 else self.none
                result = self.pay(tag,frame,site,(1+sum(self.v.a(x) for x in rs),0),
                                  known=got,evidence={"operands":[p for _,p in es]})
                return self.v.retain(result), self.npay
            if tag == "tuple":
                q = (sum(self.v.a(x) for x in rs)+len(rs)+1,len(rs)+1)
                y = ("T",*rs)
            elif tag == "case":
                q = (self.v.a(rs[0])+2,2)
                y = ("C",node[1],node[2],rs[0])
            else:
                assert tag == "prim"
                tag = node[1]
                assert tag in ("compare","add")
                u,v = (self.v.keys[x] for x in rs)
                a,b = (self.v.a(x) for x in rs)
                if u[0] != "N" or v[0] != "N":
                    self.pay(tag,frame,site,(a+b+1,0),known=self.none,
                             evidence={"operands":[p for _,p in es]})
                    return self.v.retain(self.none),self.npay
                x,y = u[1],v[1]
                p = (2*(a+b+2)).bit_length()
                if tag == "add":
                    w = a+b+3*(max(a,b)+1)+4*p
                    # These six one-short offers never fail at Add. If another
                    # grant reaches a short-work Add, exact sizing is outside
                    # this interpreter's refusal model and is not performed.
                    if self.W < w:
                        raise Capped("work-short Add symbolic sizing outside checker")
                    q = (w,max(1,(x+y).bit_length()))
                    y = ("N",x+y)
                else:
                    q = (a+b+4+4*p+(2*a if a==b else 0),2)
                    y = ("C","order",1+(x>y)-(x<y),self.empty)
            evidence = {"operand":es[0][1]} if tag=="case" else {"operands":[p for _,p in es]}
            return self.pay(tag,frame,site,q,y,evidence=evidence,sized=(tag=="add")), self.npay
        finally:
            for i, _ in reversed(es):
                self.v.release(i)

    def run(self):
        first = self.labels[self.d["admissions"][self.d["offered"][0]]]
        status = "returned"
        answer = None
        r = None
        stat = None
        try:
            self.pay("entry",(self.root,1,1),"entry",(1,0))
            r,_ = self.body(self.root, [(self.v.retain(first), self.npay)], 1, 1)
            rk = self.v.keys[r]
            assert rk[0]=="N"
            answer = rk[1]
        except Cut as e:
            status = "allowance-stop"
            stat = e.axis
        except Capped as e:
            status = "CAPPED"
            stat = str(e)
        private_last = self.sink.end
        avail = [self.W,self.C]
        if status=="CAPPED":
            return {"status":status,"reason":stat,"private_records":self.sink.count,"paid":self.npay,
                    "frames":self.depth_peak}
        ordinary = ["projection","ordinary",["return",answer] if status=="returned" else ["stop",stat]]
        linked = ["projection","linked-exact",ordinary[2],self.sample or [[0,0],avail]]
        out = {
            "status": status, "answer": answer, "available": avail,
            "debit": [self.ample[0]-self.W,self.ample[1]-self.C],
            "paid": self.npay, "paid_by_kind": dict(self.paid),
            "private_records": self.sink.count,
            "logical_sizes": {"ordinary": self.sink.finish(ordinary), "linked-exact": self.sink.finish(linked)},
            "private_last_record":private_last,
            "selected_commit_sample":self.sample,
            "first_stop":self.first_stop,
            "frames": self.depth_peak, "activations": self.acts,
            "unbounded_counterfactual_frames_at_def_activation": (
                self.shadow_frames if self.tpolicy=="branch" else None
            ),
            "paid_self_calls": dict(self.tail),
            "call_suppliers_assigned": len(self.producer_consumed),
            "values": self.v.summarize([*self.seed,*(() if r is None else (r,))]),
        }
        if r is not None:
            self.v.release(r)
        for i in reversed(self.seed):
            self.v.release(i)
        assert not any(self.v.refs)
        return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", type=Path)
    ap.add_argument("--short", choices=["W","C","neither"], default="neither")
    ap.add_argument("--expect-record-count",type=int)
    ap.add_argument("--tail-policy",choices=["branch","let-only","off"],default="branch")
    ns=ap.parse_args()
    d=json.loads(ns.file.read_bytes())
    start=perf_counter()
    m=Interpreter(d,ns.short,ns.expect_record_count,ns.tail_policy)
    out=m.run()
    out["profile"]="0185 bounded A3b paper interpretation; own compact logical JSONL, not installed E3 wire"
    out["declared_caps"]={"private_records":CAP_RECORDS,"durable_values":CAP_VALUES,"definition_frames":DEF_CAP}
    out["tail_policy"]=ns.tail_policy
    out["reduced_grant"]=ns.short
    print(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True))
    print(f"elapsed_seconds={perf_counter()-start:.3f}",file=sys.stderr)


if __name__=="__main__":
    main()
