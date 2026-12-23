"""Does certify.py take the writer's own texts?  python right.py repo | random FIRST COUNT
repo: every E3 start in a tracked .json or .jsonl file of LOOM_REPO that the writer compiles. random: drawn a3b-pair programs (random_starts.py)."""
import collections, json, sys, time
from pathlib import Path
import lab, random_starts
sys.path.insert(0, str(lab.HERE.parent / "certify"))
import certify


def starts():
    seen = set()

    def dig(x):
        if isinstance(x, dict):
            if isinstance(x.get("program"), dict) and "context" in x and "pool" in x:
                yield x
                return
            x = x.values()
        elif not isinstance(x, list):
            return
        for y in x:
            yield from dig(y)
    for f in sorted([*lab.REPO.rglob("*.json"), *lab.REPO.rglob("*.jsonl")]):
        raw = f.read_text(encoding="utf-8", errors="replace")
        try:
            documents = [json.loads(raw)]
        except ValueError:
            documents = []
            for line in raw.splitlines():
                try:
                    documents.append(json.loads(line))
                except ValueError:
                    pass
        for d in dig(documents):
            data = lab.raw(d)
            try:
                e3 = d["context"]["descriptors"]["profile"] in ("a3a-pair", "a3b-pair")
            except (KeyError, TypeError):
                continue
            if e3 and data not in seen:
                seen.add(data)
                yield data


def one(data):
    try:
        c = lab.text(data)
    except (ValueError, KeyError, TypeError) as e:
        return "writer refuses", str(e)[:60], 0, data
    if b"{ (void)r; return M1_INVALID; }" in c:
        return "only reports", "", 0, data
    t = time.time()
    ok, why = certify.check(json.loads(data), c)
    return "accepted" if ok else "REFUSED", "" if ok else why, time.time() - t, data


if __name__ == "__main__":
    if sys.argv[1] == "repo":
        work = list(starts())
    else:
        a, n = map(int, sys.argv[2:4])
        work = [lab.raw(random_starts.make(s, ["add", "sub", "compare"], "a3b-pair")) for s in range(a, a + n)]
    with lab.pool() as p:
        rows = list(p.map(one, work, chunksize=16))
    print(len(work), "distinct starts:", dict(collections.Counter(r[0] for r in rows)))
    for (k, why), n in collections.Counter((r[0], r[1]) for r in rows if r[0] == "REFUSED").most_common(12):
        print(f"{n:5} {why}")
    print("seconds for one check: longest %.2f, mean %.4f" % (max(r[2] for r in rows), sum(r[2] for r in rows) / max(1, sum(r[2] > 0 for r in rows))))
    bad = [r for r in rows if r[0] == "REFUSED"]
    if bad:
        print("smallest:", min((r[3] for r in bad), key=len).decode()[:1500])
