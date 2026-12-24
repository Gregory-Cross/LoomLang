"""The lab: build the evaluator with a planted fault, and ask a test set about it.  Nothing in the repository's copy is changed.

LOOM_TREE  a copy of the repository with the patches of edition 4      LOOM_EV  the folder that build_evaluator.py made from it      LOOM_WORK  scratch
"""
import csv, hashlib, json, lzma, os, resource, runpy, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
TREE, EV, WORK = Path(os.environ["LOOM_TREE"]), Path(os.environ["LOOM_EV"]), Path(os.environ["LOOM_WORK"])
E4 = TREE / "compiler/m2/editions/E4/tests"
OBS = ("ordinary", "linked-exact")
MODULES = ["compat", *runpy.run_path(str(TREE / "reference/ocaml/run.py"))["MODULES"]]


def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def build(at, edits):
    """edits = [(file, start, end, new)] on the staged sources, places counted in characters. The evaluator, or None and the compiler's words"""
    at = Path(at)
    if at.exists(): shutil.rmtree(at)
    shutil.copytree(EV, at); files = sorted({e[0] for e in edits})
    for f in files:
        t = (EV / f).read_text(encoding="utf-8")
        for _, a, b, new in sorted((e for e in edits if e[0] == f), key=lambda e: -e[1]): t = t[:a] + new + t[b:]
        (at / f).write_text(t, encoding="utf-8")
    first = min(MODULES.index(f.split(".")[0]) for f in files) if files else len(MODULES)
    for m in MODULES[first:]:            # what depends on a changed unit comes later in the order; interfaces stay
        p = subprocess.run(["ocamlopt", "-w", "-a", "-open", "Compat", "-c", m + ".ml"], cwd=at, capture_output=True, text=True)
        if p.returncode: return None, p.stderr
    p = subprocess.run(["ocamlopt", "-w", "-a", "-o", "evaluator", *[m + ".cmx" for m in MODULES]], cwd=at, capture_output=True, text=True)
    return (at / "evaluator", "") if p.returncode == 0 else (None, p.stderr)


def replaced(file, old, new, nth=None):
    """the edit that puts new for old, which must stand there once (or: the nth, from 0)"""
    t = (EV / file).read_text(encoding="utf-8"); n = t.count(old)
    if nth is None and n != 1: raise SystemExit(f"{n} times in {file}: {old!r}")
    a = -1
    for _ in range((nth or 0) + 1): a = t.index(old, a + 1)
    return file, a, a + len(old), new


def limits(): resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))


def run(evaluator, line, observer, seconds=10):
    """(exit or None, output, words on standard error)"""
    d = json.loads(line)
    try: p = subprocess.run([str(evaluator), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(line))], input=line, capture_output=True, timeout=seconds, preexec_fn=limits)
    except subprocess.TimeoutExpired as e: return None, e.stdout or b"", ""
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").strip()


@lru_cache(None)
def the_set(folder=E4):
    """[(name, line, {observer: (exit, bytes, sha256)})], judged by the set's own runner"""
    folder = Path(folder); want = {}
    for l in (folder / "expected.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        n, o, x, b, h = l.split("\t"); want.setdefault(n, {})[o] = (int(x), int(b), h)
    return [(json.loads(l)["start"], l + b"\n", want[json.loads(l)["start"]]) for l in (folder / "starts.jsonl").read_bytes().split(b"\n")[:-1]]


JUDGE = runpy.run_path(str(E4 / "run.py"))["judge"]


def seen_by(evaluator, documents=None, jobs=2, enough=10**9):
    """the documents that don't match, as {name: word}. After `enough` documents that failed the rest isn't asked"""
    bad = {}

    def one(doc):
        if len(bad) >= enough: return
        n, line, want = doc
        for o in OBS:
            code, out, err = run(evaluator, line, o)
            v, why = JUDGE(want[o], code, out, err)
            if v != "match": bad[n] = v; return
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(one, the_set() if documents is None else documents))
    return bad


if __name__ == "__main__":
    print(len(the_set()), "documents,", len(seen_by(EV / "evaluator", jobs=4)), "don't match on the evaluator without a fault")
