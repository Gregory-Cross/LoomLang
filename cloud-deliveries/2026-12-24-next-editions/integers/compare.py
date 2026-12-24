"""My 30 answers against the page-only reader and dot's model, and which of dot's 13 planted faults the 30 notice.
usage: python3 compare.py FOLDER_WITH_intmodel.py   (intmodel.py is model.py of dot/0632, unchanged)"""
import csv, pathlib, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import intmodel as M
here = pathlib.Path(__file__).resolve().parent
rows = lambda n: {r["id"]: r for r in csv.DictReader(open(here / n, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)}
q, mine, read = rows("questions.tsv"), rows("mine.tsv"), rows("reader.tsv")
same = [k for k in q if (mine[k]["W"], mine[k]["C"]) == (read[k]["W"], read[k]["C"])
        and (k in ("11", "23") or mine[k]["result"].replace("(T())", "") == read[k]["result"].replace("(T())", ""))]
print("reader and I agree on", len(same), "of 30; else:", [k for k in q if k not in same])
print("compared by eye: 11 and 23, refusals told in words; same deficits (construction 1; work 276, construction 2..257)")
def model(plant=None):
    out = {}
    for k, r in q.items():
        if r["op"] in ("add", "get"): continue
        out[k] = [M.run_case(r, c, plant) for c in (("A", "B") if mine[k]["result"].startswith("A ") else ("-",))]
    return out
def fits(k, got):
    w, c = " | ".join(g[1] for g in got), " | ".join(g[2] for g in got)
    res = k in ("11", "23") or mine[k]["result"].replace("A ", "").replace("B ", "") == " | ".join(g[0].replace("(T())", "") for g in got)
    return res and (w, c) == (mine[k]["W"], mine[k]["C"])
ok = model(); print("dot's model and I agree on", sum(fits(k, g) for k, g in ok.items()), "of", len(ok), "that it can take", [k for k, g in ok.items() if not fits(k, g)])
for p in ("truncate-sub","truncate-div","divisor-signed-rem","truncate-shr","magnitude-bits","promote-mixed","omit-sign-cell","swap-div-children","partial-debit","negative-zero","copies-zero-dividend","reserve-as-construction","magnitude-order"):
    print(f"  planted {p:<24} noticed by", [k for k, g in model(p).items() if g != ok[k]] or "none")
