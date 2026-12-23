#!/usr/bin/env python3
"""cmp.py STARTS --ocaml PROGRAM --lean PROGRAM [--show N] : both evaluators over the starts, both observers, compared in full.

Own cut of the OCaml records (no function of the delivered checks is used) into the shape that the Lean program prints: events with place, row,
price, balances, operands, names and keys; the end with result, reads, bounds and deficits; the sample of linked-exact; digits read.
A gap inside a set of possible widths is not printed by the Lean program, so only its ends are compared.
Then the outcomes are counted by kind and operation, each counted only from starts on which the two sides agree. Exit 1 on a difference."""
import argparse, collections, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.set_int_max_str_digits(0)
OPS = ["and", "or", "xor", "shl", "shr", "mul", "divmod"]
SIZED = set(OPS) | {"add", "sub"}


def ref(e, phase):
    return next((f for f in e["fragments"] if f["phase"] == phase), None)


def row(e):
    ev = e["event"]
    plain = {"entry": "top.entry", "local": "local.read", "literal": "literal.read", "call": "call.ordinary", "tuple": "tuple.form", "case": "case.form"}
    if ev in plain:
        return [plain[ev]]
    q = ref(e, "Quote")
    kinds = tuple(h["kind"] for h in q["operand_headers"])
    if ev == "get":
        if kinds != ("tuple", "natural"):
            return ["get.wrong-kind"]
        at = ref(e, "PositionCheck")
        return ["get.inside", "get.outside"] if at is None else ["get.inside" if at["in_range"] else "get.outside"]
    if kinds != ("natural", "natural"):
        return [ev + ".wrong-kind"]
    if ev == "compare":
        a, b = (h["width"] for h in q["operand_headers"])
        return ["compare.same-width" if a == b else "compare.different-width"]
    if ev in OPS:                        # the record names the row itself
        return [q["e4_price"]["route"]]
    assert ev in ("add", "sub"), ev
    return [ev + ".natural"]


def edge(x):
    return x if not isinstance(x, dict) else max(0, 2 ** x["power"] + x["plus"] - x["minus"])


def ends(s):
    if s["kind"] == "set":
        return [min(s["members"]), max(s["members"])]
    lo, hi = edge(s["lower"]), edge(s["upper"])
    if s["kind"] == "point-interval":
        return [min(s["point"], lo), max(s["point"], hi)]
    assert s["kind"] == "interval", s["kind"]
    return [lo, hi]


def pub(e):
    """What a commit formed or chose, from the Stage; the publication must say the same."""
    if e["event"] in ("entry", "call"):
        return {}
    s, p = ref(e, "Stage"), ref(e, "Commit")["publication"]
    assert p["reference"] == s["reference"], "publication"
    if e["event"] in ("local", "literal", "get") or row(e)[0].endswith("wrong-kind"):
        return {"chose": s["reference"]}
    out = {"formed": s["reference"]}
    if "natural" in s:
        n = s["natural"]
        assert s["binary_digits"] == format(n, "b") and s["width"] == len(s["binary_digits"]), "digits written"
        out["key"] = ["natural", str(n)]
    else:
        head = s["header"]
        out["key"] = ["tuple", s["slots"]] if head["kind"] == "tuple" else ["case", head["choice"], head["count"], head["alternative"], *s["slots"]]
    if s.get("natural_stages"):
        out["parts"] = [[t["natural"], t["reference"]] for t in sorted(s["natural_stages"], key=lambda t: ["quotient", "remainder"].index(t["role"]))]
    return out


def where(e):
    return [e["definition"], e["occurrence"], e["visit"]]


def taken(e):
    if e["event"] == "entry":
        return [e["source"]["reference"]]
    if e["event"] == "call":
        return [p["reference"] for f in e["fragments"] if f["phase"] == "Quote" for p in f["prepayment"]]
    return [o["reference"] for o in e["source"].get("operands", [])]


def cut(recs, observer):
    last = recs[-1]
    if last["kind"] == "pre-entry":
        assert len(recs) == 1
        return {"report": last["report"]["cause"]}, None
    events, end, digits, left = [], None, [], None
    for e in recs[:-1]:
        if e["kind"] == "private-structure":
            continue
        assert e["kind"] == "private-event" and end is None, "a record after the end"
        t, left = e["terminal"], e["settled"]
        if "commit" in t:
            events.append({"place": where(e), "event": e["event"], "row": row(e)[0], "price": e["event_debit"], "after": left, "operands": taken(e), **pub(e)})
        stop = t.get("stop")
        if stop and stop["phase"] == "HostStop":
            end = {"kind": "interruption", "after": stop["after"], "cause": stop["cause"], "place": where(stop),
                   "outstanding": stop["outstanding_at_stop"], "committed": stop["committed_pair"]}
        elif stop:
            w = next((f["width_evidence"] for f in e["fragments"] if "width_evidence" in f), None)
            end = {"kind": "cut", "axis": stop["axis"], "phase": stop["phase"], "place": where(stop), "rows": row(e), "operands": taken(e),
                   "requested": e["requested"], "deficits": e["deficits"], "before": e["balances_before"],
                   "widths": w and [ends(w["possible_widths"]), ends(w["deficit_image"]), w["classification"]]}
        if e["event"] in OPS + ["add", "sub", "compare"]:
            found = []
            for ph in ("SizePass", "Stage"):
                f = ref(e, ph) or {}
                l = f.get("order_witness", f).get("digit_ranges")
                found.append(l if l is None else [[r["position"], r["first"], r["last"], r["sweep"]] for r in l])
            if found != [None, None]:
                digits.append([where(e), *found])
    p = last["projection"]
    reads = [[a["access"], a["reference"], a.get("obtained_reference"), a.get("failure_argument")] for a in last["private_projection_accesses"]]
    if "result" in p:
        assert end is None or end["after"] == "commit", "a stopped run has a result"
        end = {"kind": "return", "result": p["result"], "reads": reads}
    else:
        assert "stop" in p and not reads and all(end[k] == v for k, v in p["stop"].items()), "the projection of a stop"
    run = {"run": {"names_in_order": True, "events": events, "end": end, "balances": left}}
    return (run if observer == "ordinary" else {"sample": [p["selected_debit"], p["available"]], **run}), digits


def ask(program, line):
    d, raw, got, dig = json.loads(line), line.encode(), [], []
    for o in ("ordinary", "linked-exact"):
        p = subprocess.run([program, f'{d["batch"]}/{d["start"]}', o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=120)
        if p.returncode == 2 and not p.stdout:
            m = re.search(rb"(\d+) pre-entry faults", p.stderr)
            got.append({"grounds": int(m[1])} if m else {"refused": True}); dig.append(None)
            continue
        assert p.returncode == 0 and p.stdout.endswith(b"\n"), (d["start"], p.returncode, p.stderr[:200])
        a, g = cut([json.loads(l) for l in p.stdout.splitlines()], o)
        got.append(a); dig.append(g)
    if "run" in got[0] and "sample" in got[1]:
        assert got[1].pop("run") == got[0]["run"] and dig[0] == dig[1], d["start"] + ": the observers see different runs"
    return {"start": d["start"], "ordinary": got[0], "linked-exact": got[1], **({} if dig[0] is None else {"digits": dig[0]})}


def lean(program, starts, docs):
    p = subprocess.run([program, starts], capture_output=True, check=True)
    out = [json.loads(l) for l in p.stdout.splitlines()]
    assert len(out) == len(docs), f"{len(out)} answers to {len(docs)} starts"
    for l, o in zip(docs, out):
        assert o["start"] == json.loads(l)["start"] or (o["start"] == "" and "refused" in o["ordinary"]), "answers out of order"
        o["start"] = json.loads(l)["start"]
        for x in ("ordinary", "linked-exact"):
            if "refused" in o[x]:
                assert not o[x]["refused"].startswith("internal"), o[x]
                o[x]["refused"] = True
    return out


def first(a, b, way=""):
    if a == b:
        return None
    if type(a) is type(b) is dict:
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return f"{way}/{k}: only {'OCaml' if k in b else 'Lean'} has it"
            if a[k] != b[k]:
                return first(a[k], b[k], f"{way}/{k}")
    if type(a) is type(b) is list and len(a) == len(b):
        i = next(i for i in range(len(a)) if a[i] != b[i])
        return first(a[i], b[i], f"{way}/{i}")
    return f"{way}: Lean {str(a)[:150]} | OCaml {str(b)[:150]}"


def same(a, b):                          # 1 == True and 1 == 1.0 in Python, so the texts decide
    t = lambda v: json.dumps(v, sort_keys=True)
    return t(a) == t(b)


def kinds(line, a):
    """(operation, kind) for every later operation that was reached or refused in this start."""
    d, out = json.loads(line), []
    run = a["ordinary"].get("run")
    if run is None:
        return [(d["start"].split("-")[0], "before entry: " + next(iter(a["ordinary"])))]
    for e in run["events"]:
        if e["event"] in OPS:
            out.append((e["event"], "wrong kind paid" if e["row"].endswith("wrong-kind") else "committed"))
            out.append((e["event"], "row " + e["row"]))
    end = run["end"]
    if "place" in end:
        site = d["program"]["definitions"][end["place"][0]]["sites"].get(end["place"][1], [None, None])
        if site[0] == "prim" and site[1] in OPS:
            if end["kind"] == "interruption":
                k = "stopped " + end["after"]
            elif end["rows"][0].endswith("wrong-kind"):
                k = "wrong kind refused"
            else:
                k = "refused, no price" if end["requested"][0] is None else "refused, " + end["axis"]
            out.append((site[1], k))
        else:
            out.append(("other event", end["kind"]))
    if "report" in a["linked-exact"]:
        out.append((d["start"].split("-")[0], "linked-exact report"))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("starts"); p.add_argument("--ocaml", required=True); p.add_argument("--lean", required=True); p.add_argument("--show", type=int, default=8)
    a = p.parse_args()
    docs = open(a.starts, encoding="utf-8").read().split("\n")[:-1]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        theirs = list(pool.map(lambda l: ask(a.ocaml, l), docs))
    ours = lean(a.lean, a.starts, docs)
    bad = sorted(((len(l), l, x, y) for l, x, y in zip(docs, ours, theirs) if not same(x, y)), key=lambda t: t[0])
    print(f"{len(docs)} starts, {2 * len(docs)} runs of the OCaml evaluator, {len(bad)} starts differ")
    for _, l, x, y in bad[:a.show]:
        print(" ", x["start"], first(x, y))
    count = collections.Counter(k for l, x, y in zip(docs, ours, theirs) if same(x, y) for k in kinds(l, y))
    names = sorted({k for _, k in count})
    for n in names:
        print(f"{n:26}" + "".join(f"{o}={count[o, n]:<6}" for o in OPS + ["other event"] if count[o, n]))
    ev = [e for y in theirs for e in y["ordinary"].get("run", {}).get("events", [])]
    print("events committed:", len(ev), "| events with digit ranges:", sum(len(y.get("digits") or []) for y in theirs),
          "| sweeps:", dict(collections.Counter(r[3] for y in theirs for g in y.get("digits") or [] for l in g[1:] for r in l or [])))
    exact = [y["ordinary"]["run"]["balances"] == [0, 0] for l, y in zip(docs, theirs) if y["start"].endswith("-exact") and "run" in y["ordinary"]]
    print(f"starts called exact: {len(exact)}, with 0 and 0 left: {sum(exact)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
