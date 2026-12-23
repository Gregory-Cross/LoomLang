"""How long a start takes on offers that are made to be slow.  python reader_times.py [part of a name] [--limit SECONDS]

The program is the identity, so the time is the reader's, the catalogue's and the printer's. Each kind of offer doubles its size until one run
passes the limit. Then the last two times give the exponent, and with it an estimate for 8,000,000 bytes. The estimate is an INFERENCE.
Two builds without a sanitizer: -O0, as the team's flags have it, and -O2."""
import json, math, resource, sys, time
import numpy as np
import build
import lab
import a1_emit

TOP = 7_999_000
START = {1: "E1/mixed/MIX1", 2: "E2/mixed/WS1", 3: "E3/mixed/Entry"}


def template(edition):
    d = json.loads(build.program_path(START[edition]).read_bytes())
    d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n0", "sites": {"n0": ["local", "d.p"]}}}}
    d["selection"] = ["d", "n0", 1]
    d["grant"] = {"W": 100, "C": 100}
    d["pool"] = {"e": ["tuple", []], "v0": 0} if edition > 1 else {"v0": 0}
    if edition == 3:
        d["builtin_pool"] = []
    d["admissions"] = {"h0": "v0"}; d["offered"] = ["h0"]
    return a1_emit.written(d)


def put(offer, old, new):
    assert offer.count(old) == 1, old
    return offer.replace(old, new)


def many(offer, n, value):
    return put(offer, b'"v0":0', b'"v0":0,' + b",".join(value(i) for i in range(n)))


def names(n):
    return [b"%07x" % i for i in range(n)]


def crowded(n):
    """n labels of 7 letters whose places in the index of n+2 entries all lie in its first part, so that they form one block of full places."""
    size = 16
    while size < 2 * (n + 2):
        size *= 2
    region, out, at = max(16, size // 64), [], 0
    letters = np.frombuffer(b"abcdefghijklmnopqrstuvwxyz234567", np.uint8).astype(np.uint64)
    while sum(map(len, out)) < n:
        i = np.arange(at, at + 4_000_000, dtype=np.uint64); at += 4_000_000
        h = np.full(i.shape, 14695981039346656037, np.uint64)
        text = np.empty((len(i), 7), np.uint8)
        for k in range(7):
            c = letters[(i >> np.uint64(5 * (k % 7))) & np.uint64(31)]
            text[:, k] = c
            h = (h ^ c) * np.uint64(1099511628211)
        h ^= h >> np.uint64(32)
        out.append(text[(h & np.uint64(size - 1)) < region])
    return [bytes(x) for x in np.concatenate(out)[:n]]


KINDS = {  # name: (edition, how a size in bytes gives an offer)
    "E1 one decimal numeral": (1, lambda o, s: put(o, b'"v0":0', b'"v0":' + b"7" * s)),
    "E2 one decimal numeral, no root reaches it": (2, lambda o, s: put(o, b'"v0":0', b'"v0":0,"v1":' + b"7" * s)),
    "E3 one decimal numeral, no root reaches it": (3, lambda o, s: put(o, b'"v0":0', b'"v0":0,"v1":' + b"7" * s)),
    "E3 one binary numeral, offered, so it is printed": (3, lambda o, s: put(o, b'"v0":0', b'"v0":["natural",%d,"%s"]' % (s, b"1" * s))),
    "E3 one binary numeral, no root reaches it": (3, lambda o, s: put(o, b'"v0":0', b'"v0":0,"v1":["natural",%d,"%s"]' % (s, b"1" * s))),
    "E1 many handles": (1, lambda o, s: put(o, b'"h0":"v0"', b'"h0":"v0",' + b",".join(b'"%s":"v0"' % x for x in names(s // 15)))),
    "E1 many entries": (1, lambda o, s: many(o, s // 18, lambda i: b'"%07x":%d' % (i, i + 1000000))),
    "E2 many entries, common names": (2, lambda o, s: many(o, s // 18, lambda i: b'"%07x":%d' % (i, i + 1000000))),
    "E2 many entries, names that crowd the index": (2, lambda o, s: (lambda x: many(o, len(x), lambda i: b'"%s":%d' % (x[i], i + 1000000)))(crowded(s // 18))),
    "E3 many handles, names that crowd the index": (3, lambda o, s: put(o, b'"h0":"v0"', b'"h0":"v0",' + b",".join(b'"%s":"v0"' % x for x in crowded(s // 15)))),
    "E2 one chain of tuples, offered": (2, lambda o, s: put(put(o, b'"h0":"v0"', b'"h0":"%07x"' % (s // 32 - 1)), b'"v0":0', b'"v0":0,' + b",".join(b'"%07x":["tuple",["%s"]]' % (i, b"%07x" % (i - 1) if i else b"v0") for i in range(s // 32)))),
    "E3 one wide tuple, offered": (3, lambda o, s: put(put(o, b'"h0":"v0"', b'"h0":"w"'), b'"v0":0', b'"v0":0,"w":["tuple",[' + b",".join([b'"v0"'] * (s // 5)) + b"]]")),
    "E3 a doubling tower of tuples, reserved": (3, lambda o, s: put(put(o, b'"v0":0', b'"v0":0,' + b",".join(b'"t%d":["tuple",["%s","%s"]]' % (i, *2 * [b"t%d" % (i - 1) if i else b"v0"]) for i in range(s // 45))), b'"builtin_pool":[]', b'"builtin_pool":["t%d"]' % (s // 45 - 1))),
    "E3 a doubling tower of tuples, offered": (3, lambda o, s: put(put(o, b'"v0":0', b'"v0":0,' + b",".join(b'"t%d":["tuple",["%s","%s"]]' % (i, *2 * [b"t%d" % (i - 1) if i else b"v0"]) for i in range(s // 45))), b'"h0":"v0"', b'"h0":"t%d"' % (s // 45 - 1))),
    "E2 a doubling tower of tuples, offered": (2, lambda o, s: put(put(o, b'"v0":0', b'"v0":0,' + b",".join(b'"t%d":["tuple",["%s","%s"]]' % (i, *2 * [b"t%d" % (i - 1) if i else b"v0"]) for i in range(s // 45))), b'"h0":"v0"', b'"h0":"t%d"' % (s // 45 - 1))),
}


def main():
    argv = sys.argv[1:]
    limit = float(argv.pop(argv.index("--limit") + 1)) if "--limit" in argv else 30
    part = next((x for x in argv if x != "--limit"), "")
    raws = {e: template(e) for e in START}
    for name, (edition, make) in KINDS.items():
        if part not in name:
            continue
        offer = lab.offer_of(raws[edition], "ordinary", True)
        for config in ("gcc-plain", "gcc-O2"):
            image, _ = lab.build(raws[edition], config)
            rows, size = [], 62500
            while True:
                size = min(size, TOP - 2000)
                data = make(offer, size)
                assert len(data) <= 8_000_000
                before = resource.getrusage(resource.RUSAGE_CHILDREN)
                t0 = time.time()
                got = lab.run(image, data, timeout=max(4 * limit, 60))
                wall = time.time() - t0
                after = resource.getrusage(resource.RUSAGE_CHILDREN)
                rows.append((len(data), after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime))
                if wall > limit or size >= TOP - 2000 or got[0] == "timeout":
                    break
                size *= 2
            (n1, t1), (n2, t2) = rows[-2:] if len(rows) > 1 else rows * 2
            power = math.log(t2 / t1) / math.log(n2 / n1) if t1 > .05 and n2 > n1 else None
            whole = n2 > 7_900_000
            guess = "" if whole or not power else f" exponent {power:.2f}, so about {t2 * (8e6 / n2) ** power:.0f} s at 8,000,000 bytes"
            said = got[2].decode(errors="replace").strip()[:90]
            print(f"{name} | {config} | " + ", ".join(f"{n} bytes {t:.2f} s" for n, t in rows[-3:]) + f" |{guess} | exit {got[0]} {said}", flush=True)


if __name__ == "__main__":
    main()
