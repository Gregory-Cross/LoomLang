"""pin_t.py SCRATCH: trials of pin.py with invented builds: what it refuses, and what it writes."""
import sys, json, hashlib, pathlib, shutil, subprocess
S = pathlib.Path(sys.argv[1]); T = S/"pint"; shutil.rmtree(T, ignore_errors=True); sha = lambda b: hashlib.sha256(b).hexdigest()
def fresh():
    shutil.rmtree(T, ignore_errors=True); (T/"reference/ocaml").mkdir(parents=True); (T/"compiler/m2/development").mkdir(parents=True)
    for f in ("reference/ocaml/run.py", "compiler/m2/development/stream_reference.py"): shutil.copy(S/"two"/f, T/f)
    for k in ("regular", "probe"):
        d = T/("b-"+k); d.mkdir(); img = (k*1000).encode(); (d/"evaluator.exe").write_bytes(img)
        (d/"build.json").write_text(json.dumps(dict(profile=k, matches_reference_sources=True, runner=dict(sha256=sha((T/"reference/ocaml/run.py").read_bytes())), executable=dict(sha256=sha(img), bytes=len(img)))))
R, O = "reference/ocaml/run.py", "compiler/m2/development/stream_reference.py"
def rec(k, **c): p = T/("b-"+k)/"build.json"; d = json.loads(p.read_text()); d.update(c); p.write_text(json.dumps(d))
def sub(f, a, b, n=1): t = (T/f).read_bytes().replace(a, b, n); (T/f).write_bytes(t)
def again(k="regular"): rec(k, runner=dict(sha256=sha((T/R).read_bytes())))
cases = {
 "right": (lambda: None, 0, 1), "builds in the wrong order": (lambda: None, 1, 1), "image changed after its receipt": (lambda: (T/"b-probe/evaluator.exe").write_bytes(b"x"), 0, 1), "receipt says other sources": (lambda: rec("regular", matches_reference_sources=False), 0, 1),
 "run.py changed after the build": (lambda: sub(R, b"\n", b"\n#\n"), 0, 1), "row for an image missing": (lambda: (sub(R, b'    "regular": (', b'    "Regular": ('), again(), again("probe")), 0, 1), "row for an image twice": (lambda: (sub(R, b'    "probe": (5669440', b'    "probe": (1, "' + b"0"*64 + b'"),\n    "probe": (5669440'), again(), again("probe")), 0, 1),
 "row for run.py missing": (lambda: sub(O, b"RUNNER_SHA256 = ", b"RUNNER_SHA = "), 0, 1), "second time": (lambda: None, 0, 2),
 "IMAGE AND RECEIPT both of something else": (lambda: ((T/"b-regular/evaluator.exe").write_bytes(b"no evaluator"), rec("regular", executable=dict(sha256=sha(b"no evaluator"), bytes=12))), 0, 1),
 "SOURCE CHANGED after the build": (lambda: ((T/"reference/ocaml/src").mkdir(), (T/"reference/ocaml/src/program.ml").write_bytes(b"let fault = 1")), 0, 1),
 "run.py with CRLF": (lambda: ((T/R).write_bytes((T/R).read_bytes().replace(b"\n", b"\r\n")), again(), again("probe")), 0, 1)}
for n, (f, turned, times) in cases.items():
    fresh(); f(); b = ["b-regular", "b-probe"]; b = b[::-1] if turned else b; before = (T/R).read_bytes(), (T/O).read_bytes()
    for _ in range(times): p = subprocess.run([sys.executable, "-B", str(S/"p2/b/pin.py"), *b], cwd=T, capture_output=True, text=True); mid = None
    now = (T/R).read_bytes(), (T/O).read_bytes(); lines = sum(x != y for q in (0, 1) for x, y in zip(before[q].splitlines(), now[q].splitlines()))
    print("%-42s exit %d, %d lines changed | %s" % (n, p.returncode, lines, (p.stderr or p.stdout).strip().splitlines()[-1][:110]))
