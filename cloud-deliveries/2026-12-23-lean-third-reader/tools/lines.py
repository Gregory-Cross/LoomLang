#!/usr/bin/env python3
"""lines.py E3RUN EVALUATOR STARTS [--long BYTES]: whole FILES put before e3run, against what the reference evaluator says of each document in them.

Each case is (name, bytes of the file, the documents that a reader of PROGRAM-INPUT.md would find in it). e3run must
give one answer for each, in order, equal to the evaluator's answer to those very bytes. Written by the third reader."""
import importlib.util, json, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True
e3run, evaluator, starts = sys.argv[1:4]
long = int(sys.argv[sys.argv.index("--long") + 1]) if "--long" in sys.argv else 1_000_000
spec = importlib.util.spec_from_file_location("compare", Path(starts).resolve().parent / "compare.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
L = Path(starts).read_bytes().splitlines()
a, b = L[0], L[1]
wrong = a.replace(b'"build":"', b'"build":"\xff', 1); cut = a.replace(b'"build":"', b'"build":"\xe2\x82', 1)
fffd = a.replace(b'"build":"', b'"build":"\xef\xbf\xbd', 1)
pretty = json.dumps(json.loads(b), indent=1).encode()
mid = a.index(b',') + 1
pad = lambda c: a[:mid] + c * long + a[mid:]
assert len({a, b, wrong, cut, fffd}) == 5
CASES = [
 ("one document, last LF", a + b"\n", [a]), ("one document, no last LF", a, [a]),
 ("two documents", a + b"\n" + b + b"\n", [a, b]), ("two, no last LF", a + b"\n" + b, [a, b]),
 ("CR LF", a + b"\r\n" + b + b"\r\n", [a, b]), ("CR at the very end, no LF", a + b"\r", [a + b"\r"]),
 ("CR CR LF", a + b"\r\r\n" + b, [a + b"\r", b]), ("CR alone between tokens", a[:mid] + b"\r" + a[mid:], [a[:mid] + b"\r" + a[mid:]]),
 ("CR alone between two documents: trailing input", a + b"\r" + b, [a + b"\r" + b]),
 ("two documents on one line: trailing input", a + b + b"\n", [a + b]),
 ("empty lines, LF and CR LF, before, between, after", b"\n\r\n" + a + b"\n\n\r\n\n" + b + b"\n\n", [a, b]),
 ("a line of blanks is a document", b" \t\n" + a, [b" \t", a]), ("empty file", b"", []), ("only LF", b"\n", []),
 ("wrong byte in the first of two", wrong + b"\n" + b, [wrong, b]), ("wrong byte in the second", a + b"\n" + wrong, [a, wrong]),
 ("character cut short by its closing quote", cut + b"\n" + b, [cut, b]),
 ("character cut by the LF", a[:20] + b"\xe2\x82\n" + b, [a[:20] + b"\xe2\x82", b]),
 ("U+FFFD itself", fffd, [fffd]), ("wrong byte before the document", b"\xff" + a, [b"\xff" + a]), ("wrong byte after it", a + b"\xff\n" + b, [a + b"\xff", b]),
 ("byte order mark", b"\xef\xbb\xbf" + a, [b"\xef\xbb\xbf" + a]), ("NUL", a + b"\0", [a + b"\0"]),
 ("form feed, vertical tab, U+0085 and U+2028 end no line", a + b"\x0c\n" + a + b"\x0b\n" + a + b"\xc2\x85\n" + a + b"\xe2\x80\xa8", [a + b"\x0c", a + b"\x0b", a + b"\xc2\x85", a + b"\xe2\x80\xa8"]),
 ("0x0A and 0x0D as second byte of a character", a[:20] + b"\xc3\x0a" + b, [a[:20] + b"\xc3", b]),
 (f"a line longer by {long} blanks", pad(b" ") + b"\n" + b, [pad(b" "), b]), (f"longer by {long} CR", pad(b"\r") + b"\n", [pad(b"\r")]),
 (f"a text of {long} bytes", a.replace(b'"build":"', b'"build":"' + b"x" * long, 1) + b"\n" + b, [a.replace(b'"build":"', b'"build":"' + b"x" * long, 1), b]),
]
bad, answers = 0, {"run": 0, "refused": 0, "other": 0}
with tempfile.TemporaryDirectory() as tmp:
    for name, data, docs in CASES:
        f = Path(tmp) / "f"; f.write_bytes(data); began = time.time()
        p = subprocess.run([e3run, str(f)], capture_output=True); took = time.time() - began
        got = [json.loads(l) for l in p.stdout.splitlines()]
        got = [{o: {"refused": True} if "refused" in g[o] else g[o] for o in C.OBSERVERS} for g in got]
        want = [C.ask(evaluator, d) for d in docs]
        for w in want: answers[next((k for k in ("run", "refused") if k in w["ordinary"]), "other")] += 1
        ok = p.returncode == 0 and got == want
        bad += not ok
        print("ok " if ok else "BAD", name, f"({len(docs)} documents, {len(data)} bytes, e3run {took:.2f} s)" + ("" if ok else f" exit {p.returncode}, {len(got)} answers {p.stderr[:200]}"))
        if not ok and len(got) == len(want):
            print("    ", next(C.difference(g, w) for g, w in zip(got, want) if g != w))
print(f"{len(CASES)} files, {bad} differ; the evaluator's answers by kind: {answers}")
sys.exit(1 if bad else 0)
