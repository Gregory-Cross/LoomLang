"""Eight planted logical faults: five in the number and its tables, three in the printer. Which test sees them?
python3 plants.py TREE OUT [N..]      runs a1_frames.py and a1_deep.py of a copy of TREE with each fault, and the reviewer's same.py on 40 programs."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
B, C, R = "machine/a1_bundle.py", "machine/calls.py", "runtime/a1_records.c"
PLANTS = [
    ("the first callee counts, not the largest", B, "longer={f:frames[f]+max((total[g] for g in called[f]),default=0) for f in met}", "longer={f:frames[f]+next((total[g] for g in called[f]),0) for f in met}"),
    ("it ends when the root's sum stands still, though a small cycle still grows", B, "if longer==total or", 'if longer["root"]==total["root"] or'),
    ("only a3b-pair gets a number, a3a-pair keeps 64", B, 'in E3_PROFILES else DEPTH', '=="a3b-pair" else DEPTH'),
    ("the table of open subjects stays at 64", C, "subjects(definitions, nodes, depth)\n", "subjects(definitions, nodes)\n"),
    ("the tables are made for one frame less", C, "bounds = storage(definitions, nodes, depth)", "bounds = storage(definitions, nodes, depth - 1)"),
    ("the outermost frame is left out", R, "        const node *at=nodes+(frame==f?site:frame->inner->call);\n", "        if (!frame->caller && frame!=f) continue;\n        const node *at=nodes+(frame==f?site:frame->inner->call);\n"),
    ("a frame keeps its first link", R, "frame=frame->caller) frame->caller->inner=(activation *)frame;", "frame=frame->caller) if (!frame->caller->inner) frame->caller->inner=(activation *)frame;"),
    ("the list of tuples has the innermost frame alone", R, "    for (;;frame=frame->inner) {\n", "    if (primitive==TUPLES) frame=f;\n    for (;;frame=frame->inner) {\n"),
]


def one(job):
    n, tree, out = job
    at = out / ("t%d" % n); at.mkdir(parents=True)
    copy = at / "tree"
    shutil.copytree(tree / "compiler", copy / "compiler")
    name = "no fault"
    if n:
        name, f, old, new = PLANTS[n - 1]
        p = copy / "compiler/m2" / f
        text = p.read_bytes().decode()
        assert text.count(old) == 1, (name, text.count(old))
        p.write_bytes(text.replace(old, new).encode())
    env = dict(os.environ, TREE=str(copy)); seen = []
    try:
        a = subprocess.run([sys.executable, str(HERE / "kept.py"), "a1_frames.py", str(at / "f")], env=env, capture_output=True, text=True, timeout=200)
        failed = json.loads(a.stdout)["failed"] if a.stdout.strip() else ["broke off: " + a.stderr[-150:]]
    except subprocess.TimeoutExpired:
        failed = ["no answer in 200 s"]
    seen.append("a1_frames %s" % (failed[:3] or "-"))
    d = subprocess.run([sys.executable, str(HERE / "kept.py"), "a1_deep.py", str(at / "d")], env=env, capture_output=True, text=True)
    failed = [r["case"] for r in json.loads(d.stdout.splitlines()[-1])["failed"]] if d.stdout.strip() else ["broke off: " + d.stderr[-150:]]
    seen.append("a1_deep %s" % ([x for x in failed][:3] and "%d rows, first %s" % (len(failed), failed[0]) or "-"))
    if n == 0 or n > 5:
        subprocess.run([sys.executable, str(HERE / "same.py"), "worker", "9000", "40", str(at / "s")], env=env, check=True)
        bad = [json.loads(x)[:2] for x in open(at / "s") if '"stack guard"' not in x and len(json.loads(x)) > 3 and json.loads(x)[12] is False]
        seen.append("same.py: %d runs of 40 programs differ from the evaluator" % len(bad))
    return "%d %s\n     %s" % (n, name, "\n     ".join(seen))


if __name__ == "__main__":
    tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    which = [int(x) for x in sys.argv[3:]] or range(len(PLANTS) + 1)
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(one, [(n, tree, out) for n in which]):
            print(row, flush=True)
