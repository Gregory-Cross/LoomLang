"""Machine instructions of the middle-sized starts, counted by valgrind: no noise, but an instruction isn't a time. Without the start: the same start with 0 work
is taken off. argv: builds"""
import json, pathlib, re, sys; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
def count(prog, offer):
    e = R.run(["/usr/bin/valgrind", "--tool=none", "--log-fd=2", str(prog)] if 0 else ["/usr/bin/valgrind", "--tool=callgrind", "--callgrind-out-file=/dev/null", str(prog)], offer)[3].decode(); return int(re.search(r"Collected : (\d+)", e)[1]), re.search(r"paid \d+ \d+ (\d+)", e)
for n, p in R.rows("mid.tsv"):
    d = json.loads(pathlib.Path(p).read_bytes()); enc = lambda: R.a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]; full = enc(); d["grant"]["W"] = 0; none = enc(); row = []; first = None
    for b in sys.argv[1:]:
        prog = R.S/"exe"/b/n/"program"; a, m = count(prog, full); z, _ = count(prog, none); x = (a - z) / int(m[1]); first = first or x; row.append("%s %.0f (%.2f)" % (b.split("-")[-1], x, x / first))
    print(n, m[1], "steps; instructions for each:", " | ".join(row), flush=True)
