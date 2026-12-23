"""The changed sentences T1 to T7, T10 and T11, each on the smallest starts that show it. Run: python3 -B check_changed_sentences.py [--write]

Each start of changed-sentences/ runs through both programs, cases/evaluate.py and second-evaluator/e4.mjs, for both observers. Their bytes must be
the same, and the members named by the sentence must have the values that the sentence gives. Then the record is altered to what the old sentence, or its
other reading, would say, and the same check must refuse it. Last, B1 to B5 are looked up. --write makes the start files anew.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE / "cases"))
import evaluate

F = HERE / "changed-sentences"
L, V = lambda v: ["literal", v], lambda b: ["local", b]


def doc(name, sites, root, offered="v5", f=None, W=5000, schedule="no-external-interruption"):
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1, "v2": 2, "v5": 5, "box": ["case", "a", 2, 1, "v5"], "bag": ["case", "a", 2, 1, "box"]}
    more = {"f": f} if f else {}
    return dict(batch="T", start=name, context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=schedule, scope="serial-root"),
                pool=pool, builtin_pool=["e", "none"], admissions={"h": offered}, offered=["h"], grant=dict(W=W, C=50), declarations=[["a", 2]],
                program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites), **more)), selection=["d", "entry", 1])


def rule(*patterns):
    return dict(parameters=["q"], rules=[dict(patterns=[p], body="z%d" % n) for n, p in enumerate(patterns)], sites={"z%d" % n: L("v5") for n in range(len(patterns))})


CALL = dict(c=["call", "f", ["x"]], x=V("d.p"))
OPEN = dict(CALL, o=["case_of", "c", "a", [], "y"], y=L("v5"))
BARE = lambda subject: ["case_of", subject, "a", [], "u%s" % subject]      # a case analysis of choice a; bare if its subject is no such case
STARTS = [
    doc("t1-top", CALL, "c", "box", rule(["con", "a", 1, []])),
    doc("t1-below", CALL, "c", "bag", rule(["con", "a", 1, [["con", "a", 1, []]]])),
    doc("t2-branch", dict(l=["let", "o", "z"], o=["case_of", "s", "a", [[1, "i"]], "y"], s=V("d.p"), i=BARE("t"), t=L("v5"), ut=L("v5"), y=L("v5"), z=V("d.l")), "l", "box"),
    doc("t2-else", dict(l=["let", "o", "z"], o=["case_of", "s", "a", [], "i"], s=V("d.p"), i=BARE("t"), t=L("v5"), ut=L("v5"), z=V("d.l")), "l", "box"),
    doc("t3-two", dict(c=["call", "f", ["o"]], o=BARE("i"), i=BARE("t"), t=L("v5"), ui=L("v5"), ut=L("v5")), "c", f=rule(["var", "x"])),
    doc("t3-three", dict(c=["call", "f", ["n"]], n=BARE("o"), o=BARE("i"), i=BARE("t"), t=L("v5"), uo=L("v5"), ui=L("v5"), ut=L("v5")), "c", f=rule(["var", "x"])),
    *(doc("t4-" + a, CALL, "c", f=rule(["var", "x"]), schedule=dict(selection=["d", "c", 1], after=a, cause="timer")) for a in ("before-quote", "hold", "commit")),
    doc("t5-refused-call", OPEN, "o", f=rule(["var", "x"]), W=2),
    doc("t5-refused-read", OPEN, "o", f=rule(["var", "x"]), W=1),
    doc("t6-unmatched", OPEN, "o", f=rule(["con", "a", 0, []])),
    doc("t7-read-twice", dict(m=["let", "c1", "c2"], c1=["call", "f", ["x"]], x=V("d.p"), c2=["call", "f", ["y"]], y=V("d.p")), "m",
        f=dict(parameters=["q"], root="w", sites=dict(w=["prim", "mul", ["k", "k"]], k=V("f.q")))),
    doc("t7-forms-twice", dict(w=["prim", "mul", ["k", "k"]], k=["prim", "add", ["i", "i"]], i=L("v1")), "w"),
    *(doc("t10-%d-%d" % (x, y), dict(w=["prim", "mul", ["i", "j"]], i=L("v%d" % x), j=L("v%d" % y)), "w") for x, y in ((0, 2), (2, 0), (0, 0), (1, 2), (5, 2)))]


def kinds(r): return [e.get("transition", e["kind"]) for e in r]
def event(r, site, n=0): return [e for e in r if e["kind"] == "private-event" and e["site"] == site][n]
def phase(e, name): return next(f for f in e["fragments"] if f["phase"] == name)
def bits(x): return max(1, x.bit_length())


def t1(name, r):
    failure = next(e for e in r if e.get("rejected"))["rejected"][0]
    assert failure["failure"]["reason"] == "non-empty-payload"
    deep = {"t1-top": 0, "t1-below": 1}[name]                             # of the constructor pattern whose payload should be empty
    assert failure["failure"]["payload_depth"] == failure["accesses"][-1]["payload_depth"] == deep + 1


def bad1(r): next(e for e in r if e.get("rejected"))["rejected"][0]["failure"]["payload_depth"] -= 1


def t2(name, r):
    e = next(e for e in r if e.get("transition") == "let-extension")
    assert "initializer_paid_event" not in e and e["initializer_origin"]["site"] == "d.i" and e["initializer_origin"]["origin"] == "Q-CaseNone"


def bad2(r): next(e for e in r if e.get("transition") == "let-extension")["initializer_origin"].update(occurrence="o", site="d.o")


def t3(name, r):
    a = phase(event(r, "d.c"), "Quote")["prepayment"][0]
    assert a["origin"]["site"] == ("d.o" if name == "t3-two" else "d.n")
    assert a["paid_event"] == event(r, "d.t")["terminal"]["commit"]       # the one payment at the bottom of the chain


def bad3(r): phase(event(r, "d.c"), "Quote")["prepayment"][0]["paid_event"]["site"] = "d.i"


def t4(name, r):
    assert kinds(r)[2:] == ["private-event", "public-projection"] and event(r, "d.c")["terminal"]["stop"]["after"] == name[3:]
    assert ("commit" in event(r, "d.c")["terminal"]) == (name == "t4-commit")


def bad4(r): r.insert(-1, dict(r[-1], kind="private-structure", transition="rule-selection"))


def t5(name, r):
    want = {"t5-refused-call": ["private-event", "rule-selection", "analysis-subject-cut", "public-projection"], "t5-refused-read": ["private-event", "analysis-subject-cut", "public-projection"]}[name]
    assert kinds(r)[-len(want):] == want and r[-len(want)]["phase"] == "WorkCheck" and kinds(r).count("rule-selection") == want.count("rule-selection")


def bad5(r): r[-3], r[-2] = r[-2], r[-3]


def t6(name, r):
    assert kinds(r)[-2:] == ["rule-selection", "public-projection"] and r[-2]["selection"] == "unmatched" and "failure" in r[-1]["projection"]
    assert "analysis-enter" in kinds(r) and "analysis-select" not in kinds(r) and "analysis-subject-cut" not in kinds(r)


def bad6(r): r.insert(-1, dict(r[-1], kind="private-structure", transition="analysis-subject-cut"))


def t7(name, r):
    if name == "t7-read-twice":
        assert [e["visit"] for e in r if e.get("site") == "f.k"] == [1, 2, 3, 4]
        w = [[o["reference"] for o in event(r, "f.w", n)["source"]["operands"]] for n in (0, 1)]
        assert all(a == b for a, b in w)
        assert [o["paid_event"]["visit"] for o in event(r, "f.w", 1)["source"]["operands"]] == [3, 4]
    else:
        assert [e["visit"] for e in r if e.get("site") == "d.k"] == [1, 2]
        assert [o["reference"] for o in event(r, "d.w")["source"]["operands"]] == [["formed", 1], ["formed", 2]]


def bad7(r):
    for e in r:
        if e.get("site") in ("f.k", "d.k"):
            e["visit"] = 2 - e["visit"] % 2                                # as if they were always 1 and 2
        if e.get("site") == "d.w":
            e["source"]["operands"][1]["reference"] = e["source"]["operands"][0]["reference"]


def t10(name, r):
    x, y = map(int, name.split("-")[1:])
    a, b, c, e = bits(x), bits(y), bits(x * y), event(r, "d.w")
    size, stage = phase(e, "SizePass"), phase(e, "Stage")
    row = lambda *last: [(k, 0, z, "column") for k, z in enumerate(last, 1)]
    got = lambda f: [(d["position"], d["first"], d["last"], d["sweep"]) for d in f["digit_ranges"]]
    assert got(size) == row(a - 1, b - 1) and got(stage) == row(min(a, c) - 1, min(b, c) - 1)
    assert (got(stage) == got(size)) == (x * y > 0 or a == b == 1)         # "the whole width unless a factor is 0"
    assert stage == dict(phase(e, "Commit")["publication"], phase="Stage")


def bad10(r):
    e = event(r, "d.w")
    f = phase(e, "Stage")
    f["digit_ranges"] = [dict(d, last=d["last"] + 1) for d in f["digit_ranges"]] if f["natural"] else [dict(d, last=1) for d in f["digit_ranges"]]


def t11(name, r):
    e = event(r, "d.w")
    c = e["event_debit"][1]
    assert c == phase(e, "SizePass")["construction"] == phase(e, "Stage")["width"] == len(phase(e, "Stage")["binary_digits"])
    heads = [h["width"] for h in phase(e, "Quote")["operand_headers"]]
    assert [d["last"] for d in phase(e, "Stage")["digit_ranges"]] == [min(w, c) - 1 for w in heads]


def bad11(r): phase(event(r, "d.w"), "Stage")["width"] += 1


CHECKS = {"T1": ("t1-", t1, bad1), "T2": ("t2-", t2, bad2), "T3": ("t3-", t3, bad3), "T4": ("t4-", t4, bad4), "T5": ("t5-", t5, bad5), "T6": ("t6-", t6, bad6), "T7": ("t7-", t7, bad7),
          "T10": ("t10-", t10, bad10), "T11": ("t10-", t11, bad11)}


def refused(check, name, r):
    try:
        check(name, r)
    except AssertionError:
        return True
    return False


def looked_up():
    names = {p.name.rsplit("-ordinary", 1)[0].rsplit("-linked-exact", 1)[0] for p in (HERE / "cases/records").glob("*.jsonl")}
    n = len(list((HERE / "cases/records").glob("*.jsonl")))
    order = (HERE / "BUILD-ORDER.md").read_text(encoding="utf-8")
    assert (n, len(names)) == (112, 56) and "has 112 whole records of 56 starts" in order
    print("B1   %d files, %d starts" % (n, len(names)))
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "724fd4f1^{commit}"], capture_output=True, text=True).stdout.strip()
    old = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", "724fd4f0^{commit}"], capture_output=True, text=True).stdout.strip()
    assert commit.startswith("724fd4f1") and not old and "(724fd4f1, on `main`)" in order
    print("B2   724fd4f1 names a commit, 724fd4f0 names none")
    rows = {line.split("|")[1].strip(): line for line in order.splitlines() if line.startswith("| ") and line.split("|")[1].strip().isdigit()}
    assert sorted(map(int, rows)) == list(range(13)) and "freeze" not in rows["0"].split("not frozen")[0] and "The freeze" in rows["12"]
    print("B3   steps 0 to 12; step 0 binds by digests, step 12 is the freeze")
    ruled = {p.stem for p in (HERE / "cases/starts").rglob("*.json") if any("rules" in d for d in json.loads(p.read_text(encoding="utf-8"))["program"]["definitions"].values())}
    assert not [s for s in ruled for k in ("5", "6", "8", "11") if "`%s`" % s in rows[k]] and "`let-shared-division` |" in rows["11"], ruled
    places = {s: [k for k in rows if "`%s`" % s in rows[k]] for s in sorted(ruled)}
    assert places == {"matched-rule": ["10"], "ruled-call-refused": ["3"], "unmatched-after-division": ["10"]}, places
    print("B4   the starts with definitions by rules stand in reference steps only: %s" % places)
    dev = ROOT / "compiler/m2/development"
    plants = {f: sum(w in (dev / f).read_text(encoding="utf-8", errors="replace").lower() for w in ("reserv", "alloc", "storage")) for f in ("a1_form.py", "a1_kinds.py", "a1_case.py", "a1_order.py")}
    assert all(plants.values()), plants
    print("B5   the four files are there and speak of reservations or storage: %s" % ", ".join(plants))


def main():
    if "--write" in sys.argv:
        F.mkdir(exist_ok=True)
        for s in STARTS:
            (F / (s["start"] + ".json")).write_bytes((json.dumps(s, separators=(",", ":"), ensure_ascii=False) + "\n").encode())
    texts = {p.stem: p.read_bytes() for p in sorted(F.glob("*.json"))}
    assert set(texts) == {s["start"] for s in STARTS}
    records, bad = {}, 0
    for name, text in texts.items():
        for observer in ("ordinary", "linked-exact"):
            code, lines = evaluate.run(json.loads(text), observer)
            one = "".join(x + "\n" for x in lines).encode()
            two = subprocess.run(["node", str(HERE / "second-evaluator/e4.mjs"), observer], input=text, capture_output=True)
            assert code == two.returncode == 0 and one == two.stdout, "the two programs differ: %s %s" % (name, observer)
            records[name, observer] = [json.loads(x) for x in lines]
    for key, (stem, check, spoil) in CHECKS.items():
        held = caught = n = 0
        for (name, observer), r in records.items():
            if name.startswith(stem):
                n += 1
                held += not refused(check, name, r)
                other = copy.deepcopy(r)
                spoil(other)
                caught += refused(check, name, other)
        bad += held != n or caught != n
        print("%-4s %2d records of %d starts hold what the sentence says; altered, %d of %d are refused%s" % (key, held, n // 2, caught, n, "" if held == caught == n else "   WRONG"))
    looked_up()
    print("T8, T9 and T12 speak of texts, pages and images, not of records: see CHANGES.md")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
