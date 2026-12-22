"""Eight E3-shaped store controls and a finite, no-table full-content oracle.

This code is for the finite entry/read/tuple/case/let/length fragment used here.
It does not run the compiler or predict an unbound physical wire/account. Use
--check after verifying FREEZE.sha256; --growth merely prints a new offer.
"""
import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_SITES = 520
MAX_DEPTH = 30
MAX_VALUES = 180
BUILTINS = {"option": 2, "order": 3, "truth": 2}


def writebytes(obj, canonical=False):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=canonical,
                       separators=(",", ":")) + "\n").encode("utf-8")


def container_depth(obj):
    if isinstance(obj, dict):
        return 1 + max(map(container_depth, obj.values()), default=0)
    if isinstance(obj, list):
        return 1 + max(map(container_depth, obj), default=0)
    return 0


def L(key):
    return ("literal", key)


def R(alias):
    return ("local", alias)


def T(*children):
    return ("tuple", children)


def C(choice, alt, child):
    return ("case", choice, alt, child)


def B(alias, first, rest):
    return ("let", alias, first, rest)


def N(child):
    return ("length", child)


def Mark(label, expression):
    return ("marker", label, expression)


def layout(expr):
    sites, named = {}, {}
    def walk(x, env, depth):
        assert len(sites) < MAX_SITES and depth < MAX_DEPTH
        if x[0] == "marker":
            assert x[1] not in named
            s = walk(x[2], env, depth)
            named[x[1]] = s
            return s
        s = f"n{len(sites)}"
        sites[s] = None
        k = x[0]
        if k == "let":
            assert x[1] not in env
            sites[s] = ["let", walk(x[2], env, depth + 1),
                        walk(x[3], {**env, x[1]: "d." + s}, depth + 1)]
        elif k == "local":
            sites[s] = [k, env[x[1]]]
        elif k == "literal":
            sites[s] = [k, x[1]]
        elif k == "tuple":
            sites[s] = [k, [walk(y, env, depth + 1) for y in x[1]]]
        elif k == "case":
            sites[s] = [k, x[1], x[2], walk(x[3], env, depth + 1)]
        else:
            assert k == "length"
            sites[s] = [k, walk(x[1], env, depth + 1)]
        return s
    n = walk(expr, {"input": "d.p"}, 1)
    return {"entry": "d", "definitions": {"d": {"parameters": ["p"],
            "root": n, "sites": sites}}}, named


def make(start, pool, expr, *, offered, selected, builtin=(), decl=(), stop=None):
    prog, names = layout(expr)
    context = {"admission": "A0", "admission_map": "M0", "build": "B0",
               "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3a-pair"},
               "export": "b", "program": "P-" + start, "scope": "serial-root",
               "schedule": ("no-external-interruption" if stop is None else
                            {"selection": ["d", names[stop], 1], "after": "hold",
                             "cause": "0196-held-stop"})}
    doc = {"batch": "E3-0196", "start": start, "context": context, "pool": pool,
           "admissions": {"h": offered}, "offered": ["h"], "builtin_pool": list(builtin),
           "declarations": [list(j) for j in decl], "program": prog,
           "selection": ["d", names[selected], 1], "grant": {"W": 100000, "C": 100000}}
    # Measure this candidate once at generous bounds to put an exact grant into
    # its full document. The priced event recurrence does not read these bounds
    # except checks and the terminal scheduled hold; all chosen grants still fund.
    q = Oracle(doc).run()
    w, c = q["paid"]
    if stop is not None:
        hw, hc = q["stop"]["outstanding_at_stop"]
        w, c = w + hw, c + hc
    doc["grant"] = {"W": w, "C": c}
    return doc, names


def growth(n):
    """n ordered pairs from a short base alphabet, form each and relookup first."""
    assert 1 <= n <= 130
    base = next(b for b in range(1, 12 + 1) if b*b >= n)
    pool = {f"x{k}": k for k in range(base)}
    def create(k):
        return T(L(f"x{k//base}"), L(f"x{k%base}"))
    children = [Mark("first", create(0))] + [create(k) for k in range(1, n)]
    return make(f"grow-{n:03d}", pool, T(*children, Mark("repeat", create(0))),
                offered="x0", selected="repeat")


def deck():
    pool = {"z": 0, "one": 1}
    return [
        ("LIVE", *make("live-hit-then-miss", {"z": 0},
            B("left", Mark("first", T(L("z"))),
              B("right", Mark("repeat", T(L("z"))), T(R("left"), R("right")))),
                    offered="z", selected="repeat")),
        ("TUPKEY", *make("tuple-key-positions", pool,
            T(Mark("first", T(L("z"), L("z"))), T(L("z"), L("one")),
              T(L("one"), L("z")), T(L("z")), T(L("z"), L("z"), L("z")),
              Mark("repeat", T(L("z"), L("z")))), offered="z", selected="repeat")),
        ("CASEKEY", *make("case-key-payload-tag", pool,
            T(Mark("first", C("a", 0, L("z"))), C("a", 1, L("z")),
              C("b", 0, L("z")), C("a", 0, L("one")),
              Mark("repeat", C("a", 0, L("z"))),
              C("option", 0, T()), C("option", 0, L("z")), T()),
                         offered="z", selected="repeat", decl=(("a", 2), ("b", 2)))),
        ("SEED", *make("seeded-zero-rooted-constants",
            {"z": 0, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"],
             "tz": ["tuple", ["z"]], "te": ["tuple", ["e"]]},
            T(Mark("zero", N(L("e"))), Mark("seed_t", T(L("z"))), T(),
              C("option", 0, T()), Mark("offroot", T(L("e")))),
            offered="z", selected="seed_t", builtin=("tz", "none"))),
        ("NAT", *make("unseeded-zero-natural-digits", {"one": ["natural", 1, "1"]},
            T(Mark("zero", N(T())), N(T(L("one"), L("one"))),
              N(T(L("one"), L("one"), L("one"))), Mark("repeat", N(T()))),
            offered="one", selected="repeat")),
        ("DEAD", *make("reform-after-lexical-discharge", {"z": 0},
            B("discard", B("gone", Mark("first", T(L("z"))), L("z")),
                         Mark("later", T(L("z")))),
            offered="z", selected="later")),
        ("GROW", *growth(65)),
        ("HOLDCUT", *make("hold-cut-before-fresh-stage", pool,
            B("keep", Mark("first", T(L("z"))), Mark("pause", T(L("one")))),
            offered="z", selected="pause", stop="pause")),
    ]


@dataclass(eq=False)
class Entry:
    content: tuple
    tag: tuple
    child: tuple
    indexed: bool = True


class HeldStop(Exception):
    pass


class Oracle:
    """Linear equality on exact recursive contents; no hash/bucket assumptions.

    active = explicitly chosen lexical and transient tickets. This is a
    logical live-value estimate, not a claim about compiler backing/allocator.
    """
    def __init__(self, doc, *, retain_released=True):
        self.doc = doc
        self.retain = retain_released
        self.catalogue = doc["pool"]
        self.counts = {**BUILTINS, **dict(doc["declarations"])}
        self.entries, self.refs, self.anchors = [], {}, []
        self.active, self.next_ticket, self.next_ordinal = {}, 0, 1
        self.events, self.structural, self.holder_changes, self.visits = [], [], [], Counter()
        self.paid = [0, 0]
        self.balance = [doc["grant"]["W"], doc["grant"]["C"]]
        self.sample = None
        self.stop = None
        self.peak_distinct = self.peak_holders = self.peak_name_holders = 0
        self.peak_slots = self.peak_depth = 0
        self.sites = doc["program"]["definitions"]["d"]["sites"]
        self.root = doc["program"]["definitions"]["d"]["root"]
        assert len(self.sites) < MAX_SITES and len(self.catalogue) <= 16
        canon = [self.resolve(k, ()) for k in self.catalogue]
        assert len(canon) == len(set(canon)), "pool must contain unique full content"
        self.zero_seeded = ("N", 0) in canon
        for k in self.catalogue:
            if self.resolve(k, ())[0] == "N":
                self.anchor(self.seed(k))
        roots = [doc["admissions"][key] for key in doc["offered"]]
        roots += [v[1] for v in self.sites.values() if v[0] == "literal"]
        roots += doc["builtin_pool"]
        for k in roots:
            self.anchor(self.seed(k))
        self.empty = self.lookup(("T", ()))
        if self.empty is None:
            self.empty = self.create(("T", ()), ("builtin", "empty-tuple"), ())
        self.none = self.lookup(("C", "option", 2, 0, self.empty.content))
        if self.none is None:
            self.none = self.create(("C", "option", 2, 0, self.empty.content),
                                    ("builtin", "none"), (self.empty,))
        self.anchor(self.empty)
        self.anchor(self.none)
        self.observe()
        self.seed_names = [list(e.tag) for e in self.entries]
        self.scope_check()

    def resolve(self, k, path):
        assert len(path) < MAX_DEPTH and k not in path
        x = self.catalogue[k]
        path = (*path, k)
        if type(x) is int:
            assert x >= 0
            return ("N", x)
        if x[0] == "natural":
            _, w, low = x
            assert len(low) == w and 0 < w <= 256 and set(low) <= set("01")
            assert w == 1 or low[-1] == "1"
            return ("N", int(low[::-1], 2))
        if x[0] == "tuple":
            return ("T", tuple(self.resolve(c, path) for c in x[1]))
        knd, name, count, j, p = x
        assert knd == "case" and self.counts[name] == count and 0 <= j < count
        return ("C", name, count, j, self.resolve(p, path))

    def lookup(self, val):
        return next((e for e in self.entries if e.indexed and e.content == val), None)

    def create(self, content, tag, children):
        assert len(self.entries) < MAX_VALUES and self.lookup(content) is None
        e = Entry(content, tag, children)
        self.entries.append(e)
        return e

    def seed(self, label):
        if label in self.refs:
            return self.refs[label]
        v = self.resolve(label, ())
        x = self.catalogue[label]
        if v[0] == "T":
            children = tuple(self.seed(c) for c in x[1])
        elif v[0] == "C":
            children = (self.seed(x[4]),)
        else:
            children = ()
        tag = (("canonical", "natural-zero") if v == ("N", 0) else
               ("catalogue-label", label))
        assert self.lookup(v) is None
        self.refs[label] = self.create(v, tag, children)
        return self.refs[label]

    def anchor(self, e):
        if e not in self.anchors:
            self.anchors.append(e)

    def observe(self, *, may_reclaim=False):
        """Count value headers once; count each live parent's slot positions."""
        seen = {}
        holders = Counter(e.tag for e in [*self.anchors, *self.active.values()])
        pending = [*self.anchors, *self.active.values()]
        while pending:
            e = pending.pop()
            if e.tag in seen:
                continue
            seen[e.tag] = e
            for c in e.child:
                holders[c.tag] += 1
                pending.append(c)
        self.peak_distinct = max(self.peak_distinct, len(seen))
        self.peak_holders = max(self.peak_holders, sum(holders.values()))
        self.peak_name_holders = max(self.peak_name_holders, max(holders.values(), default=0))
        self.peak_slots = max(self.peak_slots, sum(len(e.child) for e in seen.values()))
        if may_reclaim and not self.retain:
            for e in self.entries:
                if e.tag not in seen:
                    e.indexed = False
        return seen, holders

    def take(self, e):
        self.next_ticket += 1
        t = self.next_ticket
        self.active[t] = e
        self.observe()
        return t

    def release(self, t, reason, site):
        e = self.active.pop(t)
        old_live, _ = self.observe(may_reclaim=True)
        if reason in ("let-exit", "terminal-cleanup"):
            self.holder_changes.append({"site": "d." + site,
                "kind": reason, "name": list(e.tag), "still_live": e.tag in old_live,
                "still_indexed": e.indexed})
        return e

    def scope_check(self):
        checked, literals = set(), set()
        def walk(n, env, depth):
            assert depth <= MAX_DEPTH and n in self.sites and n not in checked
            checked.add(n)
            x = self.sites[n]
            k = x[0]
            if k == "literal":
                assert x[1] in self.catalogue
                literals.add(x[1])
            elif k == "local":
                assert x[1] in env
            elif k == "case":
                assert x[1] in self.counts and 0 <= x[2] < self.counts[x[1]]
                walk(x[3], env, depth+1)
            elif k == "let":
                walk(x[1], env, depth+1)
                walk(x[2], env | {"d."+n}, depth+1)
            elif k == "tuple":
                for c in x[1]:
                    walk(c, env, depth+1)
            else:
                assert k == "length"
                walk(x[1], env, depth+1)
        walk(self.root, {"d.p"}, 1)
        assert checked == set(self.sites)
        assert "entry" not in self.sites and "p" not in self.sites
        selected = self.doc["selection"]
        assert selected[0] == "d" and selected[2] == 1
        assert self.sites[selected[1]][0] != "let"

    @staticmethod
    def h(e):
        return max(1, e.content[1].bit_length()) if e.content[0] == "N" else 1

    def event(self, site, row, req, *, return_entry=None, formation=None, fields=()):
        """One priced reach. Explicit fields are a logical proof view, not wire."""
        self.visits[site] += 1
        visit = self.visits[site]
        before = self.balance.copy()
        assert all(a >= b for a, b in zip(before, req))
        fragments = ["Quote", "PairCheck" if req[1] else "WorkCheck", "FullHold"]
        r = {"site": "d." + site, "visit": visit, "activation": 1, "row": row,
             "prefix_before": len(self.events), "available_before": before,
             "request": list(req), "passed_checks": list(fragments[1:2]),
             "operand_names": [list(e.tag) for e in fields]}
        held = self.doc["context"]["schedule"]
        if isinstance(held, dict) and ["d", site, visit] == held["selection"]:
            assert held["after"] == "hold"
            live, _ = self.observe()
            self.stop = {"after":"hold","cause":held["cause"],"phase":"HostStop",
                 "site":"d."+site, "definition":"d", "occurrence":site, "visit":visit,
                 "committed_prefix":len(self.events), "committed_pair":self.paid.copy(),
                 "outstanding_at_stop":list(req), "scheduled_stage":"after_full_hold"}
            r.update(terminal={"stop":self.stop}, released_hold=[list(req)],
                committed_debit=[0, 0], outstanding_after=[0, 0], available_after=before,
                fragments=fragments + ["HostStop", "Release"], live_at_stop=len(live),
                no_stage_or_install=True)
            self.events.append(r)
            raise HeldStop
        if formation is not None:
            content, children = formation
            old = self.lookup(content)
            prior_live, _ = self.observe()
            hit = old is not None
            if old is not None:
                return_entry = old
            else:
                return_entry = self.create(content, ("formed", self.next_ordinal), children)
                self.next_ordinal += 1
            r.update(interned=hit,
                hit_had_live_value=(return_entry.tag in prior_live if hit else None),
                construction_slots=len(children), staged_new_logical_name=not hit,
                content=show(content))
            if content[0] == "C":
                r["resolved_choice"] = [content[1], content[2]]
                r["ordinal"] = content[3]
        assert return_entry is not None
        self.balance = [a-b for a,b in zip(before,req)]
        self.paid = [a+b for a,b in zip(self.paid,req)]
        r.update(terminal="commit", paid_ordinal=len(self.events)+1, committed_debit=list(req),
                 outstanding_after=[0,0], result_name=list(return_entry.tag),
                 available_after=self.balance.copy(), fragments=fragments+["Stage","Commit"])
        self.events.append(r)
        if ["d",site,visit] == self.doc["selection"]:
            self.sample = {"selected_debit":list(req), "available":self.balance.copy()}
        return self.take(return_entry)

    def eval(self, n, env, depth):
        assert depth <= MAX_DEPTH
        self.peak_depth = max(self.peak_depth, depth)
        x = self.sites[n]
        if x[0] == "literal":
            return self.event(n, "literal.read", (1,0), return_entry=self.refs[x[1]])
        if x[0] == "local":
            t, bound_prefix = env[x[1]]
            t = self.event(n, "local.read", (1,0), return_entry=self.active[t])
            self.events[-1]["lexical_input"] = [x[1], bound_prefix]
            return t
        if x[0] == "let":
            init = self.eval(x[1], env, depth+1)
            before = len(self.events)
            self.structural.append({"site": "d."+n, "phase":"let-extension",
                "activation":1, "bound_at_prefix":before,
                "reference":list(self.active[init].tag)})
            result = self.eval(x[2], {**env,"d."+n:(init,before)}, depth+1)
            self.release(init, "let-exit", n)
            return result
        children = x[1] if x[0] == "tuple" else [x[-1]]
        got = [self.eval(s, env, depth+1) for s in children]
        fields = tuple(self.active[j] for j in got)
        if x[0] == "tuple":
            shape = ("T", tuple(v.content for v in fields))
            cont, j = sum(map(self.h, fields)), len(fields)
            res = self.event(n,"tuple.form",(cont+j+1,j+1),formation=(shape,fields),fields=fields)
        elif x[0] == "case":
            v = fields[0]
            shape = ("C", x[1], self.counts[x[1]], x[2], v.content)
            res = self.event(n,"case.form",(self.h(v)+2,2),formation=(shape,fields),fields=fields)
        else:
            assert x[0] == "length" and fields[0].content[0]=="T"
            j = len(fields[0].content[1])
            k = max(1,j.bit_length())
            res = self.event(n,"length.tuple",(1+k,k),formation=(("N",j),()),fields=fields)
        for t in reversed(got):
            self.release(t,"operand-reverse",n)
        return res

    def run(self):
        e = self.refs[self.doc["admissions"][self.doc["offered"][0]]]
        t = self.event("entry","top.entry",(1,0),return_entry=e)
        try:
            res = self.eval(self.root, {"d.p":(t,1)}, 1)
        except HeldStop:
            outcome = {"stop":{"cause":self.stop["cause"]}}
            phase = "scheduled-hold"
        else:
            outcome = {"result_content":show(self.active[res].content)}
            phase = "return"
        for t in sorted(self.active, reverse=True):
            self.release(t,"terminal-cleanup",self.root)
        if self.sample is None:
            self.sample = {"selected_debit":[0,0],"available":self.balance.copy()}
        commits = sum(e["terminal"]=="commit" for e in self.events)
        formation = [e for e in self.events if "interned" in e]
        return {"start":self.doc["start"],"phase":phase,"paid":self.paid,
                "available_final":self.balance,"committed_steps":commits,
                "reached_priced_events":len(self.events),"peak_definition_frames":1,
                "peak_expression_depth":self.peak_depth,"peak_modeled_distinct_live":self.peak_distinct,
                "peak_modeled_holders":self.peak_holders,
                "peak_modeled_holders_one_name":self.peak_name_holders,
                "peak_modeled_live_slot_positions":self.peak_slots,
                "seeded_names":self.seed_names,"canonical_zero_seed":self.zero_seeded,
                "logical_misses":sum(not e["interned"] for e in formation),
                "logical_hits":sum(e["interned"] for e in formation),
                "ordinary_projection_model":{**outcome,"public_actions":[],"later_readable_state":{}},
                "linked_exact_sample":self.sample,"stop":self.stop,
                "price_records":self.events,"structural_records":self.structural,
                "model_lifetime_notes":self.holder_changes}


def show(x):
    if x[0]=="N":
        return x[1]
    if x[0]=="T":
        return {"tuple":[show(y) for y in x[1]]}
    return {"choice":x[1],"count":x[2],"ordinal":x[3],"payload":show(x[4])}


def products():
    deck_rows, products0 = [], {}
    for key, doc, sites in deck():
        r = Oracle(doc).run()
        assert r["phase"] in ("return","scheduled-hold")
        assert r["available_final"] == ([0,0] if key!="HOLDCUT" else [3,2])
        assert r["peak_definition_frames"] == 1
        stem = key+"-"+doc["start"]
        offer_bytes = writebytes(doc)
        assert 0 < len(offer_bytes) <= 8_000_000
        assert offer_bytes[-1:] == b"\n" and offer_bytes.count(b"\n") == 1
        assert b"\\" not in offer_bytes
        assert container_depth(doc) <= 64
        products0[f"programs/{stem}.json"] = offer_bytes
        products0[f"logical-records/{stem}.json"] = writebytes(r, canonical=True)
        deck_rows.append({"offer":key,"document":f"programs/{stem}.json",
             "logical_records":f"logical-records/{stem}.json", "marked_sites":sites,
             **{k:r[k] for k in ("paid","available_final","committed_steps","phase",
                "peak_definition_frames","peak_expression_depth","peak_modeled_distinct_live",
                "peak_modeled_holders","peak_modeled_holders_one_name","peak_modeled_live_slot_positions",
                "logical_misses","logical_hits","reached_priced_events","canonical_zero_seed")}})
        if key == "DEAD":
            alt = Oracle(doc, retain_released=False).run()
            assert alt["paid"] == r["paid"] and alt["ordinary_projection_model"] == r["ordinary_projection_model"]
            assert r["logical_hits"] == 1 and alt["logical_hits"] == 0
            products0[f"logical-records/{stem}-conditional-forgetting.json"] = writebytes(alt, canonical=True)
    products0["METER-SUMMARY.json"] = writebytes(deck_rows, canonical=True)
    return products0,deck_rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    p.add_argument("--growth", type=int)
    args = p.parse_args()
    if args.growth is not None:
        assert not args.check
        document, _ = growth(args.growth)
        print(writebytes(document).decode(), end="")
        return
    data, summary = products()
    for name, bytes0 in data.items():
        place = HERE/name
        if args.check:
            assert bytes0 == place.read_bytes(), name
        else:
            place.parent.mkdir(exist_ok=True, parents=True)
            place.write_bytes(bytes0)
    for row in summary:
        data0 = data[row["document"]]
        print(row["offer"], "steps", row["committed_steps"], "pair", row["paid"],
              "miss/hit", [row["logical_misses"],row["logical_hits"]],
              "peak ids/holders", [row["peak_modeled_distinct_live"],row["peak_modeled_holders"]],
              "input-byte/open-container-depth", [len(data0),container_depth(json.loads(data0))])
    print(f"{'checked' if args.check else 'built'} exactly 8 offers and 9 logical record sets")


if __name__ == "__main__":
    main()
