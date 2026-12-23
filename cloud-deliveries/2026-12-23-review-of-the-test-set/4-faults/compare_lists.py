"""Which edits of the author's list lie at the same place as one of ours. python3 -B compare_lists.py AUTHOR_FAULTS OURS EVALUATOR_SOURCES COMPILER_TREE"""
import json, sys
author, ours, ev, tree = sys.argv[1:]
A = [json.loads(l) for l in open(author, encoding="utf-8")]
base = {}
def text(side, f):
    p = ev + "/" + f if side == "evaluator" else tree + "/compiler/m2/" + f
    if p not in base:
        try: base[p] = open(p, newline="", encoding="utf-8").read()
        except OSError: base[p] = ""
    return base[p]
def span(side, f, old, new, line=None):
    body = text(side, f)
    i = body.find(old)
    if line and i >= 0:  # an edit with a line number: the occurrence nearest to that line
        want, at = sum(len(l) + 1 for l in body.split("\n")[:line-1]), i
        while at >= 0:
            if abs(at - want) < abs(i - want): i = at
            at = body.find(old, at + 1)
    if i < 0: return None
    a = b = 0
    while a < min(len(old), len(new)) and old[a] == new[a]: a += 1
    while b < min(len(old), len(new)) - a and old[-1-b] == new[-1-b]: b += 1
    return i + a, i + len(old) - b
spans, lost = [], 0
for a in A:
    for e in a["edits"]:
        if a["side"] == "decided": continue
        texts = [t for t in e if isinstance(t, str)]
        if len(texts) < 3: lost += 1; continue
        s = span(a["side"], *texts[:3], next((n for n in e if type(n) is int), None))
        if s: spans.append((a, e, s))
        else: lost += 1
print(len(spans), "edits placed,", lost, "not found in today's text")
for l in open(ours, encoding="utf-8"):
    x = json.loads(l); s = span(x["side"], x["file"], x["old"], x["new"])
    print("##", x["id"], x["expect"][:90])
    near = {(a["id"], (a["title"][:110] + " | " + repr([t for t in e if isinstance(t, str)][2])[:110]), max(0, t[0]-s[1], s[0]-t[1])) for a, e, t in spans if a["side"] == x["side"] and e[0] == x["file"] and t[0]-30 <= s[1] and s[0]-30 <= t[1]}
    for n in sorted(near, key=lambda n: n[2])[:6]: print("     ", *n)
