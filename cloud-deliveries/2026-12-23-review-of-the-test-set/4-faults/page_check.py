"""The members that matter in each new record, worked out from the page by hand, against the unchanged evaluator. python3 -B page_check.py EVALUATOR DOCUMENTS"""
import json, subprocess, sys
from pathlib import Path
program, folder = sys.argv[1:]
def run(name, observer="linked-exact"):
    raw = Path(folder, name + ".json").read_bytes()[:-1]
    p = subprocess.run([program, "v/1", observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, [json.loads(l) for l in p.stdout.decode().splitlines()], p.stderr.decode()
def same(name, *pairs):
    for got, want in pairs: assert got == want, (name, got, want)
    print("as the page says:", name)

n = "cut-of-work-in-add-of-width-two"; c, r, _ = run(n); x = r[3]       # a=b=2, p=bits(12)=4, W=2+2+3+16+6=29, S={3}, C=5
same(n, (x["requested"], [29, 3]), (x["deficits"], [29, 0]), (x["fragments"][1]["width_evidence"]["possible_widths"], dict(kind="set", members=[3])), (r[4]["projection"]["stop"], dict(axis="work")))
n = "cut-of-work-in-sub-two-wider"; c, r, _ = run(n); x = r[3]          # a=3, b=1, p=bits(12)=4, W=3+1+3+16+8=31, S={2,3}
same(n, (x["requested"], [31, None]), (x["deficits"], [31, 0]), (x["fragments"][1]["width_evidence"]["possible_widths"], dict(kind="set", members=[2, 3])))
n = "stop-before-a-quote-inside-two-operations"; c, r, _ = run(n)       # the outer operation stands first
same(n, ([(q["site"], q["child"]) for q in r[1]["pending_primitives"]], [("d.x", "y"), ("d.y", "a")]), (r[1]["requested"], None), (r[2]["projection"]["stop"], dict(cause="c")))
n = "the-screen-passes-a-head-that-is-partly-a-variable"; c, r, e = run(n)
same(n, (c, 2), (r, []), ("analysis as a live primitive operand" in e, True))
n = "an-argument-paid-in-an-else"; c, r, _ = run(n)                     # the else's read, commit 3, pays for the argument
same(n, ([(q["paid_event"]["site"], q["paid_event"]["commit_ordinal"]) for q in r[5]["fragments"][0]["prepayment"]], [("d.e", 3)]), (r[-1]["projection"]["result"], 1))
n = "a-form-of-three-bytes-that-is-too-long"; c, r, e = run(n)
same(n, (c, 2), (r, []), ("invalid UTF-8" in e, True))
n = "sub-of-numbers-whose-low-parts-stand-the-other-way"; c, r, _ = run(n) # a=34, b=33, p=bits(138)=8, W=34+33+34+32+70=203
same(n, (r[-1]["projection"]["result"], 2**33 - 2**32 - 1), (r[3]["event_debit"], [203, 32]))
n = "an-origin-counts-the-visits-of-the-analysis"; c, r, _ = run(n)
o = [q["source"]["operands"][0]["origin"] for q in r if q.get("event") == "tuple" and q["site"] == "f.z"]
same(n, ([(q["site"], q["visit"], q["origin"]) for q in o], [("f.o", 1, "Q-CaseNone"), ("f.o", 2, "Q-CaseNone")]))
n = "a-let-of-a-call-counts-all-commits"; c, r, _ = run(n)              # entry, d.a, d.c, f.z: four commits before the binding, the call's is the third
same(n, (r[5]["source"]["bound_at_prefix"], 4), (r[5]["source"]["initializer_paid_event"]["commit_ordinal"], 3))
n = "stop-after-commit-in-a-subject"; c, r, _ = run(n)
same(n, ([q.get("transition", q.get("event", q["kind"])) for q in r], ["entry", "analysis-enter", "local", "analysis-subject-cut", "public-projection"]), (r[3]["stop"], r[2]["terminal"]["stop"]), (r[2]["terminal"]["commit"]["commit_ordinal"], 2))
n = "the-selection-names-a-definition-too"; c, r, _ = run(n)            # d.a is commit 2, f.a the fourth
same(n, (r[-1]["projection"]["selected_debit"], [1, 0]), (r[-1]["projection"]["available"], [998, 1000]))
