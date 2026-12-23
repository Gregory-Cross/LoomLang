"""Matcher rows as bytes. Three independent sides:
  scan_row   ordered scan written from MATCH.md 11-13,36 and PROGRAM-INPUT.md 46-50,138; writes text directly, piece by piece
  Tree       a compiled decision tree over header tests (three orders of tests); its leaves hold per-rule templates, the row is
             built as a structure and serialized by a sorting writer
  reference  the reference evaluator built from reference/ocaml/src (ref_rows), whose b14 capture has the bound identity
A pattern is (tags, variable or None); a tag is (choice, number); all choices here have two alternatives.
A value is a pool label; pool[label] is an int, (), (None, label) for a one-field tuple, or (tag, label) for a case."""
import json, subprocess

DUMP = json.JSONEncoder(ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode


# ---------------------------------------------------------------- start document and the fields around the matcher's own part
def written(p):
    tags, x = p
    e = [] if x is None else [["var", x]]
    for c, j in reversed(tags):
        e = [["con", c, j, e]]
    return e[0]


def document(rules, args, pool, name="t"):
    k = len(args)
    ordered, todo = {}, list(args) + ["one"]
    def put(l):
        if l in ordered: return
        v = pool[l]
        if isinstance(v, tuple) and v: put(v[1])
        ordered[l] = v if isinstance(v, int) else ["tuple", list(v[1:])] if not v or v[0] is None else ["case", v[0][0], 2, v[0][1], v[1]]
    for l in todo: put(l)
    d0 = {"n1": ["let", "n2", "n0"], "n0": ["local", "d0.n1"], "n2": ["call", "d1", [f"a{i}" for i in range(k)]]}
    d0.update({f"a{i}": ["literal", l] for i, l in enumerate(args)})
    return {"batch": "T", "start": name,
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "b4-pair"},
                        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
            "admission_mode": "program-choice-roots", "rule_mode": "guard-free-first-match", "pool": ordered,
            "admissions": {"h0": "one"}, "offered": ["h0"], "grant": {"W": 40, "C": 0}, "declarations": [["A", 2], ["B", 2]],
            "program": {"entry": "d0", "definitions": {
                "d0": {"parameters": ["p0"], "root": "n1", "sites": d0},
                "d1": {"parameters": [f"q{i}" for i in range(k)],
                       "rules": [{"patterns": [written(p) for p in h], "body": f"b{i}"} for i, h in enumerate(rules)],
                       "sites": {f"b{i}": ["literal", "one"] for i in range(len(rules))}}}},
            "selection": ["d0", "n0", 1]}


def frame(doc):
    """Everything in the row that matching does not decide, from the pages' accounting: entry is Commit 1, the literals 2..k+1, the call k+2."""
    k = len(doc["program"]["definitions"]["d0"]["sites"]["n2"][2])
    rules = doc["program"]["definitions"]["d1"]["rules"]
    allvar = any(all(p[0] == "var" for p in r["patterns"]) for r in rules)
    sites = doc["program"]["definitions"]["d0"]["sites"]
    paid = [{"activation": 1, "commit_ordinal": i + 2, "definition": "d0", "occurrence": f"a{i}", "site": f"d0.a{i}", "visit": 1} for i in range(k)]
    ctx = dict(doc["context"], choices={"A": 2, "B": 2, "option": 2, "order": 3, "truth": 2}, offered=["h0"], selection=["d0", "n0", 1],
               meaning_manifest={"head_coverage": {"d1": "all-variable-head" if allvar else "coverage-unestablished"},
                                 "possible_effects": [] if allvar else ["unmatched-call"]})
    head = {"activation": 1, "available": [doc["grant"]["W"] - k - 2, 0], "batch": "T", "call_commit_ordinal": k + 2, "callee_activation": 2,
            "committed_prefix": k + 2, "definition": "d0"}
    ready = {"ready_arguments": [{"paid_event": paid[i], "position": i + 1, "reference": sites[f"a{i}"][1]} for i in range(k)]}
    tail = {"site": "d0.n2", "start": doc["start"], "start_context": ctx, "target": "d1", "transition": "rule-selection", "visit": 1}
    return k, [DUMP(p) for p in paid], head, ready, tail


# ---------------------------------------------------------------- side 1: the ordered scan, text written directly
def header_text(v):
    if isinstance(v, int): return '{"kind":"natural"}'
    if v == () or v[0] is None: return '{"arity":%d,"kind":"tuple"}' % (1 if v else 0)
    return '{"alternative":%d,"choice":"%s","count":2,"kind":"case"}' % (v[0][1], v[0][0])


def scan_part(rules, args, pool, paid):
    """The bytes from "rejected" to "selection", and the number of rules tried, reads and matches."""
    k, rejected, reads = len(args), [], 0
    for i, h in enumerate(rules):
        acc, bnd, bad = [], [], None
        for pos in range(k):
            tags, x = h[pos]
            at, d = args[pos], 0
            for c, j in tags:
                v = pool[at]
                acc.append('{"access":"pattern-header","header":%s,"parameter_position":%d,"payload_depth":%d,"phase":"RuleSelection","reference":"%s"}'
                           % (header_text(v), pos + 1, d, at))
                if isinstance(v, int) or v == () or v[0] is None:
                    bad = '{"payload_depth":%d,"reason":"non-case"}' % d
                    break
                if v[0] != (c, j):
                    bad = '{"expected":["%s",2,%d],"observed":["%s",2,%d],"payload_depth":%d,"reason":"different-tag"}' % (c, j, *v[0], d)
                    break
                acc.append('{"access":"pattern-payload-reference","obtained_reference":"%s","parameter_position":%d,"payload_depth":%d,"phase":"RuleSelection","reference":"%s"}'
                           % (v[1], pos + 1, d, at))
                at, d = v[1], d + 1
            if bad is None and x is None:
                acc.append('{"access":"empty-payload-header","header":%s,"parameter_position":%d,"payload_depth":%d,"phase":"RuleSelection","reference":"%s"}'
                           % (header_text(pool[at]), pos + 1, d, at))
                if pool[at] != ():
                    bad = '{"payload_depth":%d,"reason":"non-empty-payload"}' % d
            if bad is not None:
                break
            if x is not None:
                bnd.append('{"activation":2,"argument_paid_event":%s,"argument_reference":"%s","binder":"d1.r%d.%s","bound_at_prefix":%d,"parameter_position":%d,"payload_depth":%d,"reference":"%s","rule":%d}'
                           % (paid[pos], args[pos], i, x, k + 2, pos + 1, d, at, i))
        reads += len(acc)
        if bad is None:
            return ('"rejected":[%s],"selected":{"accesses":[%s],"body":{"definition":"d1","occurrence":"b%d","site":"d1.b%d"},"rule":%d,"substitution":[%s]},"selection":"matched"'
                    % (",".join(rejected), ",".join(acc), i, i, i, ",".join(bnd))), "", reads
        rejected.append('{"accesses":[%s],"discarded_bindings":[%s],"failing_position":%d,"failure":%s,"rule":%d}'
                        % (",".join(acc), ",".join(bnd), pos + 1, bad, i))
    fail = '"failure":{"argument_references":[%s],"definition":"d1","held":[]},' % ",".join('"%s"' % a for a in args)
    return '"rejected":[%s],"selection":"unmatched"' % ",".join(rejected), fail, reads


def scan_row(rules, args, pool, doc, observer="ordinary"):
    k, paid, head, ready, tail = frame(doc)
    part, fail, reads = scan_part(rules, args, pool, paid)
    h = DUMP(head)[1:-1]
    return ("{" + h + "," + fail + '"kind":"private-structure","observer":"' + observer + '","occurrence":"n2","phase":"RuleSelection",'
            + DUMP(ready)[1:-1] + "," + part + "," + DUMP(tail)[1:-1] + "}\n").encode(), reads


# diagnostic only: does this head match?
def fits(h, args, pool):
    for (tags, x), l in zip(h, args):
        for t in tags:
            v = pool[l]
            if isinstance(v, int) or v == () or v[0] != t: return False
            l = v[1]
        if x is None and pool[l] != (): return False
    return True


# ---------------------------------------------------------------- side 2: the compiled decision tree
class Tree:
    """order: 'needed'  test the place that the first undecided rule needs next (reads only what the record must name)
              'popular' test the open place used by most rules first; then what is still needed
              'winner'  as 'needed' backwards through the positions, and stop once the winner is certain (evidence is NOT complete)
    plant: a fault to build in (see check_bytes.py)."""

    def __init__(self, rules, order="needed", plant="", numbers=None):
        self.numbers = numbers or list(range(len(rules)))
        self.rules, self.order, self.plant, self.k = rules, order, plant, len(rules[0])
        self.root, self.nodes = None, 0
        self.uses = {}
        for h in rules:
            for p, (tags, x) in enumerate(h):
                for d in range(len(tags) + (x is None)):
                    self.uses[p, d] = self.uses.get((p, d), 0) + 1

    # facts: dict place -> class; class is a tag, "empty", or "?" for all other headers
    def verdict(self, h, facts, backwards=False):
        """True, False (surely fails), or the first place still unknown."""
        ask = None
        places = range(self.k - 1, -1, -1) if backwards else range(self.k)
        for p in places:
            tags, x = h[p]
            for d in range(len(tags) + (x is None)):
                want = tags[d] if d < len(tags) else "empty"
                got = facts.get((p, d))
                if got is None:
                    if ask is None: ask = (p, d)
                    if not backwards: return ask
                    break
                if got != want: return False
        return True if ask is None else ask

    def next(self, facts):
        if self.order == "popular":
            open_ = [q for q in self.uses if q not in facts and (q[1] == 0 or isinstance(facts.get((q[0], q[1] - 1)), tuple))]
            for h in self.rules:
                v = self.verdict(h, facts)
                if v is True: return None
                if v is not False:
                    return max(open_, key=lambda q: (self.uses[q], q))
            return None
        for h in self.rules:
            v = self.verdict(h, facts, self.order == "winner")
            if v is True: return None
            if v is not False: return v
        return None

    def build(self, facts):
        self.nodes += 1
        place = self.next(facts)
        if place is not None:
            return ["test", place, facts, {}]
        return ["leaf", self.leaf(facts)]

    def leaf(self, facts):
        out = []
        for i, h in zip(self.numbers, self.rules):
            acc, bnd, bad = [], [], None
            for p in range(self.k):
                tags, x = h[p]
                for d in range(len(tags) + (x is None)):
                    want = tags[d] if d < len(tags) else "empty"
                    got = facts.get((p, d))
                    acc.append((p, d, want == "empty", got == want and want != "empty"))
                    if got != want:
                        bad = (p, d, want, got)
                        break
                if bad: break
                if x is not None: bnd.append((p, len(tags), x))
            out.append((i, acc, bnd, bad))
            if bad is None: break
        return out

    def run(self, args, pool):
        """Walk the tree. Returns the leaf, the learned references and headers, and the header reads made."""
        if self.root is None: self.root = self.build({})
        node, ref, seen, order = self.root, {(p, 0): a for p, a in enumerate(args)}, {}, []
        while node[0] == "test":
            (p, d), facts, kids = node[1], node[2], node[3]
            v = pool[ref[p, d]]
            seen[p, d] = v
            order.append((p, d))
            if isinstance(v, int) or (v and v[0] is None): cls = "?"
            elif v == (): cls = "empty"
            else:
                cls = v[0]
                ref[p, d + 1] = v[1]
            if cls != "?" and not any((len(t) > d and t[d] == cls) or (len(t) == d and x is None and cls == "empty")
                                      for t, x in (h[p] for h in self.rules)):
                cls = "?"
            if cls not in kids: kids[cls] = self.build({**facts, (p, d): cls})
            node = kids[cls]
        return node[1], ref, seen, order

    def row(self, args, pool, doc, observer="ordinary"):
        if self.plant == "tie":            # among the heads that match, takes the most special one, not the first written
            good = [i for i, h in enumerate(self.rules) if fits(h, args, pool)]
            if len(good) > 1:
                best = max(good, key=lambda i: sum(len(t) for t, _ in self.rules[i]))
                keep = [i for i in range(len(self.rules)) if i == best or i not in good]
                return Tree([self.rules[i] for i in keep], self.order, "", keep).row(args, pool, doc, observer)
        leaf, ref, seen, order = self.run(args, pool)
        k, paid, head, ready, tail = frame(doc)
        paid = ready["ready_arguments"]
        def hd(v):
            return ({"kind": "natural"} if isinstance(v, int) else {"kind": "tuple", "arity": len(v[1:])} if v == () or v[0] is None
                    else {"kind": "case", "choice": v[0][0], "count": 2, "alternative": v[0][1]})
        rej, sel, told = [], None, set()
        plant = self.plant
        for i, acc, bnd, bad in leaf:
            A = []
            if plant == "shared" and bad:       # blames the place whose fact killed the head first in the TREE's order
                for q in order:
                    p, d = q
                    tags, x = self.rules[i][p]
                    if d < len(tags) + (x is None):
                        want = tags[d] if d < len(tags) else "empty"
                        v = seen[q]
                        if (v if v == () or isinstance(v, int) else v[0]) != (() if want == "empty" else want):
                            bad = (p, d, want, None); break
            for p, d, empty, went in (acc if plant != "order" else sorted(acc, key=lambda a: order.index(a[:2]))):
                r = {"phase": "RuleSelection", "parameter_position": p + 1, "payload_depth": d, "reference": ref[p, d]}
                if plant != "physical" or (p, d) not in told:
                    A.append(dict(r, access="empty-payload-header" if empty else "pattern-header", header=hd(seen[p, d])))
                    if went: A.append(dict(r, access="pattern-payload-reference", obtained_reference=ref[p, d + 1]))
                told.add((p, d))
            B = [{"rule": i, "activation": 2, "argument_paid_event": paid[p]["paid_event"], "argument_reference": args[p], "binder": f"d1.r{i}.{x}",
                  "bound_at_prefix": k + 2, "parameter_position": p + 1, "payload_depth": d, "reference": ref[p, d]} for p, d, x in bnd]
            if bad is None:
                sel = {"rule": i, "accesses": A, "substitution": B, "body": {"definition": "d1", "occurrence": f"b{i}", "site": f"d1.b{i}"}}
                break
            p, d, want, _ = bad
            v = seen[p, d]
            if want == "empty": f = {"payload_depth": d, "reason": "non-empty-payload"}
            elif isinstance(v, int) or v == () or v[0] is None: f = {"payload_depth": d, "reason": "non-case"}
            else: f = {"payload_depth": d, "reason": "different-tag", "expected": [want[0], 2, want[1]], "observed": [v[0][0], 2, v[0][1]]}
            if plant == "truth" and want != "empty":   # the leaf knows only that the test was false, and fills in one usual cause
                f = {"payload_depth": d, "reason": "different-tag", "expected": [want[0], 2, want[1]], "observed": [want[0], 2, 1 - want[1]]}
            rej.append({"rule": i, "accesses": A, "failing_position": p + 1, "failure": f, "discarded_bindings": [] if plant == "discarded" else B})
        row = dict(head, kind="private-structure", observer=observer, occurrence="n2", phase="RuleSelection", rejected=rej, **ready, **tail)
        if sel is None:
            row.update(selection="unmatched", failure={"argument_references": list(args), "definition": "d1", "held": []})
        else:
            row.update(selection="matched", selected=sel)
        return (DUMP(row) + "\n").encode(), len(order)


# ---------------------------------------------------------------- side 3: the reference evaluator
def ref_row(binary, doc, observer="ordinary"):
    h = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode().hex()
    r = subprocess.run([binary, "T/" + doc["start"], observer, "program", h], capture_output=True)
    lines = [l + b"\n" for l in r.stdout.split(b"\n") if b'"transition":"rule-selection"' in l]
    if r.returncode or len(lines) != 1:
        raise RuntimeError((r.returncode, r.stderr[:300], r.stdout[:300], len(lines)))
    return lines[0]
