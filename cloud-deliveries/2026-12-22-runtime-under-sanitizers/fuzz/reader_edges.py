"""The bounds of the frame, and offers of about 8,000,000 bytes that hold one very long thing, as whole processes.  python reader_edges.py CONFIG"""
import os, subprocess, sys, tempfile, time
import build
import lab
import reader_times as T

TOP = 7_999_999  # payload bytes that pass, without the LF


def cases(edition, offer):
    """name, bytes for stdin, what the exit code must be, a part of what stderr must say"""
    good = offer[:-1]
    n = TOP - len(good)
    yield "empty", b"", 2, "expected one nonempty"
    yield "a line feed", b"\n", 2, "expected one nonempty"
    yield "no line feed", good, 2, "expected one nonempty"
    yield "a byte after the line feed", offer + b"x", 2, "expected one nonempty"
    yield "one byte", b"{\n", 2, "invalid M1-offer-1 envelope"
    if edition > 1:
        yield "the largest frame", good + b" " * n + b"\n", 0, ""
        yield "the largest frame, blanks first", b" " * n + good + b"\n", 0, ""
        yield "one byte more", good + b" " * (n + 1) + b"\n", 3, "transport byte limit"
    yield "one byte more, without an end", b"[" * (TOP + 1), 3, "transport byte limit"
    yield "the most bytes, without an end", b"[" * TOP, 2, "expected one nonempty"
    yield "open brackets", b"[" * TOP + b"\n", 2, "invalid M1-offer-1 envelope"
    yield "an open string", b'{"' + b"a" * (TOP - 2) + b"\n", 2, "invalid M1-offer-1 envelope"
    yield "a long string of two-byte letters, open", b'{"' + b"\xc3\xa9" * ((TOP - 2) // 2) + b"\n", 2, "invalid M1-offer-1 envelope"
    long = b"7" * (n - 100)
    put = T.put
    yield "a long name of the batch", put(offer, b'"batch":"', b'"batch":"' + b"b" * (n - 100)), None, ""
    yield "a long grant", put(offer, b'"W":100', b'"W":' + long), None, ""
    yield "a long visit", put(offer, b'"n0",1]', b'"n0",' + long + b"]"), None, ""
    yield "a long label", offer.replace(b'"v0"', b'"' + b"v" * (n // 2 - 100) + b'"'), None, ""
    yield "a long name of a member", put(offer, b'"batch":', b'"' + b"b" * (n - 100) + b'":'), 2, "invalid M1-offer-1 envelope"
    if edition == 1:
        yield "a long string of escapes", put(offer, b'"batch":"', b'"batch":"' + b"\\u0001" * ((n - 100) // 6)), None, ""
        yield "a long scheduled visit", put(offer, b'"schedule":"no-external-interruption"', b'"schedule":{"after":"before-quote","cause":"c","selection":["d","n0",' + long + b"]}"), None, ""
    if edition == 3:
        c = b'"v0":0,"c":["case","option",%s,%s,"v0"]'
        yield "a long count", put(offer, b'"v0":0', c % (long, b"1")), None, ""
        yield "a long number", put(offer, b'"v0":0', c % (b"2", long)), None, ""
        yield "a long number, reserved", put(put(offer, b'"v0":0', c % (b"2", long)), b'"builtin_pool":[]', b'"builtin_pool":["c"]'), None, ""
        yield "a long binary numeral", put(offer, b'"v0":0', b'"v0":0,"b":["natural",%d,"%s"]' % (n - 200, b"1" * (n - 200))), 0, ""
        yield "a long width", put(offer, b'"v0":0', b'"v0":0,"b":["natural",%s,"1"]' % long[:-100]), 2, "invalid M1-offer-1 envelope"
        yield "a wrong binary numeral", put(offer, b'"v0":0', b'"v0":0,"b":["natural",%d,"%s"]' % (n - 200, b"0" * (n - 200))), 2, "invalid M1-offer-1 envelope"


def main():
    config, bad, n, t0 = sys.argv[1], 0, 0, time.time()
    for edition in (1, 2, 3):
        raw = T.template(edition)
        image, _ = lab.build(raw, config)
        for name, data, code, said in cases(edition, lab.offer_of(raw, "linked-exact", True)):
            t = time.time()
            got = lab.run(image, data, timeout=300)
            err = got[2].decode(errors="replace").strip()
            v = lab.verdict(got)
            if v == "no live record" and "long label" not in name:
                v += "?"
            wrong = v or (code is not None and (got[0] != code or said not in err)) or len(data) > 8_000_001
            bad += bool(wrong); n += 1
            print(f"{'FAULT' if wrong else 'well'} | E{edition} | {name} | {len(data)} bytes | exit {got[0]} {err[:110]} | {len(got[1])} bytes out | {time.time()-t:.1f} s {v or ''}", flush=True)
        # standard input that can't be read: a folder
        with tempfile.TemporaryDirectory() as d:
            fd = os.open(d, os.O_RDONLY)
            r, w = os.pipe()
            done = subprocess.run([str(image)], stdin=fd, capture_output=True, pass_fds=(w,), env=dict(lab.ENV, LOOM_M1_READY=str(w)))
            os.close(fd); os.close(r); os.close(w)
            wrong = done.returncode != 3 or b"read failed" not in done.stderr
            bad += wrong; n += 1
            print(f"{'FAULT' if wrong else 'well'} | E{edition} | input that can't be read | exit {done.returncode} {done.stderr[:100]}")
    print(f"{config}: {n} cases, {bad} faults, {time.time()-t0:.0f} s")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
