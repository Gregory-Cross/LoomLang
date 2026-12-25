#!/usr/bin/env python3
"""bench.py TREE NEW_FOLDER START.json ...    each start with its list (into a file on the disk) and without: median of three runs, by turns; wall time, processor time, bytes. No peak of storage: Linux counts the one that started it too."""
import importlib.util, json, os, resource, statistics, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True; tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); out.mkdir()
s = importlib.util.spec_from_file_location("lc", tree / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(s); s.loader.exec_module(lc)
import a1_emit
resource.setrlimit(resource.RLIMIT_STACK, (lc.STACK * 4, resource.getrlimit(resource.RLIMIT_STACK)[1]))
print("start | form | compile s | wall s | processor s | bytes on disk | exit")
for f in map(Path, sys.argv[3:]):
    raw = f.read_bytes(); offer = a1_emit.prepare(raw, "ordinary")[1]; (out / "offer").write_bytes(offer); made, rows = {}, {}
    for form in ("list", "note"):
        t = time.time(); lc.build(raw, out / (f.stem + "-" + form), note=form == "note"); made[form] = time.time() - t; rows[form] = []
    for _ in range(3):
        for form in rows:
            r, w = os.pipe(); to = out / "stream"
            with open(out / "offer", "rb") as i, open(to, "wb") as o, open(out / "said", "wb") as e:
                t = time.time(); p = subprocess.Popen([str(out / (f.stem + "-" + form) / "program")], stdin=i, stdout=o, stderr=e, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); _, status, u = os.wait4(p.pid, 0); wall = time.time() - t; p.returncode = 0
            os.close(r); os.close(w); rows[form].append((wall, u.ru_utime + u.ru_stime, to.stat().st_size + (out / "said").stat().st_size, os.waitstatus_to_exitcode(status)))
            if form == "note": last = (out / "said").read_text()
    for form in rows: x = [statistics.median(c) for c in zip(*rows[form])]; print("%s | %s | %.1f | %.3f | %.3f | %d | %d" % (f.stem, form, made[form], *x))
    print("  ", "; ".join(l[10:] for l in last.split("\n") if l.startswith(("loom note ending", "loom note paid"))), flush=True)
