"""Plants faults in the C runtime and in the emitter, and asks edition 4's set, in compiled programs, on Linux.

    python3 bank_c.py base                     nothing planted: every document must end as a4_set.json says. Also the lines that the set reaches (gcov)
    python3 bank_c.py drawn LANG CLASS A B K N places A..B-1 of a class of ../RULE.md's draw (LANG c or emitter), every N-th from the K-th: one row of JSON each
    python3 bank_c.py facts K N                the 106 faults of the text checker's facts.py, whose path LOOM_FACTS gives, and those of MORE below
    python3 bank_c.py table FILE...            ../results/compiled.tsv and facts-on-e4.tsv from the rows that `drawn`, `facts` and `docs` printed
    python3 bank_c.py docs FILE K N            the documents of ../docs/c_compiled.py against all rows of FILE (rows as printed by the two above); behind it `all`: those of every file there
Environment: LOOM_TREE and LOOM_EV as in lab.py. LOOM_CC: scratch (default: cc beside LOOM_EV).

The judgement is that of compiler/m2/development/a4_set.py: exit, every byte, standard error, the live account closed. A document sees a fault if one of
its four runs (production and development, both observers) has another word or other words on standard error than without the fault. `record`: the exit
or the bytes differ too, or the account does; `words` otherwise. The runtime is one shared library for each fault, the text of the program is compiled once;
for a fault of the emitter each document is printed anew and only a changed text is compiled. gcc -O0 with the set's own flags, warnings are errors."""
import hashlib, json, lzma, os, pickle, re, resource, runpy, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import draw
TREE, EV = Path(os.environ["LOOM_TREE"]), Path(os.environ["LOOM_EV"]); WORK = Path(os.environ.get("LOOM_CC", EV.parent / "cc")); WORK.mkdir(exist_ok=True)
M2 = TREE / "compiler/m2"; E4 = M2 / "editions/E4/tests"
MODES, OBS = ("production", "development"), ("ordinary", "linked-exact")
CC = ["gcc", "-std=c11", "-O0", "-fno-inline", "-fno-lto", "-fPIC", "-Wall", "-Wextra", "-Werror", "-I", str(HERE / "shim")]
RUNTIME = {p.name: p.read_text(encoding="utf-8") for p in sorted((M2 / "runtime").iterdir()) if re.match(r"(a1_|a4_|m1_|live|a1\.h).*[ch]$", p.name)}
EMITTER = {"a1_emit.py": (M2 / "machine/a1_emit.py").read_text(encoding="utf-8")}
# faults beside those of facts.py: (fact, what, file, old, new, ...)
MORE = [
 ("K5", "at the limit of depth the guard goes before a hold stop of the schedule", "a1_runtime.c", "if (here) e->cause=r->o->stop_cause;", "if (here && e->cause!=stack_guard) e->cause=r->o->stop_cause;"),
 ("K5", "at the limit of depth the guard goes before a stop before the quote", "a1_runtime.c", "    if (scheduled(r,i)) {\n        /* The visit counts.", "    if (scheduled(r,i) && !(s->op==CALL && !tail && f->level==A1_DEPTH)) {\n        /* The visit counts."),
 ("K5", "at the limit of depth the guard goes before a cut for work", "a1_runtime.c", "        if (!a1_at_least(r->o->work,r->spent.w+1)) {", "        if (!(s->op==CALL && !tail && f->level==A1_DEPTH) && !a1_at_least(r->o->work,r->spent.w+1)) {"),
 ("K20", "a stop of the schedule with the cause `stack guard` counts as the program's own", "a1_runtime.c", "!r.planted_guard && !r.controlled)", "!r.planted_guard && (!r.controlled || !strcmp(r.cause,\"stack guard\")))"),
 ("K20", "a stop of the schedule with the cause `memory guard` counts as the program's own", "a1_runtime.c", "!r.planted_guard && !r.controlled)", "!r.planted_guard && (!r.controlled || !strcmp(r.cause,\"memory guard\")))"),
 ("K19", "the route of a held sum is told by the text of the cause, not by who stopped", "a1_records.c", "e->cause==r->o->stop_cause) {", "strcmp(e->cause,\"memory guard\")) {"),
 # the same as "the calls that wait in callers are left out" of facts.py, whose place no image of edition 4 has
 ("K19", "the calls that wait in callers are left out, in the text of edition 4", "a1_records.c", "    for (;frame->caller;frame=frame->caller) frame->caller->inner", "    for (;frame->caller && primitive!=CALLS;frame=frame->caller) frame->caller->inner"),
]
MOVED = {'return fail(r,"account capacity");': 'return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");'}     # what edition 4 spells in another way in the old texts
SECONDS, ENDLESS = 5, 4      # a run without end counts as different; after ENDLESS of them the rest of the bank isn't asked
def sha(*x): return hashlib.sha256(repr(x).encode()).hexdigest()[:20]


def kept(folder, make):
    if not folder.exists():
        t = folder.with_name(f"{folder.name}.{os.getpid()}"); t.mkdir(parents=True)
        try: make(t); t.rename(folder)
        except OSError: shutil.rmtree(t)
        except BaseException: shutil.rmtree(t); raise
    return folder


def gcc(*a):
    p = subprocess.run([*CC, *map(str, a)], capture_output=True, text=True)
    if p.returncode: raise SyntaxError(next((l for l in p.stderr.splitlines() if "error:" in l), p.stderr[-300:]).split("error: ")[-1])


# ---- texts: what the emitter prints for a document, in a process of its own, so that a planted emitter can't disturb this one
PRINTER = r'''
import sys, json, pickle; sys.dont_write_bytecode=True; sys.path.insert(0, sys.argv[1]); hit=set(); one={}
def tr(fr,ev,arg):
    if not fr.f_code.co_filename.endswith("a1_emit.py"): return None
    hit.add(fr.f_lineno); return tr
if len(sys.argv)>4: sys.settrace(tr)
import a1_bundle, a1_emit
out=[]
for line in pickle.load(open(sys.argv[2],"rb")):
    r={}
    for mode in ("production","development"):
        try:
            offers={o:a1_emit.prepare(line,o)[1] for o in ("ordinary","linked-exact")}
            units,_=a1_bundle.bundle(line,mode,None,160 if mode=="development" else 0)       # as a1_offer.workshop asks for it
            units={n:one.setdefault(b,b) for n,b in units.items()}
            r[mode]=(offers,units.pop("program.c"),units)
        except ValueError as why: r[mode]=str(why)
        except Exception as why: r[mode]=f"BREAKS OFF: {type(why).__name__}: {why}"     # a4_set.py catches no other than ValueError
    out.append(r)
pickle.dump((out,hit),open(sys.argv[3],"wb"))
'''


def printed(lines, m2=M2, trace=False):
    """[{mode: (offers, text of the program, other units) or the words of the refusal}]"""
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        (Path(t) / "in").write_bytes(pickle.dumps(lines)); (Path(t) / "p.py").write_text(PRINTER)
        p = subprocess.run([sys.executable, t + "/p.py", str(m2 / "machine"), t + "/in", t + "/out", *(["trace"] if trace else [])], capture_output=True, text=True)
        if p.returncode: raise RuntimeError(p.stderr.strip().splitlines()[-1])
        out, hit = pickle.loads((Path(t) / "out").read_bytes()); return (out, hit) if trace else out


def documents():
    """[(name, line, {observer: (exit, bytes)})] of the set"""
    due = {(n, o): t for n, o, t in map(json.loads, lzma.open(E4 / "records.jsonl.xz", "rt", encoding="utf-8"))}
    ex = {tuple(r[:2]): int(r[2]) for r in (l.split("\t") for l in (E4 / "expected.tsv").read_text(encoding="utf-8").splitlines()[1:])}
    return [(n, l + b"\n", {o: (ex[n, o], due.get((n, o), "").encode()) for o in OBS}) for n, l in ((json.loads(l)["start"], l) for l in (E4 / "starts.jsonl").read_bytes().split(b"\n")[:-1])]


def units_of(text): return sha(sorted(text[2].items()))
# ---- images
def headers(units): return {n: units[n] for n in units if n.endswith(".h") and n not in ("a1_case.h", "a1_analysis.h", "a1_rules.h", "a1_order.h", "a4_event.h")}
def library(units, extra=()):
    def make(at):
        for n, b in units.items(): (at / n).write_bytes(b)
        ps = [(n, subprocess.Popen([*CC, *extra, "-I", str(at), "-c", str(c), "-o", str(at / (n + ".o"))], stderr=subprocess.PIPE, text=True)) for n, c in [*((n, at / n) for n in units if n.endswith(".c")), ("shim", HERE / "shim/shim.c")]]
        for n, p in ps:
            e = p.communicate()[1]
            if p.returncode: raise SyntaxError(next((l.split("error: ")[-1] for l in e.splitlines() if "error:" in l), e[-300:]))
        gcc("-shared", *extra, *sorted(at.glob("*.o")), "-o", at / "libloom.so")
    return kept(WORK / "libs" / sha(CC, extra, sorted(units.items())), make)


def program(text, base):
    h = headers(text[2])
    def make(at):
        for n, b in h.items(): (at / n).write_bytes(b)
        (at / "program.c").write_bytes(text[1]); gcc("-I", at, "-c", at / "program.c", "-o", at / "p.o"); gcc(at / "p.o", "-L", base, "-lloom", "-o", at / "image"); (at / "p.o").unlink()
        for n in h: (at / n).unlink()
    return kept(WORK / "programs" / sha(CC, text[1], sorted(h.items())), make) / "image"


def ask(jobs, lib, more={}):
    """[(exit, output, words, live record)] of the jobs (image, offer); shim/ask.c runs them. After ENDLESS runs without an end the rest is None"""
    tool = kept(WORK / "libs" / ("ask-" + sha((HERE / "shim/ask.c").read_bytes())), lambda at: subprocess.run(["gcc", "-O2", "-o", at / "ask", HERE / "shim/ask.c"], check=True)) / "ask"
    lines = []
    for image, offer in jobs: f = kept(WORK / "offers" / sha(offer), lambda at: (at / "o").write_bytes(offer)) / "o"; lines.append(f"{image}\t{f}\n")
    out, stuck = [], 0
    with tempfile.TemporaryFile() as given:
        given.write("".join(lines).encode()); given.seek(0)
        with subprocess.Popen([str(tool), str(SECONDS), str(lib)], stdin=given, stdout=subprocess.PIPE, env={"PATH": "/usr/bin", **more}) as p:
            for _ in lines:
                code, a, b, c = struct.unpack("4i", p.stdout.read(16)); o, e, l = p.stdout.read(a), p.stdout.read(b), p.stdout.read(c)
                try: live = json.loads(l or b"{}")
                except ValueError: live = {}
                out.append(({-1: "no end", -2: "signal"}.get(code, code), o, e.decode("utf-8", "replace"), live)); stuck += code == -1
                if stuck >= ENDLESS: p.kill(); break
    return out + [None] * (len(lines) - len(out))


def judged(due, got):
    """[kind, words]: the rules of a4_set.py"""
    code, out, err, live = got; closed = live.get("blocks_allocated") == live.get("blocks_freed") and live.get("evidence") == "ok"
    if due[0] == 2: kind = "refused" if code == 2 and not out else "DIFFERENT"
    elif code == 0 and out == due[1] and not err and closed: kind = "only reported" if json.loads(out.split(b"\n")[0])["kind"] == "pre-entry" else "match"
    elif code == 3 and due[1].startswith(out) and out.endswith(b"\n"): kind = "incomplete"
    else: kind = "DIFFERENT"
    return [kind, err.strip()]


def how(due, got):
    if got[0] == "no end": return "no end"
    if got[0] != due[0]: return f"exit {got[0]}"
    live = got[3]; closed = live.get("blocks_allocated") == live.get("blocks_freed") and live.get("evidence") == "ok"
    return "record" if got[1] != due[1] else "account" if got[0] == 0 and not closed else "words"


class Bank:
    """documents with the texts and the answers that an unplanted program gives"""
    def __init__(self, docs, store=None):
        at = WORK / f"bank-{store or sha([d[:2] for d in docs], sorted(RUNTIME.items()), EMITTER)}.pickle"
        if at.exists(): self.docs, self.texts, self.plain, self.reached = pickle.loads(at.read_bytes()); return
        self.docs = docs; self.texts, self.reached = printed([d[1] for d in docs], trace=True); self.plain = self.run(self.texts)
        at.write_bytes(pickle.dumps((self.docs, self.texts, self.plain, self.reached)))

    def run(self, texts, libs=None, only=None, more={}, modes=MODES):
        """{(name, mode): [[kind, words] twice] , [how twice]}"""
        out, libs, jobs = {}, {} if libs is None else libs, {}
        for k, (n, line, due) in enumerate(self.docs):
            for m in modes:
                if only and (k, m) not in only: continue
                t = texts[k][m]
                if isinstance(t, str): out[n, m] = [["DIFFERENT" if t.startswith("BREAKS OFF") else "refused" if due[o][0] == 2 else "no image", t] for o in OBS], [t[:10].lower() if t.startswith("BREAKS OFF") else "words" if due[o][0] == 2 else "no image" for o in OBS]; continue
                u = units_of(t)
                if u not in libs: libs[u] = library(t[2])
                jobs.setdefault(u, []).append((n, m, due, program(t, libs[u]), t[0]))
        for u, js in jobs.items():
            got = ask([(im, offers[o]) for _, _, _, im, offers in js for o in OBS], libs[u], more)
            for i, (n, m, due, *_) in enumerate(js):
                g = got[2 * i:2 * i + 2]
                if None not in g: out[n, m] = [judged(due[o], x) for o, x in zip(OBS, g)], [how(due[o], x) for o, x in zip(OBS, g)]
        return out

    def against(self, now):
        """{document: how it differs from the run without a fault}, by mode"""
        out = {m: {} for m in MODES}
        for (n, m), (kinds, hows) in now.items():
            was = self.plain[n, m][0]; d = [h if a[0] != b[0] else "words" for a, b, h in zip(kinds, was, hows) if a != b]
            if d: out[m][n] = min(d, key=["record", "account", "words"].index) if all(x in ("record", "account", "words") for x in d) else next(x for x in d if x not in ("record", "account", "words"))
        return out


def cut(texts, edits):
    """edits: (file, start, end, new) or (file, old, new), old standing there once"""
    out = dict(texts)
    for e in edits:
        t = out[e[0]]
        if len(e) == 3:
            if t.count(e[1]) != 1: raise SystemExit(f"{t.count(e[1])} times in {e[0]}: {e[1]!r}")
            a = t.index(e[1]); e = (e[0], a, a + len(e[1]), e[2])
        out[e[0]] = t[:e[1]] + e[3] + t[e[2]:]
    return out


def planted_units(files, texts):
    """the texts of the documents with the changed runtime files in place"""
    UNIT = {"a1_nat.c": "m1_admission.c", "a4_nat.c": "m1_admission.c", "a1_runtime.c": "m1_runtime.c", "a1_records.c": "m1_records.c"}
    changed, memo, out = [f for f in files if files[f] != RUNTIME[f]], {}, []
    for r in texts:
        q = {}
        for m, t in r.items():
            if isinstance(t, str): q[m] = t; continue
            k = units_of(t)
            if k not in memo:
                u = dict(t[2])
                for f in changed:
                    n = UNIT.get(f, f)
                    if f.startswith("m1_") and f in ("m1_admission.c", "m1_records.c", "m1_runtime.c") or n not in u: continue      # no image of this profile has the file
                    old, new = RUNTIME[f].encode(), files[f].encode()
                    if f == "a1.h":
                        g = b"#if A1_DEVELOPMENT"; v = b"#if " + (b"1" if m == "development" else b"0"); old, new = old.replace(g, v), new.replace(g, v)
                    if u[n].count(old) != 1: raise SystemExit("unit " + n)
                    u[n] = u[n].replace(old, new)
                memo[k] = u
            q[m] = (t[0], t[1], memo[k])
        out.append(q)
    return out


def same_image(a, b):
    """do the units say the same after the preprocessor?"""
    for u, v in {(units_of(x[m]), units_of(y[m])): (x[m], y[m]) for x, y in zip(a, b) for m in MODES if not isinstance(x[m], str)}.values():
        for n in sorted(u[2]):
            if not n.endswith(".c"): continue
            say = []
            for w in (u, v):
                with tempfile.TemporaryDirectory(dir=WORK) as t:
                    for f, x in w[2].items(): (Path(t) / f).write_bytes(x)
                    say.append(subprocess.run([*CC[:2], *CC[-2:], "-E", "-P", "-I", t, t + "/" + n], capture_output=True).stdout)
            if say[0] != say[1]: return False
    return True


def faulted(bank, lang, edits, r, both=False):
    """asks the bank about one fault and writes what it says into the row r"""
    if lang == "emitter":
        m2 = Path(tempfile.mkdtemp(dir=WORK)) / "m2"; shutil.copytree(M2 / "machine", m2 / "machine")
        for x in M2.iterdir():
            if x.name != "machine": (m2 / x.name).symlink_to(x)
        try:
            (m2 / "machine/a1_emit.py").write_text(cut(EMITTER, edits)["a1_emit.py"], encoding="utf-8")
            try: compile((m2 / "machine/a1_emit.py").read_text(encoding="utf-8"), "a1_emit.py", "exec")
            except SyntaxError as e: r["out"] = f"doesn't compile: {e.msg}"; return r
            try: texts = printed([d[1] for d in bank.docs], m2)
            except RuntimeError as e: r["out"] = f"the emitter breaks off: {e}"; r["seen"] = len(bank.docs); return r
        finally: shutil.rmtree(m2.parent)
        only = {(k, m) for k, (a, b) in enumerate(zip(bank.texts, texts)) for m in MODES if a[m] != b[m]}; r["other_texts"] = len({k for k, _ in only})
        libs = {}
    else:
        own = [e for e in edits if e[0] == "program.c"]; only, libs = None, {}      # an edit of the printed text: every place where old stands
        texts = planted_units(cut(RUNTIME, [e for e in edits if e[0] != "program.c"]), bank.texts)
        for _, old, new in own: texts = [{m: t if isinstance(t, str) else (t[0], t[1].replace(old.encode(), new.encode()), t[2]) for m, t in q.items()} for q in texts]
        if not own and same_image(bank.texts, texts): r["out"] = "not in an image of this profile"; return r
    try:
        seen = bank.against(bank.run(texts, libs, only, modes=MODES[:1])); r["asked"] = "production"
        if not seen["production"] or both: seen["development"] = bank.against(bank.run(texts, libs, only, modes=MODES[1:]))["development"]; r["asked"] = "both"
    except SyntaxError as e:
        if lang != "emitter": r["out"] = f"doesn't compile: {e}"; return r
        r["out"] = f"a printed program doesn't compile: {e}"; r["seen"] = r["other_texts"]; return r
    finally:
        if lang != "emitter":
            for l in libs.values():
                if l not in {library(t[m][2]) for t in bank.texts[:1] for m in MODES if not isinstance(t[m], str)}: shutil.rmtree(l, ignore_errors=True)
    names = [d[0] for d in bank.docs if any(d[0] in seen[m] for m in MODES)]
    r.update(out="ran", seen=len(names), production=len(seen["production"]), development=len(seen["development"]), first=[[n, *(seen[m].get(n, "") for m in MODES)] for n in names[:6]])
    return r


def drawn(lang):
    """rows of the draw, class by class"""
    return draw.draw(RUNTIME if lang == "c" else EMITTER, lang)


def facts():
    """rows with id, fact, what and edits of the form (file, old, new)"""
    t = Path(os.environ["LOOM_FACTS"]).read_text(encoding="utf-8"); ns = {}; exec(t[t.index("RT, REC, NAT"):t.index("# READ, NOT RUN")], ns); out = []
    name = {"m1_runtime.c": "a1_runtime.c", "m1_records.c": "a1_records.c", "m1_admission.c": "a1_nat.c"}
    for i, (fact, what, *e) in enumerate(ns["FAULTS"] + MORE):
        edits = []
        for f, old, new in zip(e[::3], e[1::3], e[2::3]):
            f = name.get(f, f)
            for a, b in MOVED.items():
                if f != "program.c" and old not in RUNTIME[f]: old, new = old.replace(a, b), new.replace(a, b)
            edits.append((f, old, new))
        out.append({"id": f"fact-{i}", "fact": fact, "what": what, "edits": edits})
    return out


# ---- the list: who is passed over, and why the taken ones that the set doesn't see are unseen
E1, TOOL, WORDS = "edition 1's route: no document of a4-pair comes there", "for the launcher, the controls and planted rows: prints nothing for a document", "words of a refusal on standard error"
PASS = {"c-bound-5": "a constant of the runtime of milestone 1, which no unit of an a4-pair image uses", "c-case-7": "the branch for records without `cause` and `locus`, which editions 1 and 2 have. In 3 and 4 LOCATED is `true`, so nothing comes there"}
E1_ONLY = "read resolve check_source price lower verify_order form print_check printed_rows identifier check_names encode".split()
PATH = "require digest decode unique edition written nesting start canonical outside prepare uses_calls emit".split()
DATA = "ROOT E2_PROFILES E3_PROFILES E4_PROFILES E2_MEMBERS E3_MEMBERS SELECTOR MODES DEPTH".split()       # tables of the module that the route of a4-pair reads


def passed(r):
    """why a row of the emitter is passed over, or None"""
    import ast
    line, where, name = r["line"], "", ""
    for s in ast.walk(ast.parse(EMITTER["a1_emit.py"])):
        if isinstance(s, ast.FunctionDef) and s.lineno <= line <= s.end_lineno: where = s.name if not where or s.name in PATH else where
    for s in ast.parse(EMITTER["a1_emit.py"]).body:
        if s.lineno <= line <= s.end_lineno and isinstance(s, ast.Assign): name = getattr(s.targets[0], "id", "HOOKS")
    text = EMITTER["a1_emit.py"].splitlines()[line - 1]
    if not where: return None if name in DATA or not name and "import" in text else E1 if name in ("PROFILES", "OUTSIDE") else TOOL
    if where in E1_ONLY or where == "prepare" and line >= 162 or where == "emit" and line > 362 or where == "start" and (line == 128 or "E2 declarations" in text): return E1
    if where == "emit" and line in (351, 352, 353, 354, 356, 357): return TOOL
    if where not in PATH: return TOOL
    return WORDS if re.fullmatch(r'\+"[^"]*[a-z]{3}[^"]*" *', r["old"]) else None


WHY = {      # why the set doesn't see a taken fault. equivalent: no record and no live account of any document shows it
 "c-order-0": "equivalent: writes a character below U+0020, and no string of a document has one (E4-a, Text): the reader of the emitter and that of the image both refuse it",
 "c-order-14": "equivalent: strcmp(a,b) and strcmp(b,a) are 0 together, and only that is asked",
 "c-order-19": "equivalent: strcmp(a,b) and strcmp(b,a) are 0 together, and only that is asked",
 "c-field-7": "equivalent: the loop goes over blocks that a broken-off release left on the stack. release_slots empties the stack at each release unless it meets a fault of the runtime, so at the end it is empty in a sound run",
 "c-name-6": "equivalent: a second test of the image, for an operand that is node 0. The emitter prints 1 or more, and valid() asks for position and parent of that node besides",
 "c-price-8": "limit: the image writes a line of more than 4,000,000 bytes instead of naming the limit. No run that meets a limit is a match, so no document of a set asks for it",
 "c-case-11": "equivalent: guards the number of a handle that the launcher hands over in the environment. No part of a document goes there",
 "emitter-order-17": "equivalent: the order in which a set of names is written",
 "emitter-bound-70": "storage: only a document of just 8,000,000 bytes shows it (E4-a, Text), and starts.jsonl would grow by as much",
 "emitter-name-6": "gap: a document whose declarations are an object is refused, though the page allows it",
 "emitter-price-37": "equivalent: the key in the build's own notes. Neither the offer nor the image has it",
 "emitter-case-19": "gap in the words alone: the schedule isn't looked at, and the image refuses such a document itself, with exit 2 and words of its own",
 "emitter-case-38": "gap in the words alone: the count of offered handles isn't looked at, and the image refuses such a document itself, with exit 2 and words of its own",
}


NEVER = {     # faults of `facts` that no document of the set can show
 "fact-35": "depth: with this fault a run that opens a 65th activation becomes right, and without it the program's own stop is never a match. development/a1_deep.py shows it",
 "fact-40": "equivalent: a place is read at the call alone, and by then its own argument's payment has written it",
 "fact-63": "equivalent: no cell outlives its ticket in a sound run, so no old number is ever compared",
 "fact-81": "equivalent: after the move of the result nothing reads the entry's cells",
 "fact-89": "account: the end of the run gives the value back, so blocks and bytes are right. The live record's held_before_close isn't 0 (259 documents of the set), but a4_set.py doesn't ask for it",
 "fact-90": "account: the end of the run gives the value back, so blocks and bytes are right. The live record's held_before_close isn't 0 (21 documents of the set), but a4_set.py doesn't ask for it",
 "fact-92": "equivalent: after a stop no set is looked up",
 "fact-94": "no image of a4-pair has this text. fact-112 is the same fault in the text that it has",
 "fact-104": "equivalent as long as nothing is wrong: the printer steps over 17 bytes, and reads what follows only in a fault. The checker of the text refuses it",
 "fact-105": "equivalent as long as nothing is wrong: the text is read only in a fault",
}


def table(files):
    rows, shown = {}, {}; one = lambda x: str(x).replace("\t", " ").replace("\n", " / ")
    head = lambda r: "; ".join(f"{x[0]} ({x[1] or x[2]})" for x in r.get("first", [])[:4]) or (re.sub(r" from .*|: '/.*", "", r["out"]) if r.get("seen") else "")
    for f in files:
        for l in Path(f).read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if "set" in r: shown[r["id"]] = "; ".join(x[0] for x in r.get("first", []))
            elif "id" in r: rows[r["id"]] = r
    out, missing, full = ["\t".join("number id class place old new decision reason seen_by first cause documents_that_show_it".split())], [], 0
    for lang, quota in (("c", 7), ("emitter", 3)):
        for c, rs in drawn(lang).items():
            taken = 0
            for i, d in enumerate(rs):
                if taken == quota: break
                k = f"{lang}-{c}-{i}"; r = rows.get(k); why = PASS.get(k) or (passed(d) if lang == "emitter" else None)
                if not why and not r: missing.append(k); break
                if not why and r["out"].startswith("doesn't compile"): why = r["out"]
                if not why and r["out"].startswith("not in an image"): why = "another profile: no unit of an a4-pair image has this text"
                if why: cells = ["", k, c, f"{d['file']}:{d['line']}", d["old"], d["new"], "passed over", why, "", "", "", ""]
                else:
                    taken += 1; full += 1; n = r.get("seen", 0); more = "at least " if any("no end" in x for x in r.get("first", [])) else ""
                    cells = [str(full), k, c, f"{d['file']}:{d['line']}", d["old"], d["new"], "taken", "", f"{more}{n} of 552 ({r.get('asked', 'texts')})" if n else "no document (production and development)", head(r), "" if n else WHY.get(k, "OPEN"), "" if n else shown.get(k, "")]
                out.append("\t".join(map(one, cells)))
    (HERE.parent / "results/compiled.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(full, "taken; to ask next:", missing); out = ["id\tfact\tplanted\tseen_by\tfirst\twhy_not\tdocuments_that_show_it"]
    for r in sorted((r for k, r in rows.items() if k.startswith("fact-")), key=lambda r: int(r["id"][5:])):
        n = r.get("seen", 0); why = "" if n else r["out"] if r["out"] != "ran" else NEVER.get(r["id"], "gap" if shown.get(r["id"]) else "OPEN")
        out.append("\t".join(map(one, (r["id"], r["fact"], r["what"], f"{n} of 552 ({r.get('asked', '')})" if n else "no document (production and development)", head(r), why, "" if n else shown.get(r["id"], "")))))
    (HERE.parent / "results/facts-on-e4.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")


def the_set(): return Bank(documents(), "set")


def gcov(bank):
    """{file: {line: how often the set comes there}}"""
    at = WORK / "gcov"; shutil.rmtree(at, ignore_errors=True); at.mkdir(); count = {}
    texts = bank.texts; libs = {}
    for r in texts:
        for m in MODES:
            if not isinstance(r[m], str): u = units_of(r[m]); libs.setdefault(u, library(r[m][2], ("--coverage",)))
    bank.run(texts, libs, more={"GCOV_PREFIX": str(at)})      # the folder had another name when gcc compiled in it
    for q in list(at.rglob("*.gcda")): lib = next(l for l in libs.values() if l.name in str(q)); shutil.copy(lib / (q.stem + ".gcno"), q.parent)
    for u, lib in ((l.name, l) for l in libs.values()):
        for n in ("m1_nat", "m1_admission", "m1_runtime", "m1_records", "live"):
            p = subprocess.run(["gcov", "-t", "-j", *map(str, [q for q in at.rglob(f"{n}.c.gcda") if u in str(q)])], cwd=at, capture_output=True, text=True)
            for f in json.loads(p.stdout)["files"]:
                name = Path(f["file"]).name; c = count.setdefault(name, {})
                for l in f["lines"]: c[l["line_number"]] = c.get(l["line_number"], 0) + l["count"]
    pre = next(r["production"][2] for r in texts if not isinstance(r["production"], str))
    out = {}
    for f in RUNTIME:                         # places in a unit become places in the file
        n = {"a1_nat.c": "m1_admission.c", "a4_nat.c": "m1_admission.c", "a1_runtime.c": "m1_runtime.c", "a1_records.c": "m1_records.c"}.get(f, f)
        if f in ("m1_admission.c", "m1_records.c", "m1_runtime.c") or n not in count or RUNTIME[f].encode() not in pre[n] and f != "a1.h": continue
        off = pre[n][:pre[n].find(RUNTIME[f].encode())].count(b"\n") if f != "a1.h" else 0; last = off + RUNTIME[f].count("\n")
        out[f] = {l - off: c for l, c in count[n].items() if off < l <= last}
    return out


def main():
    asked = sys.argv[1]
    if asked == "table": return table(sys.argv[2:])
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0)); resource.setrlimit(resource.RLIMIT_FSIZE, (256 << 20,) * 2)
    bank = the_set(); say = lambda r: print(json.dumps(r, ensure_ascii=False), flush=True)
    if asked == "base":
        known = json.loads((M2 / "development/a4_set.json").read_text(encoding="utf-8")); wrong = []
        for n, *_ in bank.docs:
            seen = [x for m in MODES for x in bank.plain[n, m][0]]; got = [list(x) for x in dict.fromkeys(map(tuple, seen))] if any(k != "match" for k, _ in seen) else None
            if got != known.get(n): wrong.append((n, got, known.get(n)))
        print(len(bank.docs), "documents, other than a4_set.json says:", wrong)
        (WORK / "reached.json").write_text(json.dumps({**gcov(bank), "a1_emit.py": {l: 1 for l in bank.reached}})); return 1 if wrong else 0
    if asked == "drawn":
        lang, c = sys.argv[2:4]; a, z, k, n = map(int, sys.argv[4:8])
        for i, r in list(enumerate(drawn(lang)[c]))[a:z][k::n]: say(faulted(bank, lang, [(r["file"], r["start"], r["end"], r["new"])], {"id": f"{lang}-{c}-{i}", "lang": lang, "n": i, **r}))
    if asked == "facts":
        k, n = map(int, sys.argv[2:4])
        for r in facts()[k::n]: say(faulted(bank, "c", r["edits"], dict(r)))
    if asked == "docs":
        import build
        k, n = map(int, sys.argv[3:5]); p = HERE.parent / "docs/c_compiled.py"
        if sys.argv[5:] == ["all"]: build.load()
        else: build.DOCS.clear(); exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), {**vars(build), "__name__": "documents"})
        made = build.make(EV / "evaluator"); b = Bank([(r[0], r[3], {o: (r[4][o][0], r[4][o][1].encode()) for o in OBS}) for r in made])
        if k == 0:
            for name, *_ in b.docs: say({"document": name, "without a fault": [x for m in MODES for x in b.plain[name, m][0]]})
        for r in [json.loads(l) for l in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()][k::n]:
            q = faulted(b, r.get("lang", "c"), r["edits"] if "edits" in r else [(r["file"], r["start"], r["end"], r["new"])], {"id": r["id"], "set": r.get("seen")}); say(q)


if __name__ == "__main__": sys.exit(main())
