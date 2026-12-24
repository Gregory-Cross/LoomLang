"""planted.py TREE TEST-TREE : five faults of mine behind the changed test rows, each alone in a copy: does the test see it? The first line for each test is the run without a fault. TREE is copied for each."""
import re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T = Path(sys.argv[1]); M = "compiler/m2/"; Q = rb'(?:refused|program|document|reader):'
def sub(f, a, b, n=1):
    def go(t):
        p = t / f; x = p.read_bytes(); assert x.count(a) == n, (f, x.count(a)); p.write_bytes(x.replace(a, b))
    return go
B, R, W, F = (M + x for x in ("development/broken_off_test.py", "editions/E4/tests/run_test.py", "development/writer_refusal.py", "development/a1_frames.py"))
S = M + "development/stream_compare.py"
cases = [(t, "no fault", None) for t in (B, R, W, F)] + [
    (B, "the comparers know no `document:`", sub(M + "a1_compare.py", Q, rb"(?:refused|program|reader):")),
    (B, "the comparers take capitals", sub(M + "a1_compare.py", b'rb"(?m)^' + Q, b'rb"(?mi)^' + Q)),
    (B, "the selected event at any visit", sub(S, b'for k in ("definition", "occurrence", "visit")] == self.selection:', b'for k in ("definition", "occurrence")] == self.selection[:2]:')),
    (R, "the runner takes `refused :`", sub(M + "editions/E4/tests/run.py", Q, rb"(?:refused|program|document|reader) ?:")),
    (W, "the writer takes a rule with a member more", sub(M + "machine/a2_subject.py", b'set(rule) == {"patterns", "body"}', b'set(rule) >= {"patterns", "body"}')),
    (F, "a no of a1_bind and a1_move isn't asked for", sub(M + "machine/check_image.py", b'ASKED = STEPS - {"a1_close", ', b'ASKED = STEPS - {"a1_bind", "a1_move", "a1_close", '))]
def one(c):
    test, name, plant = c
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / "t"; t.mkdir()
        for x in ("compiler", "reference/ocaml"): shutil.copytree(T / x, t / x, ignore=shutil.ignore_patterns("__pycache__"))
        if plant: plant(t)
        if test == R and plant: subprocess.run([sys.executable, "-B", "-c", "import hashlib,pathlib,re;p=pathlib.Path('compiler/m2/editions/E4/tests');s=p/'SHA256SUMS';s.write_bytes(re.sub(rb'[0-9a-f]{64}(?=  run.py\\n)',hashlib.sha256((p/'run.py').read_bytes()).hexdigest().encode(),s.read_bytes()))"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "-B", test, *([str(t / "out")] if test == F else [])], cwd=t, capture_output=True, text=True)
        return test.rsplit("/")[-1], name, r.returncode, ((r.stdout + r.stderr).strip().splitlines() or [""])[-1][:90]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, cases): print("%-20s %-45s exit %d  %s" % r)
