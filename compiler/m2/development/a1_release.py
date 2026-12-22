"""Release, the walk at S1 and close on native tuple graphs. python -B a1_release.py NEW_FOLDER [RUNTIME_FOLDER]

Hold the shared build and run slots and the memory cap. a1_release.c builds the graphs with the runtime's own
functions. The expected values are not taken from a run: they are section 5.3's table and section 8 of the A-2 spec
delta, the planted rows of A-2a, the worked start of its source map, and the cases of the review of this file's first
version (bindings in the package that brought it). A twin is the runtime with an edited text. Each edit must occur once,
and each twin must give its own values.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from c_forms import FLAGS, TOOLS, pinned

LONG = 1_000_000
KEYS = ("acquired", "released", "held", "walk", "evidence", "backstop", "final_in", "final_out", "allocated", "freed")
POOL = ("pool", "pool_released", "teardown")
OWN = ("abandoned", "missing_edges", "deepest", "tallest")  # development only


def want(row, why="", pool=(1, 0, 1), own=(0, 0, 1, 1), allocations=0):
    return dict(zip(KEYS, row), **dict(zip(POOL, pool)), **dict(zip(OWN, own)), allocations=allocations,
                status="invalid" if why else "done", why=why)


OK, BAD = "ok", "inconsistent-snapshot"
TWICE = want((11, 11, 0, 0, OK, 0, 12, 12, 3, 3), own=(0, 0, 1, 2))            # SH1
LOST = "dead block pool v0 in slot 1 of pool P, cursor 1, release"
SHORT = lambda pool, *own: want((1, 1, 0, 0, OK, 0, 1 + pool, 1 + pool, 2, 2), "record storage", pool=(pool, 0, pool), own=own, allocations=None)
STACK = want((13, 11, 2, 2, BAD, 0, 14, 12, 4, 4), "dead block formed 1 in slot 1 of formed 2, cursor 1, release", own=(2, 0, 1, 3))
UNCOUNTED = want((10, 6, 4, 4, BAD, 4, 11, 11, 3, 3), "no block in slot 1 of formed 2, cursor 1, release", own=(0, 0, 1, 2))
PATHS = want((11, 11, 0, 0, OK, 0, 12, 12, 4, 4), own=(0, 0, 1, 3))            # PP1
WORKED = want((15, 15, 0, 0, OK, 0, 16, 16, 5, 5), own=(0, 0, 1, 2))
SECOND = "dead block formed 1 in slot 1 of formed 2, cursor 1, release"
DEAD = lambda why: want((5, 3, 2, 2, BAD, 1, 6, 5, 2, 2), why, own=(1, 0, 1, 1), allocations=None)
CHAIN = lambda n: want((2 + 4 * n, 2 + 4 * n, 0, 0, OK, 0, 3 + 4 * n, 3 + 4 * n, n + 1, n + 1), own=(0, 0, 1, n))
CASES = [  # name, shape, fault, whether the last release is omitted, expected
    ("SH1", "twice", "none", "drop", TWICE),
    ("SH1w", "twice", "none", "held", want((11, 6, 5, 5, OK, 5, 12, 12, 3, 3), own=(0, 0, 1, 2))),
    ("SH1a", "twice", "increment-omitted", "drop", want((11, 10, 1, 1, BAD, 0, 12, 11, 3, 3), SECOND, own=(1, 0, 1, 2))),
    ("SH1o", "twice", "extra-child", "drop", want((11, 9, 2, 0, BAD, 0, 12, 10, 3, 1))),
    ("SH1s", "twice", "extra-root", "held", want((11, 6, 5, 5, OK, 1, 12, 8, 3, 0), own=(0, 0, 1, 0))),
    ("FR1", "twice", "retain-omitted", "held", want((10, 6, 4, 5, BAD, 4, 11, 11, 3, 3), SECOND, own=(1, 0, 1, 2))),
    ("FR1n", "twice", "retain-omitted", "drop", want((10, 10, 0, 1, BAD, 0, 11, 11, 3, 3), SECOND, own=(1, 0, 1, 2))),
    ("a slot lost before release", "twice", "hole", "drop",
        want((11, 8, 3, 0, BAD, 0, 12, 9, 3, 1), "no block in slot 1 of formed 2, cursor 1, release", own=(0, 1, 1, 1))),
    ("a slot lost before close", "twice", "hole", "held",
        want((11, 6, 5, 4, BAD, 2, 12, 9, 3, 1), "no block in slot 1 of formed 2, cursor 1, release")),
    ("an empty slot whose owner was never counted", "twice", "hole-uncounted", "held", UNCOUNTED),
    ("two suspended blocks", "stack", "none", "drop", STACK),
    ("a count lost before close", "twice", "count-lost", "drop",
        want((11, 11, 0, 0, OK, 0, 12, 11, 3, 2), "dead block pool v0 in pool, close", pool=(1, 0, 0), own=(1, 0, 1, 2))),
    ("a resource stop", "pool-short", "none", "drop", dict(SHORT(4, 0, 0, 1, 1), status="other")),
    ("a resource stop, then a fault that close meets", "pool-short", "retain-omitted", "drop", dict(SHORT(3, 1, 0, 1, 1), why=LOST)),
    ("PP1", "paths", "none", "drop", PATHS),
    ("PP1w", "paths", "none", "held", want((11, 6, 5, 5, OK, 5, 12, 12, 4, 4), own=(0, 0, 1, 3))),
    ("a pool tuple", "pool", "none", "drop", want((6, 6, 0, 0, OK, 0, 10, 10, 3, 3), pool=(4, 0, 4))),
    ("a pool tuple under a held root", "pool", "none", "held", want((6, 3, 3, 3, OK, 3, 10, 10, 3, 3), pool=(4, 0, 4))),
    ("a pool tuple that dies before close", "pool-early", "none", "drop",
        want((4, 4, 0, 0, OK, 0, 8, 7, 3, 3), "dead block pool P in pool, close", pool=(4, 2, 1), own=(1, 0, 1, 2))),
    ("a pool tuple on the suspended stack", "pool-suspended", "none", "drop",
        want((4, 4, 0, 0, OK, 0, 8, 5, 3, 3), "dead block pool v0 in slot 1 of pool P, cursor 1, release", pool=(4, 1, 0),
             own=(3, 0, 1, 2))),
    ("private and dying blocks", "fresh", "none", "drop", want((3, 3, 0, 0, OK, 0, 4, 4, 3, 3))),
    ("LC2", "deep", "none", "drop", CHAIN(LONG)),
    ("LC4", "deep", "none", "held", dict(CHAIN(LONG), released=1 + 2 * LONG, held=1 + 2 * LONG, walk=1 + 2 * LONG,
                                        backstop=1 + 2 * LONG)),
    *[("a dead block at " + use, "dead", use, "drop", DEAD("dead block formed 1 in " + why)) for use, why in (
        ("release", "t1, release"), ("move", "t1, move"), ("bind", "t1, bind"), ("local", "t1, read"),
        ("operand", "t1, read"), ("call", "t1, call"), ("jump", "t1, jump"), ("return", "t0, return"),
        ("project", "projection, project"), ("record", "t1, record"))],
    ("two dead blocks in one record", "dead", "records", "drop",
        want((9, 6, 3, 3, BAD, 1, 10, 8, 3, 3), "dead block formed 1 in t1, record", own=(2, 0, 1, 1), allocations=None)),
    ("a dead block at literal", "dead", "literal", "drop",
        want((1, 1, 0, 0, OK, 0, 2, 1, 1, 1), "dead block pool v0 in pool, read", pool=(1, 0, 0), own=(1, 0, 1, 0),
             allocations=None)),
]
# The source map's worked start: the stack, the owners of T, A, B, C and p, ordinary and pool releases, frees.
STEPS = """-|1 1 1 3 2|8|0|0
T0|0 1 1 3 2|9|0|0
T1 A0|0 0 1 3 2|10|0|0
T1 A1|0 0 1 2 2|11|0|0
T1|0 - 1 2 2|11|0|1
T2 B0|0 - 0 2 2|12|0|1
T2 B1|0 - 0 1 2|13|0|1
T2|0 - - 1 2|13|0|2
T3 C0|0 - - 0 2|14|0|2
T3 C1|0 - - 0 1|15|0|2
T3|0 - - - 1|15|0|3
-|- - - - 1|15|0|4""".splitlines()
LIVE = "static bool live(const block *b) { return b->state==LIVE && b->refs; }"
CLOSES = "    close_run(&r); /* before the status: close can meet the first fault */\n"
HIDDEN = [(CLOSES, ""), ("    *why=r.fault;\n    return status;\n", "    close_run(&r);\n    *why=r.fault;\n    return status;\n")]
KEPT = [("b=NULL;)\n    free(b);\n}", "b=NULL;)\n}")]  # a block's storage never goes back
LOOP = "        size_t i=t->refs;\n"
MARKED = "    if (b->pool || b->mark) return top;\n    b->mark=true; b->link=top;\n    return b;\n"
POP = "    while (top) {\n        block *t=top;\n        top=t->link; t->link=NULL;\n"
PUSH = "            ++n; top=meet(t->slot[i],top);\n"
ARRAY = [("static block *meet(", "static block *waiting[64]; static size_t waits=0;\nstatic block *meet("),
         (MARKED, "    if (!b->pool) waiting[waits++]=b;\n    return top;\n"),
         (POP, "    while (waits) {\n        block *t=waiting[--waits];\n")]
SCOPED = [*ARRAY, (PUSH, "            ++n; if (!i || t->slot[i]!=t->slot[i-1]) top=meet(t->slot[i],top);\n")]
DISTINCT = [(PUSH, "            if (i && t->slot[i]==t->slot[i-1]) continue;\n" + PUSH)]
DIES = "        if (!--b->refs) died(r,b);\n"
CLEAR = "    *c=(cell){0};\n    *t=(ticket){.gen=t->gen+1u};\n    live_release();\n    return drop(r,b);\n"
PASSED = (LOOP, LOOP + "        if (i==1 && t->id.formed==2 && !r->closing) t->refs=2;\n")
LATE = want((11, 10, 1, 1, BAD, 0, 12, 11, 3, 3), SECOND.replace("cursor 1", "cursor 2"), own=(1, 0, 1, 2))
HELD5 = lambda walk, blocks, tallest: want((11, 6, 5, walk, BAD if walk != 5 else OK, 5, 12, 12, blocks, blocks), own=(0, 0, 1, tallest))
TWINS = [  # name, edits, shape, fault, omitted, expected
    ("SH1b", [(LOOP, LOOP + "        if (i==1 && t->id.formed==2 && !r->closing) i=0;\n")], "twice", "none", "drop",
        want((11, 8, 3, 3, OK, 3, 12, 12, 3, 3), "no block in slot 0 of formed 2, cursor 1, release", own=(0, 0, 1, 2))),
    ("SH1c", [(LOOP, LOOP + "        if (i==1 && t->id.formed==2 && !r->closing) { ++t->refs; continue; }\n")],
        "twice", "none", "drop", want((11, 8, 3, 0, BAD, 0, 12, 9, 3, 1))),
    ("SH1d", DISTINCT, "twice", "none", "held", HELD5(3, 3, 2)),
    ("SH1d on two paths", DISTINCT, "paths", "none", "held", HELD5(5, 4, 3)),
    ("PP1m", ARRAY, "paths", "none", "held", HELD5(6, 4, 3)),
    ("PP1d", SCOPED, "paths", "none", "held", HELD5(6, 4, 3)),
    ("PP1d on two slots", SCOPED, "twice", "none", "held", HELD5(5, 3, 2)),
    ("PP1r", [(DIES, "        --b->refs; if (t->id.formed==3 && !i) b->refs=0;\n        if (!b->refs) died(r,b);\n")],
        "paths", "none", "drop", want((11, 10, 1, 1, BAD, 0, 12, 11, 4, 4),
                                      "dead block formed 1 in slot 0 of formed 2, cursor 0, release", own=(1, 0, 1, 2))),
    ("LC3, a recursive release", [("static bool release_slots(run *r) {\n", "static bool drop(run *,block *);\nstatic bool release_slots(run *r) {\n"),
        (DIES, "        if (b->refs==1) drop(r,b); else --b->refs;\n")], "twice", "none", "drop", dict(TWICE, deepest=2)),
    ("LC5, a worklist on the heap", [("    b->state=DYING;", "    static void *list=NULL; static size_t used=0;\n"
        "    list=realloc(list,++used*sizeof b);\n    b->state=DYING;")], "twice", "none", "drop", dict(TWICE, allocations=2)),
    ("the ticket retires after the loop", [(CLEAR, "    live_release();\n    if (!drop(r,b)) return false;\n"
        "    *c=(cell){0};\n    *t=(ticket){.gen=t->gen+1u};\n    return true;\n")], "twice", "increment-omitted", "drop",
        want((11, 10, 1, 2, BAD, 0, 12, 11, 3, 3), SECOND, own=(2, 0, 1, 2))),
    ("the cursor runs past a full slot", [PASSED], "twice", "increment-omitted", "drop", LATE),
    ("and the drain starts at the cursor", [PASSED, ("        t->refs=0;\n    }\n", "    }\n")], "twice", "increment-omitted", "drop",
        dict(LATE, abandoned=0)),
    ("close hides its first fault", HIDDEN, "twice", "retain-omitted", "held",
        dict(want((10, 6, 4, 5, BAD, 4, 11, 11, 3, 3), SECOND, own=(1, 0, 1, 2)), status="done")),
    ("a resource text hides the fault that close meets", HIDDEN, "pool-short", "retain-omitted", "drop",
        dict(SHORT(3, 1, 0, 1, 1), status="other")),
    ("the last fault wins", [("    if (r->fault) return false; /* the first diagnostic stays */\n", "")], "dead", "records", "drop",
        want((9, 6, 3, 3, BAD, 1, 10, 8, 3, 3), "dead block formed 2 in t5, record", own=(2, 0, 1, 1), allocations=None)),
    ("the walk is silent about an empty slot", [("{ live_inconsistent(); continue; }", "continue;")], "twice", "hole-uncounted", "held",
        dict(UNCOUNTED, evidence=OK)),
    ("the walk reads only the top of the stack", [("    for (block *t=r->dying;t;t=t->link)\n        for (size_t i=0;!t->pool",
        "    for (block *t=r->dying;t;t=NULL)\n        for (size_t i=0;!t->pool")], "stack", "none", "drop", dict(STACK, walk=1)),
    ("the live check asks for no count", [(LIVE, "static bool live(const block *b) { return b->state==LIVE; }")], "twice", "count-lost", "drop",
        want((11, 11, 0, 0, OK, 0, 12, 12, 3, 2), own=(0, 0, 1, 2))),
    ("a pool slot counted for the parent's caller", [("    if (t->pool) { if (r->closing) live_pool_close(); else live_pool_release(); }\n    else if (r->closing)",
        "    (void)t;\n    if (r->closing)")], "pool", "none", "drop",
        want((6, 6, 0, 0, "negative-balance", 0, 10, 8, 3, 3), pool=(4, 0, 2))),
    ("the walk enters pool tuples", [("    if (b->pool || b->mark) return top;\n", "    if (b->mark) return top;\n")], "pool", "none", "held",
        want((6, 3, 3, 5, BAD, 3, 10, 10, 3, 3), pool=(4, 0, 4))),
    ("the walk counts suspended pool slots", [("i=0;!t->pool && i<t->arity;++i", "i=0;i<t->arity;++i")], "pool-suspended", "none", "drop",
        want((4, 4, 0, 1, BAD, 0, 8, 5, 3, 3), "dead block pool v0 in slot 1 of pool P, cursor 1, release", pool=(4, 1, 0), own=(3, 0, 1, 2))),
    ("the retain check alone", [('        if (e.box && !live(e.box)) { fail_holder(r,e.box,"pool","read"); goto cancel; }\n', "")],
        "dead", "literal", "drop", want((1, 1, 0, 0, OK, 0, 2, 1, 1, 1), "dead block pool v0 in t5, retain", pool=(1, 0, 0),
                                        own=(1, 0, 1, 0), allocations=None)),
]
# Without the live check no use of a dead block may give the expected account.
UNCHECKED = [(LIVE, "static bool live(const block *b) { return b!=NULL; }")]
TRACED = [("        block *t=r->dying;\n" + LOOP, "        probe_step(r);\n        block *t=r->dying;\n" + LOOP)]


def run(line, **more):
    return subprocess.run(list(map(str, line)), capture_output=True, text=True, timeout=300, **more)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    parser.add_argument("runtime", type=Path, nargs="?", default=HERE.parent / "runtime")
    options = parser.parse_args()
    out, source = options.folder, options.runtime
    out.mkdir()
    began = time.perf_counter()
    if not pinned():
        raise SystemExit("the pinned compiler changed")
    gcc = TOOLS[0][0]
    text = (source / "a1_runtime.c").read_text(encoding="utf-8")
    harness = HERE / "a1_release.c"
    modes = {mode: [*FLAGS, "-DLOOM_A1=1", "-DA1_DEVELOPMENT=%d" % (mode == "development"), "-DA1_DEPTH=64"] for mode in ("production", "development")}

    def compile_one(job):
        path, target, flags = job
        made = run([gcc, *flags, "-c", path, "-o", target])
        if made.returncode:
            raise SystemExit("%s: %s" % (target, made.stderr[-2500:]))

    def build(name, mode, edits):
        folder = out / name
        folder.mkdir()
        changed = text
        for old, new in edits:
            if changed.count(old) != 1:
                raise SystemExit("%s: found %d times: %r" % (name, changed.count(old), old[:90]))
            changed = changed.replace(old, new)
        (folder / "a1_runtime.c").write_bytes(changed.encode("utf-8"))
        compile_one((harness, folder / "harness.o", [*modes[mode], "-I", folder, "-I", source]))
        made = run([gcc, folder / "harness.o", *shared[mode], "-o", folder / "harness.exe"])
        if made.returncode:
            raise SystemExit("%s: %s" % (name, made.stderr[-2500:]))
        return folder / "harness.exe"

    def judge(name, program, shape, fault, omitted, expected, production=False):
        turns = LONG if shape == "deep" else 0
        start = time.perf_counter()
        done = run([program, shape, fault, omitted, turns])
        seconds = round(time.perf_counter() - start, 2)
        lines = done.stdout.splitlines()
        got = json.loads(lines[-1]) if not done.returncode and lines else dict(failed=done.returncode, stderr=done.stderr[-300:])
        differ = {k: [v, got.get(k)] for k, v in expected.items()
                  if v is not None and not (production and k in OWN) and got.get(k) != v}
        return dict(case=name, differ=differ, seconds=seconds, observed=got, steps=[l[5:] for l in lines if l.startswith("step ")])

    shared = {}
    with ThreadPoolExecutor(6) as pool:
        jobs = []
        for mode, flags in modes.items():
            shared[mode] = [out / ("%s-%s.o" % (mode, n)) for n in ("a1_nat", "m1_nat", "a1_records", "counts")]
            files = [source / "a1_nat.c", source / "m1_nat.c", source / "a1_records.c", harness]
            jobs += [(f, t, [*flags, "-I", source] + (["-DCOUNTS"] if f == harness else [])) for f, t in zip(files, shared[mode])]
        list(pool.map(compile_one, jobs))
        plans = {"production": ("production", []), "development": ("development", []), "traced": ("development", TRACED),
                 "unchecked": ("development", UNCHECKED), "kept": ("production", KEPT), **{"twin %02d" % i: ("development", t[1]) for i, t in enumerate(TWINS)}}
        built = dict(zip(plans, pool.map(lambda n: build(n, *plans[n]), plans)))
        compiled = round(time.perf_counter() - began, 1)
        jobs = [(c[0], built["development"], *c[1:]) for c in CASES]
        # Production has no quarantine. Only graphs that read no dead block are defined there.
        jobs += [("production " + c[0], built["production"], *c[1:], True) for c in CASES if "dead block" not in c[4]["why"]]
        # The two tuples of SH1 go back to the heap at the last release. Development keeps them until close.
        jobs += [("%s SH1, blocks given back" % mode, built[build], *CASES[0][1:4], dict(TWICE, given_back=n), mode == "production")
                 for mode, build, n in (("production", "production", 2), ("development", "development", 0), ("production", "kept", 0))]
        # The long chains take the most memory, so they run one after another.
        rows = list(pool.map(lambda j: judge(*j), (j for j in jobs if j[2] != "deep"))) + [judge(*j) for j in jobs if j[2] == "deep"]
        worked = judge("the worked start", built["traced"], "worked", "none", "drop", WORKED)
        if worked["steps"] != STEPS:
            worked["differ"]["steps"] = [STEPS, worked["steps"]]
        twins = list(pool.map(lambda i: judge("twin " + TWINS[i][0], built["twin %02d" % i], *TWINS[i][2:]), range(len(TWINS))))
        blind = [judge("unchecked " + c[0], built["unchecked"], *c[1:]) for c in CASES if "dead block" in c[4]["why"]]
    failed = [r["case"] for r in [*rows, worked, *twins] if r["differ"]] + [r["case"] for r in blind if not r["differ"]]
    # A twin that gives the healthy account would show nothing.
    base = {(c[1], c[2], c[3]): c[4] for c in CASES}
    same = [t[0] for t in TWINS if t[5] == base.get((t[2], t[3], t[4])) and " on two " not in t[0]]
    report = dict(seconds=[compiled, round(time.perf_counter() - began, 1)], cases=len(rows) + 1, twins=len(twins), unchecked=len(blind), failed=failed, twins_like_healthy=same,
                  rows=[*rows, worked, *twins, *blind])
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}))
    for r in [*rows, worked, *twins]:
        if r["differ"]:
            print(r["case"], json.dumps(r["differ"])[:700], r["observed"].get("stderr", ""))
    return 1 if failed or same else 0


if __name__ == "__main__":
    sys.exit(main())
