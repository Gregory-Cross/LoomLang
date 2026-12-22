"""Compare independent frozen desk trace with separately frozen author desk trace.

Only normalized shared obligations are compared. Additional nullary header
checks by the author are tallied, not silently scored as independent agreement.
"""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from reference import linear
from ordered import catalogue_value


def repr_value(x):
    if type(x) == int:
        return x
    if "tuple" in x:
        return ["tuple", [repr_value(v) for v in x["tuple"]]]
    return ["case", x["choice"], x["count"], x["alternative"], repr_value(x["payload"])]


def repr_internal(x):
    if x[0] == "natural":
        return x[1]
    if x[0] == "tuple":
        return ["tuple", [repr_internal(v) for v in x[1]]]
    return ["case", *x[1:4], repr_internal(x[4])]


def public(x):
    if x is None:
        return None
    y = dict(x)
    if "result" in y:
        y["result"] = repr_value(y["result"])
    if "failure" in y:
        z = y["failure"]
        y["failure"] = {"definition": z["payload"]["definition"], "held": z["held"],
                        "arguments": [repr_value(w) for w in z["payload"]["arguments"]]}
    return y


def authors_reads(accesses):
    shared = []
    extra = []
    for op, row, pos, depth, value in accesses:
        if op == "empty-header":
            extra.append((row, pos, depth, value))
        elif op == "case-header":
            tag = list(value[1:4]) if value[0] == "case" else None
            shared.append(([row, pos, depth], "header", tag))
        else:
            assert op == "payload-slot"
            shared.append(([row, pos, depth], "slot0", repr_internal(value)))
    return shared, extra


def independent_reads(accesses, pool):
    return [(x["at"], x["op"], x["actual_tag"] if x["op"] == "header"
             else catalogue_value(pool, x["payload"])) for x in accesses]


def authors_refusals(attempts):
    out = []
    for row in attempts:
        if row["failed_position"] is None:
            continue
        last = row["tests"][-1]
        if last[0] == "empty":
            dep, reason = last[2]-1, "non-empty-payload"
        else:
            assert last[0] == "tag"
            dep, reason = last[2], ("non-case" if last[-1] == "kind" else "tag")
        out.append({"rule": row["rule"],
                    "failure": [row["failed_position"], dep, reason],
                    "discarded": {k: repr_internal(v) for k,v in row["discarded"].items()}})
    return out


def independent_refusals(rejected, pool):
    return [{"rule": row["rule"], "failure": row["failure"],
             "discarded": {k: catalogue_value(pool, r) for k,r in row["discarded"]}}
            for row in rejected]


def compare_match(a, b, pool):
    assert a["rule"] == b["first_rule"]
    assert [r["rule"] for r in a["attempts"]] == b["attempted"]
    assert {k: repr_internal(v) for k,v in a["bindings"].items()} == {
        k: catalogue_value(pool,r) for k,r in b["bindings"]}
    assert authors_refusals(a["attempts"]) == independent_refusals(b["rejected"], pool)
    shared, extra = authors_reads(a["accesses"])
    assert shared == independent_reads(b["inspections"], pool)
    return len(shared), len(extra)


def compare_ground(a, b):
    assert len(a) == len(b) == 1
    a, b = a[0], b[0]
    assert a["cause"] == b[0]
    if b[1] == "definition":
        assert a["definition"] == b[2]
    elif b[1] == "head":
        assert a["definition"] == b[2] and a["rule"] == b[3]
        if len(b) == 6:
            assert (a["parameter_position"], a["payload_depth"]) == (b[4], b[5])
    elif b[1] == "handle":
        assert a["offered"] == [b[2]]
    else:
        assert b[1] == "export" and a["axis"] == ["C"]


def b14():
    offers_path = HERE.parents[1]/"inputs/reference/ocaml/b14-program-starts.json"
    offers = {x["start"]: x for x in json.loads(offers_path.read_text())}
    author = {x["id"]: x["observations"] for line in (HERE.parent/"B14-LINEAR.jsonl").read_text().splitlines()
              for x in [json.loads(line)]}
    independent = json.loads((HERE/"B14-TRACE.json").read_text())
    assert set(offers) == set(author) == set(independent)
    tallies = Counter()
    for name, offer in sorted(offers.items()):
        pool = offer["pool"]
        for observer, b in independent[name].items():
            a = author[name][observer]
            tallies["runs"] += 1
            try:
                assert public(a["projection"]) == b["projection"]
                if b["projection"] is None:
                    assert a["status"] == "pre-entry" and not (a["trace"] or a["matcher"])
                    compare_ground(a["grounds"], b["preentry"])
                    tallies["pre-entry"] += 1
                    continue
                assert a["status"] == "classified"
                assert a["commits"] == b["paid"][0] and a["paid"] == b["paid"] and a["final"] == b["remaining"]
                paid_rows = [x for x in b["events"] if x["kind"] != "matcher"]
                assert len(a["trace"]) == len(paid_rows)
                for x,y in zip(a["trace"], paid_rows):
                    tallies["priced-attempts"] += 1
                    for u,v in (("site", "point"),("activation","activation"),
                                ("event","kind"),("available_before","before"),
                                ("available_after","after"),("paid_prefix","paid_prefix"),
                                ("request","request"),("debit","debit")):
                        assert x[u] == y[v], (u, x, y)
                    assert x["terminal"] == y["fragments"][-1]
                    if "ordinal" in y:
                        assert x["commit"] == y["ordinal"] and x["full_hold"] == [1, 0]
                    else:
                        assert x["deficits"] == y["deficit"] and "commit" not in x
                    if y["kind"] == "call":
                        assert x["callee"] == y["callee"]
                        assert [(r["position"], r["reference"], r["producer"]) for r in x["ready"]] == [
                            (i, ["pool", ref], producer) for i,ref,producer in y["positions"]]
                        tallies["call-ready-vectors"] += 1
                    if y["kind"] in ("literal", "local") and "ordinal" in y:
                        assert x["result_reference"] == ["pool", y["reference"]]
                    if y["kind"] == "local":
                        assert x["binder"] == y["binder"]
                m = [x for x in b["events"] if x["kind"] == "matcher"]
                assert len(a["matcher"]) == len(m)
                for x, y in zip(a["matcher"], m):
                    assert x["site"] == y["point"]
                    tallies["matcher-records"] += 1
                    if y["phase"] == "unreached":
                        assert x["state"] == "unreached" and x["after_phase"] == "WorkCheck"
                        assert x["caller_activation"] == y["activation"]
                        assert "accesses" not in x
                        tallies["unreached-matcher"] += 1
                        continue
                    assert x["state"] == ("unmatched" if y["phase"] == "unmatched" else "matched")
                    assert x["after_phase"] == "Commit"
                    assert x["callee_activation"] == y["activation"] and x["callee"] == y["definition"]
                    assert x["ready"] == [["pool", ref] for ref,_ in y["arguments"]]
                    c, e = compare_match(x, y, pool)
                    tallies["shared-rule-accesses"] += c
                    tallies["author-extra-nullary-payload-headers"] += e
            except AssertionError as er:
                raise AssertionError((name, observer, er.args)) from er
    return dict(tallies)


def curated():
    source = json.loads((HERE/"SEPARATORS.json").read_text())
    report = {}
    for name, row in source.items():
        def val(ref):
            v = row["pool"][ref]
            if type(v) == int:
                return ("natural", v)
            if v[0] == "tuple":
                return ("tuple", tuple(val(d) for d in v[1]))
            return ("case", *v[1:4], val(v[4]))
        a = linear(row["heads"], [val(r) for r in row["args"]], row["counts"])
        c, e = compare_match(a, row["expectation"], row["pool"])
        report[name] = {"shared-accesses": c, "author-extra-nullary-payload-headers": e}
    return report


if __name__ == "__main__":
    print(json.dumps({"B14-two-desk-models": b14(), "nine-curated-cases": curated()}, sort_keys=True))
