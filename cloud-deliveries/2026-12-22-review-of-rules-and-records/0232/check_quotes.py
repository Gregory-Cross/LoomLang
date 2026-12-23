"""Checks each quotation of the result against the page at the pin and at the review commit; checks the input digests.
usage: python3 -B check_quotes.py REPO PACKAGE_DIR"""
import hashlib, json, subprocess, sys
repo, src = sys.argv[1:]
PIN, NOW = "1ed640407fbb42eec97961bb06c82008104670e8", "9485e685588adab3aa95dece386ba0d9df7aff95"
def show(c, p):
    r = subprocess.run(["git", "-C", repo, "show", c + ":" + p], capture_output=True); return r.stdout if r.returncode == 0 else None
D, V, X = "docs/design/DESIGN.md", "docs/spec/evaluator/", "compiler/m2/editions/E3/EDITION.md"
Q = [(D, 15, 27, "A finite check establishes the cases it covers and no more (§23.2)."), (D, 723, 736, "a claim never says more than its statement."),
 (D, 738, 747, "No separate status is stored."), (D, 752, 755, "Without one the result is a yes for the enumerated set, by name."), (D, 754, 754, "Without one the result is a yes for the enumerated set, by name."),
 (D, 757, 766, "A positive reading needs finite, grounded support."), (D, 797, 797, "They are not points on one scale."),
 (D, 799, 811, "Rows 1 and 4 are approved for the distinction between the checker’s answer and the statement checked."),
 (D, 1098, 1098, "A build relies on runs it made or replayed; naming a build alone authenticates nothing."), (D, 1615, 1636, "Every claim is about a graph."),
 (D, 1615, 1636, "That the graph says what the text says is a claim."), (D, 1647, 1648, "Agreement on valid certificates shows nothing about a checker that accepts everything."),
 (D, 1652, 1669, "Eval settles only"), (D, 1652, 1669, "the program's soundness"), (D, 1664, 1664, "Eval settles only"), (D, 2750, 2750, "What authenticates a run record's binding to the build it names?"),
 ("docs/design/FRONT-PAGE.md", 57, 66, "evidence (what is known and why)"), (V + "CERTIFICATE.md", 3, 15, "Syntactic totality of the body settles only part (3)."),
 (V + "EVIDENCE.md", 3, 72, "A foreign run without B0 replay cannot settle the membership for B0."), (V + "RESULT.md", 3, 17, "An accepting record alone supplies no checked-action totality, literal-check execution or field-admission proof."),
 (V + "OBSERVATION.md", 29, 31, "A field outside F is *not checked*."), (V + "OUTCOME.md", 52, 69, "Uncontrolled evidence cannot certify a clean stop."),
 ("reference/ocaml/PROGRAM-INPUT.md", 75, 211, "A certificate start asks for the "), (X, 120, 128, "Never turn incomplete into return.")]
for p, a, b, q in Q:
    out = []
    for c in (PIN, NOW):
        ls = show(c, p).decode().split("\n"); out.append([i for i, l in enumerate(ls, 1) if q in l])
    print("ok " if any(a <= i <= b for i in out[0]) else "NOT", p.split("/")[-1], "%d-%d" % (a, b), "| at pin", out[0], "| now", out[1], "|", q[:60])
print("planted misquote found:", [i for i, l in enumerate(show(PIN, D).decode().split("\n"), 1) if "Every claim is about a text." in l])
for f in json.load(open(src + "/INPUT_BINDINGS.json"))["files"]:
    b = show(f["commit"], f["path"]); n = show(NOW, f["path"])
    print(f["path"], "NOT CHECKED: commit not in this clone" if b is None else ("digest and size agree" if (hashlib.sha256(b).hexdigest(), len(b)) == (f["sha256"], f["bytes"]) else "DIFFERENT"), "| unchanged at review commit:" , None if b is None else b == n)
