"""python3 right.py CORPUS.pickle : what does the checker say to each text of the emitter? By folder, and why it refuses."""
import collections, pickle, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import textcheck

count, why, slow = collections.Counter(), collections.Counter(), (0, "")
t0 = time.time()
for where, start, text, words in pickle.loads(Path(sys.argv[1]).read_bytes()):
    where = where.rsplit("/", 1)[0] if where.count("/") > 1 and not where.startswith("examples") else where
    if text is None: count[where, "no text"] += 1; why["no text: " + words.split(" at ")[0][:70]] += 1; continue
    t = time.time(); v, w = textcheck.check(start, text); slow = max(slow, (time.time() - t, where))
    count[where, v] += 1
    if v == "OUTSIDE": why["OUTSIDE " + w.split(" at ")[0].split(": ")[0]] += 1
    if v == "REFUSE": why["REFUSE " + w[:150]] += 1
total = collections.Counter()
for (where, v), n in sorted(count.items()): print(f"{n:5} {v:8} {where}"); total[v] += n
print(dict(total), f"{time.time() - t0:.1f} s, longest {slow[0]:.2f} s ({slow[1]})")
for w, n in why.most_common(40): print(f"{n:5} {w}")
sys.exit(any(w.startswith("REFUSE") for w in why))
