"""Does run.py tell a false program from a right one? python3 test_run.py    A stand-in answers from the stored records and errs in one way."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); SET = os.path.join(os.path.dirname(HERE), "set")
STAND_IN = r'''
import json, lzma, sys, os, time, signal
mode, folder, observer, key = sys.argv[1:5]; name = key.split("/", 1)[1]; sys.stdin.buffer.read(); out = None
for l in lzma.open(folder + "/records.jsonl.xz", "rt", encoding="utf-8"):
    n, o, t = json.loads(l)
    if (n, o) == (name, observer): out = t.encode()
w = sys.stdout.buffer; refused = not out; L = out.splitlines(True)
if refused:
    if mode == "refusal-exit-1": print("no", file=sys.stderr); sys.exit(1)
    if mode == "refusal-writes": w.write(b"{}\n")
    if mode == "refusal-ignored": w.write(b"{}\n"); w.flush(); sys.exit(0)
    print("andere Worte: das Dokument gilt nicht" if mode == "other-words" else "refused", file=sys.stderr); sys.exit(2)
if mode == "one-number": out = out.replace(b'"committed_prefix_after":2', b'"committed_prefix_after":3')
if mode == "no-last-feed": out = out[:-1]
if mode == "extra-line": out += L[-1]
if mode == "crlf": out = out.replace(b"\n", b"\r\n")
if mode == "other-order": out = b"".join(json.dumps(dict(reversed(json.loads(l).items())), ensure_ascii=False, separators=(",", ":")).encode() + b"\n" for l in L)
if mode == "part-exit-0": out = b"".join(L[:-1])
if mode == "part-exit-3": w.write(b"".join(L[:-1])); w.flush(); print("limit", file=sys.stderr); sys.exit(3)
if mode == "all-exit-3": w.write(out); w.flush(); sys.exit(3)
if mode == "withheld": print("withheld", file=sys.stderr); sys.exit(4)
if mode == "refuses-all": print("refused", file=sys.stderr); sys.exit(2)
if mode == "slow": time.sleep(30)
if mode == "crash": os.kill(os.getpid(), signal.SIGKILL)
if mode == "same-observer" and observer == "linked-exact": out = out.replace(b"linked-exact", b"ordinary")
w.write(out)
'''
E = [l.rstrip("\n").split("\t") for l in open(os.path.join(SET, "expected.tsv"), encoding="utf-8")][1:]        # two documents that run, one that is refused
PAID = sorted((int(b), n) for n, o, x, b, _ in E if x == "0" and int(b) > 6000 and o == "ordinary")
OK, REF = PAID[0][1] + "," + PAID[-1][1], next(n for n, _, x, _, _ in E if x == "2")
WANT = {"right": (6, 0, 0), "other-words": (6, 0, 0), "refusal-exit-1": (4, 0, 2), "refusal-writes": (4, 2, 0), "refusal-ignored": (4, 2, 0), "one-number": (2, 4, 0), "no-last-feed": (2, 4, 0),
        "extra-line": (2, 4, 0), "crlf": (2, 4, 0), "other-order": (2, 4, 0), "part-exit-0": (2, 4, 0), "part-exit-3": (2, 0, 4), "all-exit-3": (2, 0, 4), "withheld": (2, 0, 4), "refuses-all": (2, 4, 0),
        "slow": (2, 0, 4), "crash": (2, 0, 4), "same-observer": (4, 2, 0)}
bad = 0
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "stand_in.py"); open(p, "w", encoding="utf-8").write(STAND_IN)
    for m, (a, b, c) in WANT.items():
        q = subprocess.run([sys.executable, "-B", os.path.join(SET, "run.py"), "--cmd", f"{sys.executable} -B {p} {m} {SET} {{observer}} {{key}}", "--set", "large", "--only", OK + "," + REF,
                            "--seconds", "3", "--jobs", "4"], capture_output=True, text=True)
        good = f"{a} match, {b} different, {c} incomplete" in q.stdout and q.returncode == (0 if a == 6 else 1); bad += not good
        print("ok " if good else "BAD", m, "|", q.stdout.strip().splitlines()[-1] if q.stdout else q.stderr[-300:], "|", q.stdout.split("\t")[3][:110] if "\t" in q.stdout else "")
sys.exit(bad > 0)
