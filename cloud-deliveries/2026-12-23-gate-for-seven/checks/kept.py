"""The 87 kept starts of a4_compared.json, the 580 of the evaluator's session, or the 2,000 of dot/0429: the evaluator's record on one side and the
compiled program's on the other, through the comparer of TREE.   python3 -B kept.py kept|580|dot29 [FILE] [PART OF]
KEPT: the tree that has a4_compared.json. The settings TREE, EV as in feed.py, and for the images LOOM_TREE, LOOM_EVALUATOR, LOOM_WORK as in both.py of the review."""
import base64, collections, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import feed
sys.path.insert(0, os.environ["BOTH"])
text = lambda x: (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def look(job):
    import both
    k, raw, page = job
    d, out = json.loads(raw), []
    mode = both.MODES[k % 2]
    try:
        path = both.image(d, mode)
    except ValueError as why:
        path = None
    for o in both.OBSERVERS:
        code, left, err = feed.evaluated(raw, o, 20)
        if page is not None:
            assert (code, left) == page[o] or code == 2 == page[o][0], (d["start"], o)
        if path is None or code == 2:
            seen = both.compiled(path, d, o)[0] if path else "no image"
            out.append(("no record: exit %s, image %s" % (code, seen), d["start"], o)); continue
        c = both.compiled(path, d, o)
        what = "" if code == c[0] == 0 else " (exit %s and %s)" % (code, c[0])
        last = json.loads(left.splitlines()[-1]) if left else {}
        kind = "report" if last.get("kind") == "pre-entry" else next(iter({"result", "stop", "failure"} & set(last.get("projection", {}))), "none")
        out.append((kind + ": " + feed.compared(raw, o, left, c[1]) + what, d["start"], o))
    return out


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "kept":
        jobs = [(feed.a1_emit.written(r["start"]), None) for r in json.loads((Path(os.environ["LOOM_TREE"]) / "compiler/m2/development/a4_compared.json").read_bytes())]
    elif which == "580":
        jobs = [(line + b"\n", None) for line in Path(sys.argv[2]).read_bytes().splitlines()]
    else:
        p = json.loads(lzma.decompress(base64.b64decode(Path(sys.argv[2]).read_bytes())))
        want = collections.defaultdict(dict)
        for r in p["records"]:
            if r["policy"] == "R+1":
                want[r["start"]][r["observer"]] = (r["exit"], b"".join(map(text, r["records"])))
        jobs = [(feed.a1_emit.written(d), want[d["start"]]) for d in p["starts"]]
    part, of = map(int, sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
    jobs = [(k, *j) for k, j in enumerate(jobs)][part::of]
    count, first = collections.Counter(), {}
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
        for rows in ex.map(look, jobs, chunksize=4):
            for said, name, o in rows:
                count[said] += 1
                first.setdefault(said, (name, o))
    print(which, len(jobs), "starts,", sum(count.values()), "runs")
    for said, n in sorted(count.items()):
        print(f"{n:6} {said}   first: {first[said]}")
