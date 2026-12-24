#!/usr/bin/env python3
"""python3 pack.py SCRATCH OUT: the counts by kind as a table, and all rows of all runs in one packed file without the paths of this machine."""
import collections, glob, json, lzma, pathlib, sys
S, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); KINDS = "same|both refused|broken off|different|not finished|no text|frame refused|not compiled".split("|")
table = ["part\tcompiler\tgroup\t" + "\t".join(KINDS)]; rows = []
for part, folder in (("all starts", "res"), ("sanitizers, small set", "res3"), ("pcc with 3-no-assignment-member.patch", "res4"), ("deep", "res5")):
    for f in sorted(glob.glob(str(S / folder / "*.jsonl"))):
        if f.split("/")[-1] in ("times.jsonl", "through.jsonl", "stack-deep.jsonl"): continue
        c = collections.defaultdict(collections.Counter)
        for l in open(f):
            r = json.loads(l); rows.append(json.dumps(dict(r, part=part)).replace(str(S), "SCRATCH")); name = r["config"].replace(",", " ")
            c[r["group"]].update([x["kind"] for x in r["runs"].values()] if r["kind"] == "run" else [r["kind"]] * 1)
        for g, k in c.items(): assert set(k) <= set(KINDS), k; table.append("\t".join([part, name, {"forty": "forty" if part != "deep" else "deep", "e4": "edition 4"}[g], *(str(k[x]) for x in KINDS)]))
(O / "counts.tsv").write_text("\n".join(table) + "\n"); (O / "runs.jsonl.xz").write_bytes(lzma.compress("\n".join(rows).encode()))
