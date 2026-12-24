"""Faults planted in a run's folder: does check notice each?   python3 -B planted.py RUN_SHEET.PY RUNS EVALUATOR"""
import json, pathlib, shutil, subprocess, sys, tempfile
tool, runs, ev = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
AGAIN = ["--", ev, "{key}", "{observer}", "program-stdin", "{bytes}"]
def ask(f, again): p = subprocess.run([sys.executable, "-B", tool, "check", str(f), *(AGAIN if again else [])], capture_output=True, text=True); return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1][:110]
def text(o): return (json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
import runpy; S = runpy.run_path(tool)
def seal(f, **more):      # a forger who writes a fresh sheet
    s = json.loads((f / "run.json").read_bytes()); s.update(record=S["digest"](f / "record.jsonl"), start=S["digest"](f / "start.json"), **more); (f / "run.json").write_bytes(text(s))
def edit(name, old, new, sealed=False, all=False):
    def go(f):
        b = (f / name).read_bytes(); assert old in b, old; (f / name).write_bytes(b.replace(old, new) if all else b.replace(old, new, 1))
        if sealed: seal(f)
    return go
def swap(f): shutil.copyfile(runs / "02-mul-0-7/start.json", f / "start.json")
def sheet(**kw):
    def go(f): s = json.loads((f / "run.json").read_bytes()); s.update(kw); (f / "run.json").write_bytes(text(s))
    return go
# what, the run, the fault, noticed without running again, noticed with it
CASES = [("no fault", "01-divmod-0-1-F", lambda f: None, 0, 0),
 ("the start of another run", "01-divmod-0-1-F", swap, 1, 1),
 ("one space more in the start", "01-divmod-0-1-F", edit("start.json", b'"batch":', b'"batch": '), 1, 1),
 ("the record without its last line feed", "01-divmod-0-1-F", lambda f: (f / "record.jsonl").write_bytes((f / "record.jsonl").read_bytes()[:-1]), 1, 1),
 ("another observer in the sheet", "01-divmod-0-1-F", sheet(observer="linked-exact"), 1, 1),
 ("a member more in the sheet", "01-divmod-0-1-F", sheet(note="x"), 1, 1),
 ("a digest in capital letters", "01-divmod-0-1-F", lambda f: (f / "run.json").write_bytes((f / "run.json").read_bytes().replace(b"a", b"A")), 1, 1),
 ("a sheet without its line feed", "01-divmod-0-1-F", lambda f: (f / "run.json").write_bytes((f / "run.json").read_bytes()[:-1]), 1, 1),
 ("another exit in the sheet", "01-divmod-0-1-F", sheet(exit=3), 0, 1),
 ("forged: another answer, fresh sheet", "01-divmod-0-1-F", edit("record.jsonl", b'"result":"', b'"result":"9', True), 0, 1),
 ("forged: another grant in the start, fresh sheet", "01-divmod-0-1-F", edit("start.json", b'"W":', b'"W":1', True), 1, 1),
 ("forged: the build's digest", "01-divmod-0-1-F", sheet(build={"bytes": 1, "sha256": "0" * 64}), 0, 0),
 ("a refused start with a record of nothing", "09-refuses-true", lambda f: None, 0, 0)]
bad = 0
with tempfile.TemporaryDirectory() as t:
    for n, (what, run, fault, plain, again) in enumerate(CASES):
        f = pathlib.Path(t) / str(n); shutil.copytree(runs / run, f); fault(f); a, b = ask(f, False), ask(f, True); ok = (a[0], b[0]) == (plain, again); bad += not ok
        print(("ok   " if ok else "WRONG"), f"{what}: without a run {'noticed' if a[0] else 'passes'}, with a run {'noticed' if b[0] else 'passes'} | {b[1]}")
sys.exit(bad)
