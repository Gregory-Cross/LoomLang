#!/usr/bin/env python3
"""Where does the text of each message stand in the repository, outside the evaluator's own source?
usage: python3 -I frozen_census.py REPOSITORY   (tracked files, read only)"""
import collections, json, pathlib, re, subprocess, sys
R = pathlib.Path(sys.argv[1])
# message -> (source file, literal in the source, literal searched elsewhere)
M = [("unknown member", "program.ml", "unknown member"), ("missing member", "program.ml", "missing member"),
     ("expected a natural", "program.ml", "expected a natural"), ("unexpected byte", "json_in.ml", "unexpected byte"),
     ("noncanonical natural", "json_in.ml", "noncanonical natural"), ("expected ',' or '}'", "json_in.ml", "expected ',' or '}'"),
     ("expected '\"'", "json_in.ml", "expected '\""), ("repeated member", "json_in.ml", "repeated member"),
     ("unknown pool entry form", "program.ml", "unknown pool entry form"), ("literal outside the pool", "program.ml", "literal outside the pool"),
     ("unknown definition", "program.ml", "unknown definition"), ("unknown site", "program.ml", "unknown site "),
     ("unknown site form", "program.ml", "unknown site form"), ("unknown E3 primitive", "program.ml", "unknown E3 primitive"),
     ("unknown B8 primitive", "program.ml", "unknown B8 primitive"), ("pre-entry faults", "program.ml", "pre-entry faults"),
     ("unadmitted-handle", "program.ml", "unadmitted-handle"), ("visit-zero", "program.ml", "visit-zero"),
     ("unknown-occurrence", "program.ml", "unknown-occurrence")]
files = [f for f in subprocess.run(["git", "-C", str(R), "ls-files", "-z"], capture_output=True).stdout.decode().split("\0")
         if f and not f.startswith(("cloud-deliveries/", "dot-deliveries/"))]
text = {}
for f in files:
    p = R / f
    if p.is_file() and p.stat().st_size < 30_000_000: text[f] = p.read_bytes()
def kind(f):
    if f.startswith("reference/ocaml/src/"): return "SOURCE"
    if "/frozen/" in f: return "frozen"
    if f.endswith((".py", ".ml", ".js", ".mjs", ".rs", ".c")): return "code"
    if f.endswith((".json", ".jsonl", ".stderr", ".stdout", ".txt")): return "data"
    return "page"
print(len(text), "files read")
sites = {}
g = json.loads(text["reference/ocaml/src/guard-sites.json"])["modules"]
for m, v in g.items(): sites.setdefault(m, []).extend(s["range"][0] for s in v["sites"])
for m in ("program", "admission"): sites.setdefault(m + ".ml", []).extend(s["start"] for s in json.loads(text[f"reference/ocaml/src/{m}-sites.json"])["sites"])
for name, src, lit in M:
    esc = lit.replace('"', '\\"').encode()
    by = collections.defaultdict(list)
    for f, b in text.items():
        if f.startswith("reference/ocaml/src/"): continue
        n = b.count(lit.encode()) + (b.count(esc) if esc != lit.encode() else 0)
        if n: by[kind(f)].append(f"{f}:{n}")
    b = text["reference/ocaml/src/" + src]
    at = [m.start() for m in re.finditer(re.escape(lit.encode()), b)]
    later = sum(1 for s in sites.get(src, []) if at and s > at[0])
    print(f"\n## {name} | {src}, {len(at)} places | probe and guard sites after the first: {later} | "
          + ", ".join(f"{k} {len(v)}" for k, v in sorted(by.items())))
    for k in ("code", "data"):
        for x in by[k]: print("   ", k, x)
    for d, n in collections.Counter("/".join(x.split("/")[:6]) for x in by["frozen"]).items(): print("    frozen", d, n)
