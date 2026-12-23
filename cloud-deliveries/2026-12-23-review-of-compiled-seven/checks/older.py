"""Does the C compiler get the same text as before for editions 1 to 3?   python3 -B older.py OLD_TREE NEW_TREE [EVERY]
Not by comparing texts after taking parts out, but by the compiler's own result: for one start of every profile and each stored start of editions 1 to 3 the
units are printed by both trees, preprocessed with the image's flags, and the tokens (white space joined, line marks dropped) are hashed. Units equal as bytes are
skipped. As a second witness each different set of runtime units is compiled at -O2 by both and the object code (section .text and .rodata) is compared."""
import collections, glob, hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
OWN = r"""
import sys, json, hashlib, pathlib
root, out, rows = sys.argv[1:4]
sys.path.insert(0, root + "/compiler/m2/machine"); sys.setrecursionlimit(100000)
import a1_bundle, a1_emit
got, seen = [], {}
for d in json.load(open(rows)):
    for mode in ("production", "development"):
        try:
            raw = a1_emit.written(d); units, meta = a1_bundle.bundle(raw, mode, None, int(mode == "development"))
            offers = [hashlib.sha256(a1_emit.prepare(raw, o)[1]).hexdigest() for o in ("ordinary", "linked-exact")]
        except Exception as why: got.append(["refused", type(why).__name__, str(why).replace(root, "")]); continue
        program = units.pop("program.c"); key = hashlib.sha256(repr(sorted(units.items())).encode()).hexdigest()
        if key not in seen:
            at = pathlib.Path(out) / key; at.mkdir(); seen[key] = 1
            for n, b in units.items(): (at / n).write_bytes(b)
        got.append(["image", key, meta["flags"], meta["descriptor"], hashlib.sha256(program).hexdigest(), offers])
json.dump(got, open(out + "/rows.json", "w"))
"""


def whole(x): return isinstance(x, dict) and {"program", "context", "pool"} <= set(x)
def stored(root):
    for f in sorted(glob.glob(root + "/compiler/m2/**/*.json", recursive=True) + glob.glob(root + "/reference/ocaml/*.json") + glob.glob(root + "/tests/**/*.json", recursive=True)):
        if "/E4/" in f: continue
        try: todo = [json.load(open(f, encoding="utf-8"))]
        except ValueError: continue
        while todo:
            x = todo.pop()
            if whole(x): yield x
            elif isinstance(x, (dict, list)): todo += list(x.values()) if isinstance(x, dict) else x


def units(at):
    """name -> (tokens, code) of a set of runtime units. The units carry their flags in their own first lines."""
    out = {}
    for c in sorted(Path(at).glob("*.c")):
        i = ["-std=c11", "-I", str(at), "-I", str(HERE / "shim")]
        t = subprocess.run(["gcc", *i, "-E", "-P", str(c)], capture_output=True, check=True).stdout
        tokens = re.findall(rb'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\w+|[^\s\w]', t)
        o = str(c) + ".o"; subprocess.run(["gcc", *i, "-O2", "-w", "-c", str(c), "-o", o], check=True)
        code = b"".join(subprocess.run(["objcopy", "-O", "binary", "-j", s, o, "/dev/stdout"], capture_output=True).stdout for s in (".text", ".rodata", ".rodata.str1.1", ".rodata.str1.8"))
        relocations = subprocess.run(["objdump", "-r", "--no-show-raw-insn", o], capture_output=True).stdout.split(b"\n", 3)[-1]
        out[c.name] = hashlib.sha256(b" ".join(tokens)).hexdigest(), hashlib.sha256(code + relocations).hexdigest(), len(code)
    return out


def main():
    old, new = sys.argv[1:3]
    starts = list(stored(old))[::int(sys.argv[3]) if len(sys.argv) > 3 else 1]
    with tempfile.TemporaryDirectory(dir=os.environ.get("LOOM_WORK")) as t:
        (Path(t) / "own.py").write_text(OWN); running = []
        for i in range(2): json.dump(starts[i::2], open(f"{t}/in{i}", "w"))
        for side, root in (("a", old), ("b", new)):
            for i in range(2): os.mkdir(f"{t}/{side}{i}"); running.append(subprocess.Popen([sys.executable, "-B", f"{t}/own.py", root, f"{t}/{side}{i}", f"{t}/in{i}"]))
        assert not any(p.wait() for p in running)
        count, pairs = collections.Counter(), {}
        for i in range(2):
            A, B = (json.load(open(f"{t}/{s}{i}/rows.json")) for s in "ab"); assert len(A) == len(B)
            for x, y in zip(A, B):
                if x[0] == "image" and y[0] == "image":
                    pairs[(x[1], y[1])] = (f"{t}/a{i}/{x[1]}", f"{t}/b{i}/{y[1]}", x[2])
                    count["image", "program, flags, descriptor, offers", "same" if x[2:] == y[2:] else "DIFFERENT"] += 1
                else: count[x[0] + "/" + y[0], "the words", "same" if x == y else "DIFFERENT"] += 1
        with ProcessPoolExecutor(3) as ex:
            left = list(ex.map(units, [p[0] for p in pairs.values()])); right = list(ex.map(units, [p[1] for p in pairs.values()]))
        for (a, b, flags), u, v in zip(pairs.values(), left, right):
            same = lambda k: "same" if set(u) == set(v) and all(u[n][k] == v[n][k] for n in u) else "DIFFERENT " + " ".join(n for n in u if u[n][k] != v.get(n, (0, 0))[k])
            print(" ".join(flags), "| units", len(u), "| tokens", same(0), "| object code", same(1), f"({sum(x[2] for x in u.values())} bytes)")
    print(len(starts), "stored starts, two build modes")
    for k, n in sorted(count.items()): print(f"{n:6}", *k)
main()
