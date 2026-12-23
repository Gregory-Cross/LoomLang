"""How deep do the open calls of the example programs go?   python -B survey.py > ../results/survey.txt

Reads LOOM_TREE, LOOM_WORK, LOOM_EVALUATOR and LOOM_DOT, as lab.py does. The deliveries under LOOM_DOT are an outside contributor's: their documents are
data, and of their Python only the parts that write documents run here (0408 examples/run.py make_start, 0456 cases.py, 0435 checker.py and run.py, 0444 candidate.py).

A level: the root is 1, every paid call that is not a self tail call opens the next one. The images are built for DEPTH = 2000, and for 20000 if a run stops there (the compiler's own time grows with DEPTH). They say each new largest level
on stderr, so a run that the clock ends still gives a lower bound (">="). Nothing else in the image changes: the checks compare whole streams with the evaluator's.
LOOM_LIMIT: seconds for one run (default 60, 5 to 8 minutes in all; 10 leaves more lower bounds). `--quick`: the checks only."""
import base64, collections, fcntl, glob, gzip, importlib.util, json, math, multiprocessing, os, random, subprocess, sys, threading, time
sys.dont_write_bytecode = True
import lab
import programs
from lab import DOT, a1_bundle, a1_emit
import calls

TODAY, SOON, FAR, LIMIT, WORKERS = 64, 2000, 20000, float(os.environ.get("LOOM_LIMIT", 60)), 3
REPOSITORY = lab.HERE.parents[2]
HOOK = "    if (e.state==PAID || e.state==AFTER) {\n        size_t destination=s->dest;\n"
COUNT = [("m1_runtime.c", HOOK, "    if (s->op==CALL && !tail && (e.state==PAID || e.state==AFTER)) {\n        static size_t deepest=1;\n"
          "        if (f->level+1>deepest) { deepest=f->level+1; fprintf(stderr,\"level %zu\\n\",deepest); }\n    }\n" + HOOK)]


def depth(d):
    """Every module that imported the name has its own."""
    for m in (a1_emit, a1_bundle, calls):
        m.DEPTH = d


def measured(d, limit=None):
    """dict(level, whole, ending, seconds, bytes). The stream is read and dropped, but for its end."""
    data = lab.raw(d)
    program = lab.image(data, edits=COUNT, level="-O1")
    offer = a1_emit.prepare(data, "ordinary")[1]
    rr, rw = os.pipe(); lr, lw = os.pipe()
    env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
    wide = lambda: lab.resource.setrlimit(lab.resource.RLIMIT_STACK, (1 << 30, 1 << 30))
    with lab.tempfile.TemporaryFile(dir=lab.WORK) as i, lab.tempfile.TemporaryFile(dir=lab.WORK) as e:
        i.write(offer); i.seek(0)
        at, tail, size = time.perf_counter(), b"", 0
        p = subprocess.Popen([str(program)], stdin=i, stdout=subprocess.PIPE, stderr=e, env=env, pass_fds=(rw, lw), preexec_fn=wide)
        os.close(rw); os.close(lw)
        fcntl.fcntl(p.stdout, fcntl.F_SETPIPE_SZ, 1 << 20)
        late = []
        timer = threading.Timer(limit or LIMIT, lambda: (late.append(1), p.kill())); timer.start()
        while block := os.read(p.stdout.fileno(), 1 << 20):
            size += len(block); tail = (tail + block)[-(1 << 22):]
        p.stdout.close(); _, status, use = os.wait4(p.pid, 0); timer.cancel(); p.returncode = os.waitstatus_to_exitcode(status)
        os.close(rr); os.close(lr)
        e.seek(0); err = e.read().split(b"\n")
    level = max([int(x[6:]) for x in err if x.startswith(b"level ")], default=1)
    other = [x for x in err if x and not x.startswith(b"level ")]
    if late:
        end = "clock"
    elif p.returncode or other:
        end = "exit %d %s" % (p.returncode, b" ".join(other)[:60].decode(errors="replace"))
    else:
        end = lab.ending(tail)
    return dict(level=level, whole=p.returncode == 0, ending=said(end), seconds=time.perf_counter() - at, bytes=size, rss=use.ru_maxrss)


def said(end):
    if type(end) is dict and "result" in end:
        v = end["result"]
        v = v if type(v) is str else json.dumps(v, separators=(",", ":"), ensure_ascii=False)
        return "result " + (v if len(v) <= 18 else v[:12] + ".. (%d)" % len(v))
    if type(end) is dict:
        end = end.get("cause") or end.get("reason") or end
    return "stop " + (end if type(end) is str else json.dumps(end, ensure_ascii=False, separators=(",", ":")))[:46] if end != "clock" else "the clock"


# ---- which definitions can open themselves again, read from the start

def edges(program):
    """definition -> (the callees that open a frame, whether it calls itself in last place)."""
    out = {}
    for f, d in program["definitions"].items():
        sites, last = d["sites"], set()
        todo = [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
        while todo:
            i = todo.pop(); s = sites[i]; last.add(i)
            if s[0] == "let":
                todo.append(s[2])
            elif s[0] == "case_of":
                todo += [a[-1] for a in s[3]] + [x for x in s[4:] if x]
        called = [(i, s[1]) for i, s in sites.items() if s[0] == "call"]
        out[f] = ({g for i, g in called if g != f or i not in last}, any(g == f and i in last for i, g in called))
    return out


def cycles(program):
    """The sets of definitions that reach themselves through calls that open a frame. None: the depth is a constant of the text."""
    E = edges(program)

    def reach(f):
        seen, todo = set(), [f]
        while todo:
            for g in E[todo.pop()][0] - seen:
                seen.add(g); todo.append(g)
        return seen
    R = {f: reach(f) for f in E}
    return sorted({tuple(sorted(g for g in R if g in R[f] and f in R[g])) for f in R if f in R[f]})


def longest(program):
    """The largest level the text allows, when no cycle is left."""
    E = edges(program)
    high = {}

    def go(f):
        if f not in high:
            high[f] = 1 + max(map(go, E[f][0]), default=0)
        return high[f]
    return go(program["entry"])


# ---- the programs

def module(name, path, *swap):
    """The contributor's module, with the lines that look for its old folder layout replaced."""
    m = type(sys)(name); m.__file__ = str(path)
    text = path.read_text()
    for old, new in swap:
        if text.count(old) != 1:
            raise RuntimeError(f"{path.name}: {old!r} fits {text.count(old)} times")
        text = text.replace(old, new)
    sys.modules[name] = m
    exec(compile(text, str(path), "exec"), m.__dict__)
    return m


S = module("checker", DOT / "0435/checker.py")
R = module("run", DOT / "0435/run.py")
SHELF = DOT / "0408/examples"
Z = module("cases", DOT / "0456/cases.py", ("SHELF=next((BASE/'inputs/dot-deliveries').glob('*0408*'))/'examples'", "import os;SHELF=pathlib.Path(os.environ['LOOM_DOT']).resolve()/'0408/examples'"))
Z.shelf.MAX_GRANT = 10 ** 13  # the longer inputs need more than the shelf's ten million
K = module("candidate", DOT / "0444/candidate.py", ("sys.path.insert(0,str(next((PARENT/'inputs/dot-deliveries').glob('*0435*'))))", ""))
GRANT = dict(W=10 ** 12, C=10 ** 12)
read = lambda p: json.loads(p.read_bytes())


def shelf():
    kinds = {r["name"]: r["kind"] for r in read(SHELF / "catalogue.json")}
    for name, kind in kinds.items():
        t = read(SHELF / name / "program.json")
        for x in sorted((SHELF / name).glob("input-*.json")):
            yield "0408 " + name, x.stem, Z.shelf.make_start(t, kind, read(x))[0]


def cases():
    """The 30 inputs of 0456 and 0460 and their 30 wrong twins, each by the shelf's text and by 0456's rewritten one, and 0460's prime 1009."""
    for i, name in enumerate(Z.names):
        for text, t in (("", Z.template(i)), ("-anf", read(DOT / f"0456/program-{i + 8:02d}-anf.json"))):
            for n in Z.sizes[i] + [1009] * (not i and not text):
                for wrong in (False, True) if n != 1009 else (False,):
                    yield f"0456 {i + 8:02d}-{name}{text}", f"{n}{'-wrong' * wrong}", Z.encode(t, i, Z.make(i, n, wrong))[0]


def kind(name):
    return name.rstrip("0123456789") if not name.startswith("check_sqrt2") else "check_sqrt2"


def stored():
    for folder in ("0435", "0444"):
        for p in sorted((DOT / folder / "starts").glob("*.json"), key=lambda p: (p.name.split("-")[0].rstrip("0123456789.json"), len(p.name), p.name)):
            name = p.stem.split("-")[0]
            family = kind(name) + ("-a3b" if "a3b" in p.stem else "")
            if folder == "0444":
                family = next(k for k in ("check_sqrt2", "check_phi", "sqrt2", "log2", "phi", "pi", "library", "e") if name.startswith(k))
            yield f"{folder} {family}", p.stem.replace("-a4-pair", "").replace("-a3b-pair", ""), read(p)


def packed():
    for name, b in sorted(json.loads(gzip.decompress(base64.b64decode((DOT / "0462/GENERATED.gz.b64").read_bytes()))).items(), key=lambda x: (len(x[0]), x[0])):
        name = name[:-5]
        k = "reader" if name.startswith("reader") else "power" if name.startswith("power") else kind(name.split("-")[0])
        yield f"0462 {k}" + ("-tail" if name.endswith("-tail") else ""), name, json.loads(base64.b64decode(b))


def tens():
    """The starts that 0458 made beyond the stored ones, by its rules."""
    chain = R.chain()[0]
    whole = {len(str(n)): [chain[200][0][:i + 1], n] for i, (n, _, _) in enumerate(chain[200][0])}

    def program(fill, *a):
        p = S.Program("a4-pair"); getattr(p, fill)(*a)
        return p
    out = lambda family, name, p, v: ("0458 " + family, name, dict(p.document(v, name), batch="DOT0458"))
    for d in (3, 5, 9, 17, 33):
        yield out("prime", f"prefixprime{d}", program("prime"), whole[d])
    for a, b in ((17, 17), (17, 33), (100, 200)):
        x, y = whole[a], whole[b]
        yield out("factor", "factor%d" % len(str(x[1] * y[1])), program("factor"), [x[1] * y[1], x[1], y[1], x[0], y[0]])

    def less(t, old, new):
        return tuple(less(x, old, new) for x in t) if isinstance(t, tuple) else new if type(t) is int and t == old else t
    for n in (96, 128):
        a = [[((i + 3) * (k + 7) + i * i + 2 * k) % 128 for k in range(n)] for i in range(n)]
        b = [[((k + 5) * (j + 1) + k * k + 3 * j) % 128 for j in range(n)] for k in range(n)]
        c = [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]
        p = program("matrix", n)
        p.defs = {k: (q, less(body, 256, 128)) for k, (q, body) in p.defs.items()}
        yield out("matrix", f"matrix{n}", p, [a, b, c, list(map(R.pack, b))])
    for n, bound in ((128, 128), (256, 64)):
        u = [(9 * i + 7) % bound for i in range(n)]; v = [(i * i + 3) % bound for i in range(n)]
        w = [sum(u[i] * v[k - i] for i in range(n) if 0 <= k - i < n) for k in range(2 * n - 1)]
        p = program("packs"); x, y, z = (S.G(S.V("a"), S.L(i)) for i in range(3))
        p.d("entrypoint", "a", S.All(S.C("bounded", x, S.L(n), S.L(bound)), S.C("bounded", y, S.L(n), S.L(bound)), S.C("bounded", z, S.L(2 * n - 1), S.L(2 ** 22)),
                                     S.Eq(S.C("pack", z), p.m(S.C("pack", x), S.C("pack", y)))))
        yield out("poly", f"poly{n - 1}", p, [u, v, w])
    for n in (120, 240, 480):
        yield out("color", f"color{n}", program("graph", n), R.graph(n))
    for n in (500, 1000, 2000):
        for k, r in ("check_sqrt2", 2), ("check_phi", 5):
            s = 1 << 4 * (n + 12); z = math.isqrt(r * s * s)
            yield out(k, k + "-" + str(n), K.make(k), [s, 10 ** n, z, z + 1])
    x, y = S.V("x"), S.V("acc")
    for n in (59, 60, 61, 62, 63, 64, 65):
        p = S.Program("a4-pair")
        p.d("go", "x", S.Eq(x, S.L(0), S.L(0), S.Add(S.C("go", S.Sub(x, S.L(1))), S.L(1)))); p.d("entrypoint", "x", S.C("go", x))
        yield out("nontail", f"nontail{n}", p, n)
    p = S.Program("a4-pair")
    p.d("go", "x acc", S.Eq(x, S.L(0), y, S.C("go", S.Sub(x, S.L(1)), S.Add(y, S.L(1))))); p.d("entrypoint", "x", S.C("go", x, S.L(0)))
    yield out("nontail-tail", "tail65", p, 65)


def playground():
    text = "const m=require(process.argv[1]);console.log(JSON.stringify(m.map(x=>[x.id,x.document])))"
    p = subprocess.run(["node", "-e", text, str(REPOSITORY / "playground/examples.js")], capture_output=True)
    for name, d in json.loads(p.stdout) if not p.returncode else []:
        yield "playground", name, json.loads(d) if type(d) is str else d


def repository():
    """Every start in the edition's folder and in the tables of the development checks, once."""
    found = {}

    def walk(x, name):
        if type(x) is dict and {"program", "pool", "grant", "start"} <= x.keys():
            found.setdefault(json.dumps(x, sort_keys=True), (name, x))
        for v in x.values() if type(x) is dict else x if type(x) is list else ():
            walk(v, name)
    m2 = REPOSITORY / "compiler/m2"
    for p in sorted(m2.glob("editions/E3/**/*.json")) + sorted(m2.glob("development/*.json")):
        walk(read(p), "E3" if "editions" in p.parts else p.stem)
    return list(found.values())


def leaf_count(kids):
    """0462's tree and its count, for any shape: walk(t) = 1 at a leaf, walk(left)+walk(right) at a fork."""
    p, t = S.Program("a4-pair"), S.V("t")
    p.d("walk", "t", S.Eq(S.G(t, S.L(0)), S.L(0), S.L(1), S.Add(S.C("walk", S.G(t, S.L(1))), S.C("walk", S.G(t, S.L(2))))))
    p.d("entrypoint", "x", S.C("walk", S.V("x")))
    return p.document(kids, "tree")


def balanced(n):
    return [0, [], []] if n == 1 else [1, balanced(n // 2), balanced(n - n // 2)]


def path(n):
    t = [0, [], []]
    for _ in range(n - 1):
        t = [1, [0, [], []], t]
    return t


def split(n, rng):
    return [0, [], []] if n == 1 else (lambda k: [1, split(k, rng), split(n - k, rng)])(rng.randrange(1, n))


def larger():
    """The same programs at sizes that a user would try. INFERENCE only that these sizes are realistic."""
    t3, t4 = (read(next(SHELF.glob(n + "*/program.json"))) for n in ("03", "04"))
    value = lambda t, v: Z.shelf.make_start(t, "value", dict(data=v, grant=GRANT))[0]
    for n in (100, 300, 1000):
        yield "larger sum 1..n", str(n), value(t3, n)
    for n in (100, 300, 1000):
        yield "larger sum of a tuple", str(n), value(t4, [i % 7 for i in range(n)])
    for n in (100, 300, 1000):
        yield "larger list as nested pairs", str(n), programs.pairs(n, work=10 ** 13, construction=10 ** 13)
    for n in (100, 1000):
        yield "larger tree, balanced", f"{n} leaves", leaf_count(balanced(n))
        yield "larger tree, random splits", f"{n} leaves", leaf_count(split(n, random.Random(n)))
        yield "larger tree, a path", f"{n} leaves", leaf_count(path(n))
    for i, sizes in ((0, (65537, 1000003, 2 ** 31 - 1)), (1, (20, 60)), (2, (1000, 10 ** 12, 10 ** 30)), (3, (20,)), (4, (12, 30)), (5, (20,))):
        for n in sizes:
            yield f"larger {i + 8:02d}-{Z.names[i]}", str(n) if n < 10 ** 12 else "1e%d" % (len(str(n)) - 1), Z.encode(Z.template(i), i, dict(Z.make(i, n), grant=GRANT))[0]


def job(row):
    group, family, name, d = row
    try:
        for far in SOON, FAR:
            depth(far)
            r = measured(d)
            if "stack guard" not in r["ending"]:
                break
    except (ValueError, RuntimeError, OSError) as x:
        r = dict(level=0, whole=False, ending="NOT RUN " + type(x).__name__ + " " + str(x)[:60].replace("\n", " "), seconds=0, bytes=0, rss=0)
    print(f"{r["seconds"]:6.1f} s {r["bytes"]:12} {r["rss"] >> 10:6} MiB  {family} {name}", file=sys.stderr, flush=True)
    return group, family, name, bool(cycles(d["program"])), r


def main():
    print("SOURCE below: measured by this script or read from the starts. INFERENCE is said where it stands.\n")
    print("1. Checks of the method")
    few = [("chain5", programs.chain(5), 7), ("chain100", programs.chain(100), 102), ("both50", programs.both(50), None), ("pairs30", programs.pairs(30), None)]
    few += [(f + " " + n, d, None) for f, n, d in shelf() if (f[5:7], n) in (("08", "input-1"), ("12", "input-1"), ("04", "input-2"))]
    few += [(f + " " + n, d, None) for f, n, d in tens() if n in ("prefixprime5", "nontail62", "nontail63")]
    for name, d, level in few:
        depth(SOON)
        r = measured(d)
        same = lab.compiled(d, edits=COUNT, level="-O1", stack=1 << 30)["out"] == lab.reference(d)["out"]
        depth(TODAY)
        now = lab.ending(lab.compiled(d, level="-O1", stack=1 << 30)["out"])
        guard = "stack guard" in json.dumps(now)
        good = same and guard == (r["level"] > TODAY) and level in (None, r["level"])
        print(f"   {name:32} level {r['level']:4}, stream {'equal to' if same else 'DIFFERS from'} the evaluator's; with D=64: {'stack guard' if guard else 'ends'}{'' if good else '   WRONG'}")
        if not good:
            return 1
    if "--quick" in sys.argv:
        return 0
    rows = [("examples", *x) for make in (shelf, cases, stored, packed, tens, playground) for x in make()]
    tests = repository()
    flat = [d for _, d in tests if not cycles(d["program"])]
    rows += [("tests", "tests " + f, d["start"], d) for f, d in tests if cycles(d["program"])]
    rows += [("larger", *x) for x in larger()]
    first = sorted(range(len(rows)), key=lambda i: not any(k in rows[i][2] for k in ("deep", "300", "200", "299", "1000", "matrix", "prime50", "color60")))  # the long ones, so that they overlap
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        done = dict(zip(first, pool.map(job, [rows[i] for i in first], chunksize=1)))
    got = [done[i] for i in range(len(rows))]

    print("\n2. Every run: family | start | largest level (>= if the run did not end) | ending | grows with")
    for group, family, name, again, r in got:
        print(f"{family:38} | {name:38} | {'      -' if not r['level'] else ('  ' if r['whole'] else '>=') + '%5d' % r['level']} | {r['ending']:32} | {growth(family, again)}")
    print(f"\n   Also {len(flat)} distinct starts of the repository's tests in which no definition can open itself again. Their text bounds the level: at most {max(longest(d['program']) for d in flat)}. NOT RUN.")

    # INFERENCE: how far the runs that the clock ended would have gone, by the rules of section 6 and 7. How far they came depends on the machine.
    print("\n   Runs that the clock ended, and where they would have ended (INFERENCE):")
    table = []
    for g, f, n, a, r in got:
        if r["ending"] == "the clock" and (f.split(" ", 1)[1], n) in RECKONED:
            print(f"      {f} {n}: came to {r['level']}, reckoned {RECKONED[f.split(' ', 1)[1], n]}")
            r = dict(r, level=max(r["level"], RECKONED[f.split(" ", 1)[1], n]))
        if r["level"]:
            table.append((g, f, n, a, r))
    examples = [x for x in table if x[0] == "examples"]
    plain = [x for x in examples if "nontail" not in x[1]]
    print("\n3. The smallest D that lets the given part of the runs end")
    print(f"   {'':58} runs  50%   90%   95%   99%   all   stop at 64")
    best = {}
    for x in plain:
        best[x[1]] = max(best.get(x[1], x), x, key=lambda y: y[4]["level"])
    for title, some in (("all examples", examples), ("without 0458's seven starts placed around 64", plain), (".. that can open a definition again (recursive)", [x for x in plain if x[3]]),
                        (".. by family, its deepest run", list(best.values())), (".. families that are recursive", [x for x in best.values() if x[3]]),
                        ("recursive tests of the repository", [x for x in table if x[0] == "tests"]), ("the larger inputs", [x for x in table if x[0] == "larger"])):
        levels = sorted(x[4]["level"] for x in some)
        at = lambda q: levels[math.ceil(q * len(levels)) - 1]
        cut = sum(not x[4]["whole"] for x in some)
        print(f"   {title:58} {len(levels):4} {at(.5):4} {at(.9):5} {at(.95):5} {at(.99):5} {levels[-1]:5}   {sum(x > TODAY for x in levels)}" + (f"   ({cut} did not end: reckoned, or lower bounds)" if cut else ""))
    print("\n4. The deepest ten examples")
    for g, f, n, a, r in sorted(examples, key=lambda x: -x[4]["level"])[:10]:
        print(f"   {r['level']:5}  {f} {n}")
    print("\n5. Families with a run beyond 64")
    beyond = collections.Counter(x[1] for x in table if x[4]["level"] > TODAY); of = collections.Counter(x[1] for x in table)
    for f, k in beyond.items():
        print(f"   {f:38} {k} of {of[f]}")
    print("\n6. Two rules, and what depth costs")
    of = lambda key, extra, value: [value(d) + extra == r["level"] for (g, f, n, d), (*_, r) in zip(rows, got) if f in key and r["whole"] and "-wrong" not in n]
    most = lambda d: max(x for x in d["pool"].values() if type(x) is int)
    a = of(("0435 prime", "0458 prime", "0462 prime"), 4, lambda d: most(d).bit_length())
    b = of(("larger sum 1..n",), 2, lambda d: d["pool"][d["admissions"]["input"]])
    print(f"   prime: level = bits(n)+4 in {sum(a)} of {len(a)} whole runs; sum 1..n: level = n+2 in {sum(b)} of {len(b)}")
    for name in ("prime100", "prime200", "prime300"):
        x, y = (next(r for g, f, n, a, r in got if n == name + s) for s in ("-old", "-tail"))
        print(f"   {name}: recursive, level {x['level']}: {x['bytes'] / 1e6:.0f} MB in {x['seconds']:.1f} s{'' if x['whole'] else ', not at its end'}; as a loop, level {y['level']}: {y['bytes'] / 1e6:.0f} MB in {y['seconds']:.1f} s")
    print("\n7. " + READING)
    return 0


def growth(family, again):
    if not again:
        return "nothing: constant"
    for key, text in GROWTH:
        if key in family:
            return text
    return "a cycle: see the start"


RECKONED = {("prime", "prime300-old"): 998, ("prime-a3b", "prime50"): 329, ("prime-a3b", "prime50-wrong"): 329, ("tree, a path", "1000 leaves"): 1001, ("list as nested pairs", "1000"): 1002,
            ("sum 1..n", "1000"): 1002, ("sum of a tuple", "1000"): 1002, ("factor", "factor299"): 666, ("factor", "factor299-old"): 666, ("prime", "prime200-old"): 666}
LOOP, NATURE = "; could be a loop", "; recursive by nature"
GROWTH = [  # read from the definitions' cycles, and the sizes in the table agree
    ("tests", "test of the stop itself, or small"),
    ("matrix-a3b", "log of the value, one per bit; the value is a packed list, so linear in its length" + LOOP), ("poly-a3b", "log of the value, one per bit; the value is a packed list, so linear in its length" + LOOP),
    ("color-a3b", "log of the value, one per bit (a set as a number: one per member)" + LOOP), ("prime-a3b", "log of the value, one per bit, for the power and again for each product under it" + LOOP),
    ("08-prime", "log of the value (power and products), plus two per storey of the proof tree; the power could be a loop, the tree is recursive by nature"),
    ("10-pell", "log of the value, one per bit" + LOOP), ("12-", "length of a list as nested pairs (the degree), one per item" + NATURE + " where it builds a list"),
    ("prime", "log of the value, one per bit" + LOOP), ("factor", "log of the value, one per bit" + LOOP), ("power", "log of the value, one per bit" + LOOP),
    ("path", "depth of a tree" + NATURE), ("tree", "depth of a tree" + NATURE),
    ("list as nested pairs", "length of the list" + NATURE), ("tuple", "length of the list" + LOOP), ("total-witness", "length of the list" + LOOP),
    ("sum", "the natural itself" + LOOP), ("nontail", "the natural itself" + LOOP), ("reader", "the natural itself" + LOOP)]
READING = """What grows how (SOURCE: the levels above; INFERENCE: the rules beyond the measured sizes)
   constant                 loops of self tail calls: shortest walk, planarity, code distance, matrix, poly and color of edition 4, sqrt2, phi, pi, e, log2, every -tail text of 0462
   log of the value         prime and factor: bits(n)+4. So 336 at 100 digits, 666 at 200, 998 at 300, and about 3330 at 1,000 (INFERENCE). Pell: bits(a)+5.
                            Edition 3 has no product or division, so each product adds its own bits: poly31 needs 693 there and 3 in edition 4.
                            Its prime50 did not end; the same recursions, reckoned by hand, give 329 (INFERENCE; that reckoning gave the measured 20, 31, 56 at 3, 5, 9 digits).
   linear in the natural    1+..+n by a plain recursion: n+2
   linear in a list         sum of a tuple, a list as nested pairs: length+2, so 1,002 for 1,000 items. Irreducible polynomial: degree+7.
   depth of a tree          leaf count: height+2. 1,000 leaves: 12 balanced, 24 in the random trees above, 1,001 as a path (100 leaves gave 101).
                            Shelf's prime proof tree: storeys of the tree and bits of the primes add up.
   Could be a loop with an accumulator: the power, the products and quotients by doubling, the sums over a natural or a tuple. 0462 did it for the power: level 5 at every size.
   By nature: trees, and lists as nested pairs that are built or mapped in order. A loop can do those too, but only with its own list of what is left to do."""


if __name__ == "__main__":
    sys.exit(main())
