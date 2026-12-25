#!/usr/bin/env python3
"""One breach of each sentence of patches 11 and 12, planted in the runtime of a copy of the tree, and which test notices.
python3 -B limits.py TREE FOLDER-OF-both.py EVALUATOR NEW-FOLDER [NAME ...]       Linux; the tests run through on_linux2.py of claude/cloud-2026-12-24-edition-four-final"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TREE, LIN, EVAL, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], Path(sys.argv[4]).resolve()
RT, REC, EV = "compiler/m2/runtime/a1_runtime.c", "compiler/m2/runtime/a1_records.c", "compiler/m2/runtime/a4_event.h"
DEEP = "(s->op==CALL && !tail && f->level==A1_DEPTH)"
STAGE = "    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    size_t width=e->request.c;\n"
EARLY = "    block *early=allocate_block(0); no_room=!early; if (early) discard(r,early);\n"
CUT = "if (a1_transport(r,send) && e.state!=PAID && (e.state!=WORK || s->op!=CALL || !ruled(r,s->callee) || a1_unreached(r,f,i))) a1_cut(r,f,send);"
PLANTS = {
    "none": [],
    "bound before the refusal": [(RT, "        if (!a1_at_least(r->o->work,r->spent.w+1)) {\n            e.deficit.w=1; e.state=WORK;", f"        if (!{DEEP} && !a1_at_least(r->o->work,r->spent.w+1)) {{\n            e.deficit.w=1; e.state=WORK;")],
    "bound before a stop before the quote": [(RT, "    if (scheduled(r,i)) {\n        /* The visit counts.", f"    if (scheduled(r,i) && !{DEEP}) {{\n        /* The visit counts.")],
    "bound before a stop at hold": [(RT, "    bool here=!e->before && HOLDS(r,e->i);", "    bool here=!e->before && HOLDS(r,e->i) && e->cause!=stack_guard;")],
    "bound after the Commit": [(RT, "            if (deep) e.state=HOST; else\n#else", "            if (deep) e.state=AFTER; else\n#else")],
    "memory guard before a stop at hold": [(RT, "    bool here=!e->before && HOLDS(r,e->i);", "    bool here=!e->before && HOLDS(r,e->i) && !no_room;"), (RT, "static bool prepare_stop(run *r,activation *f,event *e) {", "static bool no_room;\nstatic bool prepare_stop(run *r,activation *f,event *e) {"), (EV, STAGE, EARLY + STAGE.replace("    if (STOPPED(e)) return true;\n", "    if (no_room) { e->state=HOST; return true; }\n    if (STOPPED(e)) return true;\n"))],
    "the build's stop keeps the route of add": [(REC, "e->state==HOST && r->o->stop_cause && e->cause==r->o->stop_cause", "e->state==HOST")],
    "the build's stop has a rule-selection line": [(RT, CUT, CUT.replace("(e.state!=WORK || s->op", "((e.state!=WORK && (e.state!=HOST || r->controlled)) || s->op"))],
    "the build's stop has no subject-cut": [(RT, CUT, CUT.replace("a1_transport(r,send) && ", "a1_transport(r,send) && (e.state!=HOST || r->controlled) && "))],
    "the build's stop is said to be at commit": [(REC, 'S(ok?"commit":e->before?"before-quote":"hold");', 'S(ok || (e->cause!=r->o->stop_cause && !e->before && !strcmp(e->cause,"stack guard"))?"commit":e->before?"before-quote":"hold");')],
    "memory guard at an event refused for construction": [(EV, "if (e->deficit.c) { e->state=CONSTRUCTION; return true; }\n    }", "if (e->deficit.c) { block *early=allocate_block(0); if (early) { discard(r,early); e->state=CONSTRUCTION; return true; } if (!prepare_stop(r,f,e)) return false; e->state=HOST; return true; }\n    }")],
    "another limit writes a stop": [(EV, 'if (!a4_printable(width)) return A1_LIMITED(r,e->i,RECORD,"record bytes");', "if (!a4_printable(width)) { e->state=HOST; return true; }")],
    "a stop at commit goes on": [(RT, "e.state=AFTER; e.cause=r->o->stop_cause; }", "if (s->op!=CALL) e.state=AFTER; e.cause=r->o->stop_cause; }")],
    "a refusal before a stop before the quote": [(RT, "    if (scheduled(r,i)) {\n        /* The visit counts.", "    if (scheduled(r,i) && a1_at_least(r->o->work,r->spent.w+1)) {\n        /* The visit counts.")],
}
TESTS = {"a4_ends": ["a4_ends.py"], "a4_storage": ["a4_storage.py"], "set open": ["a4_set.py", "--only", "open"], "set ruled": ["a4_set.py", "--only", "ruled"], "set meets-": ["a4_set.py", "--only", "meets-"], "set guard": ["a4_set.py", "--only", "guard"], "e4_gaps": ["e4_gaps.py"],
         "a1_analysis": ["a1_analysis.py"], "a1_rules": ["a1_rules.py"], "a1_case": ["a1_case.py"], "e3_stops": ["e3_stops.py"], "e3_gaps": ["e3_gaps.py"]}
if "TESTS" in os.environ: TESTS = {k: TESTS[k] for k in os.environ["TESTS"].split(",")}        # some of them, by comma
def one(job):
    name, test = job; at = OUT / re.sub("[^a-z]+", "-", name.lower()); folder = at / ("r-" + test.replace(" ", "-"))
    args = TESTS[test]
    p = subprocess.run([sys.executable, "-B", str(LIN / "on_linux2.py"), str(at / "tree/compiler/m2/development" / args[0]), str(folder), *args[1:]], capture_output=True, text=True,
                       env={**os.environ, "LOOM_TREE": str(at / "tree"), "LOOM_WORK": str(at / "work"), "LOOM_EVALUATOR": EVAL})
    said = (p.stdout.strip().split("\n") or [""])[-1]
    (at / ("said-" + test.replace(" ", "-") + ".txt")).write_text(p.stdout + p.stderr)
    shutil.rmtree(folder, ignore_errors=True)
    try:
        f = json.loads(said)["failed"]
        names = sorted({str(x.get("case") if isinstance(x, dict) else x[0] if isinstance(x, list) else x)[:60] for x in f}) if isinstance(f, list) else [f"{f} failed"] if f else []
    except (ValueError, KeyError, TypeError): names = [] if p.returncode == 0 else ["(no list) " + (said or (p.stderr.strip().split("\n") or [""])[-1])[:200]]
    return name, test, p.returncode, names
if __name__ == "__main__":
    wanted = sys.argv[5:] or list(PLANTS)
    for n in wanted:
        at = OUT / re.sub("[^a-z]+", "-", n.lower()); shutil.copytree(TREE / "compiler/m2", at / "tree/compiler/m2"); (at / "work").mkdir()
        for more in ("compiler", "reference", "tests", "docs"):
            for x in (TREE / more).iterdir():
                if not (at / "tree" / more / x.name).exists(): (at / "tree" / more).mkdir(exist_ok=True); os.symlink(x, at / "tree" / more / x.name)
        for file, old, new in PLANTS[n]:
            p = at / "tree" / file; s = p.read_text(encoding="utf-8")
            if s.count(old) != 1: raise SystemExit(f"{n}: {s.count(old)} times {old[:60]!r}")
            p.write_text(s.replace(old, new), encoding="utf-8")
    with ThreadPoolExecutor(3) as pool: rows = list(pool.map(one, [(n, t) for n in wanted for t in TESTS]))
    for n in wanted:
        print("##", n)
        for m, t, code, names in rows:
            if m == n and (code or names): print("  ", t, code, len(names), names[:4])
