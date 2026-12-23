"""Is every block given back?   LOOM_STARTS=.. python3 -B account.py
By counting: each image is linked again with counted.c, which counts the calls of calloc, malloc, realloc and free. Populations: the stored starts, with
every grant cut and every stop that they have; the same starts with an offer that the image refuses. Listed by how the run ended. The child's own
storage for the offer is in the count. `held` is the most blocks at one time."""
import collections, glob, json, os, re, subprocess
import rig


def look(p):
    data = rig.raw(json.load(open(p)))
    out = []
    for mode in rig.MODES:
        try:
            image = rig.image(data, mode)
        except ValueError:
            return []
        units, _ = rig.a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0)
        shared = {n: b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n") for n, b in units.items() if n != "program.c"}
        base = rig.WORK / "objects" / rig.hashlib.sha256(repr((rig.CC, sorted(shared.items()))).encode()).hexdigest()[:16]
        counted = image.with_name(f"counted-{os.getpid()}")
        source = image.with_name(f"program-{os.getpid()}.c"); source.write_bytes(units["program.c"])
        rig.cc([*rig.CC, "-I", base, "-I", rig.SHIM, source, rig.HERE / "counted.c", *sorted(base.glob("*.o")), "-Wl,--wrap=calloc,--wrap=malloc,--wrap=realloc,--wrap=free", "-o", counted])
        for o in rig.OBSERVERS:
            offer = rig.a1_emit.prepare(data, o)[1]
            for kind, wire in (("", offer), ("refused offer", offer.replace(b"a4-pair", b"a3b-pair")), ("refused offer, a label twice", offer.replace(b'"pool":{', b'"pool":{"v7":7,"v7":7,'))):
                code, text, err, live = rig.run(counted, wire)
                a, b, most = map(int, re.search(rb"COUNTED (\d+) (\d+) (\d+)", err).groups())
                last = json.loads(text.splitlines()[-1]) if text else {}
                end = kind or ("refused start" if not text else "report" if last.get("kind") == "pre-entry" else "result" if "result" in last["projection"] else "stop " + "".join(last["projection"]["stop"].values()))
                if not kind and end.startswith("stop") or not kind and end == "result":
                    events = [x for x in map(json.loads, text.splitlines()) if x["kind"] == "private-event"]
                    end += " after " + events[-1]["phase"] if end != "result" else ""
                    if any(f.get("e4_price", {}).get("route") == "divmod.funded" for x in events for f in x["fragments"]):
                        end += ", with a buffer"
                out.append((end, code, a - b, most, live["blocks_allocated"] - live["blocks_freed"] if live else None))
        counted.unlink(); source.unlink()
    return out


if __name__ == "__main__":
    table = collections.defaultdict(lambda: [0, 0, 0, 0])
    with rig.pool(4) as ex:
        for rows in ex.map(look, sorted(glob.glob(os.environ["LOOM_STARTS"] + "/**/*.json", recursive=True)), chunksize=8):
            for end, code, left, most, blocks in rows:
                t = table[end, code]
                t[0] += 1; t[1] += left != 0; t[2] = max(t[2], most); t[3] += bool(blocks)
    print("  runs  not all back  blocks not back  held  exit  ending")
    for (end, code), (n, bad, most, blocks) in sorted(table.items()):
        print(f"{n:6} {bad:13} {blocks:16} {most:5} {code:5}  {end}")
