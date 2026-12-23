"""Descriptor of E3 against EDITION.md and against the files its source hashes name. Reads only.

usage: python3 -B pages.py REPOSITORY [--plant]     (--plant changes one member at a time and expects a finding for each)"""
import copy, hashlib, json, re, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]); e3 = root / "compiler/m2/editions/E3"
page = (e3 / "EDITION.md").read_text(encoding="utf-8"); lines = page.split("\n")
raw = (e3 / "descriptor.json").read_bytes(); D = json.loads(raw)
git = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, check=True).stdout

def table(first, last): return [[c.strip() for c in l.strip("|").split("|")] for l in lines[first - 1:last]]
def check(d):
    """Structural comparison; returns the differences."""
    bad = []
    def same(what, a, b):
        if a != b: bad.append((what, a, b))
    rows = {}
    for name, price, rule in table(23, 47):
        kind = price if price in ("structural", "pre-entry") else "event"
        rows[name] = dict(kind=kind, price=None if kind != "event" else price.split(" / "), rule=rule)
    for n in sorted(set(rows) | set(d["rows"])): same("row " + n, d["rows"].get(n), rows.get(n))
    both = re.search(r"Both names cover (.*?)\.", lines[8])[1].replace(" and ", ", ").split(", ")
    for p, extra, count in (("a3a-pair", [], 22), ("a3b-pair", ["analysis", "rule-selection"], 25)):
        q = d["profiles"][p]
        same(p + " forms", sorted(q["forms"]), sorted(both + extra))
        same(p + " rows", q["rows"], sorted({r for f in q["forms"] for r in d["prerequisites"][f]}))
        same(p + " count", len(q["rows"]), count); same(p + " manifest", q["meaning_manifest"], bool(extra))
    same("gain of a3b", set(d["profiles"]["a3b-pair"]["rows"]) - set(d["profiles"]["a3a-pair"]["rows"]), {"choice.analysis", "match.heads", "match.unmatched"})
    word = dict(export="export", selection="selection", handle="handle", declaration="declaration", constructor="constructor", occurrence="occurrence", definition="definition")
    causes = {}
    for category, cause, locus, extras in table(81, 98):
        for c in cause.split(" or "): causes[category, c] = (locus, extras)
    mine = {(k, c): v for k, m in d["preentry"]["loci"].items() for c, v in m.items()}
    same("causes", set(mine), set(causes))
    for k in set(mine) & set(causes):
        locus = causes[k][0]
        said = {x for x in re.findall(r"[a-z-]+(?=\()", locus)}
        text = mine[k].replace("literal", "literal ").replace("analysis occurrence or ruled definition", "occurrence or definition")
        named = {x for x in said if re.search(r"\b" + x + r"\b", text)}
        same("locus " + k[1], named, said)
        same("pattern place " + k[1], "+ pattern" in mine[k], "payload_depth" in locus)
        same("branch place " + k[1], "+ branch" in mine[k], "position" in causes[k][1])
    same("after", d["schedule"]["object"]["after"], re.findall(r'"([^"]+)"', lines[121])[:3])
    stages = dict(re.findall(r'For "(\w+)" use scheduled_stage "(\w+)"', lines[121])); same("stages", d["schedule"]["scheduled_stage"], stages)
    same("no stage before quote", 'For "before-quote" omit scheduled_stage' in lines[121], True)
    same("priority", "[" + ",".join(d["priority"]) + "]" in lines[123], True)
    c = d["contract"]
    def span(text): return [n for a, b in re.findall(r"(\d+)(?:–(\d+))?", text) for n in range(int(a), int(b or a) + 1)]
    for line, piece in (("25", "A-3a"), ("26", "A-3b")):
        want = {b: span(g) for b, g in re.findall(r"(B\d+) (G[\dG–,]+)", c[line])}
        same("population " + piece, d["populations"][piece], {b: span(g.replace("G", "")) for b, g in re.findall(r"(B\d+) (G[\dG–,]+)", c[line])}); assert want
    same("30 and 82", [sum(map(len, d["populations"][p].values())) for p in ("A-3a", "A-3b")], [int(x) for x in re.findall(r"adds (\d+)", lines[139])])
    same("choices", d["offer"]["choices"], {k: int(v) for k, v in re.findall(r"(\w+)/(\d)", lines[12])})
    same("bytes", format(d["offer"]["limits"]["bytes"], ",") in lines[10], True)
    same("bounds 100,000", set(d["offer"]["bounds"].values()), {100000}); same("three bounds", len(d["offer"]["bounds"]), 3)
    same("R and construction", [d["compare"]["R"], d["compare"]["T"], d["compare"]["construction"]], [3, "4p", 2] if "Compare uses R=3 and T=4p, pays construction 2 once" in lines[48] else None)
    same("order", d["compare"]["order"], re.search(r"for (less), (equal) or (greater)", lines[48]).groups() and ["less", "equal", "greater"])
    same("widths", [d["widths"]["m"], d["widths"]["p"].replace("*", "")], re.findall(r"m=(max\(a,b\)), p=(bits\(2\(a\+b\+2\)\))", lines[18]) and ["max(a,b)", "bits(2(a+b+2))"])
    for r, v in d["row_sources"].items():
        for n in v["S3R3"]: same("S3 line " + str(n), str(n) in c, True)
        same("price source " + r, v["price"] is None, d["rows"].get(r, {}).get("kind") != "event")
    return bad
bad = check(D); print("structure:", len(bad), "differences", bad)
canonical = (json.dumps(D, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
print("canonical bytes", canonical == raw, "digest in EDITION.md", hashlib.sha256(raw).hexdigest() in page)

# Sentences of /contract that also stand in EDITION.md, and near copies.
norm = lambda s: re.sub(r"[*`“”]", "", s).strip()
split = lambda t: [norm(s) for s in re.split(r"(?<=[.])\s+", t) if len(norm(s)) > 25]
edition = {s for l in lines for s in split(l)}; exact, near = [], []
import difflib
words = {s: s.split() for s in edition}
for k, t in D["contract"].items():
    for s in split(t):
        if s in edition: exact.append((k, s)); continue
        w = s.split(); best = max(edition, key=lambda e: len(set(words[e]) & set(w)) / max(len(words[e]), len(w)))
        r = difflib.SequenceMatcher(None, w, words[best]).ratio()
        if r > .6: near.append((round(r, 2), k, s, best))
print("contract sentences word for word in EDITION.md:", len(exact), "near copies:", len(near))
for x in exact: print("  same", x)
for x in sorted(near, reverse=True): print("  near", x)

# Which file of the history has the bytes that a source hash names?
want = {v["sha256"]: k for k, v in D["sources"].items()}; want[D["predecessor"]] = "predecessor"
names = {}
for l in git("rev-list", "--all", "--objects").decode().split("\n"):
    h, _, p = l.partition(" ")
    if p.rsplit("/", 1)[-1] in ("PROGRAM-INPUT.md", "program.ml", "a1_compare.py", "descriptor.json", "OUTPUT_BINDINGS.json"): names[h] = p
found = {}
for h, p in names.items():
    k = want.get(hashlib.sha256(git("cat-file", "blob", h)).hexdigest())
    if k: found[k] = (p, h)
print("sources with bytes in this repository:", {k: (p, h[:10]) for k, (p, h) in found.items()})
print("not in this repository:", sorted(set(want.values()) - set(found)))
old = git("cat-file", "blob", found["PI"][1]).decode().split("\n"); now = (root / "reference/ocaml/PROGRAM-INPUT.md").read_text(encoding="utf-8").split("\n")
print("PI numbers of EDITION.md: line, start in the pinned file, start in today's file")
for n in (15, 19, 31, 53): print("  ", n, "|", old[n - 1][:70], "|", now[n - 1][:70])
moved, kept = {}, 0
for r, v in D["row_sources"].items():
    for l in (v["predecessor"] or {}).get("locations", []):
        cut = lambda rev: git("show", rev + ":" + l["file"]).decode().split("\n")[l["line"] - 1:l["through"]]
        if cut("dee02ea") == cut("HEAD"): kept += 1
        else: moved.setdefault((l["file"], l["line"]), (cut("dee02ea")[0][:80], cut("HEAD")[0][:80]))
print("row_sources locations with the same text at dee02ea and today:", kept, "; moved numbers:", len(moved))
for k, v in sorted(moved.items()): print("  ", k, v)
if "--plant" in sys.argv:
    def plant(*path, value):
        d = copy.deepcopy(D); x = d
        for p in path[:-1]: x = x[p]
        x[path[-1]] = value; return len(check(d))
    for path, value in ((("rows", "get.inside", "price", 0), "3+bits(i)"), (("rows", "let", "rule"), "x"), (("prerequisites", "sub"), ["sub.natural"]),
            (("preentry", "loci", "admission", "rule-head-arity"), "definition"), (("schedule", "scheduled_stage", "hold"), "hold"), (("populations", "A-3a", "B11"), [22]),
            (("offer", "choices", "truth"), 3), (("compare", "construction"), 3), (("profiles", "a3a-pair", "meaning_manifest"), True), (("row_sources", "let", "S3R3", 0), 18)):
        n = plant(*path, value=value); print("plant", "/".join(map(str, path)), "->", n, "differences"); assert n
