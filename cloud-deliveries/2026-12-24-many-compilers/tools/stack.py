#!/usr/bin/env python3
"""What the stack really does, seen from outside, against the numbers that linux-compile.py works with.

  python3 stack.py TREE FORTY_FOLDER RESULT_FOLDER PROGRAMS_FOLDER        programs kept by matrix.py with KEEP_PROGRAM

frame: gdb stops at the first instruction of each generated function. The way from a caller's entry to its callee's entry is the
caller's frame with its return address. least: the smallest stack limit, to 4 KiB, under which the run still gives its record."""
import collections, concurrent.futures as cf, json, os, pathlib, re, resource, subprocess, sys, tempfile
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
T, F, R, P = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:5]); sys.path.insert(0, str(T / "compiler/m2/machine")); import a1_emit
GDB = r'''
import gdb, re, collections, json, os
gdb.execute("set pagination off"); gdb.execute("set confirm off"); gdb.execute("set breakpoint pending on")
names = json.loads(os.environ["FRAMES_OF"]); at = {}
class B(gdb.Breakpoint):
    def stop(self):
        global stack, seen, deepest
        sp = int(gdb.parse_and_eval("$rsp")) & (2**64 - 1)
        while stack and stack[-1][1] <= sp: stack.pop()
        if stack: seen[stack[-1][0]].add(stack[-1][1] - sp)
        stack.append((self.what, sp)); deepest = max(deepest, len(stack)); return False
stack, seen, deepest = [], collections.defaultdict(set), 0
gdb.execute("starti < " + os.environ["OFFER"] + " > /dev/null 2>&1", to_string=True)
base = next(int(l.split('-')[0], 16) for l in open("/proc/%d/maps" % gdb.selected_inferior().pid) if os.environ["PROGRAM"] in l)
for n, a in names.items(): b = B("*%d" % (a + (base if a < 0x400000 else 0))); b.what = n
gdb.execute("continue", to_string=True)
print("SEEN " + json.dumps([deepest, {k: sorted(v) for k, v in seen.items()}]))
'''
rows = {}
for f in R.glob("*.jsonl"):
    for l in f.read_text().splitlines():
        x = json.loads(l)
        if x["kind"] == "run": rows[x["config"].replace(",", "_") + "@" + x["name"]] = x
want = json.loads((R / "evaluator.json").read_text())
def raw(x): return {n: b for n, b in ((x["name"], (F / "starts" / (x["name"] + ".json")).read_bytes()),)}[x["name"]] if x["group"] == "forty" else E4[x["name"]]
t = T / "compiler/m2/editions/E4/tests"; E4 = dict(zip([l.split("\t", 1)[0] for l in (t / "SET.tsv").read_text().splitlines()[1:]], (b + b"\n" for b in (t / "starts.jsonl").read_bytes().split(b"\n"))))
def one(p):
    x = rows[p.name]; offer = a1_emit.prepare(raw(x), "ordinary")[1]; w = want[x["group"] + "/" + x["name"]]["ordinary"]
    sym = {m[2]: int(m[1], 16) for m in re.finditer(r"(?m)^([0-9a-f]+) \w (\S+)$", subprocess.run(["nm", str(p)], capture_output=True, text=True).stdout)}
    with tempfile.NamedTemporaryFile() as f, tempfile.NamedTemporaryFile("w", suffix=".py") as g:
        f.write(offer); f.flush(); g.write(GDB); g.flush()
        env = dict(os.environ, OFFER=f.name, PROGRAM=str(p), FRAMES_OF=json.dumps({n: sym[n] for n in x["su"] if n in sym}), LOOM_M1_READY="9")
        q = subprocess.run(["bash", "-c", 'exec 9>/dev/null; exec gdb -q -nx -batch -ex "source %s" %s' % (g.name, p)], env=env, capture_output=True, text=True)
        m = re.search(r"SEEN (.*)", q.stdout); deep, seen = json.loads(m[1]) if m else (None, {"gdb": q.stderr[-200:] + q.stdout[-200:]})
        def ok(kib):
            fd = os.open("/dev/null", os.O_WRONLY)
            r = subprocess.run([str(p)], input=offer, capture_output=True, env={"LOOM_M1_READY": str(fd)}, pass_fds=(fd,), preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_STACK, (kib << 10, kib << 10)))
            os.close(fd); return r.returncode == 0 and len(r.stdout) == w["size"]
        lo, hi = 0, 8192
        while hi - lo > 4: mid = (lo + hi) // 8 * 4; lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    told = {f: v[0] if v[0] is not None else v[1] for f, v in x["su"].items()}
    off = {f: [told.get(f), s] for f, s in seen.items() if f in told and s != [told[f]]} if deep else seen
    return dict(program=p.name, D=x["D"], B=x["B"], open_seen=deep, functions=len(seen), off=off, least_KiB=hi)
with cf.ProcessPoolExecutor(3) as pool:
    for r in pool.map(one, sorted(P.iterdir())): print(json.dumps(r), flush=True)
