"""Is `pages.py` a right reading? Three judges that were there before it. Run: python3 -B check_pages.py [EVALUATOR]

1. The numbers that the case pages print (CASES-MUL-KIND.md, CASES-SHIFT-BITWISE.md), copied here by hand.
2. compiler/m2/editions/E3/checks.json: E3's own frozen expectations for its plain starts, which `run` must give again.
3. With EVALUATOR, a build of reference/ocaml: the 51 starts of batch 8 and random divisions, field by field against its records.
"""
import json
from pathlib import Path
import random
import subprocess
import sys

from pages import NONE, OPS, bits, event, image, run, shown

ROOT = Path(__file__).resolve().parents[3]
E, FIVE = ("tuple",), 5
# op, x, y, grant, w, c or None, ending, deficits, debit, settled, S as pieces or None, D or None
MUL = [("mul", x, y, g, w, c, end, deficit, debit, left, S, D) for x, y, g, w, c, end, deficit, debit, left, S, D in [
    (0, 5, (53, 0), 54, None, "work", None, (0, 0), (53, 0), [1, 3], [1, 3]), (1, 5, (53, 0), 54, None, "work", None, (0, 0), (53, 0), [1, 3], [1, 3]),
    (0, 5, (53, 2), 54, None, "work", None, (0, 0), (53, 2), [1, 3], [0, 1]), (0, 5, (53, 3), 54, None, "work", 0, (0, 0), (53, 3), [1, 3], [0]),
    (0, 5, (54, 0), 54, 1, "construction", 1, (0, 0), (54, 0), None, None), (0, 5, (54, 1), 54, 1, "return", 0, (54, 1), (0, 0), None, None),
    (1, 5, (54, 1), 54, 3, "construction", 2, (0, 0), (54, 1), None, None), (0, 5, (53, 1), 54, None, "work", None, (0, 0), (53, 1), [1, 3], [0, 2]),
    (1, 5, (54, 2), 54, 3, "construction", 1, (0, 0), (54, 2), None, None), (1, 5, (54, 3), 54, 3, "return", 0, (54, 3), (0, 0), None, None),
    (1, 5, (53, 3), 54, None, "work", 0, (0, 0), (53, 3), [1, 3], [0]), (5, 0, (53, 0), 54, None, "work", None, (0, 0), (53, 0), [1, 3], [1, 3]),
    (5, 1, (54, 3), 54, 3, "return", 0, (54, 3), (0, 0), None, None), (2, 3, (200, 10), 56, 3, "return", 0, (56, 3), (144, 7), None, None),
    (6, 13, (200, 10), 92, 7, "return", 0, (92, 7), (108, 3), None, None), (1, 1, (200, 10), 42, 1, "return", 0, (42, 1), (158, 9), None, None),
    (5, 5, (200, 10), 82, 5, "return", 0, (82, 5), (118, 5), None, None), (1, 1, (41, 0), 42, 1, "work", 1, (0, 0), (41, 0), [1], [1]),
    (2, 3, (55, 0), 56, None, "work", None, (0, 0), (55, 0), [3, 4], [3, 4]), (5, 5, (81, 0), 82, None, "work", None, (0, 0), (81, 0), [5, 6], [5, 6]),
    (E, 5, (5, 0), 5, 0, "return", 0, (5, 0), (0, 0), None, None), (E, 5, (4, 0), 5, 0, "work", 0, (0, 0), (4, 0), None, None),
    (5, E, (5, 0), 5, 0, "return", 0, (5, 0), (0, 0), None, None), (5, E, (4, 0), 5, 0, "work", 0, (0, 0), (4, 0), None, None),
    (NONE, 5, (5, 0), 5, 0, "return", 0, (5, 0), (0, 0), None, None)]]
P64, BIG = 2 ** 64, 1000000
SB = [("shl", 0, P64, (1180591620717411303424, 5), 73786976294838206864, 1, "return", 0, (73786976294838206864, 1), (1106804644422573096560, 4), None, None),
      ("shl", 1, P64, (1180591620717411303424, 5), 73786976294838206864, 18446744073709551617, "construction", 18446744073709551612, (0, 0), (1180591620717411303424, 5), None, None),
      ("shr", 5, 3, (BIG, 1), 25, 1, "return", 0, (25, 1), (999975, 0), None, None), ("shr", 5, 4, (BIG, 1), 24, 1, "return", 0, (24, 1), (999976, 0), None, None),
      ("and", 6, 3, (BIG, 2), 31, 2, "return", 0, (31, 2), (999969, 0), None, None), ("or", 6, 3, (BIG, 2), 32, 3, "construction", 1, (0, 0), (BIG, 2), None, None),
      ("xor", 6, 3, (BIG, 2), 32, 3, "construction", 1, (0, 0), (BIG, 2), None, None), ("or", 6, 3, (0, 2), 32, 3, "work", 1, (0, 0), (0, 2), [3], [1]),
      ("xor", 7, 7, (BIG, 1), 37, 1, "return", 0, (37, 1), (999963, 0), None, None), ("shl", E, 5, (5, 0), 5, 0, "return", 0, (5, 0), (0, 0), None, None),
      ("and", E, 5, (5, 0), 5, 0, "return", 0, (5, 0), (0, 0), None, None), ("shr", 5, NONE, (4, 0), 5, 0, "work", 0, (0, 0), (4, 0), None, None),
      ("xor", 5, NONE, (4, 0), 5, 0, "work", 0, (0, 0), (4, 0), None, None)]


def must(ok, *what):
    if not ok:
        raise SystemExit("DIFFERS: " + " ".join(map(str, what)))


def pages():
    for op, x, y, (W, C), w, c, end, dc, debit, left, S, D in MUL + SB:
        e = event(op, x, y, W, C)
        row = (op, x, y, W, C)
        must((e["request"], e["outcome"], e["deficits"][1], e["debit"]) == ([w, c], end, dc, debit), row, e)
        must((W - debit[0], C - debit[1]) == left and e["deficits"][0] == max(0, w - W), row, "settled")
        if S:
            must(e["S"]["members"] == S and sorted({v for lo, hi in e["D"] for v in (lo, hi)}) == D, row, e)
    for x in (0, 1):                                   # B9-03 and B9-04
        e = event("shl", x, P64, BIG, 5)
        must(e["certificate"] == dict(b=65, W=BIG, exponent=64) and e["S"] == dict(kind="point-interval", point=1, lower=18446744073709551617, upper=36893488147419103232)
             and e["D"] == [(0, 0), (18446744073709551612, 36893488147419103227)] and (e["minimum"], e["status"]) == (0, "undetermined"), "certificate", e)
    e = event("shr", 40, 3, BIG, 9)                    # B9-23
    must(e["result"] == 5 and e["reads"][1] == [dict(position=1, first=3, last=5, times=1, sweep="copy")], e)
    e = event("xor", 7, 7, BIG, 1)                     # B10-12: three size columns, one emission column, in each slot
    must([[(r["first"], r["last"]) for r in part] for part in e["reads"]] == [[(2, 0)] * 2, [(0, 0)] * 2], e)
    e = event("shl", 0, P64, 1180591620717411303424, 5)
    must([e["price"][k] for k in ("R", "T", "gamma")] == [36893488147419103232, 268, 36893488147419103298], e)
    return len(MUL) + len(SB) + 5


def edition():
    folder = ROOT / "compiler/m2/editions/E3"
    checks = json.loads((folder / "checks.json").read_text(encoding="utf-8"))["examples"]
    done = 0
    for name, row in checks.items():
        start = json.loads((folder / row["file"]).read_text(encoding="utf-8"))
        ruled = any("rules" in d for d in start["program"]["definitions"].values())
        if ruled or row["outcome"] not in ("return", "work", "construction") or row.get("linked") is None:
            continue
        got = run(start)
        must((got["outcome"], got["paid"], got["linked"]) == (row["outcome"], row["paid"], row["linked"]), name, got, row)
        if "S_interval" in row:
            s = [v for lo, hi in ([(v, v) for v in got["last"]["S"]["members"]] if got["last"]["S"]["kind"] == "set" else [(got["last"]["S"]["lower"], got["last"]["S"]["upper"])]) for v in (lo, hi)]
            must([min(s), max(s)] == row["S_interval"], name, "S")
        done += 1
    return done


def expanded(ranges):
    """Every single read that the ranges stand for."""
    out = []
    for r in ranges:
        step = 1 if r["last"] >= r["first"] else -1
        out += [(r["position"], i, r["sweep"]) for i in range(r["first"], r["last"] + step, step)] * r["times"]
    return sorted(out)


def reference(program):
    def ask(document, observer):
        raw = json.dumps(document, separators=(",", ":")).encode()
        key = document.get("fixture_key") or document["batch"] + "/" + document["start"]
        made = subprocess.run([program, key, observer, "program", raw.hex()], capture_output=True, timeout=60)
        must(made.returncode == 0, key, made.returncode, made.stderr[-200:])
        return [json.loads(line) for line in made.stdout.splitlines()]

    def compare(document, name):
        nonlocal events
        rows = ask(document, "linked-exact")
        want, shape = rows[-1]["projection"], [r for r in rows if r.get("event") == "divmod"]
        got = run(dict(document, context=dict(document["context"], schedule=schedule(document))))
        stop = want.get("stop", {})
        ending = stop.get("axis") or ("interrupted" if "cause" in stop else "return")
        must([got["outcome"], got["linked"], shown(got["result"])] == [ending, [want["selected_debit"], want["available"]], want.get("result")], name, got, want)
        if not shape or got["last"]["row"][:6] != "divmod":
            return
        events += 1
        e, last = shape[-1], got["last"]
        must([last["request"], last["deficits"]] == [e["requested"], e["deficits"]], name, last, e["requested"], e["deficits"])
        price = e["fragments"][0]["b8_price"]
        for key in ("alpha", "p", "R", "T", "gamma", "K", "L", "a", "b"):
            must(last["price"].get(key) == price.get(key) or key not in last["price"] or "wrong" in last["row"], name, key, price)
        for f in e["fragments"]:
            reads = last.get("reads")
            if f["phase"] == "SizePass":
                must(sorted((r["position"], r["index"], r["sweep"]) for r in f["digit_reads"]) == expanded(reads[0]), name, "size reads")
            if f["phase"] == "Stage" and "emission_digit_reads" in f:
                must(sorted((r["position"], r["index"], r["sweep"]) for r in f["emission_digit_reads"]) == expanded(reads[1]), name, "emission reads")
            if "width_evidence" in f:
                v = f["width_evidence"]
                must([last["S"]["lower"], last["S"]["upper"], last["minimum"], last["status"]] ==
                     [v["demand_enclosure"]["lower"], v["demand_enclosure"]["upper"], v["minimum"], v["classification"]], name, v)

    def schedule(document):
        s = document["context"]["schedule"]
        return dict(selection=s["selection"], after=s["after"], cause=s["cause"]) if isinstance(s, dict) else s

    events = whole = 0
    documents = {d["start"]: d for d in json.loads((ROOT / "reference/ocaml/b8-program-starts.json").read_text(encoding="utf-8"))}
    for name, d in documents.items():
        if name in ("G12", "G13"):                     # refused before entry
            continue
        compare(d, name)
        whole += 1
    draw = random.Random(20261222)
    base = documents["G16"]
    text = lambda v: ["natural", bits(v), "".join(str(v >> i & 1) for i in range(bits(v)))]
    for k in range(400):
        x, y = (draw.getrandbits(draw.randint(1, 14)) for _ in range(2))
        pool = dict(base["pool"], v3=text(x), v4=text(y))
        if y == 0 or x == y or x in (0, 1, 3, 9, 12) or y in (0, 1, 3, 9, 12):
            continue                                   # the pool holds each content once
        q = event("divmod", x, y, 10 ** 9, 10 ** 9)["request"]
        W, C = q[0] + 3 - draw.choice((0, 0, 1, 5)), max(0, q[1] - draw.choice((0, 0, 1, 3)))
        d = json.loads(json.dumps(dict(base, pool=pool, grant=dict(W=W, C=C), start="R%d" % k)))
        d["fixture_key"] = "B8/R%d@%s" % (k, base["fixture_key"].partition("@")[2])
        compare(d, (x, y, W, C))
        whole += 1
    return whole, events


def shape(program):
    """The reader of E3 takes each start of starts/ if the profile is a3a-pair and the seven names are `compare`: so only the names are new."""
    count = 0
    for path in sorted((Path(__file__).resolve().parent / "starts").glob("*/*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        d["context"]["descriptors"]["profile"] = "a3a-pair"
        for f in d["program"]["definitions"].values():
            for site in f["sites"].values():
                if site[0] == "prim" and site[1] in OPS:
                    site[1] = "compare"
        raw = json.dumps(d, separators=(",", ":")).encode()
        made = subprocess.run([program, "E4/" + d["start"], "linked-exact", "program", raw.hex()], capture_output=True, timeout=60)
        must(made.returncode == 0 and json.loads(made.stdout.splitlines()[-1])["kind"] == "public-projection", path.name, made.returncode, made.stderr[-200:])
        count += 1
    return count


if __name__ == "__main__":
    print("numbers printed on the pages:", pages(), "agree")
    print("E3's frozen expectations:", edition(), "plain starts agree")
    if len(sys.argv) > 1:
        print("the reference evaluator, linked-exact: %d starts agree, %d of them reach a division" % reference(sys.argv[1]))
        print("the reader of E3 takes the shape of", shape(sys.argv[1]), "starts")
    else:
        print("the reference evaluator: NOT RUN")
