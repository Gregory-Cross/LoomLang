"""Tests of linux-compile.py: python3 compiler/linux_compile_test.py [EVALUATOR]
The first are made-up children, so they need no Loom program. With an evaluator, three starts are compiled as well, and the command itself is run."""
import importlib.util, json, pathlib, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("lc", HERE / "linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
end = lambda **x: (json.dumps({"kind": "public-projection", "projection": x}) + "\n").encode()
good, stop, one, two = end(result="1"), end(stop={"axis": "work"}), b'{"step":1}\n', b'{"step":2}\n'
long, late = b'{"step":1}\n' * 9000, b'{"step":1}\n' * 8999 + two; early = b'{"kind":"pre-entry","report":{"cause":"c"}}\n'; no = (b"", 2, b"document: x\n")
def child(out, code=0, said=b"", wait=0):
    return lc.Side([sys.executable, "-I", "-c", "import os,sys,time\nos.write(1,%r); os.write(2,%r); time.sleep(%r); os._exit(%d)" % (out, said, wait, code)], b"")
CASES = [("equal results", "SAME", (one + good,), (one + good,)), ("equal stops", "SAME", (one + stop,), (one + stop,)),
    ("a step differs before two equal stops", "DIFFERENT", (one + stop,), (two + stop,)), ("another result", "DIFFERENT", (good,), (end(result="2"),)),
    ("ends early with exit 0", "DIFFERENT", (one + good,), (one,)), ("breaks off after right steps", "BROKEN OFF", (one + good,), (one, 3)),
    ("breaks off after a wrong step", "DIFFERENT", (one + good,), (two, 3)), ("nothing written", "BROKEN OFF", (b"",), (b"",)),
    ("whole record, wrong exit", "BROKEN OFF", (good,), (good, 3)), ("one refuses", "DIFFERENT", (one + good,), (b"", 2, b"document: x\n")),
    ("a late step differs", "DIFFERENT", (long + good,), (late + good,)), ("equal failures", "SAME", (end(failure={}),), (end(failure={}),)),
    ("equal reports before the run", "SAME", (early,), (early,)), ("both refuse", "BOTH REFUSED", no, no), ("exit 2 for another reason", "BROKEN OFF", (b"", 2, b"x"), (b"", 2, b"x")),
    ("no last line feed", "BROKEN OFF", (good[:-1],), (good[:-1],)), ("words on standard error", "BROKEN OFF", (good,), (good, 0, b"x")), ("a refusal with another exit", "BROKEN OFF", (b"", 1, b"document: x\n"), (b"", 1, b"document: x\n")),
    ("too slow", "CUT OFF", (one, 0, b"", 9), (one, 0, b"", 9))]
bad = 0
def report(name, want, got):
    global bad; ok = got.startswith(want); bad += not ok; print("ok  " if ok else "FAIL", name, "|", got)
begun = time.time()
for name, want, a, b in CASES: report(name, want, lc.compare(child(*a), child(*b), 1 if want == "CUT OFF" else 20)[0])
report("place of a late difference", "98997", str(lc.compare(child(long + good), child(late + good), 20)[1]))
report("a slow child is ended", "True", str(time.time() - begun < 8))
if len(sys.argv) > 1:
    start = HERE.parent / "docs/start"; ev = pathlib.Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as t:
        for name, change in (("first", {}), ("sum-4", {}), ("first", {"grant": {"W": 5, "C": 5}})):
            raw = json.dumps({**json.loads((start / (name + ".json")).read_bytes()), **change}).encode(); folder = pathlib.Path(t, name + str(len(change))); lc.build(raw, folder)
            for observer in ("ordinary", "linked-exact"):
                a, b = lc.evaluator(ev, raw, observer), lc.compiled(folder, raw, observer); word, at = lc.compare(a, b, 60); report("%s %s, %s, %d bytes" % (name, observer, b.ending, at), "SAME", word)
        no = json.loads((start / "first.json").read_bytes()); no["admissions"]["input"] = "nothing"; pathlib.Path(t, "no.json").write_text(json.dumps(no))
        fake = pathlib.Path(t, "fake evaluator"); fake.write_text("#!/bin/sh\nprintf '%s\\n' '" + good.decode().strip() + "'\n"); fake.chmod(0o755)
        for name, program, file, want in (("true", ev, start / "first.json", "0 True"), ("false", fake, start / "first.json", "1 False"), ("true, refusing", ev, pathlib.Path(t, "no.json"), "1 False")):
            p = subprocess.run([sys.executable, str(HERE / "linux-compile.py"), str(file), str(pathlib.Path(t, "by " + name)), "--evaluator", str(program)], capture_output=True, text=True)
            report("the command, with a %s evaluator" % name, want, "%d %s" % (p.returncode, "SAME" in p.stdout))
print("FAILED: %d" % bad if bad else "All passed."); sys.exit(bad > 0)
