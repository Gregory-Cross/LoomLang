"""Part B. Texts with calls against a stub runtime with scripts, in C, by the Lean definitions run in Lean, and by at.py. usage: blocks.py SCRIPTS SEED NAMES CC... ; PLANT=name for a fault"""
import sys, random, collections, time, os, subprocess, re
from concurrent.futures import ThreadPoolExecutor
from base import *; import progs, at, next as N
M64 = 2**64 - 1; P = 1099511628211
class Dumb:
    """The machine of Blocks.lean once more. The state is one object, changed in place."""
    names = dict(step=1, tail=2, bind=3, enter=4, move=5, release=6, clean=7, open=8, receive=9, jump=13); names["return"] = 12
    def __init__(self, t, funs, script):
        self.t, self.rows, self.s, self.at = t, t.rows, script, 0
        self.d = 14695981039346656037; self.calls = self.label = self.deepest = self.jumps = self.result = 0; self.f = self.sh = False
        self.cells = [0] * funs[None][0]; self.below = []; self.passed = []; self.funs = funs
    def next(self): self.at += 1; return ord(self.s[self.at - 1]) - 48 if self.at <= len(self.s) else 0
    def mix(self, *n):
        for x in n: self.d = (self.d ^ x) * P & M64
    def note(self, name, i):
        self.calls += 1; self.deepest = max(self.deepest, len(self.below) + 1); self.mix(name, i); c = self.cells
        for j, b in self.below: self.mix(j, *c); c = b
        self.mix(0, *c, self.result)
    def say(self): a = self.next(); self.f |= a == 2; self.sh |= a == 3; return a == 1 or a > 3
    fault = lambda M, s: M.f
    short = lambda M, s: M.sh
    def call(M, c, s): return s, M.do(*c)
    def do(M, k, i):
        if k == "project": M.calls += 1; M.mix(15, M.result); return M.say()
        if k in ("give", "tidy"):
            M.note(6 if k == "give" else 7, 999999); y = M.say()
            if y: M.result = 0
            return y
        M.note(M.names[k], i); r = M.rows[i] if i < len(M.rows) else None
        if k == "receive": M.mix(*M.passed)
        if k == "step" and r["op"] == "CALL" and len(M.below) + 1 >= 7: return False
        if not M.say(): return False
        if k == "step" and r["op"] != "CALL": M.label += 1; M.cells[r["dest"]] = M.label
        if k == "bind": a = M.rows[r["args"][0]]["dest"]; v = M.cells[a]; M.cells[a] = 0; M.cells[r["binding"]] = v
        if k == "move": M.result = M.cells[i]; M.cells[i] = 0
        if k in ("release", "clean"): M.cells[i] = 0
        if k == "receive": M.cells[i] = M.passed[i]
        if k == "return": M.below[0][1][M.rows[M.below[0][0]]["dest"]] = M.cells[i]; M.cells[i] = 0
        if k == "jump":
            M.jumps += 1; cs = [M.rows[a]["dest"] for a in r["args"]]; v = [M.cells[c] for c in cs]
            for c in cs: M.cells[c] = 0
            M.cells[:len(cs)] = v
        return True
    def select(M, i, s):
        M.note(14, i); a = M.next(); r = M.rows[i]
        if not a: return s, None
        paths = r["arity"] - 1; k = (a - 1) % (paths + 1); M.cells[M.rows[r["args"][0]]["dest"]] = 0
        if k < len(r["arms"]) or k == paths: M.label += 1; M.cells[r["arms"][k][1] if k < len(r["arms"]) else r["dest"]] = M.label
        return s, k
    def abandon(M, s): M.note(11, 0); return s
    def close(M, s): M.note(10, 0); return s
    def enter(M, i, cs, s, F): M.passed = [M.cells[c] for c in cs]; M.below.insert(0, (i, [0 if j in cs else v for j, v in enumerate(M.cells)])); M.cells = [0] * M.funs[F][0]; return s
    def leave(M, s): M.cells = M.below.pop(0)[1]; return s
def script(R):
    kind = R.random(); n = R.choice([40, 120, 300, 700])
    way, often = R.choice("456789"), R.choice([0, 0, .5, .75, .92])
    s = [way if R.random() < often else R.choice("1456789") for _ in range(n)]         # all calls true, the ways by chance, or mostly one of them
    if kind < .65: s[min(int(R.expovariate(1 / 60)), n - 1)] = R.choice("0023")        # and one that isn't
    if kind < .25:                                             # and more behind it, in the sweeps too
        for _ in range(R.randrange(1, 4)): s[R.randrange(n)] = R.choice("023")
    return "".join(s)
PLANTS = {  # each changes the C text only
    "goto body leads behind the first line": lambda t: re.sub(r"\nbody:\n(.*)\n", r"\n\1\nbody:\n", t, count=1),
    "goto body missing": lambda t: t.replace("\ngoto body;\n", "\n", 1),
    "two cells of pass exchanged": lambda t: re.sub(r"(cell pass\[\d\]=\{)(frame\[\d+\]),(frame\[\d+\])", r"\1\3,\2", t, count=1),
    "an argument's cell stays full": lambda t: re.sub(r"(cell pass\[\d\]=\{.*\};\n)frame\[\d+\]=.*;\n", r"\1", t, count=1),
    "frame not emptied at the start": lambda t: re.sub(r"(bool definition_\d+\(run \*r,activation \*caller,size_t call,cell \*pass\) \{\n)cell (frame\[\d+\])=\{0\};", r"\1static cell \2;", t, count=1),
    "a refused callee goes on": lambda t: re.sub(r"if\(!definition_(\d+)\(r,&f,(\d+),pass\)\) goto stop; \}", r"(void)definition_\1(r,&f,\2,pass); }", t, count=1),
    "the row of another call": lambda t: re.sub(r"if\(!definition_(\d+)\(r,&f,(\d+),pass\)\)", lambda m: "if(!definition_%s(r,&f,%d,pass))" % (m[1], int(m[2]) - 1), t, count=1)}
def one(job):
    name, count, seed, ccs, plant = job; R = random.Random("%s %s" % (name, seed)); b = Bench(TREE, WORK / "blocks")
    folder = WORK / "blocks" / (name + str(PLANTS and list(PLANTS).index(plant) if plant else "")); folder.mkdir(parents=True, exist_ok=True)
    units = b.units(progs.A[name]); text = units["program.c"].decode()
    for n, x in units.items():
        if n.endswith(".h"): (folder / n).write_bytes(x)
    clean = text[text.index('#include "a1.h"'):]; (folder / "text.c").write_text(clean)
    changed = PLANTS[plant](text) if plant else text
    if plant and changed == text: return [(name, plant, "the plant doesn't apply")]
    (folder / "program.c").write_text(changed); funs = at.functions(clean); t = N.Text(clean)
    (folder / "sizes.h").write_text("static const size_t sizes[]={%s};\n" % ",".join(str(funs[None][0] if not i else 0 if r["op"] != "CALL" else funs.get(int(r["formals"].split("_")[1]), (0,))[0]) for i, r in enumerate(t.rows)))
    scripts = [script(R) for _ in range(count)]; given = "".join(s + "\n" for s in scripts)
    env = dict(os.environ, LEAN_PATH=":".join(str(TREE.parent / "lean" / x / ".lake/build/lib/lean") for x in ("E3-text", "E3")))
    p = subprocess.run(["lean", "--run", str(HERE / "Blocks.lean"), str(folder / "text.c")], input=given, capture_output=True, text=True, env=env); lean = p.stdout.splitlines()
    if len(lean) != count: return [(name, "lean", (p.stdout + p.stderr)[-500:])]
    mine = []
    for s in scripts:
        m = Dumb(t, funs, s); _, st = at.run(m, funs, 0, 10**6); m.mix(m.result); mine.append("%d %d %s %d %d" % (m.calls, m.d, st, m.deepest, m.jumps))
    out = [(name, "at.py", count, sum(a != b for a, b in zip(lean, mine)))]
    for cc in ccs:
        exe = folder / cc.replace(" ", ""); q = subprocess.run([*cc.split(), "-std=c11", "-w", "-isystem", str(TREE / "compiler/m2/editions/E3/tests/linux"), "-I", str(folder), '-DTEXT="%s"' % (folder / "program.c"), '-DSIZES="%s"' % (folder / "sizes.h"),
                 str(HERE / "stub.c"), "-o", str(exe)], capture_output=True, text=True)
        if q.returncode: return out + [(name, cc, q.stderr[-1500:])]
        try: c = subprocess.run([str(exe)], input=given, capture_output=True, text=True, timeout=60); c = c.stdout.splitlines() + ["(crash %d)" % c.returncode] * (count - len(c.stdout.splitlines()))
        except subprocess.TimeoutExpired: c = ["(endless)"] * count
        diff = [i for i in range(count) if c[i] != lean[i]]; out.append((name, cc, count, len(diff), sum("BAD" in x for x in c)))
        if diff and not plant: out.append((name, cc, "first", scripts[diff[0]], c[diff[0]], lean[diff[0]]))
    f = [x.split() for x in lean]
    out.append((name, "ends", dict(collections.Counter(x[2] for x in f)), "different runs", len(set(x[1] for x in f)), "calls", sum(int(x[0]) for x in f), "depth", dict(sorted(collections.Counter(int(x[3]) for x in f).items())), "jumps", sum(int(x[4]) for x in f), "most", max(int(x[4]) for x in f)))
    return out
if __name__ == "__main__":
    count, seed = int(sys.argv[1]), sys.argv[2]; names = list(progs.A) if sys.argv[3] == "all" else sys.argv[3].split(","); ccs = sys.argv[4:]; begun = time.time()
    plants = list(PLANTS) if os.environ.get("PLANT") == "all" else [os.environ.get("PLANT")]
    with ThreadPoolExecutor(2) as e:
        for r in e.map(one, [(n, count, seed, ccs, p) for p in plants for n in names]):
            if plants != [None]: print("%-40s" % (plants.pop(0) if len(names) == 1 else "")); 
            for x in r: print(*x, flush=True)
    print("seconds %.0f" % (time.time() - begun))
