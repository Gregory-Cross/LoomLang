"""Checks behind POINTS.md. python3 -B points.py REPO EVALUATOR   (under a minute; writes only to a temporary folder)
Own code for the experiments; the judge under test is REPO/compiler/m2/editions/E4/tests/run.py, the reader of the writer is machine/a1_emit.py."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
REPO, EV = Path(sys.argv[1]).resolve(), str(Path(sys.argv[2]).resolve())
SET = REPO / "compiler/m2/editions/E4/tests"
sys.path[:0] = [str(REPO / "compiler/m2/machine"), str(REPO / "compiler/m2")]
import a1_emit
dump = lambda d: json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
starts = {d["start"]: d for d in (json.loads(l) for l in (SET / "starts.jsonl").read_bytes().split(b"\n") if l)}
def run(raw, d, o="ordinary"):
    p = subprocess.run([EV, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, p.stdout, p.stderr.decode()
def judge(name, out, code, observer="ordinary"):
    """what the set's own runner says of a program that prints `out` and ends with `code`"""
    with tempfile.TemporaryDirectory() as t:
        Path(t, "out").write_bytes(out)
        Path(t, "p.py").write_text("import sys\nfrom pathlib import Path\nsys.stdin.buffer.read()\nif sys.argv[1]==%r: sys.stdout.buffer.write(Path(%r).read_bytes()); sys.stdout.flush(); sys.exit(%d)\nsys.exit(9)\n" % (observer, t + "/out", code))
        q = subprocess.run([sys.executable, "-B", str(SET / "run.py"), "--cmd", f"{sys.executable} {t}/p.py {{observer}}", "--only", name, "--set", "large"], capture_output=True, text=True)
        rows = [l for l in q.stdout.splitlines() if l.split("\t")[0] in ("match", "different", "incomplete") and f"\t{observer}\t" in l]
        return rows[0].split("\t")[0] + " | " + rows[0].split("\t")[3][:110] if rows else "match | (no row of a failure)"

print("== 1. line feeds")
d = starts["row-local-read-hold"]; one, many = dump(d), json.dumps(d, indent=1).encode()
flat = many.replace(b"\n", b" ")
print("lines in the long form:", many.count(b"\n") + 1, "| reference: one line == many lines == LF made a blank:", run(one, d) == run(many, d) == run(flat, d), "| exit", run(many, d)[0])
for o in ("ordinary", "linked-exact"):
    a, b = a1_emit.prepare(one, o), a1_emit.prepare(many, o)
    print("writer of compiled programs, prepare(): subject and offer the same for both forms:", a[:2] == b[:2], "| the program is in the offer:", b'"program":{' in a[1], "| LF in the offer:", a[1].count(b"\n"))
print("a refusal keeps its byte when LF becomes a blank:", run(many + b"x", d)[2] == run(flat + b"x", d)[2], "|", run(flat + b"x", d)[2].strip())

print("== 2. and 3. a build's own stop, made from the reference's ordered stop at `hold`")
def own_stop(name, site, visit, cause):
    d = starts[name]; e = json.loads(dump(d)); e["context"]["schedule"] = {"selection": [*site, visit], "after": "hold", "cause": cause}
    code, out, err = run(dump(e), e); assert code == 0, err
    lines = [json.loads(x) for x in out.split(b"\n")[:-1]]
    for x in lines:
        if "start_context" in x: x["start_context"]["schedule"] = d["context"]["schedule"]
    return b"".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False, sort_keys=True).encode() + b"\n" for x in lines)
def find(test):
    for n, d in starts.items():
        code, out, _ = run(dump(d), d)
        if code or d["context"]["schedule"] != "no-external-interruption": continue
        for x in map(json.loads, out.split(b"\n")[:-1]):
            if x["kind"] == "private-event" and "commit" in x["terminal"] and "stop" not in x["terminal"] and test(d, x): return n, (x["definition"], x["occurrence"]), x["visit"]
n, s, v = find(lambda d, x: x["event"] in ("tuple", "case"))
text = own_stop(n, s, v, "memory guard")
print("memory guard at", ".".join(s), "of", n, "| runner, exit 3:", judge(n, text, 3), "\n   the same with exit 0:", judge(n, text, 0))
broken = text.replace(b'"cause":"memory guard"', b'"cause":"no room"')
print("   control, another cause:", judge(n, broken, 3))
def self_root(d, x):
    f = d["program"]["definitions"].get(x["definition"], {})
    return x["event"] == "call" and f.get("root") == x["occurrence"] and x["target"] == x["definition"] if "target" in x else x["event"] == "call" and x["source"]["target"] == x["definition"] and x["occurrence"] in ([f.get("root")] + [r["body"] for r in f.get("rules", [])])
hit = find(self_root)
print("a paid self call at the root of a rule's body:", hit)
if hit:
    n, s, v = hit; text = own_stop(n, s, v, "stack guard")
    print("stack guard there | runner, exit 3:", judge(n, text, 3))
print("== 4. the limit of 8,000,000 bytes")
M = 8_000_000; t = one[:-1]
for what, raw in [("whole, 8,000,000", one + b" " * (M - len(one))), ("whole, 8,000,001", one + b" " * (M + 1 - len(one))), ("not closed, 8,000,000", t + b" " * (M - len(t))), ("not closed, 8,000,001", t + b" " * (M + 1 - len(t))), ("byte 0 is wrong, 8,000,001", b"x" + b" " * M)]:
    r = run(raw, d); print(f"{what}: exit {r[0]}, {len(r[1])} bytes out, {r[2].strip()!r}")
