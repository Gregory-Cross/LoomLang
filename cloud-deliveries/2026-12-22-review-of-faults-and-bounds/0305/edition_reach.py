"""Does the list of forms see what the edition's own start documents show? python3 -B edition_reach.py REPO REF"""
import collections, glob, json, sys
from documents import evaluate
import forms
c = collections.Counter(); files = 0
for f in sorted(glob.glob(sys.argv[1] + "/compiler/m2/editions/E3/*/*.json")):
    text = open(f, "rb").read(); code, out, _ = evaluate(sys.argv[2], text, "linked-exact"); files += 1
    if code == 0: c.update(forms.forms(json.loads(text), [json.loads(l) for l in out.splitlines()], "linked-exact"))
author = {l.split("\t")[0] for l in open("REACH.tsv").read().splitlines()[1:] if l.split("\t")[1] == "0"}
print("documents", files, "forms seen", len(c), "of", len(forms.ALL), "| never in 0305 but seen here:", "; ".join("%s %d" % (g, c[g]) for g in forms.ALL if g in author and c[g]))
