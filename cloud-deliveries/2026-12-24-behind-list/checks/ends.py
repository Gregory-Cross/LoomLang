"""ends.py TREE NEW_FOLDER EVALUATOR   how the delivered command behaves at ends that its test doesn't reach"""
import importlib.util, json, os, pathlib, resource, signal, subprocess, sys, time, shutil, tempfile
sys.stdout.reconfigure(line_buffering=True); sys.dont_write_bytecode = True
A, T, EV = map(pathlib.Path, sys.argv[1:]); T = T.resolve(); T.mkdir(); tool = [sys.executable, str(A / "compiler/run-note.py")]
sum4 = json.loads((A / "docs/start/sum-4.json").read_text()); HERE = pathlib.Path(__file__).resolve().parent
s = T / "s.json"; s.write_text(json.dumps(sum4)); long = T / "long.json"; shutil.copy(HERE / 'sum-2-to-20000.json', long)
print("runs", subprocess.run([*tool, "run", s, T / "f", T / "s.note"], capture_output=True).returncode, subprocess.run([*tool, "run", long, T / "g", T / "long.note"], capture_output=True).returncode)
for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP, signal.SIGKILL):
    r = T / ("list-%d_" % sig); q = subprocess.Popen([*tool, "check", T / "long.note", long, "--evaluator", EV, "--record", r], stdout=-3, stderr=-3)
    begun = time.monotonic()
    while not any(p.stat().st_size > 10**6 for p in T.glob("list-%d_*" % sig)) and time.monotonic() < begun + 10: time.sleep(.01)
    q.send_signal(sig); x = q.wait(); print("check ended by", sig.name, "exit", x, "| left:", [(p.name, p.stat().st_size) for p in T.glob("list-%d_*" % sig)] or "nothing")
spec = importlib.util.spec_from_file_location("rn", A / "compiler/run-note.py"); rn = importlib.util.module_from_spec(spec); spec.loader.exec_module(rn)
raw = s.read_bytes()
def quiet(name, **k):
    r, w = os.pipe(); o, e = os.dup(1), os.dup(2); sys.stdout.flush(); os.dup2(w, 1); os.dup2(w, 2)
    try: x = rn.note_of(T / "f", raw, T / (name + ".note"))
    except BaseException as z: x = repr(z)
    finally: sys.stdout.flush(); os.dup2(o, 1); os.dup2(e, 2); os.close(w)
    said = os.read(r, 60000).decode(); print(name, "| exit", x, "| note file", (T / (name + ".note")).exists(), "| answer on the screen", "claimed answer  6" in said, "| left", [p.name for p in T.glob("*.part")])
link = os.link
def no(*a, **k): raise PermissionError(1, "Operation not permitted")
os.link = no; quiet("a disk without hard links"); os.link = link
old = resource.getrlimit(resource.RLIMIT_FSIZE); signal.signal(signal.SIGXFSZ, signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE, (900, old[1])); quiet("no room for the note"); resource.setrlimit(resource.RLIMIT_FSIZE, old)
# the compiler's own files, if the command is ended while it compiles
big = [0, 0]; before = set(os.listdir(tempfile.gettempdir()))
for i in range(12):
    q = subprocess.Popen([*tool, "run", s, T / ("c%d" % i), T / ("c%d.note" % i)], stdout=-3, stderr=-3); 
    while not (T / ("c%d" % i) / "program.o").exists() and q.poll() is None: time.sleep(.002)
    time.sleep(.05 + .02 * i); q.terminate(); q.wait()
time.sleep(.5); print("compiler's files left in the common folder:", len([x for x in set(os.listdir(tempfile.gettempdir())) - before if x.startswith("cc")]), "after 12 ends")
# the clock is set forward while two records are compared
lc = rn.lc; real = time.time; k = [0]
def jump(): k[0] += 1; return real() + (10**6 if k[0] > 3 else 0)
folder = T / "w"; lc.build(raw, folder); time.time = jump
print("clock set forward:", lc.compare(lc.evaluator(EV.resolve(), raw, "ordinary"), lc.compiled(folder, raw, "ordinary"), 60)[0]); time.time = real
