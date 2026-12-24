"""Twenty programs that break off, given to the runner of edition 4's set and to both comparers, each through its own whole judgement.
    python3 -B twenty.py TREE EVALUATOR [--words] [--runner RUN.PY]
The document is one of the set (13 divided by 3 as in the page's example is not in it, so a division is chosen by its event). Each program prints fixed bytes, says fixed words and ends
with a fixed exit. The runner starts it as a process. stream_compare.py takes it through its own execute() with the stand-ins of its test, a1_compare.py through its own compare() with a
receipt made here; only the tables of expected rows (resolved_expectations) are replaced, since a start of this set has none there.
The page's answer was written down before the three were asked (PAGE below): B incomplete, D different. `none` is a comparer's "no verdict", which counts as incomplete."""
import argparse, hashlib, json, lzma, os, signal, subprocess, sys, tempfile, types
from pathlib import Path
p = argparse.ArgumentParser(); p.add_argument("tree", type=Path); p.add_argument("evaluator"); p.add_argument("--out"); a = p.parse_args()
sys.set_int_max_str_digits(0); T = a.tree.resolve(); M2 = T / "compiler/m2"; SET = M2 / "editions/E4/tests"
sys.path[:0] = [str(M2 / "development"), str(M2 / "machine"), str(M2)]
import stream_compare_test as t, a1_compare as A, a1_emit
import machine.a1_emit as E
S = t.S
docs = {json.loads(l)["start"]: l + b"\n" for l in (SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
text = {}
with lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
    for l in f:
        n, o, x = json.loads(l)
        if o == "ordinary": text[n] = x.encode()
def usable(n):
    L = text[n].splitlines(True)
    if len(L) < 5 or len(text[n]) > 30000 or b'"result"' not in L[-1]: return False
    try: E.prepare(docs[n], "ordinary")
    except Exception: return False
    k = [i for i, x in enumerate(L) if json.loads(x).get("event") == "divmod"]
    return len(k) == 1 and k[0] >= 3 and len(json.loads(L[k[0]])["fragments"]) > 3
NAME = next(n for n in docs if usable(n)); W = text[NAME]; L = W.splitlines(True); D = next(i for i, x in enumerate(L) if json.loads(x).get("event") == "divmod")
REFUSED = next(n for n in docs if not text[n])
paid, before = json.loads(L[D]), json.loads(next(x for x in reversed(L[:D]) if b'"latest_debit"' in x))
stop = A.stop_record(paid, before["latest_debit"], "memory guard"); last = json.loads(L[-1])
stopped = E.encode(dict(last, projection=dict({k: v for k, v in last["projection"].items() if k != "result"}, stop=dict(cause="memory guard")), private_projection_accesses=[]))
one, two = L[0], b"".join(L[:2]); wrong = L[1].replace(b'"visit":1', b'"visit":7', 1); assert wrong != L[1]
LIMIT = b"loom limit: number width at d.n visit 1\r\nm1 child: number width\r\n"; REC = b"m1 child: record transport\r\n"; MEM = b"m1 child: memory guard\r\n"; BAD = b"m1 child: invalid M1-offer-1 envelope\r\n"
CRASH = -signal.SIGSEGV
# what, bytes, exit, words, the page's answer
CASES = [
 ("1 nothing, a limit is named", b"", 3, LIMIT, "B"), ("2 nothing, no word, exit 1", b"", 1, b"", "B"), ("3 nothing, no word, exit 2", b"", 2, b"", "B"), ("4 nothing, exit 2, says that it refuses the document", b"", 2, BAD, "D"),
 ("5 nothing, crash", b"", CRASH, b"", "B"), ("6 two right lines, a limit is named", two, 3, LIMIT, "B"), ("7 two right lines, no word, exit 2", two, 2, b"", "B"), ("8 two right lines, crash", two, CRASH, b"", "B"),
 ("9 the third line cut in the middle, output failed", two + L[2][:90], 3, REC, "B"), ("10 the first line cut in the middle, crash", one[:40], CRASH, b"", "B"), ("11 only the last line feed is missing, output failed", W[:-1], 3, REC, "B"),
 ("12 the third line cut, its last byte wrong, output failed", two + L[2][:90] + b"?", 3, REC, "D"), ("13 a wrong whole line, a limit is named", one + wrong, 3, LIMIT, "D"), ("14 a wrong whole line, crash", one + wrong, CRASH, b"", "D"),
 ("15 a wrong first bytes, crash", b"Segmentation", CRASH, b"", "D"), ("16 a line left out, a limit is named", one + L[2], 3, LIMIT, "D"), ("17 a line twice, a limit is named", one + one, 3, LIMIT, "D"),
 ("18 the whole record, then exit 3", W, 3, LIMIT, "B"), ("19 the whole record and one line more, crash", W + L[-1], CRASH, b"", "D"), ("20 no room for a record: the stop of the memory guard", b"".join(L[:D]) + stop + stopped, 3, MEM, "B")]
REFUSALS = [("R1 a refused document: nothing, a limit is named", b"", 3, b"m1 child: child stdin storage unavailable\r\n", "B"), ("R2 a refused document: a line, then a limit", one, 3, LIMIT, "D"), ("R3 a refused document: a line, then a crash", one, CRASH, b"", "D"),
 ("R4 a refused document: nothing, no word, exit 2", b"", 2, b"", "B"), ("R5 a refused document: nothing, exit 2, says so", b"", 2, BAD, "agreement")]
sha = lambda b: hashlib.sha256(b).hexdigest(); bind = lambda b: dict(bytes=len(b), sha256=sha(b))

def runner(name, out, code, err):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "o").write_bytes(out); (d / "e").write_bytes(err)
        (d / "p.py").write_text("import os,sys\nsys.stdin.buffer.read()\nos.write(1,open(%r,'rb').read())\nos.write(2,open(%r,'rb').read())\nos.kill(os.getpid(),%d) if %d<0 else os._exit(%d)\n" % (str(d / "o"), str(d / "e"), -code if code < 0 else 0, code, max(code, 0)))
        q = subprocess.run([sys.executable, "-I", "-B", str(SET / "run.py"), "--set", "large", "--only", name, "--cmd", "%s -I %s" % (sys.executable, d / "p.py")], capture_output=True, text=True)
    n = [int(x) for x in __import__("re").search(r"(\d+) match, (\d+) different, (\d+) incomplete", q.stdout).groups()]     # both observers run; the record is that of `ordinary`
    line = next((l for l in q.stdout.splitlines() if "\tordinary\t" in l), None)
    return "agreement" if line is None and n[0] else {"different": "D", "incomplete": "B"}[line.split("\t")[0]]

def stream(name, out, code, err):
    case = types.SimpleNamespace(start=json.loads(docs[name], parse_int=None), observer="ordinary"); g = t.verdict(case, text[name], out, (0, code))
    return {"incomplete": "B", "established mismatch": "D", "agreement": "agreement"}[g["conclusion"]]

def compared(name, out, code, err):
    raw, ref = docs[name], text[name]; subject, wire, fields = E.prepare(raw, "ordinary"); n = max(1, ref.count(b"\n")); triples = tuple((0, 0, 0) for _ in range(n + 1)); H = "0" * 64
    row = dict(variant=name, observer="ordinary", fixture_key=fields["key"], control="none", start=name, suite="E3-A3B", profile="a4-pair", source=bind(raw), stream=bind(ref), reference_stderr=dict(path="none"), subject=bind(subject), emitted_offer=bind(wire), exit=0 if ref else 2)
    row = E.completed(row, ref, triples)
    man = dict(descriptor=row["edition"], source=fields["source"], subject=fields["subject"], control=None, plant=None, mode="production", actions=[], edition="M2-live-2"); manifest = E.encode(man)
    image = dict(sha256=H); expected = bind(ref); full = code if code >= 0 else 3221225477
    sel = dict(variant=name, observer="ordinary", key=row["fixture_key"], control=None, mode="production", image=image, inputs={}, mixed=False, manifest=bind(manifest), plan_sha256=H, comparison_sha256=H, build=H, wrapper_exit=0, actions=[],
               a1=dict(plant=None, variant=name, observer="ordinary", mode="production", expected=expected))
    live = E.encode(dict(dict.fromkeys(A.COUNTERS, 0), phase="decoded", status="invalid" if code == 2 else "done", edition="M2-live-2", observer="ordinary", subject=sha(subject), challenge="0" * 32, evidence="ok", stdout_bytes=len(out),
        stdout_transport="failed" if err == REC else "ok", records_published=out.count(b"\n") + (err == REC)))
    if A.before_decode(out, err, code): live = E.encode(dict(json.loads(live), phase="before-decode", observer=None, subject=None))
    of = lambda b: dict(bind(b), hex=b.hex(), error=None, capped=False, final=True)
    offer = dict(fields, mode="production", variant=name, expected=sha(ref), image=H, child_stdin=bind(wire)); proc = dict(pid=1)
    r = dict(status="ATTESTED", image=image, plan_sha256=H, comparison_sha256=H, build=H, control=None, input_released=True, exit=full, terminal_exit=full, exit_sha256=sha(str(full).encode()), process=proc, completed_process=proc, loaded=dict(process=proc),
        offered_sha256=fields["source"], offered_wire=bind(wire), offer=offer, actual_child_stdin=dict(bind(wire), final=True, EOF=True), stdout=of(out), stderr=of(err), live=of(live), environment=dict(LOOM_M2_CHALLENGE="0" * 32),
        g2=dict(image_sha256=H, expected=expected, manifest=bind(manifest), control=None, variant=name, observer="ordinary"),
        capture=dict(launched=True, drainer_ran=True, early_close=False, digests_ok=True, exited_before_deadline=True, killed=False, exit=full, eof=True, eof_before_deadline=True, overflow=False, live_bytes=len(live), challenge="0" * 32))
    old, A.resolved_expectations = A.resolved_expectations, lambda spec, load: (row, ref, triples, None, dict(source_index=0))
    keep = A.completed; A.completed = lambda x, *_: x
    match, A.matching = A.matching, lambda *_: (BAD, 'the evaluator')      # the table of refusals has no row for this set
    try: g = A.compare(row, sel, r, raw, manifest, ref)
    finally: A.resolved_expectations, A.completed, A.matching = old, keep, match
    c = g.get("conclusion")
    return ({"incomplete": "B", "established mismatch": "D", "agreement": "agreement"}.get(c) or "none") + ("" if c else (" +finding" if g.get("finding") else "")), g.get("reason", "")

if __name__ == "__main__":
    print("document", NAME, "with", len(L), "lines, the division is line", D + 1, "; refused document", REFUSED); bad = 0; n = 0
    print("right run:", runner(NAME, W, 0, b""), stream(NAME, W, 0, b""), compared(NAME, W, 0, b""))
    for name, cases in ((NAME, CASES), (REFUSED, REFUSALS)):
        for what, out, code, err, page in cases:
            r = runner(name, out, code, err); s = stream(name, out, code, err) if name == NAME else "-"; c, why = compared(name, out, code, err)
            ok = len({"B" if x == "none" else x.replace("agreement", "A") for x in (page, r, s, c) if x != "-"}) == 1; bad += not ok
            print("%-72s page %-3s runner %-3s stream_compare %-3s a1_compare %s%s" % (what, page, r, s, c, "" if ok else "     <-- (%s)" % why))
    print("not one answer:", bad)
