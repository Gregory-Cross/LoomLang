"""The 2,000 starts of dot/0429, whose records an outside author worked out from the page alone, against the evaluator and the compiled programs.
python3 -B dot29.py PACKED.json.xz.b64 PART OF [FAULT]    (settings as both.py says; FAULT 0..11 of faults.py, as a control)"""
import base64, collections, hashlib, json, lzma, sys
from concurrent.futures import ProcessPoolExecutor
import both, faults
PLANT = faults.FAULTS[int(sys.argv[4])][1:] if len(sys.argv) > 4 else None
text = lambda x: (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def look(job):
    k, d, want = job; count, bad = collections.Counter(), []
    mode = both.MODES[k % 2]
    try: path = both.image(d, mode, PLANT)
    except ValueError as why: path = None; reason = str(why)[:70]
    for o in both.OBSERVERS:
        code, records = want[o]; page = b"".join(map(text, records))
        e = both.evaluated(d, o)
        same = e[0] == code and (e[1] == page or code == 2)
        count["evaluator", f"exit {code}", "as the page" if same else "DIFFERENT"] += 1
        if not same: bad.append((d["start"], o, "evaluator", e[0], e[2][:80]))
        if path is None: count["compiler refuses the start", f"exit {code}", reason] += 1; continue
        c = both.compiled(path, d, o); same = c[0] == code and (c[1] == page or code == 2 and not c[1]) and (code == 2 or not both.difference((code, page, ""), c))
        count["compiled " + mode, f"exit {code}", "as the page" if same else "DIFFERENT"] += 1
        if not same: bad.append((d["start"], o, "compiled", c[0], c[2][:80]))
    return count, bad


if __name__ == "__main__":
    raw = lzma.decompress(base64.b64decode(open(sys.argv[1]).read())); part, of = map(int, sys.argv[2:4])
    p = json.loads(raw); want = collections.defaultdict(dict)
    for r in p["records"]:
        if r["policy"] == "R+1": want[r["start"]][r["observer"]] = (r["exit"], r["records"])
    jobs = [(k, d, want[d["start"]]) for k, d in enumerate(p["starts"])][part::of]
    print(len(jobs), "starts; the packed text has SHA-256", hashlib.sha256(raw).hexdigest())
    total, bad = collections.Counter(), []
    with ProcessPoolExecutor(4) as ex:
        for c, b in ex.map(look, jobs, chunksize=8): total += c; bad += b
    for k, n in sorted(total.items()): print(f"{n:6}", *k)
    print("DIFFERENT:", len(bad), bad[:4])
