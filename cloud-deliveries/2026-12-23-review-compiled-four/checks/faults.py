"""The reviewer's own faults, each in a copy of the compiler, against the kept compiled tests. faults.py NAME ... ; the tests' own twins are left out (--starts), since a fault can touch their text.
Of a kept test the answer is that of its exit; the baseline `none` must pass all."""
import os, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TREE = Path(os.environ["TREE"]); W = Path(os.environ["WORK"]) / "faults"
RT, MA = "compiler/m2/runtime/", "compiler/m2/machine/"
F = {
 "none": [],
 "1 no test of the estimated digit": [(RT + "a4_nat.c", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", "(void)r; (void)f; (void)third;")],
 "2 a left shift by 63 digits is quoted": [(RT + "a4_nat.c", "if (b>digits-2) return A4_CAPACITY;", "if (b>digits-1) return A4_CAPACITY;")],
 "3 the buffer of a division is one word short": [(RT + "a4_event.h", "(op==A4_MUL?y->n.count:1)", "(op==A4_MUL?y->n.count:0)")],
 "4 the buffer is not given back": [(RT + "a4_event.h", "    free(scratch);\n", "")],
 "5 the parts of a division are not given back when there is no room": [(RT + "a1_runtime.c", "static void discard_parts(run *r,event *e) {\n", "static void discard_parts(run *r,event *e) {\n    (void)r; (void)e; return;\n")],
 "6 the length limit comes before a stop at hold": [(RT + "a4_event.h", "    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    size_t width=e->request.c;\n    if (!a4_printable(width))", "    size_t width=e->request.c;\n    if (a4_printable(width)) {\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true; } else")],
 "7 what is spent counts modulo 2^32 against the grant": [(RT + "a4_event.h", "(i<2?(uint32_t)(less>>(32*i)):0)+borrow", "(i<1?(uint32_t)(less>>(32*i)):0)+borrow")],
 "8 storage doesn't count the definitions that a frame goes on to": [(MA + "calls.py", "        after.append(tuple(sorted(met)))", "        after.append((k,))")],
 "9 the depth doesn't count the drivers' frames": [(MA + "a1_bundle.py", "    total.update({g:frames[g]+total[f] for g,f in member.items()})", "    total.update({g:total[f] for g,f in member.items()})")],
 "10 a list of open calls names the last call, not the one that waits": [(RT + "a1.h", "#define A1_WAITING(f) ((f)->origin.site)", "#define A1_WAITING(f) ((f)->call)")],
 "11 no room for the buffer is told as a memory guard": [(RT + "a4_event.h", 'if (!scratch) return A1_LIMITED(r,e->i,DIGITS,"digit buffer");', "if (!scratch) { if (!prepare_stop(r,f,e)) return false; e->state=HOST; return true; }")],
 "12 a divisor is zero only if it is the standing zero": [(RT + "a4_event.h", "op==A4_DIVMOD?m1_nat_zero(&y->n)", "op==A4_DIVMOD?y==r->standing")],
 "13 the slots of a division by zero get no hold": [(RT + "a1_runtime.c", "    if (A1_FILLED(e))\n        for (size_t j=0;j<e->box->arity;++j)", "    if (A1_FILLED(e) && !(e->route==PARTED && e->u.row==A4_ZERO_DIVISOR))\n        for (size_t j=0;j<e->box->arity;++j)")],
 "14 the array of a driver has room for the narrowest call": [(MA + "arms.py", "max(len(nodes[i].args) for i, _ in ways))", "min(len(nodes[i].args) for i, _ in ways))")],
}
TESTS = dict(a4_compared=["a4_compared.py", "--starts"], a1_hand=["a1_hand.py", "--starts"], a1_deep=["a1_deep.py"], a4_ends=["a4_ends.py"], a4_set=["a4_set.py", "--set", "small"])
if os.environ.get("SECOND"):  # for the faults that the first five let pass
    TESTS = dict(a4_set_large=["a4_set.py"], a1_frames=["a1_frames.py"], a1_compared=["a1_compared.py", "--starts"], plan_runs=["plan_runs.py", "trees"], a4_compared_twins=["a4_compared.py", "--twins"], a1_hand_whole=["a1_hand.py"])
def plant(name):
    t = W / name.split(" ")[0]
    shutil.rmtree(t, ignore_errors=True); (t / "work").mkdir(parents=True)
    shutil.copytree(TREE / "compiler", t / "compiler"); (t / "reference/ocaml").mkdir(parents=True)
    for file, old, new in F[name]:
        p = t / file; b = p.read_bytes().decode(); assert b.count(old) == 1, (name, b.count(old)); p.write_bytes(b.replace(old, new).encode())
    return t
if __name__ == "__main__":
    for name in ([n for n in F if n.split(" ")[0] in sys.argv[1:]] if sys.argv[1:] != ["all"] else F):
        t = plant(name); said = []
        for test, args in TESTS.items():
            try:
                p = subprocess.run([sys.executable, str(HERE / "kept.py"), args[0], str(t / test), *args[1:]], env={**os.environ, "TREE": str(t), "WORK": str(t / "work")}, capture_output=True, text=True, timeout=150)
                (t / f"{test}.txt").write_text(p.stdout + p.stderr); said.append(f"{test} {'silent' if not p.returncode else 'NOTICES'}")
            except subprocess.TimeoutExpired: said.append(f"{test} NOTICES (no end)")
            shutil.rmtree(t / test, ignore_errors=True)
        print(name, "|", "; ".join(said), flush=True)
