"""Ten ordinary slips in a copy of the runtime. Who notices? usage: slips.py NUMBER one|next|whole    (whole: a tree with the slip is written to LOOM_WORK)"""
import sys, os, json, shutil, subprocess
from pathlib import Path
A, B = "m1_runtime.c", "m1_records.c"
SLIPS = [
    ("a release doesn't raise the generation", A, "    *t=(ticket){.gen=t->gen+1u};\n    live_release();", "    *t=(ticket){.gen=t->gen};\n    live_release();"),
    ("the entry's bound is one too small", A, "        f->bound=r->prefix+1;\n", "        f->bound=r->prefix;\n"),
    ("a planned stop after the commit is tested before the cut", A, "if (e.state==PAID && due(r,i,\"commit\"))", "if (due(r,i,\"commit\"))"),
    ("a read is paid from an empty balance", A, "if (!a1_at_least(r->o->work,r->spent.w+1)) {", "if (!a1_at_least(r->o->work,r->spent.w)) {"),
    ("a release forgets the block's count", A, "    live_release();\n    return drop(r,b);\n}\nbool a1_move", "    live_release();\n    (void)b; return true;\n}\nbool a1_move"),
    ("a line that isn't taken goes unnoticed", B, "        if (!ok || !sent || sent!=amount) { r->transport_stop=true; return false; }\n", "        if (!ok || !sent || sent!=amount) return false;\n"),
    ("the end forgets the memory guard", A, "    } else if (status==M1_DONE && r.stop==HOST && !r.planted_guard && !r.controlled) {", "    } else if (0) {"),
    ("the latest debit isn't kept", A, "    r->latest=e->request;\n", ""),
    ("no look at a full count of owners", A, "            if (e.box->refs==SIZE_MAX) { fail(r,\"retain overflow\"); goto cancel; }\n", ""),
    ("a return keeps the callee's ordinal", A, "    t->ordinal=f->origin.ordinal;\n", "")]
if __name__ == "__main__":
    n, how = int(sys.argv[1]), sys.argv[2]; name, unit, old, new = SLIPS[n - 1]
    here = Path(__file__).resolve().parent; env = dict(os.environ, EDITS=json.dumps([[unit, old, new]]), TAG="slip%d" % n)
    if how == "one": argv = [sys.executable, str(here / "runs.py"), "production", "16", "250", "1"]
    elif how == "next": argv = [sys.executable, str(here / "nextruns.py"), "production", "14", "3", "12"]
    else:
        tree = Path(os.environ["LOOM_WORK"]) / ("tree%d" % n)
        if not tree.exists(): shutil.copytree(os.environ["LOOM_TREE"], tree, ignore=shutil.ignore_patterns("docs", ".git", "reference"))
        f = tree / "compiler/m2/runtime" / {A: "a1_runtime.c", B: "a1_records.c"}[unit]
        t = (Path(os.environ["LOOM_TREE"]) / "compiler/m2/runtime" / f.name).read_bytes().decode(); assert t.count(old) == 1
        f.write_bytes(t.replace(old, new).encode())
        argv = [sys.executable, "-I", "-B", str(tree / "compiler/m2/editions/E3/tests/run.py"), "compiled", str(tree), "-"]
    out = subprocess.run(argv, env=env, capture_output=True, text=True); lines = (out.stdout + out.stderr).splitlines()
    if how == "whole": print(n, name, "| whole programs: exit", out.returncode, "|", " / ".join(lines[-4:])[:600])
    else:
        at = next((i for i, l in enumerate(lines) if "calls compared" in l), len(lines) - 1)
        print(n, name, "|", how, "|", lines[at][-90:], "|", " ".join(" ".join(l.split()) for l in lines[at + 1:] if not l.startswith("    (")))
