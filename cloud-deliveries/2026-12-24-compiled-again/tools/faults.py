"""Does the comparison see a fault? python3 -B faults.py TREE EVALUATOR START.json BUILD NEW_FOLDER. Each fault is one edit of the C text that again.py built."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
tree, evaluator, start, built, out = sys.argv[1:]; out = pathlib.Path(out); out.mkdir(); shim = str(pathlib.Path(tree).resolve() / "compiler/m2/editions/E3/tests/linux")
FAULTS = [("none", "m1_nat.c", "", ""),
    ("a product loses the carry above 64 bits", "m1_admission.c", "high+=low<v;", "high+=0;"),
    ("a product costs one unit more", "m1_admission.c", "gamma=a*b+2*R;", "gamma=a*b+2*R+1;"),
    ("a quote says p one too large", "m1_admission.c", "size_t p=width(2*(a+b+2))", "size_t p=1+width(2*(a+b+2))"),
    ("a block is never freed", "live.c", "void live_freed(void) { inc(&c.freed); }", "void live_freed(void) { if (c.freed<c.allocated-1) inc(&c.freed); if (c.freed==99) c.freed=98; }")]
def one(f):
    name, unit, old, new = f; to = out / str(FAULTS.index(f)); shutil.copytree(built, to); (to / "program").unlink()
    text = (to / unit).read_text(); assert not old or text.count(old) == 1, (name, text.count(old)); (to / unit).write_text(text.replace(old, new) if old else text)
    subprocess.run(["gcc", "-std=c11", "-O0", "-isystem", shim, *sorted(p.name for p in to.glob("*.c")), "-o", "program"], cwd=to, check=True)
    r = again.compare(to / "program", tree, evaluator, start, "ordinary"); c = r["compiled"]
    return "%-42s %-9s first difference at byte %s, exit %s, closed %s" % (name, r["verdict"], r["first_difference"], c["exit"], c["closed"])
with ThreadPoolExecutor(3) as p: print("\n".join(p.map(one, FAULTS)))
