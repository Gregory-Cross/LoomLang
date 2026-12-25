#!/usr/bin/env python3
"""Compile one Loom start on Linux, run it, and compare its record with the evaluator's, byte for byte.

  python3 compiler/linux-compile.py START.json NEW_FOLDER --evaluator ../loom-linux/evaluator

A trial build with this machine's gcc, or with --cc clang. It does NOT show that the compiler is correct, that the Windows build behaves the
same, or that anything is accepted: machine code, stack and launcher are not checked. SAME speaks of this one start.
Compiling runs a C compiler and its output: use it on starts that you trust."""
import argparse, ctypes, hashlib, json, os, pathlib, re, resource, select, shutil, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
M2 = pathlib.Path(__file__).resolve().parent / "m2"
sys.path.insert(0, str(M2 / "machine"))
FLAGS = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror".split()
TRIED = {"gcc": (9, 13, 14), "clang": (14, 18, 20)}            # Ubuntu 24.04 on x86-64: branch claude/cloud-2026-12-24-many-compilers
STACK = 2 << 20                                              # a1_bundle.STACK_RESERVE: the bundle shares out this much
BLOCK, REFUSED = 1 << 20, (b"refused:", b"program:", b"document:", b"reader:")

def frames(report, called):
    """The stack that each printed function takes, from the compiler's own report. gcc counts the return address. clang doesn't, and its lines have no
    column. A function that nothing calls may be left out: clang does so at -O0 too. No other may be missing, or the room for calls would be a guess."""
    said = {name: int(size) + (0 if column else 8) for column, name, size in re.findall(r"(?m)^[^:\s]+:\d+(:\d+)?:(\w+)\t(\d+)\tstatic$", report)}
    met, new = set(), {"root"}
    while new: met |= new; new = {g for f in new for g in called[f]} - met
    if lost := sorted(met - said.keys()): raise ValueError("this compiler gives no fixed stack size for " + ", ".join(lost))
    return {f: said.get(f, 1) for f in called}

def build(raw, folder, compiler="gcc", note=False):
    """Two steps: the compiler reports the frames of a first program, and from them the bundle works out how many calls may be open.
    `note`: a program that keeps no list of its steps. Only run-note.py asks for it."""
    import a1_bundle, a1_emit
    a1_emit.prepare(raw, "ordinary")                          # a start without an offer can't be run either
    def cc(units, *more):
        for name, text in units.items(): (folder / name).write_bytes(text)
        subprocess.run([compiler, *FLAGS, "-isystem", str(M2.parent / "linux"), "-isystem", str(M2 / "editions/E3/tests/linux"), *more], cwd=folder, check=True,
                       env={**os.environ, "TMPDIR": str(folder)})          # the compiler's own files: if it is ended, they stay there and not in the common folder
    units, _ = a1_bundle.bundle(raw, "production", None, 0, note=note); folder.mkdir()
    cc(units, "-fstack-usage", "-c", "program.c", "-o", "program.o")
    if not (folder / "program.su").is_file(): raise ValueError(compiler + " doesn't report how much stack a function takes (-fstack-usage). Use gcc or clang")
    units, meta = a1_bundle.finish(raw, "production", None, frames((folder / "program.su").read_text(), a1_bundle.generated(raw)), 0, note=note)
    cc(units, *sorted(n for n in units if n.endswith(".c")), "-o", "program")
    if not (folder / "program").is_file(): raise ValueError(compiler + " says that all is well and has made no program")
    return meta["stack"]["D"]

def ready(start, folder, compiler):
    """What must be right before anything is compiled. Gives the new folder and the compiler, both as whole paths, and leaves room for the calls."""
    folder = folder.resolve()
    if folder.exists(): sys.exit("The folder exists already: choose another name.")
    if folder.is_relative_to(M2.parents[1]): sys.exit("Choose a folder outside the repository.")
    if not start.is_file(): sys.exit("There is no file " + str(start))
    if not (cc := shutil.which(compiler)): sys.exit("There is no compiler " + compiler)
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    if 0 <= soft < STACK:                                     # -1 is no limit
        if 0 <= hard < STACK: sys.exit("The stack limit here is below 2 MiB (ulimit -Hs): the program could crash.")
        resource.setrlimit(resource.RLIMIT_STACK, (STACK, hard))
    return folder, os.path.abspath(cc)                        # it is called in the new folder

def known(compiler):
    """Its name for the first lines, and a word of warning if its records were never compared."""
    try: said = subprocess.run([compiler, "-dM", "-E", "-x", "c", "/dev/null"], capture_output=True, text=True).stdout
    except OSError: sys.exit("There is no compiler " + compiler)
    number = lambda name: int((re.search(r"(?m)^#define %s (\d+)$" % name, said) or [0, 0])[1])
    name, n, tried = ("clang", number("__clang_major__"), TRIED["clang"]) if number("__clang_major__") else ("gcc", number("__GNUC__"), TRIED["gcc"])
    if not n or "#define __PCC__" in said: return compiler + ", which is neither gcc nor clang: never tried"
    if not all("#define %s 1\n" % x in said for x in ("__x86_64__", "__LP64__")): return "%s %d: never tried on this kind of machine, only on x86-64" % (name, n)
    return "%s %d%s" % (name, n, "" if n in tried else ": this version was never tried, others were")

LIBC = ctypes.CDLL(None)

def storage(): resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))

def bounds(parent):
    """For a started program: its storage, and that it ends with the command, however that ends."""
    storage(); LIBC.prctl(1, signal.SIGKILL)                  # 1 is PR_SET_PDEATHSIG
    if os.getppid() != parent: os._exit(1)                    # the command ended before that line

class Side:
    """A started program: what it wrote is counted and digested, not kept."""
    words = REFUSED
    def __init__(self, command, given, env={}, fds=()):
        self.err, f, here = tempfile.TemporaryFile(), tempfile.TemporaryFile(), os.getpid(); f.write(given); f.seek(0)
        self.p = subprocess.Popen(command, stdin=f, stdout=subprocess.PIPE, stderr=self.err, env=env, pass_fds=fds, preexec_fn=lambda: bounds(here))
        self.size, self.sha, self.tail, self.held, self.open = 0, hashlib.sha256(), b"", b"", True
    def read(self):
        self.held = b = os.read(self.p.stdout.fileno(), BLOCK); self.open = bool(b)
        self.size += len(b); self.sha.update(b); self.tail = (self.tail + b)[-(8 << 20):] if b"\n" not in b[:-1] else b
    def end(self, kill, stop):
        while not kill and time.monotonic() < stop and not os.waitid(os.P_PID, self.p.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT): time.sleep(.01)
        os.kill(self.p.pid, signal.SIGKILL)                   # nothing happens to a program that has ended
        self.p.stdout.close(); _, status, used = os.wait4(self.p.pid, 0); self.exit = self.p.returncode = os.waitstatus_to_exitcode(status)
        self.cpu = used.ru_utime + used.ru_stime; self.err.seek(0); self.said = self.err.read(4000)
        self.ending = ending(self.tail) if self.exit == 0 else None

def ending(tail):
    """The end that a whole record names, or None."""
    try: last = json.loads(tail[:-1].split(b"\n")[-1]) if tail.endswith(b"\n") else {}
    except ValueError: return None
    if last.get("kind") == "pre-entry": return "refused before the run: " + str(last["report"]["cause"])
    return next((k + " " + (v if type(v) is str else json.dumps(v, ensure_ascii=False)) for k, v in last.get("projection", {}).items() if k in ("result", "stop", "failure")), None)

def compare(a, b, seconds):
    """Both records as they are written, block by block. Gives the verdict and how many bytes were compared."""
    at, wrong, cut, stop = 0, None, False, time.monotonic() + seconds
    while wrong is None and not cut:
        for s in (a, b):
            if s.open and not s.held:
                if select.select([s.p.stdout], [], [], max(0, stop - time.monotonic()))[0]: s.read()
                else: cut = True
        n = min(len(a.held), len(b.held))
        if n and a.held[:n] != b.held[:n]: wrong = at + next(i for i in range(n) if a.held[i] != b.held[i]); break
        if not n and not (a.open and b.open): break           # one record has ended, or both
        at, a.held, b.held = at + n, a.held[n:], b.held[n:]
    full = wrong is not None and not guarded(a, wrong - at, stop) and guarded(b, wrong - at, stop)      # a program may name such a cause itself
    longer = bool(a.held or b.held)
    for s in (a, b): s.end(cut or wrong is not None or bool(s.held), stop)
    return "BROKEN OFF: no room for more, " + full if full else verdict(a, b, at, wrong, cut, longer), at if wrong is None else wrong

def guarded(s, i, stop):
    """The guard that ended the compiled program, if the line that differs says so. The edition calls such a run incomplete and no other answer."""
    while s.open and b"\n" not in s.held[i:] and time.monotonic() < stop:
        if select.select([s.p.stdout], [], [], max(0, stop - time.monotonic()))[0]: held = s.held; s.read(); s.held = held + s.held
    found = re.search(rb'"stop":\{"after":"[a-z-]+","cause":"(stack guard|memory guard)"', s.held[i:].split(b"\n")[0])
    return found and found[1].decode()

def verdict(a, b, at, wrong, cut, longer):
    if wrong is not None: return "DIFFERENT"
    if cut: return "CUT OFF: --seconds are over"
    refused = [s.exit == 2 and not s.size and s.said.startswith(s.words) for s in (a, b)]
    if all(refused): return "BOTH REFUSED, nothing compared"
    if any(refused): return "DIFFERENT"                       # one takes the document and the other doesn't
    if longer: return "DIFFERENT" if min(a, b, key=lambda s: s.size).exit == 0 else "BROKEN OFF"
    return "SAME" if at == a.size == b.size > 0 and a.ending and b.ending and not (a.said or b.said) else "BROKEN OFF"

def compiled(folder, raw, observer):
    import a1_emit
    ready, w = os.pipe(); s = Side([str(folder / "program")], a1_emit.prepare(raw, observer)[1], {"LOOM_M1_READY": str(w)}, (w,)); os.close(w); s.ready = os.fdopen(ready, "rb"); s.words += (b"m1 child:",) * (json.loads(raw)["context"]["descriptors"]["profile"] not in a1_emit.E4_PROFILES); return s   # the program says there that it is ready, so it stays open. Before edition 4 an image refuses with no other words
def evaluator(program, raw, observer):
    d = json.loads(raw); key = d.get("fixture_key") or d["batch"] + "/" + d["start"]; key += "/" + d["reading"] if "reading" in d else ""
    return Side([str(program), key, observer, "program-stdin", str(len(raw))], raw)

def streams():
    """A closed 0, 1 or 2 is /dev/null from here on. Otherwise a pipe or a file for a child could get that number, and the child would write its own words into it."""
    for k in range(3):
        try: os.fstat(k)
        except OSError: os.set_inheritable(os.open(os.devnull, os.O_RDWR), True)      # it gets the lowest free number, which is k
    for f in filter(None, (sys.stdout, sys.stderr)): f.reconfigure(errors="backslashreplace")      # a screen that can't show a sign of the answer; a closed one is None

def main():
    streams(); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("start", type=pathlib.Path); p.add_argument("folder", type=pathlib.Path, help="is made; holds the C text and the program")
    p.add_argument("--evaluator", type=pathlib.Path, required=True, help="made by reference/ocaml/linux-quickstart.py")
    p.add_argument("--cc", default="gcc", metavar="COMPILER", help="gcc (if you say nothing) or clang, also with a version: clang-18")
    p.add_argument("--observer", choices=("ordinary", "linked-exact"), default="ordinary"); p.add_argument("--seconds", type=float, default=600)
    o = p.parse_args(); 0 < o.seconds < 1e9 or p.error("--seconds: a number above 0 and below 10^9")
    print("Trial build on Linux. It shows nothing about the Windows build and proves nothing about the compiler.")
    if not (o.evaluator.is_file() and os.access(o.evaluator, os.X_OK)): sys.exit("There is no evaluator that can run at " + str(o.evaluator))
    folder, cc = ready(o.start, o.folder, o.cc)
    print("Compiler:", known(cc)); raw = o.start.read_bytes()
    try: print("Compiled:", folder / "program", "with room for", build(raw, folder, cc), "open calls")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e: sys.exit("NOT COMPILED, nothing compared: " + str(e))
    a, b = evaluator(o.evaluator.resolve(), raw, o.observer), compiled(folder, raw, o.observer); word, at = compare(a, b, o.seconds)
    print(word + ":" if word == "SAME" else word + ".", at, "bytes agree" + {"SAME": ", for this one start and this one compiler", "DIFFERENT": " before the first difference"}.get(word, ""))
    for name, s in (("evaluator", a), ("compiled ", b)):
        print("  %s exit %s, %d bytes, %.1f s, %s" % (name, s.exit, s.size, s.cpu, "; ".join(filter(None, (s.ending, s.said.decode(errors="replace").strip()[:200]))) or "no ending"))
    sys.exit(0 if word == "SAME" else 1)
if __name__ == "__main__": main()
