"""python3 -B load.py TREE CHECK NEW_FOLDER [--log FILE] ARGS: one of the repository's own checks on Linux, two workers. With --log: every build and child is recorded."""
import sys, json, threading, hashlib, runpy, concurrent.futures as cf
from pathlib import Path
S = Path(__file__).resolve().parent
sys.path.insert(0, str(S / "li")); import linux_images
tree, check, *rest = sys.argv[1:]
log = None
if "--log" in rest: i = rest.index("--log"); log = Path(rest[i + 1]); del rest[i:i + 2]
P = cf.ThreadPoolExecutor
class Two(P):
    def __init__(self, n=2, *a, **k): super().__init__(min(n or 2, 2), *a, **k)
cf.ThreadPoolExecutor = Two; cf.thread.ThreadPoolExecutor = Two
off = linux_images.load(tree)
if log:
    lock, builds, f = threading.Lock(), {}, open(log, "w")
    old = off.workshop
    def workshop(out):
        build, judge = old(out)
        def b(name, document, mode, edits):
            p = build(name, document, mode, edits)
            d = off.raw(document) if not isinstance(document, bytes) else document
            with lock: builds[str(p)] = dict(name=name, doc=d.decode(), mode=mode, twin=bool(edits))
            return p
        return b, judge
    off.workshop = workshop
    ch = off.child
    def child(program, wire, *a):
        r = ch(program, wire, *a)
        with lock: f.write(json.dumps(dict(builds.get(str(program), {"unknown": str(program)}), wire=wire.decode("utf-8", "surrogateescape"), exit=r[0], out=hashlib.sha256(r[1].encode()).hexdigest(), lines=r[1].count("\n"))) + "\n")
        return r
    off.child = child
sys.argv = [check, *rest]
if check == "a1_offer.py": sys.setrecursionlimit(50000); sys.exit(off.main())  # a second copy would have the pinned compiler again
runpy.run_path(str(Path(off.__file__).parent / check), run_name="__main__")
