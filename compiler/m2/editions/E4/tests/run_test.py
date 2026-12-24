#!/usr/bin/env python3
"""The tests of run.py: python3 run_test.py. Python 3.8 or newer, about ten seconds, nothing outside a temporary folder is written.
First the set with one thing wrong in it: the runner must name it and run nothing. Then stand-ins for a program: one that is right and some that err in one way."""
import contextlib, hashlib, io, json, lzma, os, re, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import run
NAMES = ("reads-white-space", "refuses-true", "gap03", "divmod-64-by-2-C60")
STAND_IN = '''import json, sys
how, folder, observer = sys.argv[1:4]; d = json.loads(sys.stdin.buffer.read()); w = json.load(open(folder + "/some.json")); code, text = w[d["start"] + " " + observer]; out = text.encode()
if code == 2 and how != "silent": sys.stderr.write(how[6:] if how.startswith("says: ") else "refused: no reason")
if how == "admits" and code == 2: code = 0
if how == "speaks" and code == 2: out = b"no\\n"
if how == "limit where a refusal is due" and code == 2: code = 3
elif how == "a line, then a limit, where a refusal is due" and code == 2: code, out = 3, b"no\\n"
elif code == 0:
    if how == "refuses": code, out = 2, b""; sys.stderr.write("refused: no reason")
    if how.startswith("breaks down: "): code, out = 2, b""; sys.stderr.write(how[13:])
    if how == "silent": code, out = 2, b""
    if how.startswith("own stop"):       # the last paid event has no room for its line
        lines = [json.loads(l) for l in out.splitlines()]; k = max(i for i, l in enumerate(lines) if l["kind"] == "private-event" and l["debit_attempted"]); cause = "stack guard" if "stack" in how else "memory guard"
        sys.path.insert(0, w["here"]); sys.dont_write_bytecode = True; import run; p = lines[-1]; p["projection"].pop("result", None); p["projection"]["stop"] = dict(cause=cause); p["private_projection_accesses"] = []
        e = lines[k] = run.stopped(lines[k], next((l["latest_debit"] for l in reversed(lines[:k]) if l["kind"] == "private-event"), [0, 0]), cause)
        if "available" in p["projection"] and not any([l.get(x) for x in ("definition", "occurrence", "visit")] == d["selection"] for l in lines[:k]): p["projection"].update(available=e["settled"], selected_debit=[0, 0])
        if "another batch" in how: p["batch"] = "x"
        if "wrong site" in how: e["site"] = "d.none"
        if "wrong balance" in how: e["settled"] = [0, 0]
        if "a result" in how: p["projection"] = dict(result=0)
        if "wrong line" in how: lines[0]["batch"] = "x"
        code, out = 3, "".join(json.dumps(l, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\\n" for l in [*lines[:k + 1], p]).encode()
        if "exit 0" in how: code, out = 0, b"".join(out.splitlines(True)[:-1])
        if "bytes after it" in how: out += b"?"
        if "cut" in how: out = b"".join(out.splitlines(True)[:-1])[:-99] + (b"?" if "other bytes" in how else b"")
    if how == "limit": code, out = 3, b"".join(out.splitlines(True)[:1])
    if how == "limit, wrong line": code, out = 3, b"".join(out.splitlines(True)[:1]).replace(b'"W":', b'"W":1', 1)
    if how == "limit, cut line": code, out = 3, out[:len(out) // 2]
    if how == "limit, cut line of other bytes": code, out = 3, out[:len(out) // 2] + b"?"
    if how == "limit 0": out = b"".join(out.splitlines(True)[:1])
    if how == "one digit": out = out.replace(b'"W":', b'"W":1', 1)
    if how == "spaces": out = out.replace(b'","', b'", "', 1)
    if how == "no line feed": out = out[:-1]
    if how == "other words": sys.stderr.write("anything")
sys.stdout.buffer.write(out); sys.stdout.flush(); sys.exit(code)'''

def ask(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = run.main(list(args))
    return code, out.getvalue()

def edit(folder, name, change):
    p = os.path.join(folder, name); b = open(p, "rb").read(); c = change(b); assert b != c, name; open(p, "wb").write(c)

def seal(folder):
    open(os.path.join(folder, "SHA256SUMS"), "wb").write("".join("%s  %s\n" % (hashlib.sha256(open(os.path.join(folder, n), "rb").read()).hexdigest(), n) for n in run.FILES).encode())

def without(b, name): return b"".join(l + b"\n" for l in b.split(b"\n")[:-1] if b'"start":"%s"' % name not in l)
def damaged():
    """(what is wrong, the change, the words that must be said)"""
    first = lambda b: b.split(b"\n")[0] + b"\n"
    yield "a document is missing", lambda f: edit(f, "starts.jsonl", lambda b: without(b, b"gap03")), "gap03 is missing in starts.jsonl"
    yield "a document too many", lambda f: edit(f, "starts.jsonl", lambda b: b + first(b).replace(b'"start":"', b'"start":"new-')), "is one too many"
    yield "a document changed", lambda f: edit(f, "starts.jsonl", lambda b: re.sub(rb'("grant":\{"C":0,"W":)3(\}(?=[^\n]*"start":"gap03"))', rb"\g<1>4\2", b)), "gap03 is changed"
    yield "a document twice", lambda f: edit(f, "starts.jsonl", lambda b: b + first(b)), "stands twice"
    yield "a line of the table is missing", lambda f: edit(f, "SET.tsv", lambda b: b"".join(l + b"\n" for l in b.split(b"\n")[:-1] if not l.startswith(b"gap03\t"))), "gap03 is one too many"
    yield "an expected answer is missing", lambda f: edit(f, "expected.tsv", lambda b: re.sub(rb"gap03\tordinary[^\n]*\n", b"", b)), "expected.tsv and SET.tsv differ at gap03"
    yield "an expected answer changed", lambda f: edit(f, "expected.tsv", lambda b: re.sub(rb"(gap03\tordinary\t0\t\d+\t)[0-9a-f]", rb"\1x", b)), "another record than expected.tsv names"
    yield "a record changed", lambda f: edit(f, "records.jsonl.xz", lambda b: lzma.compress(lzma.decompress(b).replace(b"deficits", b"deficit", 1))), "another record than expected.tsv names"
    yield "a key changed", lambda f: edit(f, "KEYS.tsv", lambda b: b.replace(b"H.both", b"H.bath", 1)), "KEYS.tsv isn't the file that SHA256SUMS names"
    yield "half a file", lambda f: edit(f, "records.jsonl.xz", lambda b: b[:-99]), "Error"

def main():
    failed = []; n = 0
    def must(what, ok, said=""):
        nonlocal n; n += 1
        if not ok: failed.append(what); print("FAILED:", what, said[:300])
    with tempfile.TemporaryDirectory() as t:
        must("the set is whole", not run.whole(HERE), str(run.whole(HERE)[:3]))
        for k, (what, change, words) in enumerate(damaged()):
            for sealed in (False, True):       # with the old digests, and with new ones, as after an edit that somebody thought was right
                f = os.path.join(t, "%d-%d" % (k, sealed)); shutil.copytree(HERE, f, ignore=shutil.ignore_patterns("__pycache__")); change(f)
                if sealed:
                    if what == "a key changed": continue
                    seal(f)
                ran = os.path.join(f, "ran"); code, said = ask("--folder", f, "--show", "99", "--cmd", '"%s" -c "open(r\'%s\',\'w\')"' % (sys.executable.replace("\\", "/"), ran.replace("\\", "/")))
                must(what + (", sealed anew" if sealed else ""), code == 1 and words in said and "WHOLE" in said and not os.path.exists(ran), said); shutil.rmtree(f)
        want = {(l[0], l[1]): int(l[2]) for l in (l.split("\t") for l in open(os.path.join(HERE, "expected.tsv"), encoding="utf-8").read().splitlines()[1:])}
        with lzma.open(os.path.join(HERE, "records.jsonl.xz"), "rt", encoding="utf-8", newline="\n") as f: some = {a + " " + o: (want[a, o], x) for a, o, x in map(json.loads, f) if a in NAMES}
        some["here"] = HERE
        json.dump(some, open(os.path.join(t, "some.json"), "w")); open(os.path.join(t, "stand_in.py"), "w").write(STAND_IN)
        for how, m, d, i in (("right", 8, 0, 0), ("other words", 8, 0, 0), ("admits", 6, 2, 0), ("speaks", 6, 2, 0), ("refuses", 2, 6, 0), ("silent", 0, 0, 8), ("limit", 2, 0, 6),
                # E4-e: with exit 2 a line must begin with one of four words. The words of a breakdown, of a wrong command or of a sentence with the word in it are none
                *(("says: " + w, 8, 0, 0) for w in ("program: x at /pool", "document: x", "reader: x", "a warning\nrefused: x")), *(("says: " + w, 6, 0, 2) for w in ("Fatal error: exception Out_of_memory", "fatal error: runtime: out of memory", "the document is refused: x", " refused: x", "Refused: x", "refused : x", "refused")),
                *(("breaks down: " + w, 2, 0, 6) for w in ("Fatal error: exception Out_of_memory", "python3: can't open file x", "m1 child: retain overflow")),
                ("own stop", 2, 0, 6), ("own stop, stack, at no call", 2, 6, 0), ("own stop, wrong site", 2, 6, 0), ("own stop, wrong balance", 2, 6, 0), ("own stop, exit 0, nothing after it", 2, 0, 6), ("own stop, cut in its line", 2, 0, 6), ("own stop, cut, other bytes", 2, 6, 0), ("own stop, then a result", 2, 6, 0), ("own stop, after a wrong line", 2, 6, 0), ("own stop, a projection of another batch", 2, 6, 0), ("own stop, bytes after it", 2, 6, 0),
                ("limit, wrong line", 2, 6, 0), ("limit, cut line", 2, 0, 6), ("limit, cut line of other bytes", 2, 6, 0), ("limit where a refusal is due", 6, 0, 2), ("a line, then a limit, where a refusal is due", 6, 2, 0),
                ("limit 0", 2, 6, 0), ("one digit", 2, 6, 0), ("spaces", 2, 6, 0), ("no line feed", 2, 6, 0)):
            q = lambda s: '"' + s.replace("\\", "/") + '"'
            code, said = ask("--set", "large", "--only", ",".join(NAMES), "--cmd", " ".join((q(sys.executable), "-I", q(os.path.join(t, "stand_in.py")), q(how), q(t), "{observer}")))
            must("a program that is or does: " + how, code == (m != 8) and "%d match, %d different, %d incomplete" % (m, d, i) in said, said)
        try: code, said = ask("--set", "large", "--only", "gap03,no-such-name", "--cmd", " ".join((q(sys.executable), "-I", q(os.path.join(t, "stand_in.py")), "right", q(t), "{observer}")))
        except SystemExit as e: code, said = e.code, ""
        must("a name that isn't in the set", code not in (0, None), said)
    print("%d tests, %s" % (n, "all pass" if not failed else "%d FAILED" % len(failed))); return 1 if failed else 0
if __name__ == "__main__": sys.exit(main())
