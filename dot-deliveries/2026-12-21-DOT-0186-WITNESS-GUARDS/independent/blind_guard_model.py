#!/usr/bin/env python3
"""Independent B15 desk check against a separately fixed hand table.

Only the named B15 starts and valid tiny proposed fixtures are in scope.
A normalized logical ledger, not the installed reader, evaluator or wire records.
No CASES-GUARDS.md, archived answer, author model or repo code is opened.
"""
from collections import Counter
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parent
STARTS = ROOT.parent.parent / "inputs/reference/ocaml/b15-program-starts.json"
HAND = ROOT / "HAND-TABLE.tsv"


class End(Exception):
    def __init__(self, kind, **evidence):
        self.info = {"outcome": kind, **evidence}


class Machine:
    def __init__(self, doc, observer):
        self.d = doc
        self.observer = observer
        self.program = doc["program"]
        self.defs = self.program["definitions"]
        self.pool = doc["pool"]
        self.grant = doc["grant"]
        self.rem = [self.grant.get(k, 0) for k in ("W", "C")]
        self.choices = {"truth": 2, "option": 2, "order": 3, **dict(doc["declarations"])}
        self.ev = []
        self.rec = []
        self.pay = 0
        self.visit = Counter()
        self.call_reach = Counter()
        self.assigned = set()
        self.activation = 1
        self.formed = {}
        self.value_to_ref = {self.content(ref): ref for ref in self.pool}

    def desc(self, ref):
        return self.pool[ref] if ref in self.pool else self.formed[ref]

    def content(self, ref):
        a = self.desc(ref)
        if isinstance(a, int):
            return ("natural", a)
        if a[0] == "tuple":
            return ("tuple", tuple(self.content(x) for x in a[1]))
        assert a[0] == "case", a
        return ("case", a[1], a[2], a[3], self.content(a[4]))

    def render(self, ref):
        def unbox(x):
            if x[0] == "natural":
                return x[1]
            if x[0] == "tuple":
                return [unbox(y) for y in x[1]]
            return {"choice": x[1], "number": x[3], "payload": unbox(x[4])}
        return unbox(self.content(ref))

    def qualified(self, name):
        d, n, v = name
        if not d in self.defs or not isinstance(v, int) or v < 1:
            return False
        if "." in n:
            site, suffix = n.split(".", 1)
            node = self.defs[d]["sites"].get(site, [])
            if not node or node[0] != "call":
                return False
            target, _, mem = node[1:]
            checks = [f"membership({int(i)+1})" for i, t in mem.items() if t is not None]
            checks += [f"condition({i})" for i, _ in enumerate(self.defs[target]["conditions"], 1)]
            return suffix in checks
        return n in self.defs[d]["sites"] and self.defs[d]["sites"][n][0] != "let"

    def admission(self):
        reasons = []
        for k in ("W", "C"):
            if k not in self.grant:
                reasons.append({"target": k, "tag": "missing-limit"})
        for h in self.d["offered"]:
            if h not in self.d["admissions"]:
                reasons.append({"target": h, "tag": "unadmitted-handle"})
        for d, fn in self.defs.items():
            for s, node in fn["sites"].items():
                if node[0] != "call":
                    continue
                t, children, m = node[1:]
                assert len(children) == len(self.defs[t]["parameters"]) >= 1, node
                for i, test in m.items():
                    assert str(int(i)) == i and 0 <= int(i) < len(children), node
                    if test is None:
                        reasons.append({"target": f"{d}.{s}", "tag": "missing-test",
                                        "position": int(i) + 1})
                    else:
                        assert len(self.defs[test]["parameters"]) == 1
                        if self.defs[test]["conditions"]:
                            raise End("document-error", tag="implicit-test-has-conditions")
                for c in self.defs[t]["conditions"]:
                    assert 1 <= len(c["on"]) == len(self.defs[c["test"]]["parameters"]) <= 2
                    assert all(0 <= i < len(children) for i in c["on"])
                    if self.defs[c["test"]]["conditions"]:
                        raise End("document-error", tag="implicit-test-has-conditions")
        if self.observer == "linked" and not self.qualified(self.d["selection"]):
            reasons.append({"target": ".".join(self.d["selection"][:2]), "tag": "bad-selection"})
        if len(reasons) > 1:
            raise End("document-error", tag="multiple-established-grounds", reasons=reasons)
        if reasons:
            raise End("pre-entry", **reasons[0])

    def bill(self, d, n, a, kind, request=(1, 0), **fields):
        key = f"{d}.{n}"
        self.visit[key] += 1
        visit = self.visit[key]
        w, c = request
        row = {"site": key, "visit": visit, "activation": a, "kind": kind,
               "before": list(self.rem), "request": list(request), "prefix": self.pay, **fields}
        self.ev.append(row)
        deficits = [max(0, w-self.rem[0]), max(0, c-self.rem[1])]
        if any(deficits):
            axis = "work" if deficits[0] else "construction"
            row.update(phase="WorkCheck" if request == (1, 0) else "PairCheck",
                       deficits=deficits, hold=None, stage=None, debit=[0, 0],
                       available=list(self.rem))
            raise End(axis + "-stop", stop_site=key, stop_visit=visit, stop_activation=a)
        self.rem[0] -= w
        self.rem[1] -= c
        self.pay += 1
        row.update(phase="Commit", commit=self.pay, hold=list(request), debit=list(request),
                   available=list(self.rem))
        return self.pay

    def classify(self, p, ref, d, r, bind):
        if p[0] == "var":
            bind[f"{d}.r{r}.{p[1]}"] = ref
            return True
        _, choice, number, sub = p
        v = self.desc(ref)
        if isinstance(v, int) or v[:4] != ["case", choice, self.choices[choice], number]:
            return False
        child = v[4]
        if not sub:
            return self.content(child) == ("tuple", ())
        assert len(sub) == 1
        return self.classify(sub[0], child, d, r, bind)

    def body(self, target, args, caller_site, caller_visit, test_origin=False):
        self.activation += 1
        ac = self.activation
        assert ac <= 64, ac  # finite exact bounds for the approved tiny starts, not hardware
        f = self.defs[target]
        if "rules" in f:
            attempts = []
            for i, row in enumerate(f["rules"]):
                bind = {}
                assert len(row["patterns"]) == len(args)
                for pos, (p, v) in enumerate(zip(row["patterns"], args), 1):
                    if not self.classify(p, v, target, i, bind):
                        attempts.append({"rule": i, "first_bad_position": pos, "discard": bind})
                        break
                else:
                    self.rec.append({"step": "select-rule", "target": target, "chosen": i,
                                     "rejected": attempts, "activation": ac, "substitution": bind})
                    root = row["body"]
                    break
            else:
                self.rec.append({"step": "nonmatch", "target": target, "rejected": attempts})
                raise End("unmatched", target=target, refs=args, held=[])
        else:
            bind = {f"{target}.{k}": v for k, v in zip(f["parameters"], args)}
            root = f["root"]
        val, producing = self.eval(target, root, bind, ac)
        if "result_check" in f:
            name = f["result_check"]
            rs = self.d["result_maps"][name].get(val)
            if rs is None:
                # Open model boundary, not a source-determined refusal.
                self.rec.append({"step": "unbound-result-record", "target": target,
                                 "map": name, "ref": val, "producer": producing})
                raise End("NOT RUN", tag="unbound-result-record", target=target, refs=[val])
            self.rec.append({"step": "result-check", "target": target, "map": name, "ref": val,
                             "producer": producing, "checking_call": caller_site,
                             "call_visit": caller_visit, "settlement": rs,
                             "available": list(self.rem), "is_implicit": test_origin})
            if rs == "rejected":
                raise End("result-rejection", target=target, tag="result", refs=[val], held=[],
                          result_call=caller_site, result_call_visit=caller_visit)
            if rs == "exhausted":
                raise End("result-allowance-stop", target=target, tag="result", refs=[val],
                          result_call=caller_site, result_call_visit=caller_visit)
            assert rs == "accepted", rs
        return val

    def tested(self, d, n, a, trigger, tag, test, subset, witness, target, all_args):
        name = f"{n}.{tag}"
        try:
            self.bill(d, name, a, "T1", call_visit=trigger, target=test,
                      ready_reused_refs=subset, reused_origins=witness)
        except End:
            self.rec.append({"step": "unpaid-test", "test": test, "tag": tag})
            raise
        site = f"{d}.{name}"
        try:
            v = self.body(test, subset, site, self.visit[site], True)
        except End as e:
            kind = e.info["outcome"]
            if kind == "result-allowance-stop":
                state = ("result-check-exhausted" if e.info["result_call"] == site
                         and e.info["result_call_visit"] == self.visit[site] else "body-cut")
            else:
                state = "body-cut" if kind.endswith("-stop") else "propagated-test-" + kind
            self.rec.append({"step": state, "test": test, "tag": tag, "trigger": f"{d}.{n}"})
            raise
        cv = self.content(v)
        if cv not in (("case", "truth", 2, 0, ("tuple", ())),
                      ("case", "truth", 2, 1, ("tuple", ()))):
            self.rec.append({"step": "malformed-test-verdict", "test": test, "tag": tag, "ref": v})
            raise End("document-error", tag="malformed-truth-void-entire-prefix")
        good = cv[3] == 1
        self.rec.append({"step": "accept" if good else "reject", "test": test, "tag": tag, "ref": v})
        if not good:
            raise End("guard-rejection", target=target, tag=tag, refs=all_args, held=[])

    def contribution(self, ref):
        cv = self.content(ref)
        if cv[0] == "natural":
            return max(1, cv[1].bit_length())
        if cv[0] == "tuple" or cv == ("case", "option", 2, 0, ("tuple", ())):
            return 1
        raise End("NOT RUN", tag="uncovered-formation-contribution")

    def form(self, d, s, a, desc, cv, quote):
        num = self.bill(d, s, a, desc[0], quote, ready_form=desc)
        ref = self.value_to_ref.get(cv)
        if ref is None:
            ref = f"@{len(self.formed)+1}"
            self.formed[ref] = desc
            self.value_to_ref[cv] = ref
        return ref, num

    def eval(self, d, s, env, a):
        kind, *args = self.defs[d]["sites"][s]
        if kind == "local":
            ref = env[args[0]]
            return ref, self.bill(d, s, a, kind, binder=args[0], ref=ref)
        if kind == "literal":
            ref = args[0]
            return ref, self.bill(d, s, a, kind, ref=ref)
        if kind == "let":
            v, ori = self.eval(d, args[0], env, a)
            self.rec.append({"step": "let-bind", "site": f"{d}.{s}", "ref": v,
                             "origin": ori, "activation": a, "prefix": self.pay})
            return self.eval(d, args[1], {**env, f"{d}.{s}": v}, a)
        if kind == "tuple":
            refs = [self.eval(d, x, env, a)[0] for x in args[0]]
            j = len(refs)
            q = (sum(self.contribution(x) for x in refs) + j + 1, j + 1)
            return self.form(d, s, a, ["tuple", refs], ("tuple", tuple(self.content(x) for x in refs)), q)
        if kind == "case":
            choice, n, leaf = args
            ref, _ = self.eval(d, leaf, env, a)
            count = self.choices[choice]
            cv = ("case", choice, count, n, self.content(ref))
            return self.form(d, s, a, ["case", choice, count, n, ref], cv,
                             (self.contribution(ref)+2, 2))
        assert kind == "call", kind
        t, children, mem = args
        name = f"{d}.{s}"
        self.call_reach[name] += 1
        trigger = self.call_reach[name]
        vals, witness = [], []
        for child in children:
            v, p = self.eval(d, child, env, a)
            vals.append(v)
            witness.append(p)
        md = self.defs[t]
        self.rec.append({"step": "ready", "site": name, "call_visit": trigger, "target": t,
                         "refs": vals, "origins": witness, "activation": a})
        for i in sorted(map(int, mem)):
            self.tested(d, s, a, trigger, f"membership({i+1})", mem[str(i)],
                        [vals[i]], [witness[i]], t, vals)
        for j, item in enumerate(md["conditions"], 1):
            indices = item["on"]
            self.tested(d, s, a, trigger, f"condition({j})", item["test"],
                        [vals[i] for i in indices], [witness[i] for i in indices], t, vals)
        assert len(witness) == len(set(witness)) and not self.assigned.intersection(witness)
        assert all(0 < v <= self.pay for v in witness)
        self.assigned.update(witness)
        pc = self.bill(d, s, a, "written-call", target=t, refs=vals, assigned=witness)
        return self.body(t, vals, name, self.visit[name]), pc

    def run(self, verbose=False):
        try:
            self.admission()
            d = self.program["entry"]
            e = self.defs[d]
            assert self.d["context"]["schedule"] == "no-external-interruption"
            (h,) = self.d["offered"]
            ref = self.d["admissions"][h]
            self.bill(d, "entry", 1, "entry", ref=ref)
            v, _ = self.eval(d, e["root"], {f"{d}.{e['parameters'][0]}": ref}, 1)
        except End as x:
            outcome = x.info
        else:
            outcome = {"outcome": "returned", "refs": [v]}
        nonpurchase = outcome["outcome"] in ("pre-entry", "document-error", "NOT RUN")
        # A tool diagnostic can have an executed trace but no purchased projection.
        outcome["commits"] = self.pay
        if not nonpurchase:
            outcome["remaining"] = list(self.rem)
            if "refs" in outcome:
                outcome["rendered"] = [self.render(x) for x in outcome["refs"]]
            if self.observer == "linked":
                sd, sn, sv = self.d["selection"]
                hit = next((r for r in self.ev if r["site"] == f"{sd}.{sn}"
                            and r["visit"] == sv and r["phase"] == "Commit"), None)
                outcome["purchase"] = ([hit["debit"], hit["available"]] if hit
                                       else [[0,0], list(self.rem)])
        if verbose:
            outcome.update(events=self.ev, structural=self.rec)
        return outcome


def run_fixed(full):
    docs = json.loads(STARTS.read_text())
    hand = list(csv.DictReader(HAND.open(), delimiter="\t"))
    assert [x["start"] for x in docs] == [x["start"] for x in hand]
    results = []
    for doc, exp in zip(docs, hand):
        assert doc["selection"] == ["d0", "n0", 1]
        for observer in ("ordinary", "linked"):
            got = Machine(doc, observer).run(True)
            for k in ("outcome","target","tag","stop_site","stop_visit","stop_activation"):
                assert str(got.get(k,"-")) == exp[k], (doc["start"], observer,k,exp[k],got)
            refs = ",".join(got.get("refs", [])) or "-"
            assert refs == exp["refs"], (doc["start"],observer,refs,exp["refs"])
            assert str(got["commits"]) == exp["paid"]
            if exp["finalW"] == "-":
                assert "remaining" not in got and "purchase" not in got
            else:
                pair = [int(exp["finalW"]), 0]
                assert got["remaining"] == pair
                if observer == "linked":
                    assert got["purchase"] == [[int(exp["selected_debitW"]),0], pair]
            concise = got if full else {k:v for k,v in got.items() if k not in ("events","structural")}
            results.append({"start": doc["start"],"observer":observer, **concise})
    ct = Counter(x["outcome"] for x in results if x["observer"] == "ordinary")
    total = sum(x["commits"] for x in results if x["observer"] == "ordinary")
    print(json.dumps({"fixed_starts": len(docs), "predictions": len(results),
                      "class_per_observer": dict(ct), "commits_per_observer": total,
                      "observation_definition": "normalized logical desk, not native encoding",
                      "rows": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run_fixed("--full" in sys.argv)
