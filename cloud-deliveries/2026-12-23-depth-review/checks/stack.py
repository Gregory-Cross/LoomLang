"""What stands on the stack beside the counted frames?      python3 stack.py [windows]
1. From the compiler's own call graph (-fcallgraph-info=su): the largest sum of frames of runtime functions above a generated function, for each helper
   that generated code calls, and between `main` and `root`. The C library's functions are leaves here and are named. A cycle would be an endless stack: refused.
2. Linux only: measured. The callee of a1_root paints the free stack before the run; afterwards the lowest changed byte tells what was used. A run at the
   computed limit, for a stop in both modes and both observers, minus the frames B."""
import collections, json, re, sys, tempfile
from pathlib import Path
import made, rig


def graph(u, tool):
    size, edges, own = {}, collections.defaultdict(set), {}
    with tempfile.TemporaryDirectory(dir=rig.WORK) as t:
        t = Path(t)
        for n, b in u.items():
            (t / n).write_bytes(b)
        for n in u:
            if n.endswith(".c"):
                rig.do([*tool, "-I", t, "-fcallgraph-info=su", "-c", n, "-o", n + ".o"], cwd=t)
        for ci in t.glob("*.ci"):
            text = ci.read_text()
            for title, label in re.findall(r'node: \{ title: "([^"]*)" label: "([^"]*)"', text):
                m = re.search(r"\\n(\d+) bytes \((\w+)", label)
                if m:
                    # "dynamic,bounded": the arguments beyond the sixth are pushed, and the size has them
                    assert m[2] == "static" or "(dynamic,bounded)" in label and not generated(title), label
                    size[title] = int(m[1])
                    own.setdefault(title.rsplit(":", 1)[-1], title)
            for a, b in re.findall(r'edge: \{ sourcename: "([^"]*)" targetname: "([^"]*)"', text):
                edges[a].add(b)
    return size, {a: {b if b in size else own.get(b.rsplit(":", 1)[-1], b) for b in bs} for a, bs in edges.items()}


def highest(f, size, edges, stop=lambda g: False):
    memo, on = {}, []

    def go(g):
        if g not in size:
            return 0, [g + "*"]
        if g in on:
            raise SystemExit("recursion: %s" % on[on.index(g):])
        if g not in memo:
            on.append(g)
            best = max((go(h) for h in edges.get(g, ()) if not stop(h)), key=lambda x: x[0], default=(0, []))
            on.pop()
            memo[g] = size[g] + best[0], [g.rsplit(":", 1)[-1]] + best[1]
        return memo[g]
    return go(f), memo


generated = lambda g: re.search(r"(^|:)(root|definition_\d+)$", g) is not None


def static(name, tool):
    data = rig.raw(made.start(made.FAMILIES[name], 6)[0])
    for mode in rig.MODES:
        u, meta = rig.whole(data, mode, tool)
        size, edges = graph(u, tool)
        called = {h for g in size if generated(g) for h in edges.get(g, ()) if not generated(h)}
        rows = sorted((highest(h, size, edges)[0] for h in called), reverse=True)
        (above, way), _ = highest("main", size, edges, generated)
        reached = set()
        for h in called:
            reached |= {x[:-1] for g in highest(h, size, edges)[1] for x in [y + "*" for y in edges.get(g, ()) if y not in size]}
        down = 0
        for f in ("main", "m1_program_run", "a1_root"):
            down += next(v for k, v in size.items() if k.rsplit(":", 1)[-1] == f)
        print("%s, %s: under root %d bytes (main, m1_program_run, a1_root); fill %d; D %d, B %d" % (name, mode, down, meta["S_fill"], meta["stack"]["D"], meta["B"]))
        for total, path in rows[:3]:
            print("   %5d  %s" % (total, " > ".join(path)))
        print("   the clean-up: %5d  %s" % next(((t, " > ".join(p)) for t, p in rows if p[0] == "a1_release")))
        print("   functions from outside at the greatest depth:", ", ".join(sorted(reached)))


PAINT = """#pragma GCC diagnostic ignored "-Wuninitialized"
#pragma GCC diagnostic ignored "-Wmaybe-uninitialized"
#define ROOM 1900000
static __attribute__((noinline)) void paint(void) { volatile unsigned char p[ROOM]; for(size_t i=0;i<sizeof p;++i) p[i]=0x5c; }
static __attribute__((noinline)) size_t used(void) { volatile unsigned char p[ROOM]; size_t i=0; while(i<sizeof p && p[i]==0x5c) ++i; return sizeof p-i; }
m1_status a1_root(run *r) { paint(); m1_status s=root(r); fprintf(stderr,"USED %zu\\n",used()); return s; }"""
ROOT = "m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }"


def measured(name):
    for mode in rig.MODES:
        u, meta = rig.whole(rig.raw(made.start(made.FAMILIES[name], 6)[0]), mode)
        exe = rig.link(rig.edited(u, [("program.c", ROOT, PAINT)]))
        D = meta["stack"]["D"]
        for observer in rig.OBSERVERS:
            code, out, err, live = rig.run(exe, rig.raw(made.start(made.FAMILIES[name], D + 5)[0]), observer, timeout=200)
            got = int(re.search(r"USED (\d+)", err)[1])
            print("%-10s %-11s %-12s D %4d B %7d used %7d, so %5d above the last frame; stopped at the limit: %s" % (
                name, mode, observer, D, meta["B"], got, got - meta["B"], b'"stop":{"cause":"stack guard"}' in out[-400:]), flush=True)
        exe.unlink()


if __name__ == "__main__":
    if "measured" in sys.argv:
        for n in sys.argv[2:]:
            measured(n)
    else:
        for n in ("params-1", "rules-4", "subject-5"):
            static(n, rig.WIN if "windows" in sys.argv else rig.GCC)
