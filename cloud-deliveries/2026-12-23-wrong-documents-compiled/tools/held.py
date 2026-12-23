"""python3 held.py REPORT-OF-MAIN.json > ../RULES-HELD.md     the table of rules by station, from document_rules.json and from the standing test's report on unpatched main"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "standing"))
import wrong_documents as docs

table = json.loads((HERE / "standing/document_rules.json").read_text(encoding="utf-8"))
main = defaultdict(set)
for r in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")):
    if m := re.match(r"GAP (\w+) ([\w-]+): (.*) \((ordinary|linked-exact)\)$", r["case"]):
        main[m[1], docs.edition(m[2])].add((m[2], m[3]))
text = {m[1]: m[2] for m in re.finditer(r"^\| (\w\d\d) \| (.*?) \| [-Rr/*]+ \|", (HERE / "RULES-OWN.md").read_text(encoding="utf-8"), re.M)}
rows = defaultdict(lambda: [0] * 9)
for name, start in table["starts"].items():
    letters = [w for r in start["letters"] for w in [r.split()[0]] * int(r.split()[1])]
    for (rule, _, _), w in zip(docs.wrong(name), letters):
        if rule == "right" or w[:2] != "RR":
            continue
        c = rows[rule, docs.edition(name)]
        c[0] += 1
        c[1] += w[2] != "-"
        c[2] += w[3] != "-"
        c[3] += w[2] != "-" or w[3] != "-"
        c[4] += w[4] in "RSB"
        c[5] += w[5].isupper()
        c[6] += w[5:] == "RR"
        c[7] += w[2:4] != "--" or w[5:].upper() == "RR"
        c[8] += "B" in w[2:4]
print("""# Which station holds which rule

SOURCE, counted by `tools/held.py` from `standing/document_rules.json`: main f2d9b048 with F1, F2 and `patches/E1-rest.patch`. Only documents that the evaluator refuses for both observers. The last column is main without the patches.

- **Writer**: refused by `a1_emit.prepare` or by `a1_bundle.bundle` (the two numbers in brackets). A Python error counts as refused here, and stands apart in REPORT.md.
- **Gate**: its reader, resolver or judge asked alone. Edition 1 has none.
- **Image**: an offer written by hand, past writer and gate, sent to the image of the right start: refused / could show the fault. `-`: the fault is in the program, which no offer has.
- **Alone**: the only station that holds the rule. **No** would be a rule that nobody holds.

| Rule | Text | Edition | Documents | Writer (prepare, bundle) | Gate | Image | Alone | Gaps on main |
|---|---|---|---|---|---|---|---|---|""")
for (rule, ed), c in sorted(rows.items()):
    if c[7] != c[0]:
        alone = "**No**"
    else:
        full = [n for n, x in (("writer", c[3] == c[0]), ("gate", ed > 1 and c[4] == c[0]), ("image", c[5] == c[6] == c[0])) if x]
        alone = full[0] if len(full) == 1 else "" if full else "no one of them alone"
    said = text.get(rule, "").split(". ")[0].split(":")[0][:90]
    print(f"| {rule} | {said} | {ed} | {c[0]} | {c[3]} ({c[1]}, {c[2]}) | {'-' if ed == 1 else c[4]} | {'-' if not c[5] else f'{c[6]}/{c[5]}'} | {alone} | {len(main[rule, ed]) or ''} |")
