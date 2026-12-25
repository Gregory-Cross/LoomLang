#!/usr/bin/env python3
"""gen.py CLONE FOLDER EVALUATOR [--texts=a,b,..] [--edits=N] [--wild=N] [--run=N] [--seed=N] : does the checker of E4-text take a C text of which its suppositions are false?

CLONE is a copy to work in: it has reference/lean/E4-text built (with .lake), and the script writes Judge.lean and its target there. FOLDER is new or was made by this script. For each kept text:
 1. EDITS: each number and each name of the text is replaced at one place, or at two or all places where it stands; entries and lines change places. `judge laid`
    (judge.lean, put behind a copy of Check.lean) says for each whether SOME program has this text: `read` gives a tree and `laid` holds.
 2. WILD: `judge wild` changes the program of the text and what a program leaves open, and prints the new tree. So come texts that no single edit reaches, also of programs
    that the language refuses: the suppositions speak of them too.
 3. Each text that is taken and differs is compiled against the runtime (gcc -O2, production form) and run on about 25 starts: its own, less work and construction, other inputs,
    ordered stops, and starts with a ground. Two comparisons:
      M  with Lean: `judge exec` says what `Starts` and `Assumed` leave possible of an exit 0: a report, or a run with this end and these payments, or none.
      E  with the evaluator, if the language admits the program: the record, line for line as JSON; it is said if only the order of members differs.
         E also shows a program that the language reports for its names (names.py): `admitted` of ../E4 doesn't see names.
    An exit that isn't 0 is no falsity. It is counted by its words. ("crash, room": the array of a driver has more than 9999 cells.)
 4. Every tenth of them, and each with a difference or a crash, also with gcc -fsanitize=address,undefined.
Texts that `laid` took before its two last clauses (word O) are run too, apart from the others: the two known holes must show themselves there.
Bounds: --edits candidates, --wild tries and --run texts of each kind for each kept text; a bound that is reached is said. One process at a time, 20 s and 2 GB each."""
import collections, copy, hashlib, json, os, random, re, resource, shutil, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.set_int_max_str_digits(0)
R, D, EV = (Path(a).resolve() for a in sys.argv[1:4])
opt = dict(a[2:].split("=", 1) for a in sys.argv[4:])
TEXTS = opt.get("texts", "sum,turns,three,count,two,ways,branch,shared,zero,entry").split(",")
SEED = int(opt.get("seed", 1))
EDITS, WILD, RUN = int(opt.get("edits", 9000)), int(opt.get("wild", 250)), int(opt.get("run", 70))
F, INC = R / "reference/lean/E4-text", R / "compiler/m2/editions/E3/tests/linux"
sys.path.insert(0, str(R / "compiler/m2/machine"))
import a1_bundle, a1_emit

def limits():
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64_000_000, 64_000_000))
def sh(args, cap=True, t=20, **kw):
    try:
        return subprocess.run([str(a) for a in args], capture_output=True, timeout=t, preexec_fn=limits if cap else None, **kw)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, b"", b"timeout")

def judge():
    """The tool, built once in the folder of the clone's copy."""
    exe = F / ".lake/build/bin/judge"
    model, tail = (F / "Text/Model.lean").read_text("utf-8"), (Path(__file__).parent / "judge.lean").read_text("utf-8")
    cut = lambda a, b: model[model.index(a):model.index(b)].replace("read text", "cached text")
    machine = cut("/-- Where a machine meets a limit", "open Classical in") + cut("/-- The lines, one after another, by computation", "theorem exec_at")
    mark = re.search(r"(?m)^-- MODEL.*$", tail)
    src = re.sub(r"(?m)^def main : ", "def toolMain : ", (F / "Check.lean").read_text("utf-8")) + tail[:mark.end()] + "\n" + machine + tail[mark.end():]
    if not exe.exists() or not (F / "Judge.lean").exists() or (F / "Judge.lean").read_text("utf-8") != src:
        (F / "Judge.lean").write_text(src, "utf-8", newline="\n")
        toml = (F / "lakefile.toml").read_text("utf-8")
        if "judge" not in toml: (F / "lakefile.toml").write_text(toml + '\n[[lean_exe]]\nname = "judge"\nroot = "Judge"\n', "utf-8", newline="\n")
        p = subprocess.run(["lake", "build", "judge"], cwd=F, capture_output=True, text=True, env=dict(os.environ, LEAN_NUM_THREADS="1"))
        assert not p.returncode, p.stdout[:3000]
    return exe

# ---- 1. the edits
NUMBERS = ["0", "+1", "-1", "*2", str(2**31), str(2**32), str(2**32 + 1), str(2**63 - 1), str(2**63), "+2^64", "0%d", "%du", "", "%d%d"]
def other(n, how):
    n = int(n)
    if how == "0%d": return "0%d" % n
    if how == "%du": return "%du" % n
    if how == "%d%d": return "%d%d" % (n, n)
    if how == "+1": return str(n + 1)
    if how == "-1": return str(n - 1)
    if how == "*2": return str(2 * n)
    if how == "+2^64": return str(n + 2**64)
    return how
def edits(t, rng):
    """(what, [(at, length, new), ..])"""
    begin = t.index("\n") + 1
    lines, at = [], 0
    for l in t.split("\n"): lines.append((at, l)); at += len(l) + 1
    number = [(m.start(), m[0]) for m in re.finditer(r"\d+", t) if m.start() >= begin]
    name = [(m.start() + 1, m[1]) for m in re.finditer(r'"([^"\n]*)"', t) if m.start() >= begin]
    some = sorted({n for _, n in name if not n.startswith(("empty", "full", "\\"))})
    odd = ["", "zz9", "a" * 400, "a b", "-", "."]
    single = []
    for p, n in number: single += [("number", [(p, len(n), other(n, h))]) for h in NUMBERS]
    for p, n in name: single += [("name", [(p, len(n), x)]) for x in odd + rng.sample(some, min(4, len(some))) + [n + ".", n + " ", n[:-1], n.upper()]]
    # adjacent entries of a line, adjacent lines
    for p, l in lines[1:]:
        for m in re.finditer(r'(\{[^{}]*\}|"[^"]*"|\w+)(,)(\{[^{}]*\}|"[^"]*"|\w+)', l): single.append(("entries exchanged", [(p + m.start(), len(m[0]), m[3] + "," + m[1])]))
    for (p, a), (q, b) in zip(lines[1:], lines[2:]):
        if a != b and b: single.append(("lines exchanged", [(p, len(a) + 1 + len(b), b + "\n" + a)]))
        single.append(("line doubled", [(p, len(a), a + "\n" + a)])); single.append(("line left out", [(p, len(a) + 1, "")]))
    pairs = []
    # one name wherever it stands as a whole, and as a part between dots
    for n in some:
        for x in odd + some:
            if x != n: pairs.append(("name everywhere", [(p, len(m), x) for p, m in name if m == n]))
        if re.fullmatch(r"\w+", n):
            for x in ["zz9", "B", "a b", "entry", "main", "d", "f", "0"]:
                spot = [(p + m.start(1), len(n), x) for p, s in name for m in re.finditer(r"(?:^|(?<=[. ]))(%s)(?=\.|$)" % re.escape(n), s)]
                pairs.append(("part of names everywhere", spot))
    # one number in two of the places where a size stands, and in all of them
    size = [(p, n) for p, n in number if re.match(r"ticket |argument_set |producer |open_subject |static const image|cell pass\[|a1_carry|static const m1_choice", t[t.rfind("\n", 0, p) + 1:p + 1] + t[p:p + 1])]
    for i, (p, n) in enumerate(size):
        for q, m in size[i + 1:]:
            if m == n: pairs += [("number at two places", [(p, len(n), other(n, h)), (q, len(n), other(n, h))]) for h in NUMBERS]
    for n in {n for _, n in number}: pairs += [("number everywhere", [(p, len(n), other(n, h)) for p, m in number if m == n]) for h in NUMBERS[:-1]]
    for w in sorted(set(re.findall(r"\b(?:group|args|arms|heads|tags|formals|definition)_\d+", t))):
        stem, k = w.rsplit("_", 1)
        for h in NUMBERS: pairs.append(("identifier everywhere", [(m.start(), len(w), stem + "_" + other(k, h)) for m in re.finditer(r"\b%s\b" % w, t)]))
    by, seen, out = collections.defaultdict(list), set(), []
    for x in single + pairs: by[x[0]].append(x)
    for v in by.values(): rng.shuffle(v)
    while len(out) < EDITS and any(by.values()):      # of each kind as many as of the others, while there are
        for what, l in [v.pop() for v in by.values() if v]:
            l = [e for e in sorted(set(l)) if t[e[0]:e[0] + e[1]] != e[2]]
            if l and tuple(l) not in seen: seen.add(tuple(l)); out.append((what, l))
    return out, any(by.values()), len(pairs) + len(single)
def patch(t, l):
    out, at = [], 0
    for p, n, x in l: out += [t[at:p], x]; at = p + n
    return "".join(out) + t[at:]

# ---- 3. the starts
def starts(doc, t, rng):
    """(name, document, observer), for the declarations that the text has"""
    pairs = lambda l: [[a, int(b)] for a, b in re.findall(r'\{"([^"]*)","(\d+)"\}', l)]
    declared = pairs(re.search(r"declared\[\]=(.*)", t)[1])
    doc = copy.deepcopy(doc)
    if [list(x) for x in (doc["declarations"].items() if type(doc["declarations"]) is dict else doc["declarations"])] != declared: doc["declarations"] = declared
    def put(d, v):
        """The label of this value in the pool of d; an entry of its own only if none holds it."""
        pool = d["pool"]
        def value(e):
            if type(e) is int: return e
            return ("tuple", *(value(pool[x]) for x in e[1])) if e[0] == "tuple" else ("case", e[1], e[2], e[3], value(pool[e[4]]))
        for l, e in pool.items():
            if value(e) == v: return l
        l = "g%d" % len(pool)
        e = v if type(v) is int else ["tuple", [put(d, x) for x in v[1:]]] if v[0] == "tuple" else ["case", v[1], v[2], v[3], put(d, v[4])]
        while l in pool: l += "x"
        pool[l] = e
        return l
    for n, l in enumerate(re.findall(r'(?m)^\{"[^"]*","[^"]*","([^"]*)",LITERAL,', t)):      # a label that the edit brought gets a value of its own
        doc["pool"].setdefault(l, 1000 + n)
    out = [("own", doc, "ordinary"), ("own, linked", doc, "linked-exact")]
    def also(name, f, observer="ordinary"):
        d = copy.deepcopy(doc); f(d); out.append((name, d, observer))
    grant = doc["grant"]
    for w, c in ((0, 9), (3, 9), (11, 9), (23, 9), (grant["W"], 0), (grant["W"], 2), (47, 5)): also("less", lambda d: d.update(grant=dict(W=w, C=c)))
    def give(v): return lambda d: d["admissions"].__setitem__(d["offered"][0], put(d, v))
    unit = ("tuple",)
    inputs = [0, 2**70 + 3, ("tuple", 1, 0, 1), ("case", "option", 2, 1, ("case", "option", 2, 1, 7))]
    own = rng.sample(declared, min(4, len(declared))) if len(declared) > 4 else declared
    for a, k in own:
        if k: inputs += [("case", a, k, 0, unit), ("case", a, k, k - 1, ("case", a, k, 0, unit))]
    for v in inputs: also("other input", give(v))
    sites = re.findall(r'(?m)^\{"([^"]*)","[^"]*",[^,]*,(\w+),0,0,\d+,\d+,"([^"]*)"', t)
    sites = [(d, o) for o, op, d in sites if op not in ("LET", "ANALYSIS", "RULES")]
    for after in ("before-quote", "hold", "commit"):
        d_, o_ = rng.choice(sites)
        for v in (1, 2): also("stop", lambda d: d["context"].update(schedule=dict(selection=[d_, o_, v], after=after, cause="c")))
    also("ground", give(("case", "no-such", 2, 0, unit))); also("ground", give(("case", "truth", 3, 2, unit)))
    if own: also("ground", give(("case", own[0][0], own[0][1] + 1, own[0][1], unit)))
    also("ground", lambda d: d.update(offered=["nobody"])); also("ground", lambda d: d["grant"].pop("W"))
    also("ground", lambda d: d.update(selection=["main", "nowhere", 1]), "linked-exact")
    also("ground", lambda d: d.update(selection=[*rng.choice(sites), 1]), "linked-exact")
    return out
def wire(d, observer, subject):
    d = {k: v for k, v in d.items() if k != "program"}
    d.update(format="M2-offer-1", subject=subject, observer=observer)
    return a1_emit.written(d)

def told(p):
    """What an exit 0 says, in the words of `judge exec`."""
    l = [json.loads(x) for x in p.stdout.splitlines()]
    if not l: return "nothing"
    if l[-1]["kind"] == "pre-entry": return "report" if len(l) == 1 else "report behind lines"
    if l[-1]["kind"] != "public-projection": return "no last line"
    y, paid = l[-1]["projection"], [x for x in l if x["kind"] == "private-event"]
    if "result" in y: end = "result " + str(y["result"])
    else:
        s = next((x["terminal"]["stop"] for x in paid if "stop" in x["terminal"]), {})
        end = ("cut {definition}|{occurrence}|{visit}|{axis}" if "axis" in s else "stop {definition}|{occurrence}|{visit}|{after}|{cause}").format(**s) if s else "no stop"
    return ";".join(["run", end, *("%s|%s|%s|%s|%s" % (x["definition"], x["occurrence"], x["visit"], *x["event_debit"]) for x in paid if "commit" in x["terminal"])])

SAN = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined"]
class Images:
    def __init__(self, d, raw):
        self.d = d; d.mkdir(parents=True, exist_ok=True)
        units = a1_bundle.bundle(raw, "production", None, 0)[0]
        for n, b in units.items(): (d / n).write_bytes(b)
        t = units["program.c"]; k = t.index(b'#include "a1.h"')
        self.head, self.text = t[:k], t[k:].decode()
        for flags, tag in ((["-O2"], "o"), (SAN, "san.o")):
            for u in d.glob("*.c"):
                if u.name != "program.c":
                    p = sh(["gcc", "-w", *flags, f"-I{INC}", f"-I{d}", "-c", u, "-o", u.with_suffix("." + tag)], cap=False, t=60); assert not p.returncode, p.stderr
    def build(self, text, san=False):
        (self.d / "program.c").write_bytes(self.head + text.encode())
        x = self.d / ("imagesan" if san else "image"); x.unlink(missing_ok=True)
        p = sh(["gcc", "-w", *(SAN if san else ["-O2"]), f"-I{INC}", f"-I{self.d}", "-o", x, self.d / "program.c", *sorted(self.d.glob("*.san.o") if san else [o for o in self.d.glob("*.o") if ".san" not in o.name])], cap=not san)
        if p.returncode: return None, next((m[0] for l in p.stderr.decode().splitlines() for m in [re.search(r"(error:|undefined|relocation truncated).*", l)] if m), "gcc")[:60]
        return x, ""
def run(x, offer, san=False):
    r, w = os.pipe()
    p = sh([x], cap=not san, input=offer, pass_fds=(w,), env={"LOOM_M1_READY": str(w), "ASAN_OPTIONS": "detect_leaks=0"})
    os.close(r); os.close(w); return p
def evaluated(d, observer):
    raw = a1_emit.written(d)
    return sh([EV, d["batch"] + "/" + d["start"], observer, "program-stdin", len(raw)], input=raw)

def words(p):
    e = [l for l in p.stderr.decode(errors="replace").splitlines() if l.strip("= ")]
    return re.sub(r"\d+", "N", e[0])[:80] if e else ""

def main():
    J = judge(); D.mkdir(parents=True, exist_ok=True); allbad = 0; total = collections.Counter()
    for name in TEXTS:
        began = time.time(); rng = random.Random(f"{name} {SEED}")
        raw = (F / "texts" / (name + ".json")).read_bytes(); doc = json.loads(raw)
        im = Images(D / name, raw); base = im.text
        assert base.encode() == (F / "texts" / (name + ".c.txt")).read_bytes(), name
        (D / name / "base").write_text(base, newline="\n")
        # 1
        cand, capped, wanted = edits(base, rng)
        (D / name / "patches").write_text("\n".join(",".join("%d %d %s" % (p, n, x.encode().hex()) for p, n, x in l) for _, l in cand) + "\n", newline="\n")
        p = sh([J, "laid", D / name / "base", D / name / "patches"], cap=False, t=600); verdicts = p.stdout.decode().split("\n")[:-1]
        assert len(verdicts) == len(cand), (len(verdicts), len(cand), p.stderr[-300:])
        kinds = collections.Counter((w, v) for (w, _), v in zip(cand, verdicts) if v[0] in "LO")
        taken = [(w, v, patch(base, l)) for (w, l), v in zip(cand, verdicts) if v[0] in "LO"]
        print(f"{name}: {len(cand)} edits{' CAPPED, of %d' % wanted if capped else ''}; not read {verdicts.count('N')}, read but laid out for no program {sum(v[0] == 'R' for v in verdicts)}, taken {sum(v[0] == 'L' for v in verdicts)}, taken only without the two clauses {verdicts.count('O')}")
        print("   taken edits by kind:", ", ".join(f"{w} {v} {n}" for (w, v), n in sorted(kinds.items())))
        # 2
        W = D / name / "wild"; shutil.rmtree(W, ignore_errors=True); W.mkdir()
        p = sh([J, "wild", D / name / "base", W, SEED, WILD], cap=False, t=600); w = p.stdout.decode().splitlines(); assert not p.returncode, p.stderr[-300:]
        print(f"   {WILD} other programs:", dict(collections.Counter(re.sub(r" \d+$", "", x) for x in w)))
        wild = [("wild", x.split()[0], (W / (x.split()[1] + ".text")).read_text()) for x in w if x[0] in "LO"]
        def some(l, n):
            """At most n, of each kind as many as the others if there are so many."""
            by = collections.defaultdict(list)
            for x in l: by[x[0]].append(x)
            for v in by.values(): rng.shuffle(v)
            out = []
            while len(out) < n and any(by.values()): out += [v.pop() for v in by.values() if v]
            return out[:n]
        go = some([x for x in taken if x[1] != "O"], RUN) + some([x for x in wild if x[1] != "O"], RUN) + some([x for x in taken + wild if x[1] == "O"], 12)
        rest = len(taken) + len(wild) - len(go)
        # 3
        count, bad, ends, unbuilt, shown = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), []
        for i, (what, v, t) in enumerate([("the kept text", "LA", base)] + go):
            if i % 20 == 0: print(f'{name} {i}', file=sys.stderr, flush=True)
            tag = "old " if v == "O" else ""
            x, why = im.build(t)
            if not x: unbuilt[tag + re.sub(r"\d+", "N", why)] += 1; continue
            count[tag + "built"] += 1
            (D / name / "text").write_text(t, newline="\n"); subject = re.search(r'image program=\{"([^"]*)"', t)[1]
            l = starts(doc, t, random.Random(i + 1000 * SEED)); files = []
            for k, (_, d, o) in enumerate(l): (D / name / f"offer{k}").write_bytes(wire(d, o, subject)); files.append(D / name / f"offer{k}")
            lean = sh([J, "exec", D / name / "text", *files], cap=False, t=120).stdout.decode().splitlines(); lean = [x.rstrip(";") for x in lean]
            if len(lean) != len(l): count["no answer of Lean in 120 s"] += 1; lean = ["?"] * len(l)
            program = sh([J, "doc", D / name / "text"], cap=False).stdout.decode() if v == "LA" else "?"
            program = None if program.startswith("?") else json.loads(program)
            def compare(image, san):
                worst = None
                for k, (kind, d, o) in enumerate(l):
                    p = run(image, files[k].read_bytes(), san); count[tag + ("sanitized runs" if san else "runs")] += 1
                    e = f"exit {p.returncode} {words(p)}" if p.returncode else "exit 0 " + told(p).split(";")[0]
                    if not san: ends[(tag + kind, e, "Lean: " + lean[k].split(";")[0][:24])] += 1
                    diff = None
                    if p.returncode == 0:
                        if lean[k] != "?" and told(p) != lean[k]: diff = "M"
                        elif not san and program and k < 13:
                            q = evaluated(dict(d, program=program["program"]), o); count["asked the evaluator"] += 1
                            if q.returncode: count["the evaluator refuses: " + re.sub(r"\d+", "N", words(q))[:60]] += 1
                            elif [json.loads(x) for x in q.stdout.splitlines()] != [json.loads(x) for x in p.stdout.splitlines()]: diff = "E"
                            elif q.stdout != p.stdout: count["records equal but for the order of members"] += 1
                            else: count["records equal to the evaluator's"] += 1
                    elif p.returncode < 0 or b"runtime error" in p.stderr or b"AddressSanitizer" in p.stderr: diff = "crash" + (", room" if max(map(int, re.findall(r"cell pass\[(\d+)\];", t)), default=0) > 9999 else "")
                    if diff:
                        bad[(tag, diff, what, kind)] += 1; worst = worst or (diff, k)
                        if len(shown) < 6 or not any(s[:3] == (tag, diff, what) for s in shown): shown.append((tag, diff, what, v, kind, told(p)[:110] if not p.returncode else e, lean[k][:110], hashlib.sha256(t.encode()).hexdigest()[:12]))
                        keep = D / name / f"bad-{tag.strip()}{diff[:5]}-{i}"
                        if not keep.exists(): keep.mkdir(); (keep / "text").write_text(t, newline="\n"); (keep / "offer").write_bytes(files[k].read_bytes())
                return worst
            worst = compare(x, False)
            if worst or i % 10 == 0:
                y, why = im.build(t, True)
                if y: count["sanitized"] += 1; compare(y, True)
        print(f"   built {dict(count)}; {rest} taken texts NOT RUN (--run)"); print("   not built:", dict(unbuilt))
        for (k, e, m), n in sorted(ends.items()): print(f"      {n:5} {k}: {e} | {m}")
        print("   DIFFERENCES:", {" ".join(k): n for k, n in bad.items()} or "none")
        for s in shown: print("     ", s)
        new = sum(n for k, n in bad.items() if not k[0] and not k[1].startswith("crash")); allbad += new
        total.update(edits=len(cand), taken=len(taken) + len(wild), built=count["built"], runs=count["runs"] + count["sanitized runs"], old_built=count["old built"], new=new, crashes=sum(n for k, n in bad.items() if not k[0] and k[1].startswith("crash")), evaluator=count["records equal to the evaluator's"])
        print(f"   {time.time() - began:.0f} s", flush=True)
    print("ALL:", dict(total)); return 1 if allbad else 0
if __name__ == "__main__": sys.exit(main())
