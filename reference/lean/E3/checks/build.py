#!/usr/bin/env python3
"""Check 3: the text builds, without a warning, and rests on no more than Lean's three axioms.

    build.py [--fresh]

--fresh builds from nothing in a temporary folder and leaves this one as it is. One thread on one processor is used
(so on Linux; elsewhere only the number of threads is set). The time is printed, and on Linux the largest memory of all
processes together (their resident sets added up, so shared pages count more than once). Exit 1 if the build fails, warns, some theorem rests on `sorry`
or on an added axiom, the audit did not look at any theorem or finds another program in a document or on the shelf, or Lean's kernel refuses
a theorem when `leanchecker`, which comes with Lean, gives it all of them again: the audit alone doesn't see a theorem that was
added past the kernel. Fingerprint.lean looks for axioms a second time, since it runs no code of this folder and the audit does. A file of LoomE3/ that LoomE3.lean doesn't import fails there too."""
import os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
SHELF = "examples/09-shortest-walk/program.json"       # the audit reads it
PAGE = os.sysconf("SC_PAGE_SIZE") if hasattr(os, "sysconf") else 0


def family(root):
    """Resident bytes of a process and all below it (Linux); 0 where /proc is missing."""
    parents, size = {}, {}
    for p in Path("/proc").glob("[0-9]*/stat"):
        try:
            f = p.read_text().rpartition(")")[2].split()
            parents[int(p.parent.name)], size[int(p.parent.name)] = int(f[1]), int(f[21]) * PAGE
        except (OSError, IndexError):
            pass
    total, todo = 0, [root]
    while todo:
        x = todo.pop()
        total += size.get(x, 0)
        todo += [c for c, q in parents.items() if q == x]
    return total


def run(args, cwd):
    """Exit code, output, largest memory."""
    top, done = [0], threading.Event()
    one = (lambda: os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})) if hasattr(os, "sched_setaffinity") else None
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", preexec_fn=one,
                         env={**os.environ, "LEAN_NUM_THREADS": "1"})
    def watch():
        while not done.wait(0.05):
            top[0] = max(top[0], family(p.pid))
    t = threading.Thread(target=watch)
    t.start()
    out = p.communicate()[0]
    done.set()
    t.join()
    return p.returncode, out, top[0]


def memory(top):
    return f", at most {top / 1e6:.0f} MB" if top else ""


def beside(place, modules):
    """The search for axioms once more, in a process that runs nothing of the folder: a proof file can change what the audit's commands do."""
    code, out, top = run(["lake", "env", "lean", "-s65536", "--run", str(Path(__file__).resolve().parent / "Fingerprint.lean"), modules], place)
    good = not code and re.fullmatch(r"[1-9]\d*", out.strip())
    print(f"axioms, read from outside: {out.strip() + ' theorems, passed' if good else out.strip()[-1500:] + chr(10) + 'axioms, read from outside: failed'}{memory(top)}")
    return bool(good)


def check(place):
    text = "\n".join(re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S) for f in [*place.glob("*.lean"), *place.glob("LoomE3/**/*.lean")])
    for word in ("sorry", "axiom", "native_decide"):
        if re.search(rf"\b{word}\b", text):
            print(f"the text has the word {word} outside a comment")
            return 1
    began = time.time()
    code, out, top = run(["lake", "build"], place)
    if code or "warning:" in out:
        print(out[-6000:])
        print("build: " + ("failed" if code else "warnings"))
        return 1
    print(f"build: passed in {time.time() - began:.0f} s{memory(top)}")
    code, out, top = run(["lake", "env", "lean", "checks/Audit.lean"], place)
    print(re.sub(r"^\S+: info: ", "", out.strip()))
    print(f"audit: {'failed' if code else 'passed'}{memory(top)}")
    counts = re.findall(r"axioms: (\d+) theorems, with those that Lean generates; none rests on more than ", out)
    if code or len(counts) != 1 or int(counts[0]) == 0 or not beside(place, "LoomE3"):
        return 1
    modules = ["LoomE3", *sorted(".".join(f.relative_to(place).with_suffix("").parts) for f in place.glob("LoomE3/**/*.lean"))]
    code, out, top = run(["lake", "env", "leanchecker", *modules], place)
    print(out.strip()[-2000:] + f"kernel again: {len(modules)} files {'failed' if code else 'passed'}{memory(top)}")
    return 1 if code or not modules else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--fresh" not in sys.argv[1:]:
        return check(HERE)
    with tempfile.TemporaryDirectory() as tmp:
        place = Path(tmp) / HERE.relative_to(ROOT)
        shutil.copytree(HERE, place, ignore=shutil.ignore_patterns(".lake", "__pycache__"))
        (Path(tmp) / SHELF).parent.mkdir(parents=True)
        shutil.copy(ROOT / SHELF, Path(tmp) / SHELF)
        return check(place)


if __name__ == "__main__":
    sys.exit(main())
