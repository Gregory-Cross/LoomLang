"""Tests of linux-compile.py: python3 compiler/linux_compile_test.py [EVALUATOR]
The first are made-up children, so they need no Loom program. With an evaluator, three starts are compiled as well, and the command itself is run."""
import importlib.util, json, os, pathlib, resource, shutil, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("lc", HERE / "linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
end = lambda **x: (json.dumps({"kind": "public-projection", "projection": x}) + "\n").encode()
good, stop, one, two = end(result="1"), end(stop={"axis": "work"}), b'{"step":1}\n', b'{"step":2}\n'
long, late = b'{"step":1}\n' * 9000, b'{"step":1}\n' * 8999 + two; early = b'{"kind":"pre-entry","report":{"cause":"c"}}\n'; no = (b"", 2, b"document: x\n")
def child(out, code=0, said=b"", wait=0):
    return lc.Side([sys.executable, "-I", "-c", "import os,sys,time\nos.write(1,%r); os.write(2,%r); time.sleep(%r); os._exit(%d)" % (out, said, wait, code)], b"")
CASES = [("equal results", "SAME", (one + good,), (one + good,)), ("equal stops", "SAME", (one + stop,), (one + stop,)),
    ("a step differs before two equal stops", "DIFFERENT", (one + stop,), (two + stop,)), ("another result", "DIFFERENT", (good,), (end(result="2"),)),
    ("ends early with exit 0", "DIFFERENT", (one + good,), (one,)), ("a whole record, and then another", "DIFFERENT", (one + good,), (one + good + good,)), ("breaks off after right steps", "BROKEN OFF", (one + good,), (one, 3)),
    ("breaks off after a wrong step", "DIFFERENT", (one + good,), (two, 3)), ("nothing written", "BROKEN OFF", (b"",), (b"",)),
    ("whole record, wrong exit", "BROKEN OFF", (good,), (good, 3)), ("one refuses", "DIFFERENT", (one + good,), (b"", 2, b"document: x\n")),
    ("a late step differs", "DIFFERENT", (long + good,), (late + good,)), ("equal failures", "SAME", (end(failure={}),), (end(failure={}),)),
    ("equal reports before the run", "SAME", (early,), (early,)), ("both refuse", "BOTH REFUSED", no, no), ("exit 2 for another reason", "BROKEN OFF", (b"", 2, b"x"), (b"", 2, b"x")),
    ("no last line feed", "BROKEN OFF", (good[:-1],), (good[:-1],)), ("words on standard error", "BROKEN OFF", (good,), (good, 0, b"x")), ("a refusal with another exit", "BROKEN OFF", (b"", 1, b"document: x\n"), (b"", 1, b"document: x\n")),
    ("too slow", "CUT OFF", (one, 0, b"", 9), (one, 0, b"", 9))]
full = b'{"step":2,"stop":{"after":"hold","cause":"stack guard","x":1}}\n'
CASES += [("no room for another call", "BROKEN OFF: no room for more, stack guard", (one + one + good,), (one + full + stop,)), ("a program that names this cause itself", "DIFFERENT", (one + full + stop,), (one + full.replace(b"2", b"3") + stop,)),
    ("the guard only in a later line", "DIFFERENT", (one + one + good,), (one + two + full + stop,))]
bad = 0
def report(name, want, got):
    global bad; ok = got.startswith(want); bad += not ok; print("ok  " if ok else "FAIL", name, "|", got)
begun = time.time()
for name, want, a, b in CASES: report(name, want, lc.compare(child(*a), child(*b), 1 if want == "CUT OFF" else 20)[0])
report("place of a late difference", "98997", str(lc.compare(child(long + good), child(late + good), 20)[1]))
report("a slow child is ended", "True", str(time.time() - begun < 8))
real, asked = time.time, []; time.time = lambda: (asked.append(1), real() + 10**6 * (len(asked) > 2))[1]           # somebody sets the clock while two records are compared
try: report("the clock is set forward meanwhile", "SAME", lc.compare(child(one + good), child(one + good), 20)[0])
finally: time.time = real
starter = subprocess.Popen([sys.executable, "-c", """import importlib.util, sys, time; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("lc", sys.argv[1]); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
print(lc.Side(["/bin/sleep", "30"], b"").p.pid, flush=True); time.sleep(30)""", str(HERE / "linux-compile.py")], stdout=subprocess.PIPE, text=True); started = pathlib.Path("/proc", starter.stdout.readline().strip(), "exe")      # one that has ended has none, though nobody may have fetched its exit
was = started.exists(); starter.kill(); starter.wait(); time.sleep(.3); report("the command is killed: its program ends too", "True False", "%s %s" % (was, started.exists()))
GCC = "program.c:5:44:root\t400\tstatic\nprogram.c:9:46:definition_1\t544\tstatic\n"; CLANG = "program.c:5:root\t392\tstatic\nprogram.c:9:definition_1\t536\tstatic\n"
def frames(text, called):
    try: return str(sorted(lc.frames(text, called).items()))
    except ValueError as e: return "refused: " + str(e)
two_, dead = {"root": ["definition_1"], "definition_1": ["definition_1"]}, {"root": ["definition_1"], "definition_1": [], "definition_2": ["definition_1"]}; both = "[('definition_1', 544), ('root', 400)]"
report("gcc's report", both, frames(GCC, two_)); report("clang's report, without the return address", both, frames(CLANG, two_))
report("a function that nothing calls is left out", "[('definition_1', 544), ('definition_2', 1), ('root', 400)]", frames(CLANG, dead))
report("a copy under another name", "refused", frames(GCC.replace("definition_1", "definition_1.constprop"), two_)); report("a size that isn't fixed", "refused", frames(GCC.replace("544\tstatic", "544\tdynamic"), two_))
with tempfile.TemporaryDirectory() as t:
    pathlib.Path(t, "w.c").write_text("""#include <windows.h>
ssize_t half(int f, const void *b, size_t n) { (void)f; return (ssize_t)fwrite(b,1,n>3?n/2:n,stdout); }
int main(void) { DWORD sent=0; BOOL ok=WriteFile((HANDLE)1,"0123456789",10,&sent,NULL); return ok && sent==10 ? 0 : 1; }""")
    for cc in filter(shutil.which, ("gcc", "clang")):
        subprocess.run([cc, *lc.FLAGS, "-Dwrite=half", "-isystem", str(HERE / "linux"), "w.c", "-o", "w"], cwd=t, check=True); p = subprocess.run([t + "/w"], capture_output=True)
        report("a block written in parts, " + cc, "0 b'0123456789'", "%d %s" % (p.returncode, p.stdout))
        report("the name of " + cc, cc, lc.known(cc))
if len(sys.argv) > 1:
    start = HERE.parent / "docs/start"; ev = pathlib.Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as t:
        for name, change in (("first", {}), ("sum-4", {}), ("first", {"grant": {"W": 5, "C": 5}})):
            raw = json.dumps({**json.loads((start / (name + ".json")).read_bytes()), **change}).encode(); folder = pathlib.Path(t, name + str(len(change))); lc.build(raw, folder)
            for observer in ("ordinary", "linked-exact"):
                a, b = lc.evaluator(ev, raw, observer), lc.compiled(folder, raw, observer); word, at = lc.compare(a, b, 60); report("%s %s, %s, %d bytes" % (name, observer, b.ending, at), "SAME", word)
        no = json.loads((start / "first.json").read_bytes()); no["admissions"]["input"] = "nothing"; pathlib.Path(t, "no.json").write_text(json.dumps(no))
        literal, cells = ["literal", "one"], ["b%d" % i for i in range(70)]        # 300 open calls with frames of about 2,000 bytes: more than 512 KiB of stack
        sites = {"look": ["case_of", "test", "order", [[1, "end"], [0, "never"]], "more"], "test": ["prim", "compare", ["x1", "z"]], "x1": ["local", "f.x"], "z": ["literal", "zero"], "end": ["literal", "zero"], "never": ["tuple", cells],
            "more": ["prim", "add", ["c", "o"]], "o": literal, "c": ["call", "f", ["m"]], "m": ["prim", "sub", ["y", "p"]], "y": ["local", "f.x"], "p": literal, **{c: literal for c in cells}}
        d = json.loads((start / "first.json").read_bytes()); d.update(pool={"zero": 0, "one": 1, "n": 300}, admissions={d["offered"][0]: "n"}, grant={"W": 10**9, "C": 10**9}, selection=["main", "r", 1],
            program={"entry": "main", "definitions": {"main": {"parameters": ["p"], "root": "r", "sites": {"q": ["local", "main.p"], "r": ["call", "f", ["q"]]}}, "f": {"parameters": ["x"], "root": "look", "sites": sites}}})
        d["context"]["descriptors"]["profile"] = "a4-pair"; deep = pathlib.Path(t, "deep.json"); deep.write_text(json.dumps(d)); hard = resource.getrlimit(resource.RLIMIT_STACK)[1]
        for cc in filter(shutil.which, ("gcc", "clang")):
            for name, limits, want in (("a small soft stack limit", (512 << 10, hard), "0 True False"), ("a small hard one", (512 << 10, 512 << 10), "1 False True")):
                p = subprocess.run([sys.executable, str(HERE / "linux-compile.py"), str(deep), str(pathlib.Path(t, name + cc)), "--cc", cc, "--evaluator", str(ev)], capture_output=True, text=True, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_STACK, limits))
                report("%s, %s" % (name, cc), want, "%d %s %s" % (p.returncode, "SAME" in p.stdout, "stack limit here" in p.stderr))
        fake = pathlib.Path(t, "fake evaluator"); fake.write_text("#!/bin/sh\nprintf '%s\\n' '" + good.decode().strip() + "'\n"); fake.chmod(0o755)
        def tool(name, text): f = pathlib.Path(t, name); f.write_text("#!/bin/sh\n" + text); f.chmod(0o755); return str(f)
        one_step = tool("one step", 'for a in "$@"; do [ "$a" = -c ] && exec gcc "$@"; done; [ "$1" = -dM ] && exec gcc "$@"; exit 0\n'); tool("my gcc", 'exec gcc "$@"\n')
        for name, cc, want in (("makes no program", one_step, "1 False True"), ("stands in this folder", "./my gcc", "0 True False"), ("isn't there", "no gcc", "1 False False")):
            p = subprocess.run([sys.executable, str(HERE / "linux-compile.py"), str(start / "first.json"), str(pathlib.Path(t, "with " + name)), "--cc", cc, "--evaluator", str(ev)], cwd=t, capture_output=True, text=True)
            report("a compiler that " + name, want, "%d %s %s" % (p.returncode, "SAME" in p.stdout, "no program" in p.stderr)); report("  in plain words", "True", str("Traceback" not in p.stderr))
        report("a compiler for another machine", "gcc 13: never tried on this kind of machine", lc.known(tool("arm", "printf '#define __GNUC__ 13\\n#define __aarch64__ 1\\n#define __LP64__ 1\\n'\n")))
        pair = json.loads((start / "first.json").read_bytes()); pair.update(pool={"n": 5, "one": 1}, admissions={pair["offered"][0]: "n"}, grant={"W": 1000, "C": 900}, selection=["d", "s", 1],
            program={"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": "s", "sites": {"s": ["tuple", ["k", "o"]], "k": ["local", "d.x"], "o": literal}}}}); pathlib.Path(t, "pair.json").write_text(json.dumps(pair))
        p = subprocess.run([sys.executable, str(HERE / "linux-compile.py"), str(pathlib.Path(t, "pair.json")), str(pathlib.Path(t, "pair")), "--evaluator", str(ev)], capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "ascii"})
        report("a screen that can't show the answer's signs", "0 True", "%d %s" % (p.returncode, "SAME" in p.stdout))
        for name, program, file, want in (("true", ev, start / "first.json", "0 True"), ("false", fake, start / "first.json", "1 False"), ("true, refusing", ev, pathlib.Path(t, "no.json"), "1 False")):
            p = subprocess.run([sys.executable, str(HERE / "linux-compile.py"), str(file), str(pathlib.Path(t, "by " + name)), "--evaluator", str(program)], capture_output=True, text=True)
            report("the command, with a %s evaluator" % name, want, "%d %s" % (p.returncode, "SAME" in p.stdout))
print("FAILED: %d" % bad if bad else "All passed."); sys.exit(bad > 0)
