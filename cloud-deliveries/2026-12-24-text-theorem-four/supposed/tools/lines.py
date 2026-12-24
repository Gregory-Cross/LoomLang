"""Every way through the three texts' bodies, against the meaning that the 11 sentences about C give them. usage: lines.py [COMPILER FLAGS...]"""
import sys, itertools
from base import *

def body(text):
    """The statements, read from the characters by the forms of Stmt.print; anything else stops."""
    a = text.index("activation f={.cells=frame};\n") + 29; out = []
    for l in text[a:text.index("\n}\n", a)].split("\n"):
        call = lambda s: ("project", None) if s == "a1_project(r)" else (lambda m: (("give" if m[1] == "release" and m[2] == "SIZE_MAX" else m[1]), None if m[2] == "SIZE_MAX" else int(m[2])))(re.fullmatch(r"a1_(step|release|move)\(r,&f,(\d+|SIZE_MAX)(?:,false)?\)", s))
        if m := re.fullmatch(r"if\(!(a1_.*\))\) goto stop;", l): out.append(("orStop", call(m[1])))
        elif m := re.fullmatch(r"if\(!(a1_.*\))\) return M1_INVALID;", l): out.append(("orInvalid", call(m[1])))
        elif l == "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }": out.append(("projectOrStop",))
        elif l == "return M1_DONE;": out.append(("returnDone",))
        elif l == "stop:": out.append(("label",))
        elif l == "if(r->fault) return M1_INVALID;": out.append(("ifFault",))
        elif m := re.fullmatch(r"for\(size_t i=(\d+);i-->0;\) if\(!a1_release\(r,&f,i,true\)\) return M1_INVALID;", l): out.append(("sweep", int(m[1])))
        elif l == "a1_abandon(r,&f);": out.append(("abandon",))
        elif l == "if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }": out.append(("ifShort",))
        elif l == "return a1_project(r)?M1_DONE:M1_INCOMPLETE;": out.append(("returnProject",))
        else: raise SystemExit("line: " + l)
    return out
def ways(b):
    """(answers, calls and status) of every way. State: fault, short."""
    behind = b[b.index(("label",)) + 1:]
    def call(c, fault, short):
        say = c[0] + ("" if c[1] is None else " %d" % c[1]) + ";"
        for a in "10fts": yield a, say, a == "1", fault or a == "f", short or a in "ts"
    def go(l, fault, short):
        if not l: raise SystemExit("the end of the body")
        x, l = l[0], l[1:]
        if x[0] in ("orStop", "orInvalid"):
            for a, say, ok, f, s in call(x[1], fault, short):
                for r in go(l, f, s) if ok else go(behind, f, s) if x[0] == "orStop" else [("", "-> invalid")]: yield a + r[0], say + r[1]
        elif x[0] == "projectOrStop":
            for a, say, ok, f, s in call(("project", None), fault, short):
                for r in go(l, f, s) if ok else go(behind, f, s) if s else [("", "-> invalid")]: yield a + r[0], say + r[1]
        elif x[0] == "returnDone": yield "", "-> done"
        elif x[0] == "label": yield from go(l, fault, short)
        elif x[0] == "ifFault": yield from [("", "-> invalid")] if fault else go(l, fault, short)
        elif x[0] == "sweep":
            if x[1] == 0: yield from go(l, fault, short); return
            for a, say, ok, f, s in call(("clean", x[1] - 1), fault, short):
                for r in go([("sweep", x[1] - 1)] + l, f, s) if ok else [("", "-> invalid")]: yield a + r[0], say + r[1]
        elif x[0] == "abandon":
            for r in go(l, fault, short): yield r[0], "abandon;" + r[1]
        elif x[0] == "ifShort":
            if not short: yield from go(l, fault, short); return
            for a, say, ok, f, s in call(("tidy", None), fault, short): yield a, say + ("-> incomplete" if ok else "-> invalid")
        else:
            for a, say, ok, f, s in call(("project", None), fault, short): yield a, say + ("-> done" if ok else "-> incomplete")
    yield from go(b, False, False)
if __name__ == "__main__":
    compiler, *flags = sys.argv[1:] or ["gcc"]
    b = Bench(TREE, WORK / "lines", compiler=compiler); total = 0
    for name in ("sum", "nested", "deep"):
        d = json.loads((TEXTS / (name + ".json")).read_text()); units = b.units(d); at = WORK / "lines" / (name + compiler + "".join(flags)); at.mkdir(exist_ok=True)
        text = units["program.c"].decode()
        if (TEXTS / (name + ".c.txt")).read_text() not in text: raise SystemExit("another text than the delivery's")
        if "PLANT" in os.environ: old, new = os.environ["PLANT"].split("=>"); assert old in text; text = text.replace(old, new, 1); units["program.c"] = text.encode()
        for n, x in units.items(): (at / n).write_bytes(x)
        (at / "lines.c").write_bytes(b"#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define CELLS %d\n" % int(re.search(r"cell frame\[(\d+)\]", text)[1]) + (HERE / "lines.c").read_bytes())
        done = subprocess.run([*b.flags, *flags, "program.c", "lines.c", "-o", "lines"], cwd=at, capture_output=True, text=True)
        if done.returncode: raise SystemExit(done.stderr[-1500:])
        want = list(ways(body((TEXTS / (name + ".c.txt")).read_text())))
        got = subprocess.run([str(at / "lines")], input="".join(a + "\n" for a, _ in want), capture_output=True, text=True).stdout.splitlines()
        bad = [(a, w, g) for (a, w), g in zip(want, got) if w != g]; total += len(want)
        print("%-7s %5d ways, %d different" % (name, len(want), len(bad) + abs(len(want) - len(got))), *bad[:1])
