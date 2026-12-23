"""The starts that the evaluator's own session kept, compiled: its digests against the images' streams.   python3 -B given.py STARTS_FOLDER
The folder has starts.jsonl and expected.tsv (claude/cloud-2026-12-23-seven-in-todays-evaluator, starts/). No evaluator runs here."""
import collections, hashlib, json, sys
import rig


def look(job):
    d, wanted = job
    data, out = rig.raw(d), []
    for mode in rig.MODES:
        try:
            image = rig.image(data, mode)
        except ValueError as why:
            return [("not taken: " + str(why)[:70], d["start"])]
        for o, (code, size, digest) in wanted.items():
            got = rig.run(image, rig.a1_emit.prepare(data, o)[1])
            same = (str(got[0]), str(len(got[1])), hashlib.sha256(got[1]).hexdigest()) == (code, size, digest)
            closed = got[3]["blocks_allocated"] == got[3]["blocks_freed"]
            out.append(("the same record" if same and closed else f"exit {code} there, exit {got[0]} here, {got[2].decode().strip()}", d["start"]))
    return out


if __name__ == "__main__":
    wanted = collections.defaultdict(dict)
    for row in open(sys.argv[1] + "/expected.tsv").read().splitlines()[1:]:
        start, observer, code, size, digest = row.split("\t")[:5]
        wanted[start][observer] = code, size, digest
    starts = [json.loads(x) for x in open(sys.argv[1] + "/starts.jsonl")]
    count, names = collections.Counter(), collections.defaultdict(set)
    with rig.pool(4) as ex:
        for rows in ex.map(look, [(d, wanted[d["start"]]) for d in starts], chunksize=8):
            for k, name in rows:
                count[k] += 1; names[k].add(name)
    print(len(starts), "starts")
    for k, n in sorted(count.items()):
        print(f"{n:6} {k}", "" if k == "the same record" else sorted(names[k])[:6])
