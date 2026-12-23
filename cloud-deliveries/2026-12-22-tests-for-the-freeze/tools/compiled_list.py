"""Which documents a compiled program takes today: COMPILED.md.  python3 -B compiled_list.py REPOSITORY"""
import concurrent.futures as cf, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools")); import compiled, observe
with tempfile.TemporaryDirectory() as t:
    c = compiled.Compiled(sys.argv[1], t); rows = [(p, json.loads(l)) for p in ("set", "more") for l in open(ROOT / p / "EXPECTED.jsonl", encoding="utf-8")]
    def one(x):
        p, r = x; a = c.answers(r["name"], (ROOT / p / (r["name"] + ".json")).read_bytes(), observe.OBSERVERS)
        if isinstance(a, str): return p, r["name"], "waits", r["today"]["linked-exact"]["ending"]
        w = [r["today"][o] for o in observe.OBSERVERS]; g = [(a[o][0], observe.digest(a[o][1]) if a[o][0] == 0 else None) for o in observe.OBSERVERS]
        same = all(x == (y["exit"], y["sha256"]) for x, y in zip(g, w)); return p, r["name"], ("runs, same records" if w[0]["exit"] == 0 or w[1]["exit"] == 0 else "refused by both") if same else "refused already, as decided" if r["labels"] else "DIFFERENT", r["today"]["linked-exact"]["ending"]
    with cf.ThreadPoolExecutor(4) as pool: got = list(pool.map(one, rows))
with open(ROOT / "COMPILED.md", "w", encoding="utf-8") as f:
    f.write("# The documents and the compiled programs of today\n\nSOURCE (run): built from compiler/m2 as it is, with gcc on Linux, production text; both observers; every byte of the records compared. A trial build, no conformance claim. Made by tools/compiled_list.py.\n\n| Outcome | set | more |\n|---|--:|--:|\n")
    for k in ("runs, same records", "refused by both", "refused already, as decided", "waits", "DIFFERENT"): f.write("| %s | %d | %d |\n" % (k, *(sum(g[0] == p and g[2] == k for g in got) for p in ("set", "more"))))
    f.write("\n\"Runs\" includes reports of one ground. A document with rules that is refused for another reason is refused by both.\n")
    for k, h in (("waits", "Waiting for rules in the compiler"), ("runs, same records", "Run today with the same records"), ("refused by both", "Refused by both"), ("refused already, as decided", "Refused already, as decided; the evaluator of today runs them")): 
        f.write("\n## %s\n\n" % h + "\n".join("- %s: %s" % (p, ", ".join("%s (%s)" % (g[1], g[3]) if k == "waits" else g[1] for g in got if g[0] == p and g[2] == k) or "none") for p in ("set", "more")) + "\n")
print(*[(k, sum(g[2] == k for g in got)) for k in sorted({g[2] for g in got})]); sys.exit(any(g[2] == "DIFFERENT" for g in got))
