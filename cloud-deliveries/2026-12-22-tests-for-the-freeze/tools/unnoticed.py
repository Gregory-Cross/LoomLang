"""Which faults no document, or no document of a set, notices.  python3 -B unnoticed.py FAULTS.jsonl MATRIX... [-- PREFIX of the names that count]"""
import json, sys
a = sys.argv[1:]; prefix = a[a.index("--") + 1] if "--" in a else ""; a = a[:a.index("--")] if "--" in a else a
F = {r["id"]: r for r in map(json.loads, open(a[0], encoding="utf-8"))}; M = {r["id"]: r["noticed"] for p in a[1:] for r in map(json.loads, open(p))}
for i, f in F.items():
    if i not in M: continue
    mine = [n for n in M[i] if n.startswith(prefix)]
    if not mine: print(i, f["breaks"], f["title"], "| others:", list(M[i])[:4])
print(len(M), "judged;", sum(not M[i] for i in M), "unnoticed by all")
