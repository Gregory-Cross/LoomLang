"""Digests that files of a tree name of one another: the set's list, checks.json, the page's table of files. usage: seal.py TREE"""
import hashlib, re, sys
from pathlib import Path
E = Path(sys.argv[1])/"compiler/m2/editions/E4"; T = E/"tests"; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
names = "KEYS.tsv README.md SET.tsv expected.tsv records.jsonl.xz run.py run_test.py starts.jsonl".split()
(T/"SHA256SUMS").write_bytes("".join(sha(T/n)+"  "+n+"\n" for n in names).encode())
c = (E/"checks.json").read_bytes().decode(); (E/"checks.json").write_bytes(re.sub(r"[0-9a-f]{64}", sha(E/"descriptor.json"), c).encode())
t = (E/"EDITION.md").read_bytes().decode()
for f in ("MEMBERS.md", "DIVISION-PRICE.md", "descriptor.json"):
    t, n = re.subn(r"(\(%s\) \| `)[0-9a-f]{64}" % re.escape(f), lambda m: m[1]+sha(E/f), t); assert n == 1, f
(E/"EDITION.md").write_bytes(t.encode())
L = Path(sys.argv[1])/"reference/lean/E4/checks/pins.json"
if L.exists():      # the Lean text names the four files that it was read against
    t = L.read_bytes().decode()
    for f in ("EDITION.md", "MEMBERS.md", "DIVISION-PRICE.md", "descriptor.json"): t = re.sub(r'(E4/%s": ")[0-9a-f]{64}' % re.escape(f), lambda m: m[1]+sha(E/f), t)
    L.write_bytes(t.encode())
P = Path(sys.argv[1])/"reference/lean/E4/checks/later.py"
if P.exists():      # and the evaluator that gave its stored answers
    t, n = re.subn(rb"[0-9a-f]{64}(?=, built by)", sha(Path(sys.argv[1])/"reference/ocaml/src/program.ml").encode(), P.read_bytes()); assert n == 1; P.write_bytes(t)
