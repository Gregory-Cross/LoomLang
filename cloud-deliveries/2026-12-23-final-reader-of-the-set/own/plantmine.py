"""Takes each of the final reader's repairs out of a copy of run.py and sees which of the cases about refusals notice. Ordinary user, at most 200 processes."""
import subprocess, shutil, os, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W = Path("/tmp/w/pm"); shutil.rmtree(W, ignore_errors=True); W.mkdir()
E3 = Path("/tmp/w/fin/compiler/m2/editions/E3")
P = {"sound": ("", ""),
 "no kind": ('if ending(2, b"", message) not in (want["ending"], "document error"):', "if False:"),
 "no number": ("    if number and number not in", "    if False and number not in"),
 "number in a name": ('r"(?<![\\w.])\\d+(?!\\w)"', 'r"\\d+"'),
 "crash of the compiler": ("|reader: (?:Attribute|Type|Key|Index|Name|Recursion|Assertion|ZeroDivision)\\w*Error\\b", ""),
 "crash": ("    if CRASH.search(message):", "    if False:"),
 "empty words": ("    if not message.strip():", "    if False:"),
 "exact words again": ("    wrong = other_words(want, words, message)", '    wrong = "refused for another reason"'),
 "words not said": ('    if read:\n        print("OTHER WORDS', '    if False:\n        print("OTHER WORDS')}
def one(kv):
    n, (a, b) = kv; d = W / n.replace(" ", "-") / "E3"; d.parent.mkdir(); shutil.copytree(E3, d, ignore=shutil.ignore_patterns("derived", "gaps", "mixed", "prices", "__pycache__"))
    f = d / "tests/run.py"; t = f.read_text()
    if a: assert t.count(a) == 1, (n, t.count(a)); f.write_text(t.replace(a, b))
    subprocess.run(["chown", "-R", "nobody", str(d.parent)]); tmp = d.parent / "tmp"; tmp.mkdir(); os.chmod(tmp, 0o777)
    r = subprocess.run(["setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", "prlimit", "--nproc=200", "timeout", "100", sys.executable, "-I", "-B", "cases.py", "words", "refus", "grounds", "accident", "crash"], cwd=d / "tests", env={"PATH": os.environ["PATH"], "HOME": str(tmp), "TMPDIR": str(tmp)}, capture_output=True, text=True)
    out = r.stdout.split("\n"); return n, out[-2] if len(out) > 1 else r.stderr[-300:], [x[8:110] for x in out if x.startswith("WRONG")]
os.chmod("/tmp/claude-0", 0o755)
with ThreadPoolExecutor(4) as ex:
    for n, last, w in ex.map(one, P.items()): print("%-22s %s\n      %s" % (n, last, "\n      ".join(w[:3])))
