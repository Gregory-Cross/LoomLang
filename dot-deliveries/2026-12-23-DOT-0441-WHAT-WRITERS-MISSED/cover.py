import csv,itertools
from pathlib import Path
rows=list(csv.DictReader(Path(__file__).with_name("COVERAGE.tsv").open(),delimiter="\t"))
choices="FSTBVHRPA"
def measure(rs):
    threshold=(4*len(rs)+4)//5
    for k in range(len(choices)+1):
        vals=[]
        for c in itertools.combinations(choices,k):
            n=sum(bool(set(c)&set(r["choices"].split(","))) for r in rs)
            vals.append((n,"".join(c)))
        best=max(n for n,c in vals)
        if k<=3 or best>=threshold: print(k,best,len(rs),[c for n,c in vals if n==best])
        if best>=threshold: return
measure(rows)
for card in sorted({r["card"] for r in rows}):
    print("omit",card);measure([r for r in rows if r["card"]!=card])
