"""Time of whole runs of a real compiled program (gcc -O0, as the repository's checks build it), to see where an offer's check spends it.
python3 -B timing_0291.py REPO NEW_FOLDER      Offers: one numeral of D digits; N numerals, with a program of 40 sums that each look for a name."""
import sys, time, json
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import linux_images
A = linux_images.load(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(); build = A.workshop(out)[0]
import a1_emit
def start(pool, sums):
    s = {"z": ["local", "d.p"]}; last = "z"
    for i in range(sums): s.update({"o%d" % i: ["literal", "one"], "s%d" % i: ["prim", "add", [last, "o%d" % i]]}); last = "s%d" % i
    return dict(batch="T", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3a-pair"), export="b", program="P",
        schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(h="one"), offered=["h"], grant=dict(W=10**6, C=10**5), declarations=[],
        program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], sites=s, root=last))), selection=["d", "entry", 1], builtin_pool=[])
images = {}
def once(name, pool, sums):
    if sums not in images: images[sums] = build("t%d" % sums, start(dict(one=1), sums), "production", [])
    wire = a1_emit.prepare(A.raw(start(pool, sums)), "ordinary")[1]; best = 9e9
    for _ in range(3):
        t = time.perf_counter(); code, text, err, _ = linux_images.child(images[sums], wire); best = min(best, time.perf_counter() - t)
        assert code == 0 and '"result":%d' % (1 + sums) in text, (code, err, text[-300:])
    print("%-42s %8d bytes %8.0f ms" % (name, len(wire), best * 1000), flush=True)
for d in (1, 25000, 50000, 100000): once("one numeral of %d digits" % d, dict(one=1, big=int("7" * d) if d > 1 else 7), 0)
for n in (10, 25000, 50000, 100000):
    for sums in (0, 40): once("%d numerals, %d sums" % (n, sums), dict(one=1, **{"v%d" % i: i + 1000 for i in range(n)}), sums)
