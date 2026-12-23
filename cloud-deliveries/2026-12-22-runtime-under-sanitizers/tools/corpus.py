"""The repository's own starts, under the sanitizers.  python corpus.py CONFIG [--mode development] [--shard i/n] [--part starts|streams]

part streams: each unplanted row of the frozen tables: its image, its observer, and its exact frozen stream and exit code.
part starts:  each start under compiler/ that the emitter takes, both observers. Only the sanitizers and the account judge it.
"""
import argparse, collections, hashlib, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import lab
import a1_emit

FROZEN = lab.M2 / "frozen/A1"


def rows():
    for table in sorted(FROZEN.rglob("CONTROLS.json")):
        for r in json.loads(table.read_bytes())["rows"]:
            if not r.get("source") or not r.get("stream") or "sha256" not in (r.get("emitted_offer") or {}):
                continue
            yield table.parent, r


def starts():
    seen = set()
    for p in sorted((lab.REPO / "compiler").rglob("*.json")):
        if not {"starts", "reference-inputs", "mixed", "derived", "prices", "gaps"} & {p.parent.name}:
            continue
        raw = p.read_bytes()
        h = hashlib.sha256(raw).digest()
        if h in seen:
            continue
        seen.add(h)
        try:
            lab.units_of(raw)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        yield p, raw


def main():
    a = argparse.ArgumentParser(); a.add_argument("config"); a.add_argument("--mode", default="production")
    a.add_argument("--shard", default="0/1"); a.add_argument("--part", default="streams"); a.add_argument("--jobs", type=int, default=2)
    a = a.parse_args()
    i, n = map(int, a.shard.split("/"))
    t0, kinds, bad = time.time(), collections.Counter(), []

    def stream(item):
        folder, r = item
        raw = (folder / r["source"]["path"]).read_bytes()
        if a1_emit.arm(r) or a1_emit.call_twin(r["control"]):
            return "planted, skipped", None
        try:
            image, _ = lab.build(raw, a.config, a.mode)
            offer = (folder / r["emitted_offer"]["path"]).read_bytes()
        except ValueError as e:
            return "refused by the emitter: " + str(e)[:40], None
        got = lab.run(image, offer)
        want = (folder / r["stream"]["path"]).read_bytes()
        name = f"{folder.name} {r['variant']} {r['observer']}"
        if v := lab.verdict(got):
            return "FAULT", (name, v)
        if got[1] != want:
            return "stream differs", (name, r.get("comparison"), len(got[1]), len(want), got[0], got[2][:120])
        if got[0] != r.get("exit", got[0]):
            return "exit differs", (name, got[0], r.get("exit"))
        return f"equal, exit {got[0]}", None

    def start(item):
        p, raw = item
        try:
            image, _ = lab.build(raw, a.config, a.mode)
            offers = [lab.offer_of(raw, o, True) for o in ("ordinary", "linked-exact")]
        except ValueError as e:
            return "refused by the emitter: " + str(e)[:40], None
        for offer in offers:
            got = lab.run(image, offer)
            if v := lab.verdict(got):
                return "FAULT", (str(p.relative_to(lab.REPO)), v)
            kinds[f"run, exit {got[0]}"] += 1
        return "start", None

    todo = [x for k, x in enumerate(rows() if a.part == "streams" else starts()) if k % n == i]
    with ThreadPoolExecutor(a.jobs) as pool:
        for kind, detail in pool.map(stream if a.part == "streams" else start, todo):
            kinds[kind] += 1
            if detail:
                bad.append((kind, *detail))
    for b in bad[:25]:
        print(b)
    print(a.config, a.mode, a.part, a.shard, dict(kinds), f"{time.time()-t0:.0f} s")
    # Two starts are known to differ: a profile that no edition has, and a start that only the launcher refuses.
    known = ("grounds-5b", "MR-schedule")
    sys.exit(any(b[0] == "FAULT" or not any(k in str(b[1]) for k in known) for b in bad))


if __name__ == "__main__":
    main()
