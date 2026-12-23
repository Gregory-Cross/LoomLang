"""python3 members.py OUT.jsonl [START ...]     every place of the right starts, one at a time: left out, of every other sort, a neighbour's value, a little more or less

No rule is asked for here, so a gap that no rule names can show. The rows are those of compare.py, with the rule `-`."""
import copy, json, random, sys, time
import compare, rig, wrong_documents as docs


def places(x, path=()):
    if path:
        yield path, x
    for k, v in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
        yield from places(v, path + (k,))


def changed(name):
    """(what, document), each document once."""
    s, seen, rnd = docs.RIGHT[name], {docs.raw(docs.RIGHT[name])}, random.Random(name)
    texts = sorted({x for _, x in places(s) if type(x) is str} | {k for _, x in places(s) if type(x) is dict for k in x})
    for path, old in places(s):
        news = [v for v in docs.SORTS if docs.sort(v) != docs.sort(old) or v != old] + [0, 1, ""]
        if type(old) is int:
            news += [old + 1, max(old - 1, 0), 2 ** 64 - 1, 2 ** 64, docs.Raw(b"-0"), docs.Raw(b"1.0")]
        elif type(old) is str:
            news += [old + "x", old + " ", old.upper(), docs.Raw(b'"\\u0061"'), *rnd.sample(texts, min(6, len(texts)))]
        elif type(old) is list:
            news += [old + old[-1:], old[:-1], old[::-1], old + [None]]
        elif type(old) is dict:
            news += [{**old, "x": 0}, {**old, "": ""}, dict(reversed(old.items()))]
        for v in news + docs.alike(old):
            yield f"{'/'.join(map(str, path))} = {v.data.decode() if isinstance(v, docs.Raw) else json.dumps(v, ensure_ascii=False)[:80]}", docs.change(name, path, lambda _: copy.deepcopy(v))
        if type(path[-1]) is str:
            for other in ("x", "", *rnd.sample(texts, 2)):
                holder = docs.at(s, path[:-1])
                if other not in holder:
                    yield f"{'/'.join(map(str, path))} renamed {other!r}", docs.renamed(name, path[:-1], path[-1], other)
        yield f"{'/'.join(map(str, path))} left out", docs.without(name, path)


def jobs(names):
    for name in names:
        seen = {docs.raw(docs.RIGHT[name])}
        for what, doc in changed(name):
            data = docs.raw(doc)
            if data not in seen:
                seen.add(data)
                yield name, "-", what, doc


if __name__ == "__main__":
    begun, work = time.time(), list(jobs(sys.argv[2:] or list(docs.RIGHT)))
    with rig.pool() as pool, open(sys.argv[1], "w") as out:
        for row in pool.map(compare.look, work, chunksize=8):
            row["verdict"] = compare.verdict(row)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(work), "documents,", round(time.time() - begun), "s")
