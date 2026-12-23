"""Do the records stay what they were?      LOOM_OLD=COPY LOOM_TREE=COPY python3 -B before.py FROM COUNT
LOOM_OLD is the repository before the patch. Each start gets the old image and the new one, both built in the repository's two steps, for both observers
and in both modes in turn. Where the old image didn't stop at the guard, exit, stream and words must be the same. Where it did, the new one must give
the evaluator's record, or stop at the guard itself. Starts: gen.py's (LOOM_GEN), every program of edition 3 that the repository stores, and the families of programs.py
on both sides of 64."""
import collections, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path


def starts(first, count):
    import frames, gen, programs
    for s in range(first, first + count):
        d = gen.start(s); yield "gen%d" % s, d if isinstance(d, dict) else json.loads(d)
    if first == 0:
        for profile, name, d in frames.stored():
            if profile in ("a3a-pair", "a3b-pair"):
                yield name, d
        for f in (*programs.FAMILIES, "tree", "loop"):
            for n in (3, 60, 62, 63, 64, 100) if f not in ("tree", "loop") else (3, 7):
                yield f + str(n), getattr(programs, f)(n)


def worker(first, count, part, out):
    sys.path.insert(0, os.environ["LOOM_GEN"])
    import lab
    with open(out, "w") as rows:
        for i, (name, d) in enumerate(starts(first, count)):
            if i % 3 != part:
                continue
            data, row = lab.raw(d), [name]
            for observer in lab.OBSERVERS:
                mode = lab.MODES[(i // 3 + (observer == "ordinary")) % 2]
                try:
                    program, meta = lab.image(data, mode, full=True)
                    got = lab.run(program, lab.a1_emit.prepare(data, observer)[1], timeout=30)
                except Exception as why:
                    row.append(["refused", type(why).__name__ + str(why)[:80]]); continue
                guard = b'"projection"' in got["out"][-600:] and lab.ending(got["out"]).get("cause") == "stack guard"
                right = None
                if guard or len(got["out"]) and os.environ["LOOM_SIDE"] == "new" and name.startswith(("chain", "pairs", "both", "subject")):
                    try:
                        right = hashlib.sha256(lab.reference(data, observer, timeout=30)["out"]).hexdigest()
                    except subprocess.TimeoutExpired:
                        right = "out of time"
                row.append([got["exit"], hashlib.sha256(got["out"]).hexdigest(), got["err"].decode(errors="replace")[:200], lab.closed(got["live"]) if got["out"] else None, meta["stack"]["D"], guard, right])
            print(json.dumps(row), file=rows, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(*map(int, sys.argv[2:5]), sys.argv[5]); sys.exit()
    with tempfile.TemporaryDirectory() as t:
        for side, tree in (("old", os.environ["LOOM_OLD"]), ("new", os.environ["LOOM_TREE"])):
            running = [subprocess.Popen([sys.executable, "-B", __file__, "worker", *sys.argv[1:3], str(i), f"{t}/{side}{i}"], env=dict(os.environ, LOOM_TREE=tree, LOOM_SIDE=side)) for i in range(3)]
            assert not any([p.wait() for p in running]), "a worker broke off"
        count, wrong, depths = collections.Counter(), [], collections.Counter()
        for i in range(3):
            for a, b in zip(map(json.loads, open(f"{t}/old{i}")), map(json.loads, open(f"{t}/new{i}")), strict=True):
                assert a[0] == b[0]
                for x, y in zip(a[1:], b[1:], strict=True):
                    if x[0] == "refused" or y[0] == "refused":
                        what = "refused with the same words" if x == y else "WRONG refusal"
                    elif x[3] is False or y[3] is False:
                        what = "WRONG account"
                    elif not x[5]:
                        what = "the same: " + ("exit %d" % x[0]) if x[:4] == y[:4] else "WRONG record"
                    else:
                        what = "the old one stopped, the new one gives the evaluator's record" if y[1] == x[6] else "the old one stopped, the new one stops deeper" if y[5] and y[4] > x[4] else "the old one stopped, and the evaluator has no answer in 30 s" if x[6] == "out of time" else "WRONG after the old stop"
                    if y[0] != "refused":
                        depths["64" if y[4] == 64 else "%d00 to %d99" % (y[4] // 500 * 5, y[4] // 500 * 5 + 4)] += 1
                    count[what] += 1
                    if "WRONG" in what:
                        wrong.append((a[0], x, y))
        for k, n in sorted(count.items()):
            print(f"{n:6} {k}")
        print("       the new D:", dict(sorted(depths.items(), key=lambda x: int(x[0].split()[0]))))
        for w in wrong[:4]:
            print(*w, sep="\n   ")
