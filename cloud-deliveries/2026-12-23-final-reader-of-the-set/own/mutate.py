"""Systematic mutants of page_eval.py: each changes one comparison, constant, operator or condition. Lists those that no document of the set notices.
  python3 mutate.py list | python3 mutate.py run PART OF | python3 mutate.py one N"""
import ast, sys, json, gzip, re, threading, types, subprocess, resource, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE = Path(__file__).resolve().parent
T = Path(os.environ.get("SET", "/tmp/claude-0/repo/compiler/m2/editions/E3/tests"))
SRC = (HERE / "page_eval.py").read_text()
CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add}
def sites(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Compare):
            for i, op in enumerate(n.ops): out.append((n, "cmp", i))
        elif isinstance(n, ast.BoolOp):
            for i in range(len(n.values)): out.append((n, "drop", i))
        elif isinstance(n, ast.BinOp) and type(n.op) in BIN and not isinstance(n.left, ast.Constant): out.append((n, "bin", 0))
        elif isinstance(n, ast.Constant) and type(n.value) is int and n.lineno > 60: out.append((n, "int", 0))
        elif isinstance(n, ast.IfExp): out.append((n, "then", 0)); out.append((n, "else", 0))
        elif isinstance(n, ast.If): out.append((n, "never", 0))
    return out
def mutant(k):
    tree = ast.parse(SRC); n, what, i = sites(tree)[k]; was = ast.unparse(n)[:110]; line = n.lineno
    if what == "cmp": n.ops[i] = CMP[type(n.ops[i])]()
    elif what == "drop": del n.values[i]; n.values += [n.values[0]] if len(n.values) == 1 else []
    elif what == "bin": n.op = BIN[type(n.op)]()
    elif what == "int": n.value += 1
    elif what == "then": n.test = ast.Constant(True)
    elif what == "else": n.test = ast.Constant(False)
    elif what == "never": n.test = ast.Constant(False)
    return ast.unparse(tree), "%d %s%d: %s" % (line, what, i, was.replace("\n", " "))
kind = lambda m: re.findall(r"has (\d+) pre-entry", m) or re.findall(r"at byte (\d+)", m)
def load():
    exp = [json.loads(l) for l in open(T / "expected.jsonl")]
    rec = {(a, b): c for a, b, c in (json.loads(l) for l in gzip.open(T / "records.jsonl.gz", "rt", encoding="utf-8", newline="\n"))}
    first = ("six-fields-over-analyses-rules-and-compare", "a-failure-after-two-rejected-heads-names-three-arguments", "a3a-runs-its-twelve-forms", "the-example-of-the-page", "seven-grounds-in-heads", "five-grounds-in-declarations")
    exp.sort(key=lambda r: r["name"] not in first)
    return exp, rec, {r["name"]: (T / "documents" / (r["name"] + ".json")).read_bytes()[:-1] for r in exp}
def one(k, exp, rec, docs):
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30,) * 2)
    text, what = mutant(k)
    m = types.ModuleType("e"); got = []
    def f():
        try: exec(compile(text, "m", "exec"), m.__dict__)
        except BaseException as x: got.append("doesn't load"); return
        for r in exp:
            for o, e in r["answers"].items():
                try: c, t, w = m.answer(docs[r["name"]], o)
                except BaseException as x: c, t, w = 1, "", repr(x)
                if c != e["exit"] or (t != rec[r["name"], o] if c == 0 else kind(w) != kind(e["words"])): got.append(r["name"]); return
    sys.setrecursionlimit(20000); threading.stack_size(1 << 27)
    t = threading.Thread(target=f, daemon=True); t.start(); t.join(15)
    os.write(1, (json.dumps([k, what, got[0] if got else "timeout" if t.is_alive() else None], ensure_ascii=False) + "\n").encode()); os._exit(0)
if __name__ == "__main__":
    n, live = len(sites(ast.parse(SRC))), 0
    data = load()
    if sys.argv[1] == "list": print(n); sys.exit()
    ks = [int(x) for x in sys.argv[2:]] if sys.argv[1] == "one" else range(int(sys.argv[2]), n, int(sys.argv[3]))
    for k in ks:                      # one process for each mutant, at most four at once
        if live == 4: os.wait(); live -= 1
        if os.fork() == 0: one(k, *data)
        live += 1
    while live: os.wait(); live -= 1
