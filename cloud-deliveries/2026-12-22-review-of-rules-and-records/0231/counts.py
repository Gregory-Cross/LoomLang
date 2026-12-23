"""Recount the stated numbers of 0231 from the pages at the pin and from the delivered files. usage: python3 -B counts.py"""
import collections, hashlib, json, re, subprocess
from common import *
PIN = "1ed640407fbb42eec97961bb06c82008104670e8"
show = lambda p, c=PIN: subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"], capture_output=True, check=True).stdout
E3, PI = "compiler/m2/editions/E3/EDITION.md", "reference/ocaml/PROGRAM-INPUT.md"
WORDS = "must only exactly never none no omit cannot limit limits bound bounds require required requires reject rejects refuse refuses refusal".split()
def tokens(l): return [w.lower() for w in re.split(r"[^A-Za-z0-9_]+", l) if w]
def marks(l):
    t = tokens(l); s = set(t) & set(WORDS)
    for a, b in (("at", "most"), ("may", "not"), ("must", "not")):
        if re.search(rf"(?<!\w){a} {b}(?!\w)", l, re.I): s.add(a + " " + b)
    if "must not" in s and "must" not in s: s.add("must")
    return s
def modal(l): return sum(t in ("must", "only", "exactly", "no") for t in tokens(l)) + len(re.findall(r"(?<!\w)at most(?!\w)", l, re.I))
for c in (PIN, "9485e685588adab3aa95dece386ba0d9df7aff95"):
    L = [l for p in (E3, PI) for l in show(p, c).decode().splitlines() if l.strip()]
    m = [marks(l) for l in L]; o = [modal(l) for l in L]
    print(c[:7], "nonblank", len(L), "keyword lines", sum(map(bool, m)), "marks", sum(map(len, m)), "modal", sum(o), "on", sum(map(bool, o)))
C = json.load(open(DOT + "/SOURCE-CENSUS.json")); M = json.load(open(DOT + "/MODAL-INDEX.json"))
print("census file", len(C), sum(bool(r["keywords"]) for r in C), sum(len(r["keywords"]) for r in C), "modal file", len(M), len({(r["source"], r["line"]) for r in M}))
src = {"E3": show(E3).decode().splitlines(), "PI": show(PI).decode().splitlines()}
print("census lines with a wrong hash", sum(hashlib.sha256(src[r["source"]][r["line"] - 1].encode()).hexdigest() != r["line_sha256"] for r in C))
K = json.load(open(DOT + "/DESK-CASES.json")); R = json.load(open(DOT + "/DESK-RESULTS.json")); X = json.load(open(DOT + "/OBSERVER-CROSSCHECK.json"))
kinds = collections.Counter(p["expected_kind"] for p in K["pairs"]); causes = {p["expected_cause"] for p in K["pairs"] if p["expected_kind"] == "pre-entry"}
print("pairs", len(K["pairs"]), dict(kinds), "controls", len(K["controls"]), "contrasts", len(K["overlaps"]), "decisions", 2 * len(K["pairs"]) + len(K["controls"]) + len(K["overlaps"]), "cross", len(X), "causes in pairs", len(causes))
table = {w for l in src["E3"][78:98] for w in re.split(r" or ", l.split("|")[2].strip()) if l.startswith("|") and "-" in w and not w.startswith("---")}
print("causes in E3 79-98", len(table), "in no pair", sorted(table - causes)); diag = open(DOT + "/DIAGNOSTICS.md").read()
print("table causes absent from DIAGNOSTICS.md", [w for w in table if f"| {w} |" not in diag])
ch = show("compiler/m2/machine/choices.py").decode(); cs = set(re.findall(r'"([a-z-]+)"', ch.split("CAUSES = frozenset({")[1].split("})")[0])); used = set(re.findall(r'(?:Ground\("[a-z]+",|arm\()\s*"([a-z-]+)"', ch)) | set(re.findall(r'\("([a-z-]+)", name in', ch))
print("choices.py causes", len(cs), "raised in its code", len(used & cs), "all in the table", cs <= table)
b = json.load(open(DOT + "/OUTPUT_BINDINGS.json")); print("output bindings wrong", [f["path"] for f in b["files"] if hashlib.sha256(open(f"{DOT}/{f['path']}", "rb").read()).hexdigest() != f["sha256"]], "of", len(b["files"]))
i = json.load(open(DOT + "/INPUT_BINDINGS.json")); print("input bindings wrong", [f["path"] for f in i["files"] if hashlib.sha256(show(f["path"])).hexdigest() != f["sha256"]], "of", len(i["files"]))
h = open(DOT + "/HANDOFF.md").read(); print("handoff hashes right", all(hashlib.sha256(open(f"{DOT}/{n}", "rb").read()).hexdigest() in h for n in ("FREEZE.md", "SOURCE-CENSUS.json", "desk_model.py")))
print("rows of FREEZE", len(re.findall(r"^\| C\d\d ", open(DOT + "/FREEZE.md").read(), re.M)), "symbolic rows", len(re.findall(r"^\| S\d\d ", open(DOT + "/SYMBOLIC-OBLIGATIONS.md").read(), re.M)))
