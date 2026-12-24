"""add_doc.py TREE SECOND EVALUATOR : one more document in edition 4's set: a definition by rules that has no parameters, so its only possible head has no patterns.
SECOND is the folder of the second evaluator (writer.py, show.py). Its record goes in; the reference evaluator has to give the same bytes. Then the least small set is worked out anew."""
import csv, hashlib, json, lzma, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
tree, ev = Path(sys.argv[1]), sys.argv[3]; sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0); sys.path.insert(0, sys.argv[2])
import writer as W, show as SH
T = tree/"compiler/m2/editions/E4/tests"; CH = dict(W.CHOICES, variant="c12"); KEY, NAME = "B.no-patterns", "rules-without-patterns"; sha = lambda b: hashlib.sha256(b).hexdigest()
d = {"admissions": {"h": "x"}, "batch": "E4", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
     "declarations": [], "grant": {"C": 0, "W": 0}, "offered": ["h"], "pool": {"x": 6, "y": 7},
     "program": {"definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["local", "d.p"]}}, "f": {"parameters": [], "rules": [{"body": "z", "patterns": []}], "sites": {"z": ["literal", "y"]}}}, "entry": "d"},
     "selection": ["d", "n", 1], "start": NAME}
text = lambda: json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
d["grant"] = {"C": 500, "W": 500}; end = json.loads(W.write(text(), "ordinary", CH)[1].split("\n")[-2])["projection"]; L = [json.loads(x) for x in W.write(text(), "ordinary", CH)[1].split("\n")[:-1]]
paid = [l["event_debit"] for l in L if l["kind"] == "private-event"]; d["grant"] = {"C": sum(p[1] for p in paid), "W": sum(p[0] for p in paid)}; line = text()
rec, exp = [], []
for o in ("ordinary", "linked-exact"):
    c, t, _ = W.write(line, o, CH); b = line.encode()+b"\n"; p = subprocess.run([ev, d["batch"]+"/"+NAME, o, "program-stdin", str(len(b))], input=b, capture_output=True); assert (p.returncode, p.stdout.decode()) == (c, t) and c == 0, o
    exp.append(f"{NAME}\t{o}\t{c}\t{len(t.encode())}\t{sha(t.encode())}"); rec.append(json.dumps([NAME, o, t], ensure_ascii=False))
got = json.loads(t.split("\n")[0])["start_context"]["meaning_manifest"]; assert got == {"head_coverage": {"f": "all-variable-head"}, "possible_effects": []}, got
keys = {l.split("\t")[0]: set(l.split("\t")[1].split(" ")) for l in (T/"KEYS.tsv").read_bytes().decode().split("\n")[1:-1]}; assert NAME not in keys; keys[NAME] = set(SH.show(line, CH)) | {KEY}
rows = {r["name"]: r for r in csv.DictReader((T/"SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}; head = list(next(iter(rows.values()))); was = {n for n in rows if rows[n]["set"] == "small"}
rows[NAME] = {"name": NAME, "set": "small", "from": "claude/cloud-2026-12-23-edition-four-last", "key": KEY, "section": "MEMBERS, `meaning_manifest`", "fact": 'gives 6; f has no parameters and one rule without patterns; coverage {"f":"all-variable-head"}, possible effects []', "keys": str(len(keys[NAME])), "sha256": sha(b)}
names = list(rows); all_keys = sorted(set().union(*keys.values())); at = {k: i for i, k in enumerate(all_keys)}
A = csr_matrix(([1]*sum(map(len, keys.values())), tuple(zip(*[(at[k], j) for j, n in enumerate(names) for k in keys[n]]))), shape=(len(all_keys), len(names)))
s = milp(np.ones(len(names)), constraints=LinearConstraint(A, 1), integrality=np.ones(len(names)), bounds=Bounds(0, 1), options={"time_limit": 40, "mip_rel_gap": 0}); assert s.status == 0
small = was | {NAME}; assert set().union(*(keys[n] for n in small)) == set(all_keys) and len(small) == round(s.fun), (len(small), s.fun)
add = lambda f, x: (T/f).write_bytes((T/f).read_bytes()+("\n".join(x)+"\n").encode())
add("starts.jsonl", [line]); add("KEYS.tsv", [NAME+"\t"+" ".join(sorted(keys[NAME]))]); add("SET.tsv", ["\t".join(rows[NAME][h] for h in head)]); add("expected.tsv", exp)
(T/"records.jsonl.xz").write_bytes(lzma.compress(lzma.decompress((T/"records.jsonl.xz").read_bytes())+("\n".join(rec)+"\n").encode(), preset=9 | lzma.PRESET_EXTREME))
n = len(rows)
for f, pairs in ((T/"README.md", (("the small set, 178 documents", f"the small set, {len(small)} documents"), ("# all 564", f"# all {n}"), ("shows all 722 keys", f"shows all {len(all_keys)} keys"))), (tree/"compiler/m2/development/a4_set.py", (("The 564 documents", f"The {n} documents"),)), (tree/"reference/lean/E4/OPERATIONS.md", (("the 564 documents", f"the {n} documents"),)), (tree/"reference/lean/E4/README.md", (("the 564 documents", f"the {n} documents"),))):
    t = f.read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, a; t = t.replace(a, b)
    f.write_bytes(t.encode())
print(n, "documents,", len(small), "small, the least,", len(all_keys), "keys, grant", d["grant"])
