"""faults.py TREE OUT: ordinary faults of my own in the new lines, each in a copy, before the new test's starts and the older kept tests."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S = Path(os.environ["S"]); T, OUT = Path(sys.argv[1]), Path(sys.argv[2]); RT = "compiler/m2/runtime/"
FAULTS = [
 ("each argument of the line has the first one's payment and origin", "a1_rules.h", "supplied(l,r,caller,r->im->tickets+f->cells[j].index,j+1)", "supplied(l,r,caller,r->im->tickets+f->cells[s && k==s->alternative?0:j].index,j+1)"),
 ("one argument too few is kept", "a1_rules.h", "r->failed_arguments=n; ", "r->failed_arguments=n>1?n-1:n; "),
 ("every rejected head costs one work", "a1_rules.h", "        if (!a1_matched(r,f,i,s->alternative)) return -1;\n        for", "        r->spent.w+=k;\n        if (!a1_matched(r,f,i,s->alternative)) return -1;\n        for"),
 ("the search is paid twice, after its line", "a1_rules.h", "r->stop=FAILED_CALL; r->open=0;", "r->stop=FAILED_CALL; ++r->spent.w; r->open=0;"),
 ("open subjects stay open", "a1_rules.h", "r->stop=FAILED_CALL; r->open=0;", "r->stop=FAILED_CALL;"),
 ("only the last head is asked for cover", "a1.h", "for (size_t k=0;k<rules->alternative;++k) {\n        size_t j=0;", "for (size_t k=rules->alternative-1;k<rules->alternative;++k) {\n        size_t j=0;"),
 ("only the first head is asked for cover", "a1.h", "for (size_t k=0;k<rules->alternative;++k) {\n        size_t j=0;", "for (size_t k=0;k<1;++k) {\n        size_t j=0;"),
 ("room is counted in heads, not in parameters", "a1_rules.h", "s->choice>most) most=s->choice;", "s->alternative>most) most=s->alternative;"),
 ("arguments are numbered from 0 in the projection", "a1_records.c", "walk_value(l,&one,r,c->box,j+1,accesses)", "walk_value(l,&one,r,c->box,j,accesses)"),
 ("the failing definition is that of the frame's first call", "a1_rules.h", "r->failed_definition=s->definition;", "r->failed_definition=im->nodes[f->call].callee?im->nodes[f->call].callee:s->definition;"),
 ("what is left is shown, not what was left at the selected event", "a1_records.c", "available(l,r,r->sampled?r->sample_spent:r->spent)", "available(l,r,r->sampled && r->stop!=FAILED_CALL?r->sample_spent:r->spent)"),
 ("nothing is given back at the end", "a1_runtime.c", "if (r.failed_arguments && !r.fault) {", "if (r.failed_arguments && r.fault) {"),
]
TESTS = [("new: a1_unmatched", "a1_unmatched", "--starts"), ("a4_set, its unmatched", "a4_set", "--only", "unmatched"), ("a1_rules", "a1_rules", "--starts"), ("e3_offer", "e3_offer")]


def run(a, **e): return subprocess.run(list(map(str, a)), capture_output=True, text=True, env=dict(os.environ, **e))


def one(job):
    n, (title, file, old, new) = job; C = OUT / f"f{n}"; C.mkdir(parents=True)
    subprocess.run(f"cp -r {T}/compiler {T}/reference {T}/examples {C}/", shell=True, check=True)
    p = C / RT / file; t = p.read_text(encoding="utf-8"); assert t.count(old) == 1, (title, t.count(old)); p.write_text(t.replace(old, new), encoding="utf-8")
    seen = {}
    for name, test, *more in TESTS:
        w = C / ("w-" + test); w.mkdir(); r = run(["python3", "-B", S / "linux/on_linux2.py", C / f"compiler/m2/development/{test}.py", C / ("o-" + test), *more], LOOM_TREE=str(C), LOOM_WORK=str(w))
        seen[name] = "SEES" if r.returncode else "passes"
        if r.returncode and "failed" not in r.stdout + r.stderr: seen[name] += " " + (r.stdout + r.stderr)[-200:]
    w = C / "w-my"; w.mkdir(); r = run(["python3", "-B", S / "my/run.py", 0, 24], LOOM_TREE=str(C), LOOM_WORK=str(w))
    try: seen["24 drawn"] = "%d runs differ" % json.loads(r.stdout)["differ"]
    except ValueError: seen["24 drawn"] = "broke: " + r.stderr[-200:]
    shutil.rmtree(C); print(json.dumps([title, seen]), flush=True)


with ThreadPoolExecutor(2) as pool: list(pool.map(one, enumerate(FAULTS)))
