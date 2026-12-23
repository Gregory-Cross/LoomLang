"""The repository's own planted rows and E1's escapes under the sanitizers.  python planted.py CONFIG
A planted image breaks an owner, a cell or a write on purpose, so exit 2 to 4 and an account that does not close are what it is for. Here only a
word of a sanitizer counts, and whether the stream is the frozen one."""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import lab, own, corpus
import a1_emit


def main():
    config, t0, kinds, bad = sys.argv[1], time.time(), collections.Counter(), []

    def one(item):
        folder, r = item
        plant = a1_emit.arm(r)
        raw = (folder / r["source"]["path"]).read_bytes()
        seen = None
        for mode in ("development", "production"):
            try:
                image, _ = lab.build(raw, config, mode, plant=plant)
                break
            except ValueError as e:
                seen = "refused by the emitter: " + str(e)[:40]
        else:
            return seen, None
        got = lab.run(image, (folder / r["emitted_offer"]["path"]).read_bytes())
        same = got[1] == (folder / r["stream"]["path"]).read_bytes()
        if any(m in got[2] for m in lab.MARKS) or got[0] not in (0, 2, 3, 4):
            return "SANITIZER", (r["control"], plant, mode, got[0], [x for x in got[2].decode(errors="replace").splitlines() if "ERROR" in x or "runtime error" in x or x.startswith("    #") ][:5])
        return f"{'equal' if same else 'other'} stream, exit {got[0]}", None if same else ("other stream", r["control"], r["observer"], got[2][:90])
    with ThreadPoolExecutor(2) as pool:
        for kind, detail in pool.map(one, [x for x in corpus.rows() if a1_emit.arm(x[1])]):
            kinds[kind] += 1
            if detail: bad.append(detail)
    for b in bad:
        if b[0] != "other stream": print(b)
    print("another stream than the healthy frozen one:", sorted({b[1] for b in bad if b[0] == "other stream"}))
    text = "\"\\/\b\f\n\r\t\x01\x1f\x7f\u00e9\u20ac\U0001f600"
    d = json.loads((lab.M2 / "frozen/A1/batch-A/starts/AG01.json").read_bytes())
    d["batch"], d["start"] = text, text * 50
    d["context"].update(admission=text, admission_map=text, build=text, program=text)
    raw = json.dumps(d).encode()
    image, _ = lab.build(raw, config)
    for ascii_only in (False, True):  # the launcher writes the letters themselves, but the reader also takes \u
        offer = json.loads(lab.offer_of(raw, "linked-exact", False))
        got = lab.run(image, (json.dumps(offer, ensure_ascii=ascii_only, sort_keys=True, separators=(",", ":")) + "\n").encode())
        kept = got[1] and all(json.loads(x)["batch"] == text for x in got[1].splitlines())
        print("escapes", "\\u" if ascii_only else "raw", "exit", got[0], lab.verdict(got), "kept" if kept else "LOST")
    print(config, dict(kinds), f"{time.time()-t0:.0f} s")


main()
