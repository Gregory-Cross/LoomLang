"""What compiled.py and cfaults.py share: the starts, the images, the runs. Python 3, gcc, Linux. Everything is built in work/ beside this file.
LOOM_TREE and LOOM_EVALUATOR may name another tree and another evaluator; the defaults are ../tree and ../ref/evaluator."""
import collections, hashlib, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
TREE = Path(os.environ.get("LOOM_TREE", HERE.parent / "tree")).resolve()
EVALUATOR = os.environ.get("LOOM_EVALUATOR", str(HERE.parent / "ref/evaluator"))
OBSERVERS, MODES, JOBS = ("ordinary", "linked-exact"), ("production", "development"), 3
FLAGS = ["-std=c11", "-Wall", "-Wextra", "-Werror", "-I", str(HERE / "shim")]


def sha(b): return hashlib.sha256(b).hexdigest()


def written(d): return (json.dumps(d, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode()


def starts(path):
    """[(key, raw)] in the order of the file. Two starts with one key stop everything, since the answers go by key."""
    out, seen = [], set()
    sys.set_int_max_str_digits(0)
    for n, line in enumerate(Path(path).read_bytes().splitlines(), 1):
        if not line.strip(): continue
        d = json.loads(line); key = d["batch"] + "/" + d["start"]
        if key in seen: sys.exit(f"{path}: line {n}: the key {key} occurs twice")
        if any(c in key for c in "\t\n"): sys.exit(f"{path}: line {n}: a tab or a line feed in the key")
        seen.add(key); out.append((key, line.strip() + b"\n"))
    return out


def kept(path, make):
    """The file or folder at path, made in one step if it isn't there."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        t = Path(tempfile.mkdtemp(prefix=".t", dir=path.parent))
        try:
            made = make(t)
            try: os.rename(made, path)
            except OSError:
                if not path.exists(): raise
        finally: shutil.rmtree(t, ignore_errors=True)
    return path


def stored(raw): # an input file for the runner
    def make(t): (t / "x").write_bytes(raw); return t / "x"
    h = sha(raw); return kept(WORK / "in" / h[:2] / h[:32], make)


def gcc(*a, env=None):
    p = subprocess.run(["gcc", *map(str, a)], capture_output=True, text=True, env=env)
    if p.returncode: raise RuntimeError("gcc: " + p.stderr[:1500])


def runner():
    def make(t): gcc("-O2", "-Wall", "-Werror", "-o", t / "x", HERE / "run.c"); return t / "x"
    return kept(WORK / ("run-" + sha((HERE / "run.c").read_bytes())[:12]), make)


Ran = collections.namedtuple("Ran", "exit out err live")


def run(jobs, seconds, env=None, dump=None):
    """jobs: [(id, input path, program, argument ..)] -> {id: Ran}. JOBS processes at a time, each with 4 GB of address space.
    exit: a text, 'T' for no answer in time, 'S11' for a signal. out: 'length:hash' of stdout."""
    jobs, answers = list(jobs), {}
    if not jobs: return answers
    tool = str(runner())

    def part(k):
        text = "".join("\t".join(map(str, j)) + "\n" for j in jobs[k::JOBS])
        if not text: return ""
        p = subprocess.run([tool, str(seconds), *([str(dump)] if dump else [])], input=text, capture_output=True, text=True, errors="replace", env={**os.environ, **(env or {})})
        if p.returncode: raise RuntimeError("the runner stopped: " + p.stderr[:500])
        return p.stdout
    with ThreadPoolExecutor(JOBS) as ex:
        for text in ex.map(part, range(JOBS)):
            for line in text.splitlines():
                i, *rest = line.split("\t"); answers[i] = Ran(*rest)
    if len(answers) != len(jobs): raise RuntimeError(f"{len(jobs)} runs asked, {len(answers)} answered")
    return answers


def output(job, seconds, env=None):
    """The whole stdout of one run, for a report on a difference."""
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        run([job], seconds, env, t)
        return (Path(t) / "0").read_bytes()


def compiler(tree):
    """The compiler's modules of a tree. One tree for one process."""
    sys.path[:0] = [str(Path(tree) / "compiler/m2/machine")]
    import a1_bundle, a1_emit
    return a1_bundle, a1_emit
