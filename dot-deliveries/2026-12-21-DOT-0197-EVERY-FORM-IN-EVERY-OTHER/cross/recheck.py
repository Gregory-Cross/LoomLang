"""Independent E3 logical re-derivation for the sealed, nonrecursive 5+5.

No native runner, wire-format claim, imported evaluator, or author expectations.
Other operations, admission, schedules and jump machinery are intentionally
outside this small desk rechecker; unknown input features raise an error.
"""
import copy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2] / "inputs/compiler/m2/editions/E3"


class Refusal(Exception):
    pass


def bits(x):
    return max(1, x.bit_length())


def contribution(x):
    return bits(x[1]) if x[0] == "N" else 1


def show(x):
    if x[0] == "N":
        return x[1]
    if x[0] == "T":
        return [show(y) for y in x[1]]
    return [x[1], x[3], show(x[4])]


def value(content, name, witness, origin):
    return {"content": content, "name": name, "witness": witness, "origin": origin}


def small(v):
    return {k: v[k] for k in ("name", "witness", "origin")}


class Run:
    def __init__(self, offer):
        self.offer = offer
        self.defs = offer["program"]["definitions"]
        self.start = offer["program"]["entry"]
        self.profile = offer["context"]["descriptors"]["profile"]
        assert offer["context"]["schedule"] == "no-external-interruption"
        self.selected = tuple(offer["selection"])
        self.initial = [offer["grant"]["W"], offer["grant"]["C"]]
        self.avail = self.initial[:]
        self.claimed = set()
        self.commits = []
        self.structural = []
        self.frames = []
        self.visits = {}
        self.activations = 1
        self.stopped = None
        self.names = {}
        self.catalogue = {}
        self.formed = 0
        self.choices = {"option": 2, "order": 3, "truth": 2}
        self.choices.update(offer["declarations"])

        for label, node in offer["pool"].items():
            if isinstance(node, int) or node[0] == "natural":
                self.seed(label)
        root = offer["admissions"][offer["offered"][0]]
        self.argument = self.seed(root)
        for label in offer["builtin_pool"]:
            self.seed(label)
        for definition in self.defs.values():
            for node in definition["sites"].values():
                if node[0] == "literal":
                    self.seed(node[1])
        self.empty = ("T", ())
        self.none = ("C", "option", 2, 0, self.empty)
        self.names.setdefault(self.empty, ["builtin", "empty-tuple"])
        self.names.setdefault(self.none, ["builtin", "none"])

    def seed(self, label):
        if label in self.catalogue:
            return self.catalogue[label]
        raw = self.offer["pool"][label]
        if isinstance(raw, int):
            node = ("N", raw)
        elif raw[0] == "natural":
            assert len(raw[2]) == raw[1]
            node = ("N", sum(int(d) << i for i, d in enumerate(raw[2])))
        elif raw[0] == "tuple":
            node = ("T", tuple(self.seed(x) for x in raw[1]))
        else:
            assert raw[0] == "case"
            node = ("C", *raw[1:4], self.seed(raw[4]))
        assert node not in self.names, ("duplicate catalogue content", label)
        self.names[node] = ["canonical", "natural-zero"] if node == ("N", 0) else label
        self.catalogue[label] = node
        return node

    def stamp(self, d, n):
        self.visits[d, n] = self.visits.get((d, n), 0) + 1
        return [d, n, self.visits[d, n]]

    def attempt(self, site, activation, row, work, result=None, construction=0,
                widths=None, compute=None, formed=False, assignment=None):
        assert len(self.commits) < 200
        prior = self.avail[:]
        record = {"site": site, "activation": activation, "row": row,
                  "before": prior, "committed_before": len(self.commits)}
        if assignment is not None:
            assert all(isinstance(i, int) and 1 <= i <= len(self.commits)
                       for i in assignment)
            assert len(set(assignment)) == len(assignment)
            assert set(assignment).isdisjoint(self.claimed)
            self.claimed.update(assignment)
            record["suppliers"] = assignment
        wshort = max(work - prior[0], 0)
        if compute is not None and not wshort:
            result = compute()
            construction = bits(result[1])
        if wshort and compute is not None:
            record.update(request_work=work, widths=sorted(set(widths)),
                          construction_deficits=sorted({max(c-prior[1], 0)
                                                        for c in widths}),
                          work_deficit=wshort, semantic_release=None,
                          semantic_work_hold=None, terminal="work")
        else:
            cshort = max(construction - prior[1], 0)
            record["request"] = [work, construction]
            if wshort or cshort:
                record.update(deficits=[wshort, cshort],
                              semantic_release=([work, 0] if compute else None),
                              semantic_work_hold=([work, 0] if compute else None),
                              terminal=("work" if wshort else "construction"))
        if "terminal" in record:
            record["pending"] = copy.deepcopy(self.frames)
            self.stopped = record
            raise Refusal(record["terminal"])

        self.avail = [prior[0] - work, prior[1] - construction]
        record.update(ordinal=len(self.commits)+1, after=self.avail[:], terminal="Commit")
        self.commits.append(record)
        if result is not None:
            if formed:
                hit = result in self.names
                if not hit:
                    self.formed += 1
                    self.names[result] = ["formed", self.formed]
                record["interned"] = hit
            record["result_name"] = self.names[result]
            return value(result, self.names[result], record["ordinal"], site)

    def evaluate(self, d, n, activation, env, depth=0):
        assert depth <= 64
        node = self.defs[d]["sites"][n]
        op = node[0]
        site = self.stamp(d, n)
        if op in ("literal", "local"):
            obj = self.catalogue[node[1]] if op == "literal" else env[node[1]]
            return self.attempt(site, activation, op+".read", 1, obj)

        if op == "let":
            init = self.evaluate(d, node[1], activation, env, depth)
            self.structural.append({"kind":"let-extended", "site":site,
                                    "activation":activation, "init":small(init)})
            return self.evaluate(d, node[2], activation,
                                 dict(env, **{d+"."+n:init["content"]}), depth)

        if op == "case_of":
            frame = {"outer":site, "role":"analysis subject", "completed":[]}
            self.structural.append({"kind":"subject-enter", "site":site, "activation":activation})
            self.frames.append(frame)
            subject = self.evaluate(d, node[1], activation, env, depth)
            self.frames.pop()
            obj = subject["content"]
            if obj[0] != "C" or obj[1] != node[2]:
                self.structural.append({"kind":"outside", "site":site, "activation":activation})
                return value(self.none, self.names[self.none], subject["witness"],
                             ["Q-CaseNone", site, activation])
            for pos, (alt, body) in enumerate(node[3]):
                if obj[3] == alt:
                    self.structural.append({"kind":"arm", "site":site, "activation":activation,
                                            "position":pos})
                    bindings = dict(env, **{d+"."+n+".b"+str(pos):obj[4]})
                    return self.evaluate(d, body, activation, bindings, depth)
            assert node[4] is not None
            self.structural.append({"kind":"else", "site":site, "activation":activation})
            return self.evaluate(d, node[4], activation, env, depth)

        if op in ("prim", "call", "tuple", "case"):
            children = node[-1] if op in ("prim", "call", "tuple") else node[-1:]
        else:
            raise AssertionError("outside selected frozen fragment: "+op)
        role = ("binary "+node[1] if op == "prim" else op)
        frame = {"outer":site, "role":role, "position":None, "completed":[]}
        self.frames.append(frame)
        args = []
        for pos, ch in enumerate(children):
            frame["position"] = pos + 1
            v = self.evaluate(d, ch, activation, env, depth)
            args.append(v)
            got = small(v)
            if op in ("tuple", "case"):
                got["contribution"] = contribution(v["content"])
            frame["completed"].append(got)
        frame["position"] = "ready"
        vals = [v["content"] for v in args]
        if op == "call":
            callee, definition = node[1], self.defs[node[1]]
            self.attempt(site, activation, "call.ordinary", 1,
                         assignment=[v["witness"] for v in args])
            ordinal = self.commits[-1]["ordinal"]
            self.activations += 1
            child_id = self.activations
            frame["position"] = "committed, waiting for body"
            if "root" in definition:
                body = definition["root"]
                bindings = {callee+"."+k:x for k,x in zip(definition["parameters"], vals)}
            else:
                bindings = None
                for ri, rule in enumerate(definition["rules"]):
                    substs = {}
                    if all(self.match(p, x, substs) for p, x in zip(rule["patterns"], vals)):
                        body, bindings = rule["body"], {f"{callee}.r{ri}.{k}":v
                                                       for k,v in substs.items()}
                        self.structural.append({"kind":"rule-selected", "site":site,
                                                "callee_activation":child_id, "rule":ri})
                        break
                assert bindings is not None, "unmatched outside selected fragment"
            returned = self.evaluate(callee, body, child_id, bindings, depth+1)
            res = value(returned["content"], returned["name"], ordinal, returned["origin"])
        elif op == "tuple":
            w = sum(map(contribution, vals)) + len(vals) + 1
            res = self.attempt(site, activation, "tuple.form", w, ("T", tuple(vals)),
                               construction=len(vals)+1, formed=True)
        elif op == "case":
            tag, alt = node[1:3]
            res = self.attempt(site, activation, "case.form", contribution(vals[0])+2,
                               ("C", tag, self.choices[tag], alt, vals[0]),
                               construction=2, formed=True)
        else:
            kind = node[1]
            assert all(x[0] == "N" for x in vals)
            lhs, rhs = vals[0][1], vals[1][1]
            a, b = bits(lhs), bits(rhs)
            m, scratch = max(a,b), 4 * bits(2*(a+b+2))
            if kind == "compare":
                work = a + b + 3 + scratch + 1 + (2*m if a == b else 0)
                tag = (lhs > rhs) - (lhs < rhs) + 1
                row = "compare."+("same-width" if a == b else "different-width")
                res = self.attempt(site, activation, row, work,
                                   ("C", "order", 3, tag, self.empty),
                                   construction=2, formed=True)
            else:
                if kind == "add":
                    work = a + b + (m+1) + scratch + 2*(m+1)
                    widths = [a+1] if a == b and a >= 2 else [m,m+1]
                    compute=lambda: ("N", lhs+rhs)
                else:
                    assert kind == "sub"
                    work = a + b + a + scratch + 2*(m+1)
                    widths = ([1] if a < b else range(1,max(1,a-1)+1) if a==b
                              else range(1,a+1) if a==b+1 else [a-1,a])
                    compute=lambda: ("N", max(lhs-rhs,0))
                res = self.attempt(site, activation, kind+".natural", work,
                                   widths=widths, compute=compute, formed=True)
        self.frames.pop()
        return res

    def match(self, pattern, v, out):
        if pattern[0] == "var":
            assert pattern[1] not in out
            out[pattern[1]] = v
            return True
        assert pattern[0] == "con"
        if v[0] != "C" or (v[1], v[3]) != (pattern[1], pattern[2]):
            return False
        return (v[4] == self.empty if not pattern[3]
                else self.match(pattern[3][0], v[4], out))

    def run(self):
        d = self.start
        self.attempt(self.stamp(d,"entry"), 1, "top.entry", 1)
        try:
            r = self.evaluate(d, self.defs[d]["root"], 1, {d+".p":self.argument})
            projection = {"result":show(r["content"]), "result_name":r["name"]}
        except Refusal as s:
            projection = {"stop":{"axis":s.args[0]}}
        sample = next((e for e in self.commits if tuple(e["site"]) == self.selected), None)
        projection["linked"] = ([sample["request"], sample["after"]] if sample
                                else [[0,0], self.avail[:]])
        return {"logical_projection":projection,
                "commit_count":len(self.commits),
                "settled_debit":[i-a for i,a in zip(self.initial,self.avail)],
                "commits":self.commits, "structural":self.structural,
                "stopped":self.stopped,
                "selected_expression_entered":self.visits.get(self.selected[:2],0)>=self.selected[2]}


five = (
    ("gaps/Gap01", [41,4], 4, 8, [[38,4],[0,0]]),
    ("mixed/MixA", [56,4], 6, ["order",0,[]], [[28,2],[0,0]]),
    ("mixed/MixB", [43,6], 8, 8, [[32,4],[0,0]]),
    ("mixed/BareArg", [4,0], 4, ["option",0,[]], [[1,0],[1,0]]),
    ("mixed/ZeroNew", [108,9], 13, [["order",1,[]],2], [[6,3],[0,0]]),
)
cuts = (
    ("X1","mixed/MixA",[26,1],3,[3,0],["d","n1",1],"work",[[0,0],[23,1]]),
    ("X2","mixed/MixB",[8,1],4,[4,0],["f","wrap",1],"work",[[0,0],[4,1]]),
    ("X3","mixed/ZeroNew",[102,5],11,[78,4],["d","n10",1],"construction",[[0,0],[24,1]]),
    ("X4","mixed/ZeroNew",[107,8],12,[102,6],["d","n4",1],"work",[[0,0],[5,2]]),
    ("X5","gaps/Gap10",[3,0],3,[3,0],["f","y",1],"work",[[1,0],[0,0]]),
)


def load(label):
    return json.loads((ROOT / (label+".json")).read_text(encoding="utf-8"))


def main():
    runs = {}
    for label, grant, count, result, linked in five:
        offer = load(label)
        assert [offer["grant"]["W"], offer["grant"]["C"]] == grant, label
        got = Run(offer).run()
        assert got["commit_count"] == count and got["settled_debit"] == grant, (label,got)
        assert got["logical_projection"]["result"] == result, (label,got)
        assert got["logical_projection"]["linked"] == linked, (label,got)
        runs[label] = got
    for code, label, grant, count, paid, site, axis, linked in cuts:
        offer = load(label)
        offer["grant"] = dict(zip(("W","C"),grant))
        got = Run(offer).run()
        assert got["commit_count"] == count and got["settled_debit"] == paid, (code,got)
        assert got["stopped"]["site"] == site and got["stopped"]["terminal"] == axis, (code,got)
        assert got["logical_projection"]["linked"] == linked, (code,got)
        runs[code] = got
    offer = load("mixed/MixB")
    offer["selection"] = ["d","n6",1]
    got = Run(offer).run()
    assert got["logical_projection"]["result"] == 8 and not got["selected_expression_entered"], got
    assert got["logical_projection"]["linked"] == [[0,0],[0,0]], got
    runs["MixB-written-unreached"] = got
    assert [e["site"] for e in runs["gaps/Gap01"]["commits"]][1:3] == [
        ["d","n1",1], ["d","n1",2]]
    assert runs["mixed/BareArg"]["commits"][2]["suppliers"] == [2]
    assert runs["mixed/ZeroNew"]["commits"][3]["result_name"] == ["formed",1]
    assert runs["mixed/ZeroNew"]["commits"][7]["result_name"] == ["formed",1]
    assert runs["mixed/ZeroNew"]["commits"][7]["interned"] is True
    assert runs["X1"]["stopped"]["construction_deficits"] == [0,1]
    assert runs["X2"]["stopped"]["deficits"] == [1,1]
    assert [f["role"] for f in runs["X2"]["stopped"]["pending"]] == [
        "analysis subject", "call", "case"]
    assert runs["X3"]["stopped"]["semantic_release"] == [24,0]
    assert runs["X3"]["stopped"]["pending"][0]["completed"][0]["contribution"] == 1
    assert len(runs["X4"]["stopped"]["pending"][0]["completed"]) == 2
    assert runs["X5"]["stopped"]["pending"][0]["position"] == "committed, waiting for body"
    json.dump(runs, sys.stdout, separators=(",", ":"), sort_keys=True)
    print()


if __name__ == "__main__":
    main()
