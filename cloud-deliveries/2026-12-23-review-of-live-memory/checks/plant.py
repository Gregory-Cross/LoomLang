"""Plants each fault of faults.py in a copy of the patched source, builds it and lets the checks look.
plant.py BUILD_SCRIPT PATCHED_TREE BASE_IMAGE REPO WORK FIRST STEP"""
import importlib.util, json, shutil, subprocess, sys, time
from pathlib import Path
build, tree, base, repo, work, first, step = sys.argv[1:8]
here = Path(__file__).resolve().parent; spec = importlib.util.spec_from_file_location("faults", here.parent / "patch" / "faults.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
only = sys.argv[8].split(",") if len(sys.argv) > 8 else None
for f in [f for f in m.FAULTS if not only or f["id"] in only][int(first)::int(step)]:
    w = Path(work) / str(f["id"]); shutil.rmtree(w, ignore_errors=True); shutil.copytree(tree, w / "tree")
    p = w / "tree/reference/ocaml/src/program.ml"; s = p.read_bytes().decode(); assert s.count(f["old"]) == 1, f["id"]
    p.write_bytes(s.replace(f["old"], f["new"]).encode())
    b = subprocess.run([sys.executable, "-B", build, str(w / "out"), str(w / "tree"), "--unlocked"], capture_output=True, text=True)
    if b.returncode: print(f["id"], "DOES NOT BUILD", b.stderr[-300:], flush=True); continue
    image = str(w / "out/evaluator"); found = "NOT NOTICED"; t = time.time()
    for name, cmd in (("drawn", [str(here / "against.py"), image, "700000", "120", "--quiet", "--base", base]), ("loops", [str(here / "against.py"), image, "0", "150", "--loops", "--quiet", "--base", base]), ("older editions", [str(here / "older_editions.py"), base, image, repo, "0", "150"]),
                      ("room chain", [str(here / "room_chain.py"), base, image])):
        try: r = subprocess.run([sys.executable, "-B", *cmd], capture_output=True, text=True, timeout=100)
        except subprocess.TimeoutExpired: continue
        if r.returncode: found = "noticed by %s: %s" % (name, (r.stdout + r.stderr).strip().splitlines()[-1][:230]); break
    print(f["id"], "|", f["what"], "|", found, "| %.0f s" % (time.time() - t), flush=True); shutil.rmtree(w)
