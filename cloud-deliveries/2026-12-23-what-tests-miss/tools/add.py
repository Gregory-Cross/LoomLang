"""Adds the documents of ../docs to edition 4's test set in TREE. The runner and its tests stay as they are.
    python3 add.py TREE EVALUATOR DELIVERY-OF-DIVISION-PRICE VARIANT       (VARIANT: draft, or c12 after both changes of price)
SET.tsv, KEYS.tsv, expected.tsv, starts.jsonl, records.jsonl.xz get new lines at their ends; README.md its numbers and one row; SHA256SUMS is made anew;
a4_set.json and a4_set.py (the same set in compiled programs) get what COMPILED.json beside this file says.
Before anything is written every record is compared with the two second sources. A document with fewer than one second source is marked in its `from`."""
import csv, hashlib, json, lzma, os, re, sys
from pathlib import Path
import build, second
HERE = Path(__file__).resolve().parent
tree, evaluator, at, variant = sys.argv[1:5]; T = Path(tree) / "compiler/m2/editions/E4/tests"; sha = lambda b: hashlib.sha256(b).hexdigest()
SENTENCES = {l.split("\t")[0]: l.split("\t")[1] for p in [HERE.parent / "results/sentences.tsv"] if p.exists() for l in p.read_text(encoding="utf-8").splitlines()[1:]}
TITLES = {"E4-a": "E4-a, What the reader takes", "E4-b": "E4-b, Table E4-b, prices", "E4-c": "E4-c, Names", "E4-d": "E4-d, Pre-entry decision", "E4-e": "E4-e, Interruptions", "E3-b": "E3-b, Charges and timing", "E3-c": "E3-c, Identity, continuations and calls", "E3-d": "E3-d, Pre-entry decision", "E3-e": "E3-e, Observation and interruption", "E3-g": "E3-g, frames"}
def section(why, seen):
    """where the page gives the rule: the sentence for which the document was written, or the name at the end of its reason"""
    if seen and str(seen[0]) in SENTENCES: s = SENTENCES[str(seen[0])]; return TITLES.get(s, s)
    m = re.search(r"\((E[34]-[a-i])[^()]*\)$", why); return TITLES.get(m.group(1), m.group(1)) if m else "E4-e, Interruptions"
build.load(); rows = build.make(evaluator); got = second.compare(at, variant, [(n, line.decode(), o, *rec[o]) for n, _, _, line, rec, _ in rows for o in build.OBS])
wrong = {n: g for n, g in got.items() if any(not v.startswith(("same", "silent")) for v in g.values())}
if wrong: raise SystemExit(f"the second sources say something else: {wrong}")
import facts, show, writer                      # of the delivery, on the path since second.compare
read = lambda n: (T / n).read_bytes().decode()
table, keys, exp, starts = read("SET.tsv"), read("KEYS.tsv"), read("expected.tsv"), read("starts.jsonl"); recs = lzma.decompress((T / "records.jsonl.xz").read_bytes()).decode()
there = {l.split("\t")[0] for l in keys.splitlines()}; n0 = len(there) - 1; small0 = sum(l.split("\t")[1] == "small" for l in table.splitlines()[1:])
for n, why, want, line, rec, seen in rows:
    if n in there: raise SystemExit(f"{n} is in the set already")
    code, text = rec["ordinary"]; L = [json.loads(x) for x in text.splitlines()]; key = "M." + n; shown = set()
    if code == 0 and "projection" in L[-1]:
        try: shown = {k for k in show.show(line.decode(), dict(writer.CHOICES, variant=variant)) if not k.startswith("!")}
        except writer.Silent: pass
    have = sorted(shown | {key}); fact = facts.fact("M", None, L, code); many = sum(v == "same" for v in got[n].values())
    src = "claude/cloud-2026-12-23-what-tests-miss" + ("" if many else ", one source only")
    table += "\t".join((n, "small", src, key, section(why, seen), re.sub(r"[\t\n\r]", " ", f"{why}. {fact}"), str(len(have)), sha(line))) + "\n"
    keys += n + "\t" + " ".join(have) + "\n"; starts += line.decode()
    for o in build.OBS:
        c, t = rec[o]; exp += "%s\t%s\t%d\t%d\t%s\n" % (n, o, c, len(t.encode()), sha(t.encode())); recs += json.dumps([n, o, t], ensure_ascii=False) + "\n"
w = lambda n, t: (T / n).write_bytes(t.encode())
w("SET.tsv", table); w("KEYS.tsv", keys); w("expected.tsv", exp); w("starts.jsonl", starts); (T / "records.jsonl.xz").write_bytes(lzma.compress(recs.encode(), preset=9 | lzma.PRESET_EXTREME))
K = {l.split("\t")[0]: l.split("\t")[1].split(" ") for l in keys.splitlines()[1:]}; small = [l.split("\t")[0] for l in table.splitlines()[1:] if l.split("\t")[1] == "small"]
every = {k for v in K.values() for k in v}; miss = every - {k for n in small for k in K[n]}
if miss: raise SystemExit(f"the small set misses {sorted(miss)}")
# could a smaller choice show all keys? An exact solver says so (scipy)
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix
names, place = list(K), {k: i for i, k in enumerate(sorted(every))}
A = csr_matrix(([1] * sum(map(len, K.values())), tuple(zip(*[(place[k], j) for j, n in enumerate(names) for k in K[n]]))), shape=(len(place), len(names)))
s = milp(np.ones(len(names)), constraints=LinearConstraint(A, 1), integrality=np.ones(len(names)), bounds=Bounds(0, 1), options={"time_limit": 40}); least = round(s.fun) if s.status == 0 else None
BREAK = """            except ValueError as why:
                seen += [["refused" if (d["start"], o) in refused else "no image", str(why)] for o in OBSERVERS]
                continue
"""
BROKEN = BREAK + """            except (KeyError, IndexError, TypeError) as why:  # the writer of the text broke off on a malformed document: no program is made, but it isn't told in words either
                seen += [["refused" if (d["start"], o) in refused else "DIFFERENT", "the writer broke off: " + type(why).__name__] for o in OBSERVERS]
                continue
"""
def put(text, old, new):
    if text.count(old) != 1: raise SystemExit(f"{text.count(old)} times: {old!r}")
    return text.replace(old, new)
r = read("README.md"); r = put(r, f"# the small set, {small0} documents", f"# the small set, {len(small)} documents"); r = put(r, f"# all {n0}", f"# all {len(K)}")
old = re.search(r"The small set shows all \d+ keys(, and no smaller choice of these documents does\.|\. \d+ of the documents would be enough[^\n.]*\.)", r).group()
r = put(r, old, f"The small set shows all {len(every)} keys" + (", and no smaller choice of these documents does." if least == len(small) else f". {least} of the documents would be enough: some older ones stay in it, since the newer ones came later." if least else "."))
r = put(r, "| F | two faults that no other key found | | |", "| F | two faults that no other key found | M | what the first 552 documents didn't see, each with its reason in its fact |")
w("README.md", r); files = sorted(["KEYS.tsv", "README.md", "SET.tsv", "expected.tsv", "records.jsonl.xz", "run.py", "run_test.py", "starts.jsonl"])
w("SHA256SUMS", "".join(sha((T / f).read_bytes()) + "  " + f + "\n" for f in files))
D = Path(tree) / "compiler/m2/development"; known = (D / "a4_set.json").read_text(encoding="utf-8"); more = json.loads((HERE / "compiled.json").read_text(encoding="utf-8")) if (HERE / "compiled.json").exists() else {}
if more:
    known = known.rstrip(); assert known.endswith("}"); known = known[:-1].rstrip() + ",\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False) for k, v in more.items()) + "\n}\n"; json.loads(known); (D / "a4_set.json").write_bytes(known.encode())
p = (D / "a4_set.py").read_bytes().decode(); p = put(p, f'"""The {n0} documents', f'"""The {len(K)} documents'); p = put(p, f"{4 * n0:,} runs", f"{4 * len(K):,} runs"); p = put(p, BREAK, BROKEN); (D / "a4_set.py").write_bytes(p.encode())
print(len(rows), "documents added,", len(K), "now;", len(small), "in the small set, least", least, ";", len(every), "keys; one source only:", [n for n, g in got.items() if not any(v == "same" for v in g.values())])
