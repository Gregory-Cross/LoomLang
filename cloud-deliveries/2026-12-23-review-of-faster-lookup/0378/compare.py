"""Every drawn document under both observers: exit, stdout and stderr of the images against the first. Kinds of ending are counted on the first.
usage: compare.py REPO FROM TO IMAGE..."""
import collections, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "shared")); import draw
def key(text):
    """the key that run.py gives a start, read from the text, since a drawn document may be broken"""
    m = {k: re.search('"%s":"([^"]*)"' % k, text) for k in ("fixture_key", "reading", "batch", "start")}; v = {k: x[1] if x else "x" for k, x in m.items()}
    return v["fixture_key"] + ("/" + v["reading"] if m["reading"] else "") if m["fixture_key"] else v["batch"] + "/" + v["start"]
def run(image, d, o):
    p = subprocess.run([image + "/ref", key(d.decode()), o, "program-stdin", str(len(d))], input=d, capture_output=True, timeout=300); return p.returncode, p.stdout, p.stderr
def kind(g):
    code, out, err = g; err = err.decode("utf-8", "replace")
    if code: return "refused: " + re.sub(r"\S*[0-9./:<(]\S*", "*", err.strip().splitlines()[-1])[:60]
    kinds = [json.loads(l) for l in out.splitlines()]; last = [k for k in kinds if k["kind"] == "public-projection"]
    if not last: return kinds[-1]["kind"]
    q = last[-1]["projection"]
    if "stop" in q: return "stop: " + (q["stop"] if isinstance(q["stop"], str) else json.dumps(sorted(q["stop"]) if isinstance(q["stop"], dict) else q["stop"]))[:60]
    return "failure" if "failure" in q else "returns a result"
def main(repo, a, b, images):
    starts = draw.committed(repo); ends = collections.Counter(); differ = collections.Counter(); first = {}; size = 0
    def job(i):
        d = draw.document(i, starts); return i, [(o, [run(im, d, o) for im in images]) for o in ("ordinary", "linked-exact")]
    with ThreadPoolExecutor(3) as ex:
        for i, rows in ex.map(job, range(a, b)):
            for o, g in rows:
                ends[("refused" if g[0][0] else kind(g[0]))] += 1; size += len(g[0][1])
                if g[0][0]: ends[" " + kind(g[0])] += 1
                for im, x in zip(images, g):
                    if x != g[0]: differ[Path(im).name] += 1; first.setdefault(Path(im).name, (i, o, g[0][0], x[0], g[0][2][-120:], x[2][-120:]))
    return ends, differ, first, size
if __name__ == "__main__":
    a, b = int(sys.argv[2]), int(sys.argv[3]); ends, differ, first, size = main(sys.argv[1], a, b, sys.argv[4:])
    print("documents %d to %d, both observers, %d runs of each image, %d bytes of records of the first" % (a, b - 1, 2 * (b - a), size))
    print("endings:", {k: v for k, v in ends.items() if k[0] != " "}); print("distinct refusals:", len([k for k in ends if k[0] == " "]))
    for k, v in sorted(ends.items(), key=lambda x: -x[1])[:28]: print("  ", v, k)
    for im in sys.argv[4:]: print(Path(im).name, "runs that differ from the first:", differ[Path(im).name], first.get(Path(im).name, ""))
