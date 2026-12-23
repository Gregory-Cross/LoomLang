"""python3 -B proposed.py DOCUMENTS BYTE-CASES REF : the two misnamed documents under a3b-pair, and the page's own trials for five untested causes"""
import sys, json, subprocess
import desk
D, B, REF = sys.argv[1:4]


def show(name, d):
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    e, c, t, w = desk.answer(b, "ordinary")
    q = subprocess.run([REF, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    print(name, "->", e, w, "| built evaluator exit", q.returncode, "same record" if t and q.stdout == t.encode() else q.stderr.decode()[:60])


for n in ("report-an-empty-rule-list", "two-grounds-a-repeated-branch-of-no-choice"):
    d = json.loads(desk.load(D + "/" + n + ".json"))
    d["context"]["descriptors"]["profile"] = "a3b-pair"
    show(n + " under a3b-pair", d)
want = {"duplicate-choice-declaration", "root-case-number-out-of-range", "undeclared-analysis-choice", "branch-number-out-of-range", "empty-rule-definition"}
for r in json.load(open(B))["reports"]:
    c = json.loads(r["expected_line"])["report"]
    if c["cause"] in want or c["locus"]["kind"] in ("builtin", "definition"):
        show(r["offer"]["start"] + " " + c["cause"] + " " + c["locus"]["kind"], r["offer"])
