#!/usr/bin/env python3
"""Attacks on compiler/linux-compile.py: python3 attack_script.py REPOSITORY EVALUATOR
Each case states the answer that is due by the table of docs/start/COMPILE.md before it runs. A case is a pair of children for `compare`, a stand-in
evaluator beside a truly compiled program, or the whole command. One case runs at a time, so two children at most.
It works in a new folder of the temp folder (TMPDIR) and removes it."""
import atexit, importlib.util, json, os, pathlib, resource, shutil, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
REPO, EV = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); TOOL = REPO / "compiler/linux-compile.py"
spec = importlib.util.spec_from_file_location("lc", TOOL); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
tally = [0, 0]; T = pathlib.Path(tempfile.mkdtemp(prefix="attack-")); atexit.register(shutil.rmtree, T, True); FIRST = REPO / "docs/start/first.json"; PY = sys.executable
def case(name, due, run):
    """due: the word that the answer must begin with"""
    try: got = str(run())
    except Exception as e: got = "TRACEBACK %s: %s" % (type(e).__name__, str(e)[:90])
    ok = got == due or got.startswith((due + ".", due + ":", due + ","))
    tally[not ok] += 1; print("%s %s | due %s | got %s" % ("as due" if ok else "NOT   ", name, due, got.replace("\n", " ")[:150]), flush=True)
def script(name, text, shebang="#!" + PY + " -I"):
    f = T / name; f.write_text(shebang + "\n" + text); f.chmod(0o755); return f
def ended(**x): return (json.dumps({"kind": "public-projection", "projection": x}) + "\n").encode()

# 1. Pairs of made-up children
def child(code): return lc.Side([PY, "-I", "-c", "import os,sys,time,signal\nw=lambda b,f=1:os.write(f,b)\n" + code], b"")
def pair(a, b, seconds=20): return lambda: lc.compare(child(a), child(b), seconds)[0]
R = ended(result="7"); full = "w(%r)" % (b'{"s":1}\n' + R); part = "w(%r)" % b'{"s":1}\n'
E3G = b'{"s":2,"stop":{"after":"hold","cause":"stack guard"}}\n'; step = b'{"s":2}\n'
for name, due, a, b in [
    ("equal", "SAME", full, full),
    ("compiled exits 3 after a whole record", "BROKEN OFF", full, full + ";os._exit(3)"),
    ("evaluator exits 1 after a whole record", "BROKEN OFF", full + ";os._exit(1)", full),
    ("both exit 3 after whole records", "BROKEN OFF", full + ";os._exit(3)", full + ";os._exit(3)"),
    ("compiled killed after a whole record", "BROKEN OFF", full, full + ";os.kill(os.getpid(),9)"),
    ("both killed by SEGV", "BROKEN OFF", full + ";os.kill(os.getpid(),11)", full + ";os.kill(os.getpid(),11)"),
    ("both cut at the same line", "BROKEN OFF", part, part),
    ("both cut inside the last line", "BROKEN OFF", "w(%r)" % R[:-4], "w(%r)" % R[:-4]),
    ("only the last line feed missing on one side", "DIFFERENT", full, "w(%r)" % (b'{"s":1}\n' + R[:-1])),
    ("one byte more at the end", "DIFFERENT", full, full + ";w(b' ')"),
    ("a second whole record at the end", "DIFFERENT", full, full + ";" + full),
    ("a second record that comes late", "DIFFERENT", full, full + ";time.sleep(.5);" + full),
    ("the same extra empty line on both", "BROKEN OFF", full + ";w(b'\\n')", full + ";w(b'\\n')"),
    ("byte by byte against one block", "SAME", full, "[w(bytes([c])) for c in %r]" % (b'{"s":1}\n' + R)),
    ("words on both standard errors", "BROKEN OFF", full + ";w(b'x',2)", full + ";w(b'x',2)"),
    ("5,000 blanks, then words on standard error", "BROKEN OFF", full, full + ";w(b' '*5000+b'x',2)"),
    ("stdout closed early, then a crash", "BROKEN OFF", full, full + ";os.close(1);time.sleep(.3);os._exit(3)"),
    ("stdout closed early, then a good exit", "SAME", full, full + ";os.close(1);time.sleep(.3);os._exit(0)"),
    ("difference in the last byte of 3 MB", "DIFFERENT", "sys.stdout.write('a'*3000000+'b')", "sys.stdout.write('a'*3000000+'c')"),
    ("difference just after a block of 64 KiB", "DIFFERENT", "sys.stdout.write('a'*65536+'b')", "sys.stdout.write('a'*65536+'c')"),
    ("last line of 4 MB, equal", "SAME", "sys.stdout.write('{\"projection\":{\"result\":\"'+'1'*4000000+'\"}}\\n')", "sys.stdout.write('{\"projection\":{\"result\":\"'+'1'*4000000+'\"}}\\n')"),
    ("edition 3: stack guard, exit 0", "BROKEN OFF", "w(%r)" % (step + R), "w(%r)" % (E3G + ended(stop={"cause": "stack guard"}))),
    ("edition 4: stack guard, exit 3", "BROKEN OFF", "w(%r)" % (step + R), "w(%r);w(b'loom limit: stack guard at f.c visit 9\\nm1 child: stack guard\\n',2);os._exit(3)" % E3G),
    ("edition 4: exit 3 on both", "BROKEN OFF", "w(%r);w(b'stack guard',2);os._exit(3)" % E3G, "w(%r);w(b'stack guard',2);os._exit(3)" % E3G),
    ("the guard's line is for another step at another site", "DIFFERENT", "w(%r)" % (b'{"event":"add","site":"main.a"}\n' + R), "w(%r)" % (b'{"event":"call","site":"main.b","stop":{"after":"hold","cause":"stack guard"}}\n' + ended(stop={"cause": "stack guard"}))),
    ("neither writes, both exit 0", "BROKEN OFF", "pass", "pass"),
    ("the last line is no object, on both", "BROKEN OFF", "w(b'[]\\n')", "w(b'[]\\n')"),
    ("a projection that is no object", "BROKEN OFF", "w(b'{\"projection\":[]}\\n')", "w(b'{\"projection\":[]}\\n')"),
]: case(name, due, pair(a, b))
def endless():
    begun = time.time(); q = "import resource;resource.setrlimit(resource.RLIMIT_CPU,(4,4))\nwhile 1:w(b'a\\n'*30000)"
    word = lc.compare(child(q), child(q), .7)[0]; return "%s after %.1f s" % ("cut late" if time.time() - begun > 2.5 else word, time.time() - begun)
case("two fast endless children, --seconds 0.7", "CUT OFF", endless)
case("equal records, one side then sleeps past --seconds", "CUT OFF", pair(full, full + ";os.close(1);time.sleep(9)", 1))
case("the limit passes between two writes", "CUT OFF", pair(full, part + ";time.sleep(9)", 1))

# 2. Stand-in evaluators beside the program that gcc makes
raw = FIRST.read_bytes(); lc.build(raw, T / "first"); record = subprocess.run([str(EV), "mine/first", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True).stdout
(T / "record").write_bytes(record); n = len(record); head = "import os,sys,time\nr=open(%r,'rb').read()\nw=lambda b:os.write(1,b)\n" % str(T / "record")
def beside(text, folder=T / "first", doc=raw): f = script("ev", head + text) if isinstance(text, str) else text; return lambda: lc.compare(lc.evaluator(f, doc, "ordinary"), lc.compiled(folder, doc, "ordinary"), 20)[0]
for name, due, text in [
    ("the true evaluator", "SAME", EV), ("evaluator writes nothing", "DIFFERENT", "pass"), ("evaluator writes nothing, exit 1", "BROKEN OFF", "os._exit(1)"),
    ("right record, exit 1", "BROKEN OFF", "w(r);os._exit(1)"), ("right record, then SIGSEGV", "BROKEN OFF", "w(r);os.kill(os.getpid(),11)"),
    ("right record and a byte", "DIFFERENT", "w(r+b'\\n')"), ("without the last byte", "DIFFERENT", "w(r[:-1])"), ("the first half", "DIFFERENT", "w(r[:%d])" % (n // 2)),
    ("the first half, killed", "BROKEN OFF", "w(r[:%d]);os.kill(os.getpid(),9)" % (n // 2)), ("words on standard error", "BROKEN OFF", "w(r);os.write(2,b'warning')"),
    ("slow, in pieces", "SAME", "[(w(r[i:i+3000]),time.sleep(.1)) for i in range(0,len(r),3000)]"), ("one byte turned", "DIFFERENT", "w(r[:900]+bytes([r[900]^1])+r[901:])"),
    ("a refusal", "DIFFERENT", "os.write(2,b'refused: x');os._exit(2)"), ("asks for 5 GB", "BROKEN OFF", "x=bytearray(5<<30);w(r)"),
]: case("evaluator: " + name, due, beside(text))
other = json.loads(raw); other["grant"] = {"W": 35, "C": 5}; other = json.dumps(other).encode()
case("program of another start with the same C text", "SAME", beside(EV, doc=other))       # the grant isn't in the program, so this is right
case("program made for sum-4", "DIFFERENT", lambda: (lc.build((REPO / "docs/start/sum-4.json").read_bytes(), T / "sum4"), beside(EV, T / "sum4")())[1])

# 3. The guard of the build, with programs of editions 3 and 4 that have too many open calls
def deep(profile):
    sites = {"look": ["case_of", "test", "order", [[1, "end"], [0, "never"]], "more"], "test": ["prim", "compare", ["x1", "z"]], "x1": ["local", "f.x"], "z": ["literal", "zero"], "end": ["literal", "zero"], "never": ["tuple", ["b%d" % i for i in range(100)]], **{"b%d" % i: ["literal", "one"] for i in range(100)},   # wide frames, so that few calls fit
        "more": ["prim", "add", ["c", "o"]], "o": ["literal", "one"], "c": ["call", "f", ["m"]], "m": ["prim", "sub", ["y", "p"]], "y": ["local", "f.x"], "p": ["literal", "one"]}
    d = json.loads(raw); d.update(pool={"zero": 0, "one": 1, "n": 600}, admissions={"input": "n"}, grant={"W": 10**9, "C": 10**9}, selection=["main", "r", 1],
        program={"entry": "main", "definitions": {"main": {"parameters": ["p"], "root": "r", "sites": {"q": ["local", "main.p"], "r": ["call", "f", ["q"]]}}, "f": {"parameters": ["x"], "root": "look", "sites": sites}}})
    d["context"]["descriptors"]["profile"] = profile; return json.dumps(d).encode()
import a1_emit
for profile in ("a3b-pair", "a4-pair"):
    doc, folder = deep(profile), T / profile; lc.build(doc, folder); case(profile + ": too many open calls", "BROKEN OFF", beside(EV, folder, doc))
    (T / "offer").write_bytes(a1_emit.prepare(doc, "ordinary")[1])
    same = script("ev2", "import os\nos.dup2(os.open(%r,0),0)\nos.environ['LOOM_M1_READY']=str(os.open('/dev/null',1));os.set_inheritable(int(os.environ['LOOM_M1_READY']),True)\nos.execv(%r,['x'])" % (str(T / "offer"), str(folder / "program")))
    case(profile + ": the evaluator meets the same stack guard", "BROKEN OFF", beside(same, folder, doc)); shutil.rmtree(folder)

# 4. The whole command
count = 0
def command(start=FIRST, cc="gcc", ev=EV, folder=None, cwd=T, env={}, before=None, **more):
    def run():
        global count; count += 1
        p = subprocess.run([PY, str(TOOL), str(start), str(folder or T / ("out%d" % count)), "--cc", str(cc), "--evaluator", str(ev)], cwd=cwd, env={**os.environ, **env}, preexec_fn=before, stderr=subprocess.PIPE, **{"stdout": subprocess.PIPE, **more})
        out, err = (p.stdout or b"").decode(errors="replace"), p.stderr.decode(errors="replace")
        if "Traceback" in err: return "TRACEBACK " + err.strip().splitlines()[-1]
        words = [x for x in out.splitlines() if x.startswith(("SAME", "DIFF", "BROKEN", "CUT", "BOTH"))]; said = words[0] if words else err.strip()
        return said if (p.returncode == 0) == said.startswith("SAME") else "exit %d with: %s" % (p.returncode, said)
    return run
sh = "#!/bin/sh"; script("my-gcc", 'exec gcc "$@"\n', sh); (T / "link-gcc").symlink_to("my-gcc"); (T / "sub").mkdir(); FLAG = 'for a in "$@"; do [ "$a" = -c ] && exec gcc "$@"; done; [ "$1" = -dM ] && exec gcc "$@"\n'
case("--cc ./my-gcc", "SAME", command(cc="./my-gcc")); case("--cc ../link-gcc, a link", "SAME", command(cc="../link-gcc", cwd=T / "sub"))
case("--cc my-gcc by a relative PATH", "SAME", command(cc="my-gcc", env={"PATH": ".:" + os.environ["PATH"]}))
case("compiler does nothing", "NOT COMPILED", command(cc="true")); case("compiler fails", "NOT COMPILED", command(cc="false"))
case("no program at the second step", "NOT COMPILED", command(cc=script("cc1", FLAG + "exit 0\n", sh)))
case("compiler makes a program that prints a result", "DIFFERENT", command(cc=script("cc2", FLAG + "printf '#!/bin/sh\\necho \"{\\\\\"projection\\\\\":{\\\\\"result\\\\\":\\\\\"7\\\\\"}}\"\\n' > program; chmod +x program\n", sh)))
case("program for another machine", "NOT COMPILED", command(cc=script("cc3", FLAG + "printf '\\177ELF junk' > program; chmod +x program\n", sh)))
case("program without the right to run", "NOT COMPILED", command(cc=script("cc4", FLAG + 'gcc "$@"; chmod -x program\n', sh)))
WRAP = """#include <errno.h>
#include <unistd.h>
ssize_t __real_write(int f,const void *b,size_t n); ssize_t __wrap_write(int f,const void *b,size_t n);
ssize_t __wrap_write(int f,const void *b,size_t n) { static unsigned k; if (++k%%3==0) { errno=EINTR; return -1; } %s return __real_write(f,b,n>700?700:n>3?n/2:n); }
"""
for name, due, text in (("short and interrupted writes", "SAME", ""), ("a write that fails in the middle", "BROKEN OFF", "if (k>9) { errno=EIO; return -1; }"), ("a write that takes nothing", "BROKEN OFF", "if (k>9) return 0;")):
    (T / "wrap.c").write_text(WRAP % text); case(name, due, command(cc=script("cc5", FLAG + 'exec gcc "$@" %s -Wl,--wrap=write\n' % (T / "wrap.c"), sh)))
stale = T / "stale"; stale.mkdir(); shutil.copy(T / "first/program", stale)
case("a folder that exists", "The folder exists already", lambda: command(folder=stale)().replace("already:", "already."))
swap = T / "swap.json"; swap.write_bytes(raw)
case("the start changes during compiling", "SAME", command(start=swap, cc=script("cc6", '[ "$1" = -dM ] || echo "{}" > %s\nexec gcc "$@"\n' % swap, sh)))
case("evaluator is a text without #!", "There is no evaluator", lambda: command(ev=script("plain", "", "\x7fELF"))().replace("evaluator that", "evaluator. that"))
case("a memory limit of 3 GB is already set (ulimit -v)", "SAME", command(before=lambda: resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))))
case("SIGCHLD ignored by the caller", "SAME", command(before=lambda: signal.signal(signal.SIGCHLD, signal.SIG_IGN)))
def closed(fd):
    def run():
        p = subprocess.run([PY, str(TOOL), str(FIRST), str(T / ("closed%d" % fd)), "--evaluator", str(EV)], cwd=T, preexec_fn=lambda: os.close(fd), capture_output=True); return "exit %d %s" % (p.returncode, "" if p.returncode == 0 else p.stdout[-300:] + p.stderr[-150:])
    return run
for fd, name in ((0, "input"), (1, "output"), (2, "error")): case("standard %s closed, the records are equal" % name, "exit 0 ", closed(fd))
def lost():
    p = subprocess.run([PY, str(TOOL), str(FIRST), str(T / "lost"), "--evaluator", str(EV)], stdout=open("/dev/full", "w"), stderr=subprocess.PIPE); return "no success" if p.returncode else "exit 0"
case("the answer goes to a full disk", "no success", lost)
def filled(): resource.setrlimit(resource.RLIMIT_FSIZE, (30000, 30000))
case("no room for the C text", "NOT COMPILED", command(before=filled))
print("%d as due, %d not" % tuple(tally)); sys.exit(tally[1] > 0)
