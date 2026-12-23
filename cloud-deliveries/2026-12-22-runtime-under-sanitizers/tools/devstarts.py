"""The starts inside the repository's development tests, with their expected streams.  python devstarts.py CONFIG [--mode M] [--shard i/n]

a1_case.json, a1_analysis.json, a1_jumps.json and a1_order.json give the SHA-256 of the whole stream for each observer.
e3_offer.py and a1_offer.py have starts in Python with an exit code. Those files import msvcrt or ctypes parts at most through c_forms, which
we do not run: only their tables are read.
"""
import argparse, collections, hashlib, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import lab
import a1_emit

DEV = lab.M2 / "development"
sys.path.insert(0, str(DEV))


def digest(x):
    return (x or {}).get("sha256") if isinstance(x, dict) else x


def tables():
    """name, start document, observer, digest or None, exit or None"""
    for name in ("a1_case", "a1_analysis", "a1_jumps", "a1_order"):
        table = json.loads((DEV / (name + ".json")).read_bytes())
        for r in table["own"] if isinstance(table, dict) else table:
            if "start" not in r:
                continue
            streams = r.get("streams") or r.get("reference") or {}
            for o in ("ordinary", "linked-exact"):
                yield f"{name} {r['name']}", r["start"], o, digest(streams.get(o)), None
        if isinstance(table, dict):
            for f, streams in table["files"].items():
                raw = json.loads((lab.M2 / "editions/E3" / (f + ".json")).read_bytes())
                streams = streams.get("streams", streams)
                for o in ("ordinary", "linked-exact"):
                    yield f"{name} {f}", raw, o, digest(streams.get(o)), None
    import e3_offer
    for name, start, observer, answer in e3_offer.CASES:
        yield "e3_offer " + name, start, observer, None, {"count": 2, "bound": 2, "line": 0, "enter": 0}.get(answer[0])
    import a1_offer
    for r in a1_offer.RUNS:
        yield "a1_offer " + r[0], r[1], "ordinary", None, r[2]


def main():
    a = argparse.ArgumentParser(); a.add_argument("config"); a.add_argument("--mode", default="production"); a.add_argument("--shard", default="0/1"); a.add_argument("--jobs", type=int, default=2)
    a = a.parse_args(); i, n = map(int, a.shard.split("/")); t0 = time.time()

    def one(x):
        name, start, observer, want, code = x
        try:
            raw = start if isinstance(start, bytes) else a1_emit.written(start)
            image, _ = lab.build(raw, a.config, a.mode)
            offer = lab.offer_of(raw, observer, True)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            return "refused by the emitter: " + str(e)[:38], None
        got = lab.run(image, offer, timeout=120)
        if v := lab.verdict(got):
            return "FAULT", (name, observer, v)
        if want and hashlib.sha256(got[1]).hexdigest() != want:
            return "stream differs", (name, observer, got[0], len(got[1]), got[2][:100])
        if code is not None and code != got[0]:
            return "exit differs", (name, observer, got[0], code, got[2][:100])
        return ("equal stream" if want else "right exit" if code is not None else "no answer in the table") + f", exit {got[0]}", None

    kinds, bad = collections.Counter(), []
    with ThreadPoolExecutor(a.jobs) as pool:
        for kind, detail in pool.map(one, [x for k, x in enumerate(tables()) if k % n == i]):
            kinds[kind] += 1
            if detail:
                bad.append((kind, *detail))
    for b in bad[:12]:
        print(b)
    print(a.config, a.mode, a.shard, dict(kinds), f"{time.time()-t0:.0f} s")
    sys.exit(any(b[0] in ("FAULT", "stream differs", "exit differs") for b in bad))


if __name__ == "__main__":
    main()
