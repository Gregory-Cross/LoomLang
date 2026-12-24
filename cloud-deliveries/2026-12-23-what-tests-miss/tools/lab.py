"""The lab: build the evaluator with a planted fault, and ask a test set about it.  Nothing in the repository's copy is changed.

LOOM_TREE  a copy of the repository with the patches of edition 4      LOOM_EV  the folder that build_evaluator.py made from it      LOOM_WORK  scratch, with `ask`, made by gcc -O2 -o $LOOM_WORK/ask ask.c
"""
import hashlib, json, os, re, runpy, shutil, subprocess, sys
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


def run(evaluator, line, observer, seconds=10):
    """(exit or None, output, words on standard error)"""
    try: d = json.loads(line); key = d["batch"] + "/" + d["start"]
    except (ValueError, KeyError, TypeError): key = "B/s"        # edition 3's set has documents that are no JSON
    try: p = subprocess.run([str(evaluator), key, observer, "program-stdin", str(len(line))], input=line, capture_output=True, timeout=seconds)
    except subprocess.TimeoutExpired as e: return None, e.stdout or b"", ""
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").strip()


@lru_cache(None)
def the_set(folder=E4):
    """[(name, line, {observer: (exit, bytes, sha256)})], judged by the set's own runner"""
    folder = Path(folder); want = {}
    for l in (folder / "expected.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        n, o, x, b, h = l.split("\t"); want.setdefault(n, {})[o] = (int(x), int(b), h)
    return [(json.loads(l)["start"], l + b"\n", want[json.loads(l)["start"]]) for l in (folder / "starts.jsonl").read_bytes().split(b"\n")[:-1]]


ASK = WORK / "ask"


def laid(name, documents, evaluator=None):
    """writes the documents and the records due as files, once, and gives the list for ask.c. The records are those of `evaluator` (default: the one without a fault)"""
    at = WORK / ("laid-" + name); got = at / "list"
    if got.exists(): return got
    tmp = WORK / f"laid-{name}.{os.getpid()}"; tmp.mkdir(); rows = []
    for i, (n, line, want) in enumerate(documents):
        try: d = json.loads(line); key = d["batch"] + "/" + d["start"]
        except (ValueError, KeyError, TypeError): key = "B/s"
        if not re.fullmatch(r"[^\t\n\0]+", key): key = "B/s"
        (tmp / f"{i}.json").write_bytes(line)
        for o in OBS:
            c, out, _ = run(evaluator or EV / "evaluator", line, o)
            if want and (c, len(out), hashlib.sha256(out).hexdigest()) != tuple(want[o]): raise SystemExit(f"{n} {o}: not the record due")
            (tmp / f"{i}.{o}").write_bytes(out); rows.append("\t".join((n, o, key, str(at / f"{i}.json"), str(at / f"{i}.{o}"), str(c))))
    (tmp / "list").write_text("\n".join(rows) + "\n", encoding="utf-8")
    try: tmp.rename(at)
    except OSError: shutil.rmtree(tmp)
    return got


def seen_by(evaluator, listed, enough=10**9, seconds=5):
    """{document: [observer, exit, same output?]} for the documents that don't match; both observers are asked. After `enough` of them the rest isn't asked"""
    with open(listed, "rb") as f: p = subprocess.run([str(ASK), str(evaluator), str(seconds), str(enough)], stdin=f, capture_output=True, text=True, check=True)
    return {r[0]: r[1:4] for r in (l.split("\t") for l in p.stdout.splitlines())}


def e4(): return laid("e4", the_set())


if __name__ == "__main__":
    print(len(the_set()), "documents,", len(seen_by(EV / "evaluator", e4())), "don't match on the evaluator without a fault")
