"""Read only the card's three fixed Loom offer documents, with two one-unit controls.

This is a new desk evaluator. Its events reproduce the 0185 author-log format;
its terminal projection is an explicitly local extension. It does not run or
import a repository program, evaluate native Loom, or read any output captures.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time


LIMITS = {
    "document_bytes": 32768, "document_sites": 600, "dispatches": 3_000_000,
    "private_records": 2_500_000, "value_keys": 100_000, "open_frames": 64,
    "natural_bits": 128, "record_bytes": 8192
}
OLD_PACKET = "dot-deliveries/2026-12-21-DOT-0185-CHEAPER-RANK"
INPUTS = {4: "compact/H4.json", 6: "compact/H6.json", 8: "preferred/H8.min.json"}
EXACT = {
    4: {"records": 3128, "paid": 2365, "answer": 2, "allowance": (6430, 743), "depth": 5},
    6: {"records": 47417, "paid": 36192, "answer": 4, "allowance": (74186, 8688), "depth": 5},
    8: {"records": 1858633, "paid": 1384669, "answer": 8, "allowance": (2522590, 370420), "depth": 55},
}


def no_duplicates(items):
    o = {}
    for k, v in items:
        if k in o:
            raise ValueError("duplicate member " + k)
        o[k] = v
    return o


def load_file(path):
    with path.open("rb") as f:
        raw = f.read(LIMITS["document_bytes"] + 1)
    if len(raw) > LIMITS["document_bytes"]:
        raise Capped("document-byte ceiling")
    return json.loads(raw, object_pairs_hook=no_duplicates)


def line(x):
    return (json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def bits(n):
    return max(1, n.bit_length())


class Stop(Exception):
    pass


class Capped(Exception):
    pass


class Jump:
    __slots__ = ["args", "act", "depths"]

    def __init__(self, args, act, depths):
        self.args, self.act, self.depths = args, act, depths


class Values:
    """Canonical content IDs with bounded live graph and offline last use.

    Keeping compact content/name keys is measurement bookkeeping, not
    modeled backing lifetime. Every child is older than its immutable parent.
    """

    def __init__(self, catalogue):
        self.ids = {}
        self.nodes = []
        self.children = []
        self.ref = []
        self.names = []
        self.contrib = []
        self.first = []
        self.last = []
        self.live = [0, 0, 0]  # natural, tuple, case
        self.lpeak = self.live.copy()
        self.lpeak_total = 0
        self.lpeak_compounds = 0
        self.lpeak_total_at = 0
        self.hp = [0, 0]
        self.hp_at = [0, 0]
        self.hp_value = [None, None]
        self.link_slots = 0
        self.link_peak = 0
        self.external = 0
        self.external_peak = 0
        self.hpeak_total = 0
        self.j = 0
        self.form_misses = [0, 0, 0]
        self.form_seen = [0, 0, 0]
        self.form_resident = [0, 0, 0]
        self.form_reborn = [0, 0, 0]
        self.max_natural = 0
        self.max_evaluated_natural = 0
        self.max_tuple_fields = 0
        self.named_peak = [0, None]
        self.seed = []
        self.labels = {}
        for label, n in catalogue.items():
            assert type(n) is int and n >= 0
            v = self._create((0, n), ["canonical", "natural-zero"] if n == 0 else ["pool", label], 0)
            self.labels[label] = v
            self.seed.append(v)
        self.empty = self._create((1, ()), ["builtin", "empty-tuple"], 0)
        self.none = self._create((2, "option", 0, self.empty), ["builtin", "none"], 0)
        self.seed += [self.empty, self.none]
        for v in self.seed:
            self.acquire(v)

    def _create(self, key, name, at):
        if len(self.nodes) >= LIMITS["value_keys"]:
            raise Capped("value-key ceiling")
        assert key not in self.ids
        i = len(self.nodes)
        k = key[0]
        self.ids[key] = i
        self.nodes.append(key)
        links = () if k == 0 else key[1] if k == 1 else (key[-1],)
        assert all(0 <= j < i for j in links)
        self.children.append(links)
        self.ref.append(0)
        self.names.append(name)
        self.contrib.append(bits(key[1]) if k == 0 else 1)
        self.first.append(at)
        self.last.append(at)
        if k == 0:
            if bits(key[1]) > LIMITS["natural_bits"]:
                raise Capped("natural-width ceiling")
            self.max_natural = max(self.max_natural, key[1])
        return i

    def form(self, key):
        """Called only when a priced formation is already affordable."""
        k = key[0]
        if k == 1:
            self.max_tuple_fields = max(self.max_tuple_fields, len(key[1]))
        v = self.ids.get(key)
        if v is None:
            self.form_misses[k] += 1
            ordinal = sum(self.form_misses)
            return self._create(key, ["formed", ordinal], self.j)
        self.form_seen[k] += 1
        if self.ref[v]:
            self.form_resident[k] += 1
        else:
            self.form_reborn[k] += 1
        return v

    def touch(self, v):
        self.last[v] = self.j

    def result_ref(self, v):
        self.touch(v)
        n = self.names[v]
        if self.nodes[v][0] == 0:
            if self.nodes[v][1] > self.max_evaluated_natural:
                self.max_evaluated_natural = self.nodes[v][1]
        # All generated reference names contain ASCII only, never an escape.
        size = 5 + 2 + len(n[0]) + len(n[1]) if type(n[1]) is str else 5 + len(n[0]) + len(str(n[1]))
        if size > self.named_peak[0]:
            assert size == len(line(n)) - 1
            self.named_peak = [size, n, self.j]
        return n

    def _bump(self, v):
        self.ref[v] += 1
        n = self.ref[v]
        for a in (0, 1) if self.nodes[v][0] else (0,):
            if n > self.hp[a]:
                self.hp[a] = n
                self.hp_at[a] = self.j
                self.hp_value[a] = v
        if n != 1:
            return
        k = self.nodes[v][0]
        self.live[k] += 1
        if self.live[k] > self.lpeak[k]:
            self.lpeak[k] = self.live[k]
        total = sum(self.live)
        if total > self.lpeak_total:
            self.lpeak_total, self.lpeak_total_at = total, self.j
        if total - self.live[0] > self.lpeak_compounds:
            self.lpeak_compounds = total - self.live[0]
        for child in self.children[v]:
            self.link_slots += 1
            self._bump(child)

    def _drop(self, v):
        n = self.ref[v]
        assert n > 0
        self.ref[v] = n - 1
        if n == 1:
            self.live[self.nodes[v][0]] -= 1
            for child in reversed(self.children[v]):
                self.link_slots -= 1
                self._drop(child)

    def acquire(self, v):
        self.external += 1
        self._bump(v)
        if self.external > self.external_peak:
            self.external_peak = self.external
        if self.link_slots > self.link_peak:
            self.link_peak = self.link_slots
        if self.external + self.link_slots > self.hpeak_total:
            self.hpeak_total = self.external + self.link_slots

    def release(self, v):
        self._drop(v)
        self.external -= 1

    def describe(self, v):
        return None if v is None else {
            "name": self.names[v], "kind": ("natural", "tuple", "case")[self.nodes[v][0]],
            "nodesize": self.contrib[v] if self.nodes[v][0] == 0 else len(self.children[v]),
            "natural": self.nodes[v][1] if self.nodes[v][0] == 0 else None
        }

    def tally(self, at_end):
        # Inclusive record epochs. Persistent admitted roots are used until the
        # final projection. The backing of a live immutable compound keeps its
        # child slots; propagate latest uses down through the content DAG.
        last = self.last.copy()
        for v in self.seed:
            last[v] = max(last[v], at_end)
        for v in reversed(range(len(last))):
            for c in self.children[v]:
                last[c] = max(last[c], last[v])
        changes = []
        for i, key in enumerate(self.nodes):
            changes.append((self.first[i], key[0], 1))
            changes.append((last[i] + 1, key[0], -1))
        changes.sort()
        ll = [0, 0, 0]
        lp = ll.copy()
        lt = 0
        lc = 0
        ttime = 0
        itt = iter(changes)
        z = next(itt, None)
        while z is not None:
            ztime = z[0]
            while z is not None and z[0] == ztime:
                _, k, n = z
                ll[k] += n
                z = next(itt, None)
            assert min(ll) >= 0
            for j in range(3):
                lp[j] = max(lp[j], ll[j])
            if sum(ll) > lt:
                lt, ttime = sum(ll), ztime
            lc = max(lc, ll[1] + ll[2])
        assert ll == [0, 0, 0]
        assert self.external == len(self.seed)
        assert all(self.ref[i] == 0 for i in set(range(len(self.nodes))) - set(self.seed))
        return {
            "kind_order": ["natural", "tuple", "case"],
            "pinned": Counter(self.nodes[a][0] for a in self.seed),
            "distinct_created_excluding_pinned": self.form_misses,
            "formations_all": [a+b for a,b in zip(self.form_misses, self.form_seen, strict=True)],
            "historical_name_hits": self.form_seen,
            "hits_already_held": self.form_resident,
            "hits_with_no_live_backing": self.form_reborn,
            "no_free_peak_by_kind": list(map(sum, zip(self.form_misses, (9, 1, 1), strict=True))),
            "no_free_peak_all": len(self.nodes),
            "oracle_last_use_peak_by_kind": lp,
            "oracle_last_use_peak_compounds": lc,
            "oracle_last_use_peak_all": lt,
            "oracle_last_use_peak_at": ttime,
            "owner_graph_peak_by_kind": self.lpeak,
            "owner_graph_peak_compounds": self.lpeak_compounds,
            "owner_graph_peak_all": self.lpeak_total,
            "owner_graph_peak_at": self.lpeak_total_at,
            "max_holders_any": {"count": self.hp[0], "record": self.hp_at[0], "value": self.describe(self.hp_value[0])},
            "max_holders_compound": {"count": self.hp[1], "record": self.hp_at[1], "value": self.describe(self.hp_value[1])},
            "all_holder_slots_peak": self.hpeak_total,
            "external_holder_slots_peak": self.external_peak,
            "internal_holder_slots_peak": self.link_peak,
            "max_loaded_or_evaluated_natural": self.max_natural,
            "max_evaluated_natural": self.max_evaluated_natural,
            "most_tuple_fields": self.max_tuple_fields,
            "longest_printed_value_name": self.named_peak,
        }


class Count:
    def __init__(self, t, mode):
        self.lines = 0
        self.length = 0
        self.digest = hashlib.sha256()
        self.bytes = Counter()
        self.kinds = Counter()
        self.maximum = (0, None, None)
        self.last = None
        self.deciles = []
        # Pre-registered index partition; use only if exact old count agrees.
        total = EXACT[t]["records"] + 1
        self.targets = [(total*k + 9)//10 for k in range(1, 10)] if mode == "exact" else []

    def put(self, item, paid, available):
        if self.lines >= LIMITS["private_records"]:
            raise Capped("logical-record ceiling")
        packed = line(item)
        n = len(packed)
        if n > LIMITS["record_bytes"]:
            raise Capped("logical-record byte ceiling")
        self.lines += 1
        self.length += n
        self.digest.update(packed)
        op = item["op"]
        self.kinds[op] += 1
        self.bytes[op] += n
        if n > self.maximum[0]:
            self.maximum = (n, self.lines, {"op": op, "site": item.get("site"), "visit": item.get("visit")})
        self.last = item
        if self.targets and self.targets[0] == self.lines:
            self.targets.pop(0)
            self.deciles.append({"records": self.lines, "bytes": self.length, "paid": paid,
                                  "available": list(available)})

    def private(self):
        return {"records": self.lines, "bytes": self.length, "sha256": self.digest.hexdigest(),
                "records_by_kind": self.kinds, "bytes_by_kind": self.bytes, "longest": self.maximum,
                "last_private_record": self.last}

    def as_with_terminal(self, terminal, record, check_deciles):
        if terminal is None:
            return None
        packed = line(terminal)
        sha = self.digest.copy()
        sha.update(packed)
        n = len(packed)
        d = self.private()
        del d["last_private_record"]
        d.update(records=self.lines + 1, bytes=self.length + n, sha256=sha.hexdigest(),
                 records_by_kind={**self.kinds, "public-projection": 1},
                 bytes_by_kind={**self.bytes, "public-projection": n},
                 longest=self.maximum if self.maximum[0] >= n else
                     [n, self.lines+1, {"op": "public-projection"}],
                 last_record=terminal)
        d["deciles"] = self.deciles + [dict(records=d["records"], bytes=d["bytes"], **record)] if check_deciles else None
        return d


class Meter:
    def __init__(self, doc, t, mode):
        profile = doc["context"]
        assert profile["descriptors"]["profile"] == "a3b-pair"
        assert (profile["scope"], profile["schedule"], profile["export"]) == ("serial-root", "no-external-interruption", "b")
        assert doc["builtin_pool"] == [] and len(doc["offered"]) == 1
        assert len(doc["pool"]) == 9
        self.defs = doc["program"]["definitions"]
        assert sum(len(x["sites"]) for x in self.defs.values()) <= LIMITS["document_sites"]
        self.doc = doc
        self.target = tuple(doc["selection"])
        self.v = Values(doc["pool"])
        self.t, self.mode = t, mode
        self.grant = (doc["grant"]["W"], doc["grant"]["C"])
        self.W, self.C = self.grant
        self.result = None
        self.ordinal = 0
        self.dispatches = 0
        self.activations = 1
        self.visits = Counter()
        self.used = bytearray([0])
        self.used_count = 0
        self.first_stop = None
        self.charges = Counter()
        self.paid = Counter()
        self.sample = None
        self.depth_max = [1, 1, 1]
        self.depth_witness = [None, None, None]
        self.counterfactual_cap_64 = [None, None, None]
        self.tail_hits = Counter()
        self.first_tails = {}
        self.stream = Count(t, mode)

    def event(self, item):
        self.stream.put(item, self.ordinal, (self.W, self.C))

    def structure(self, op, f, node, act, visit=None, **kwargs):
        self.v.j = self.stream.lines + 1
        self.event(dict(op=op, site=[f, node], activation=act, visit=visit, **kwargs))

    def stage(self, f, node, act, depth, op, work, construction, *,
              result=None, key=None, summands=None, evidence=None, operands=()):
        """Stage one affordable action; activate its result before releasing operands."""
        self.v.j = self.stream.lines + 1
        self.visits[f, node] += 1
        j = self.visits[f, node]
        before = {"W": self.W, "C": self.C}
        item = dict(op=op, site=[f, node], visit=j, activation=act, depth=depth, before=before)
        if evidence is not None:
            item.update(evidence)
        for o in operands:
            self.v.touch(o)
        if self.W < work:
            if summands is not None:
                a, b = (self.v.contrib[h] for h in operands)
                m = max(a, b)
                widths = [m+1] if a == b and m >= 2 else [m, m+1]
                construction = widths[0] if len(widths) == 1 else None
                item["construction_deficit_image"] = sorted({max(0, c-self.C) for c in widths})
            item.update(outcome="refused", axis="work", quote=[work, construction],
                        deficit=[work-self.W, None if construction is None else max(0, construction-self.C)],
                        sizing="unreached", after=before)
        else:
            if summands is not None:
                n = sum(summands)
                construction = bits(n)
                key = (0, n)
                item["sizing"] = "work-held"
            if self.C < construction:
                item.update(outcome="refused", axis="construction", quote=[work, construction],
                            deficit=[0, construction-self.C], after=before)
                if summands is not None:
                    item["released"] = [work, 0]
        if "axis" in item:
            self.first_stop = item
            self.event(item)
            raise Stop()
        if key is not None:
            assert result is None
            result = self.v.form(key)
        if result is not None:
            item["result_ref"] = self.v.result_ref(result)
            self.v.acquire(result)
        self.W -= work
        self.C -= construction
        self.ordinal += 1
        self.used.append(0)
        self.paid[op] += 1
        self.charges[op, 0] += work
        self.charges[op, 1] += construction
        item.update(outcome="committed", quote=[work, construction],
                    after={"W": self.W, "C": self.C}, ordinal=self.ordinal)
        self.event(item)
        if (f, node, j) == self.target:
            self.sample = {"selected_debit": [work, construction], "available": item["after"],
                           "basis": "selected-commit"}
        return result, self.ordinal

    def expr(self, f, o, e, act, depths, whole=True, branch=False):
        self.dispatches += 1
        if self.dispatches > LIMITS["dispatches"]:
            raise Capped("occurrence-dispatch ceiling")
        spec = self.defs[f]["sites"][o]
        k = spec[0]
        D = depths[0]
        if k == "local":
            return self.stage(f, o, act, D, k, 1, 0, result=e[spec[1]],
                              evidence={"binder": spec[1]})
        if k == "literal":
            return self.stage(f, o, act, D, k, 1, 0, result=self.v.labels[spec[1]],
                              evidence={"pool_reference": spec[1]})
        if k == "let":
            v, p = self.expr(f, spec[1], e, act, depths, False)
            binder = f+"."+o
            self.v.j = self.stream.lines+1
            self.v.touch(v)
            self.structure("let-extension", f, o, act, binder=binder, prior_commit=self.ordinal, origin=p)
            assert binder not in e
            e[binder] = v
            try:
                return self.expr(f, spec[2], e, act, depths, whole, branch)
            finally:
                self.v.release(e.pop(binder))
        if k == "case_of":
            self.visits[f, o] += 1
            visit = self.visits[f, o]
            self.structure("analysis-enter", f, o, act, visit)
            try:
                v, p = self.expr(f, spec[1], e, act, depths, False)
            except Stop:
                self.structure("analysis-subject-cut", f, o, act, visit)
                raise
            self.v.j = self.stream.lines+1
            self.v.touch(v)
            desc = self.v.nodes[v]
            if desc[0] != 2 or desc[1] != spec[2]:
                self.structure("analysis-select", f, o, act, visit, arm="bare-none", subject_commit=p)
                self.v.acquire(self.v.none)
                self.v.release(v)
                return self.v.none, None
            for i, (alt, child) in enumerate(spec[3]):
                if alt == desc[2]:
                    binder = f+"."+o+".b"+str(i)
                    u = desc[3]
                    self.structure("analysis-select", f, o, act, visit, arm=i, binder=binder, subject_commit=p)
                    self.v.acquire(u)
                    self.v.release(v)
                    assert binder not in e
                    e[binder] = u
                    try:
                        return self.expr(f, child, e, act, depths, whole, True)
                    finally:
                        self.v.release(e.pop(binder))
            self.structure("analysis-select", f, o, act, visit, arm="else", subject_commit=p)
            self.v.release(v)
            assert spec[4] is not None
            return self.expr(f, spec[4], e, act, depths, whole, True)

        children = spec[1] if k == "tuple" else [spec[3]] if k == "case" else spec[1:] if k == "get" else spec[2]
        obtained = []
        owned = True
        try:
            for child in children:
                obtained.append(self.expr(f, child, e, act, depths, False))
            values, witnesses = tuple(x[0] for x in obtained), [x[1] for x in obtained]
            a = [self.v.contrib[v] for v in values]
            if k == "tuple":
                n = len(values) + 1
                return self.stage(f, o, act, D, k, sum(a)+n, n, key=(1, values),
                                  operands=values, evidence={"operands": witnesses})
            if k == "case":
                return self.stage(f, o, act, D, k, a[0]+2, 2, key=(2, spec[1], spec[2], values[0]),
                                  operands=values, evidence={"operand": witnesses[0]})
            if k == "get":
                tup, nd = (self.v.nodes[v] for v in values)
                result = tup[1][nd[1]] if tup[0] == 1 and nd[0] == 0 and nd[1] < len(tup[1]) else self.v.none
                return self.stage(f, o, act, D, k, sum(a)+1, 0, result=result,
                                  operands=values, evidence={"operands": witnesses})
            if k == "prim":
                op = spec[1]
                assert op in ("add", "compare")
                x, y = (self.v.nodes[v] for v in values)
                ev = {"operands": witnesses}
                if x[0] or y[0]:
                    return self.stage(f, o, act, D, op, sum(a)+1, 0, operands=values, result=self.v.none,
                                      evidence=ev)
                pw = 4*bits(2*(sum(a)+2))
                if op == "add":
                    w = sum(a) + pw + 3*(max(a)+1)
                    return self.stage(f, o, act, D, op, w, None, summands=(x[1],y[1]), evidence=ev, operands=values)
                ordinal = 0 if x[1] < y[1] else (1 if x[1] == y[1] else 2)
                w = sum(a) + 4 + pw + (2*a[0] if a[0] == a[1] else 0)
                return self.stage(f, o, act, D, op, w, 2, key=(2,"order",ordinal,self.v.empty),
                                  evidence=ev, operands=values)
            if k != "call":
                raise ValueError("not a priced node of the three subjects")
            assert len(set(witnesses)) == len(witnesses)
            for w in witnesses:
                assert w is not None and 0 < w <= self.ordinal and not self.used[w]
                self.used[w] = 1
                self.used_count += 1
            target = spec[1]
            self_reuse = target == f and whole
            _, paid = self.stage(f, o, act, D, k, 1, 0, operands=values,
                                 evidence={"target": target, "witnesses": witnesses, "direct_tail_self": self_reuse})
            self.activations += 1
            act1 = self.activations
            jump_depths = (D + (not self_reuse), depths[1] + (not (self_reuse and not branch)), depths[2]+1)
            for i, d in enumerate(jump_depths):
                if d > self.depth_max[i]:
                    self.depth_max[i] = d
                    self.depth_witness[i] = dict(site=[f,o], target=target, activation=act1, paid=paid)
                if d > 64 and self.counterfactual_cap_64[i] is None:
                    self.counterfactual_cap_64[i] = dict(site=[f,o], target=target, attempted=d, paid=paid)
            if jump_depths[0] > LIMITS["open_frames"]:
                raise Capped("logical-open-frame ceiling")
            classification = ("self-tail-through-branch" if branch else "self-tail-no-branch") if self_reuse else (
                "direct-self-not-whole-result" if target == f else "other-target")
            self.tail_hits[classification] += 1
            self.first_tails.setdefault(classification, dict(site=[f,o], target=target, paid=paid))
            owned = False
            if self_reuse:
                return Jump(values, act1, jump_depths)
            v = self.invoke(target, values, act1, jump_depths)
            return v, paid  # forward the original call Commit, not callee's last read
        finally:
            if owned:
                for v, _ in reversed(obtained):
                    self.v.release(v)

    def invoke(self, f, args, act, depths):
        # Fully reusable direct self transfers are iterated. Counterfactual
        # depths use the same call path but do not alter evaluation.
        definition = self.defs[f]
        names = [f+"."+p for p in definition["parameters"]]
        while True:
            env = dict(zip(names, args, strict=True))
            try:
                p = self.expr(f, definition["root"], env, act, depths)
            finally:
                for v in reversed(args):
                    self.v.release(v)
            if not isinstance(p, Jump):
                return p[0]
            args, act, depths = p.args, p.act, p.depths

    def projection(self, observer, status):
        core = {"later_readable_state": {}, "public_actions": []}
        if status == "returned":
            core["result"] = self.result
        else:
            core["stop"] = {"axis": self.first_stop["axis"]}
        if observer == "linked-exact":
            core.update(selected_debit=self.sample["selected_debit"],
                        available=[self.sample["available"][k] for k in ("W", "C")])
        return {"batch": self.doc["batch"], "start": self.doc["start"], "kind": "public-projection",
                "observer": observer, "projection": core}

    def run(self):
        entry = self.doc["program"]["entry"]
        h = self.doc["offered"][0]
        v = self.v.labels[self.doc["admissions"][h]]
        status = "returned"
        cap = None
        try:
            self.stage(entry, "<top-entry>", 1, 1, "entry", 1, 0, operands=(v,))
            self.v.acquire(v)
            n = self.invoke(entry, (v,), 1, (1,1,1))
            desc = self.v.nodes[n]
            assert desc[0] == 0
            self.result = desc[1]
            self.v.j = self.stream.lines+1
            self.v.touch(n)
            self.v.release(n)   # terminal receiver has the value (not a native serialization)
        except Stop:
            status = "allowance-stop"
        except Capped as e:
            status, cap = "CAPPED", str(e)
        if status == "CAPPED":
            return {"status": status, "cap": cap, "t": self.t, "grant_mode": self.mode,
                    "author_private_prefix": self.stream.private(), "complete": False,
                    "observer": None, "physical_delivery_checked": False}
        assert sum(self.paid.values()) == self.ordinal
        used = {"W": self.grant[0]-self.W, "C": self.grant[1]-self.C}
        assert all(sum(q for (k,i),q in self.charges.items() if i == j) == used[axis]
                   for j,axis in enumerate(("W","C")))
        assert self.used_count <= self.ordinal
        if self.sample is None and status != "CAPPED":
            self.sample = {"selected_debit": [0,0], "available": {"W": self.W, "C": self.C},
                           "basis":"admitted-end-no-selected-commit"}
        same_n = self.mode == "exact" and self.stream.lines == EXACT[self.t]["records"]
        if self.mode == "exact" and status == "returned":
            assert same_n and self.ordinal == EXACT[self.t]["paid"] and self.result == EXACT[self.t]["answer"]
            assert self.depth_max[0] == EXACT[self.t]["depth"]
            assert self.W == self.C == 0
        prefix = self.stream.private()
        frame = {
            "order": ["selected-branch-and-let-tail", "let-only-tail", "no-tail-reuse"],
            "same_path_max_depth": self.depth_max, "peak_sites": self.depth_witness,
            "first_over_64_after_paid_call": self.counterfactual_cap_64,
            "call_kinds": self.tail_hits, "first_examples": self.first_tails,
            "activations": self.activations
        }
        final = {"paid": self.ordinal, "available": [self.W,self.C]}
        return {
            "status": status, "cap": cap, "t": self.t, "grant_mode": self.mode, "debit": used,
            "result": self.result, "available": {"W":self.W,"C":self.C}, "paid_steps": self.ordinal,
            "dispatches": self.dispatches, "first_stop": self.first_stop, "frames": frame,
            "paid_by_kind": self.paid, "selected_sample": self.sample, "call_witness_assignments": self.used_count,
            "values": self.v.tally(self.stream.lines + (status != "CAPPED")),
            "author_private_prefix": prefix,
            "observer": {ob: self.stream.as_with_terminal(self.projection(ob,status) if status != "CAPPED" else None,
                       final, same_n) for ob in ("ordinary","linked-exact")}
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("t", type=int, choices=INPUTS)
    p.add_argument("mode", choices=("exact","W-short","C-short"))
    a = p.parse_args()
    base = a.inputs / OLD_PACKET
    raw = load_file(base / INPUTS[a.t])
    binding = hashlib.sha256((base/"PROFILE.md").read_bytes()).hexdigest()
    assert raw["context"]["descriptors"]["hash"] == binding
    assert tuple(raw["grant"][k] for k in ("W","C")) == EXACT[a.t]["allowance"]
    doc = {**raw, "grant": raw["grant"].copy()}
    if a.mode != "exact":
        doc["grant"][a.mode[0]] -= 1
    if a.t == 8 and a.mode != "exact":
        supplied_short = load_file(base / "preferred" / f"H8-{a.mode}.json")
        # The supplied offer assigns a different start label to its control.
        # Compare document semantics before adopting that sealed label.
        assert {k:v for k,v in supplied_short.items() if k != "start"} == {k:v for k,v in doc.items() if k != "start"}
        doc = supplied_short
    sys.setrecursionlimit(10000)
    since = time.monotonic()
    result = Meter(doc, a.t, a.mode).run()
    result.update(input_subject=INPUTS[a.t], start=doc["start"], logical_caps=LIMITS,
                  elapsed_ms=int((time.monotonic()-since)*1000))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
