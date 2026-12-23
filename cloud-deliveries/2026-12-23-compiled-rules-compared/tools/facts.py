"""What really happened in a run, read from the evaluator's records alone."""
import json
from collections import Counter


def tails(program):
    """The self-calls in last position: root or rule body, through let bodies and the paths of an analysis (EDITION.md E3-c)."""
    out = set()
    for name, d in program["definitions"].items():
        waiting = [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
        while waiting:
            s = waiting.pop(); x = d["sites"][s]
            if x[0] == "let":
                waiting.append(x[2])
            elif x[0] == "case_of":
                waiting += [b for _, b in x[3]] + ([x[4]] if x[4] is not None else [])
            elif x[0] == "call" and x[1] == name:
                out.add((name, s))
    return out


def key(ref):
    return json.dumps(ref)


class Heap:
    """The values behind the references: the document's pool, and what the records say was formed. The matcher here is our own."""

    def __init__(self, d):
        self.at, self.d = {}, d
        for label, v in d["pool"].items():
            self.at[key(label)] = ("n", v) if type(v) is int else ("t", len(v[1])) if v[0] == "tuple" else ("c", v[1], v[3], key(v[4]))
        self.at[key(["builtin", "empty-tuple"])] = ("t", 0)
        self.at[key(["builtin", "none"])] = ("c", "option", 0, key(["builtin", "empty-tuple"]))
        self.at[key(["canonical", "natural-zero"])] = ("n", 0)

    def learn(self, p):
        if "header" in p:
            h = p["header"]
            self.at[key(p["reference"])] = ("t", h["arity"]) if h["kind"] == "tuple" else ("c", h["choice"], h["alternative"], key(p["slots"][0]))
        elif "reference" in p:
            self.at.setdefault(key(p["reference"]), ("n", p.get("natural", p.get("arity"))))

    def fits(self, pattern, ref):
        v = self.at[ref]
        if pattern[0] == "var":
            return True
        if v[0] != "c" or v[1:3] != (pattern[1], pattern[2]):
            return False
        return self.fits(pattern[3][0], v[3]) if pattern[3] else self.at[v[3]] == ("t", 0)

    def first(self, target, refs):
        """Every rule whose head fits, in written order."""
        return [k for k, r in enumerate(self.d["program"]["definitions"][target]["rules"]) if all(self.fits(p, x) for p, x in zip(r["patterns"], refs))]


def facts(d, text):
    """A Counter of happenings, the list of (target, rule chosen, heads tried), and the faults that our own matcher finds in the evaluator."""
    c, chosen, wrong, tail, heap = Counter(), [], [], tails(d["program"]), Heap(d)
    lines = [json.loads(x) for x in text.splitlines()]
    if len(lines) == 1 and lines[0]["kind"] == "pre-entry":
        return Counter({"report " + lines[0]["report"]["cause"]: 1}), [], []
    before, depth = {}, {1: 1}
    for x in lines:
        t = x.get("transition")
        jump = (x.get("definition"), x.get("occurrence")) in tail
        if x["kind"] == "private-event":
            c["events"] += 1
            c["event " + x["event"]] += 1
            for f in x["fragments"]:
                if f["phase"] == "Commit":
                    p = f.get("publication") or {}
                    heap.learn(p)
                    c["number beyond 64 bits formed"] += (p.get("natural") or 0) >= 2**64
                    if x["event"] == "call":
                        depth[p["activation"]] = depth[x["activation"]] + (not jump)
                        c["jump, any body"] += jump
        elif x["kind"] == "public-projection":
            p = x["projection"]
            c["ends " + ("result" if "stop" not in p and "failure" not in p else "failure" if "failure" in p else "cut" if "axis" in p["stop"] else "interrupted")] += 1
        elif t == "rule-selection":
            c["search " + x["selection"]] += 1
            if x["selection"] != "matched":
                continue
            c["jump" if jump else "call to rules"] += 1
            me, callee, sel = x["activation"], x["callee_activation"], x["selected"]
            k, args = sel["rule"], x["ready_arguments"]
            refs = [key(a["reference"]) for a in args]
            c["wide argument"] += any(heap.at[r][0] == "n" and heap.at[r][1] >= 2**64 for r in refs)
            all_ = heap.first(x["target"], refs)
            if all_[:1] != [k] or [r["rule"] for r in x["rejected"]] != list(range(k)):
                wrong.append((x["call_commit_ordinal"], k, all_))
            rules = d["program"]["definitions"][x["target"]]["rules"]
            c["a later head fits too"] += len(all_) > 1
            c["a later head with a tag fits too"] += any(any(p[0] == "con" for p in rules[n]["patterns"]) for n in all_[1:])
            c["rules after a head of variables"] += any(all(p[0] == "var" for p in r["patterns"]) for r in rules[:-1])
            chosen.append((x["target"], k, len(x["rejected"]) + 1))
            c["heads tried"] += len(x["rejected"]) + 1
            c["twenty heads tried"] += len(x["rejected"]) >= 19
            if jump:
                last = before[me]
                c["jump to an earlier rule" if k < last else "jump to a later rule" if k > last else "jump to the same rule"] += 1
            before[callee] = k
            for r in x["rejected"]:
                f = r["failure"]
                c["reason " + f["reason"]] += 1
                c["failure at depth %d" % min(f["payload_depth"], 4)] += 1
                c["failure in argument %d" % min(r["failing_position"], 4)] += 1
                c["bindings given up"] += len(r["discarded_bindings"])
                if f["reason"] == "different-tag":
                    a, b = f["expected"], f["observed"]
                    c["same number, other choice"] += a[0] != b[0] and a[2] == b[2]
                    c["tag of a wide number"] += max(a[2], b[2]) >= 2**31
            sub = sel["substitution"]
            c["two variables of one value"] += len({key(b["argument_reference"]) for b in sub}) < len(sub)
            for b in sub:
                c["variable at depth %d" % min(b["payload_depth"], 4)] += 1
                c["variable of a bare none"] += "argument_origin" in b
                c["variable inside a bare none"] += "argument_origin" in b and b["payload_depth"] > 0
            c["bare none as argument"] += any("origin" in a for a in args)
        elif t:
            c[t] += 1
            if t == "analysis-select":
                c["selects " + x["selection"]["kind"]] += 1
    c["frames"] = max(depth.values())
    return Counter({k: v for k, v in c.items() if v}), chosen, wrong
