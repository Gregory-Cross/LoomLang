"""The two functions of a4_compared.py that say what a run must have, on starts that its table doesn't have.   (settings as kept.py)
`formations` against the rule by prices of stream_compare.Names; `counts` against the live record of the compiled program."""
import collections, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import feed
sys.path.insert(0, os.environ["BOTH"]); sys.path.insert(0, str(feed.M2 / "development"))
sys.modules.setdefault("launcher", type(sys)("launcher")); sys.modules["launcher"].LIMIT = 1 << 27
import a4_compared as K


def look(raw):
    import both
    d = json.loads(raw); out = []
    try: path = both.image(d, "production")
    except ValueError as why: return [("no image: " + str(why)[:60], d["start"])]
    for o in both.OBSERVERS:
        code, left, err = feed.evaluated(raw, o, 10)
        if code or b'"pre-entry"' in left[:300]: out.append(("no run: exit %s" % code, d["start"])); continue
        records = [json.loads(x) for x in left.splitlines()]
        wrong = K.misnamed(left.decode()), feed.compared(raw, o, left)
        out.append(("names: both rules take it" if wrong == (None, "equal") else f"names: {wrong}", d["start"]))
        live = both.compiled(path, d, o)[3]; want = K.counts(d, records)
        got = {k: live.get(k) for k in want}
        out.append(("counts equal" if got == want else "counts DIFFER " + str({k: (want[k], got[k]) for k in want if got[k] != want[k]}), d["start"]))
    return out


if __name__ == "__main__":
    base = json.loads((feed.M2 / "development/a4_compared.json").read_bytes())
    jobs = [x + b"\n" for x in Path(sys.argv[1]).read_bytes().splitlines()]
    plain = next(r["start"] for r in base if r["name"] == "divmod-45-6")
    # the table's plain division and product, whose pool has the zero in binary
    for op in ("divmod", "mul"):
        d = json.loads(json.dumps(plain).replace('"divmod"', '"%s"' % op))
        jobs.append(feed.a1_emit.written(dict(d, start="zero-in-binary-" + op, pool=dict(d["pool"], i0=["natural", 1, "0"]))))
        jobs.append(feed.a1_emit.written(dict(d, start="zero-in-binary-by-" + op, pool=dict(d["pool"], i0=["natural", 1, "0"], n4=["natural", 3, "011"]))))
    count, first = collections.Counter(), {}
    with ProcessPoolExecutor(3) as ex:
        for rows in ex.map(look, jobs, chunksize=4):
            for said, name in rows: count[said] += 1; first.setdefault(said, name)
    for k, n in sorted(count.items()): print(f"{n:6} {k}   first: {first[k]}")
