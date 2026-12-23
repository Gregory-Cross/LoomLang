"""Shared by the measuring scripts. Uses lab.py of the delivery `how-deep` unchanged (it builds with -O0 and the shim)."""
import os, sys, json, subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("LOOM_TREE", str(HERE / "src")); os.environ.setdefault("LOOM_WORK", str(HERE / "work"))
sys.path.insert(0, str(HERE.parent / "b/how-deep/checks"))
sys.dont_write_bytecode = True
import lab, programs
sys.path.insert(0, str(HERE / "src/compiler/m2/machine"))


def go(program, d, observer="ordinary", timeout=50):
    """Two runs of one image: peak RSS from the meter without the preload, then peak live heap with it."""
    offer = lab.a1_emit.prepare(lab.raw(d), observer)[1]
    res = {}
    for heap in (False, True):
        rr, rw = os.pipe(); lr, lw = os.pipe(); mr, mw = os.pipe(); hr, hw = os.pipe()
        env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
        cmd = [str(HERE / "meter"), str(mw)]
        if heap:
            cmd += ["/usr/bin/env", "LD_PRELOAD=" + str(HERE / "heap.so"), "HEAP_FD=%d" % hw]
        with tempfile.TemporaryFile(dir=HERE / "work") as i, tempfile.TemporaryFile(dir=HERE / "work") as o, tempfile.TemporaryFile(dir=HERE / "work") as e:
            i.write(offer); i.seek(0)
            p = subprocess.Popen(["/usr/bin/timeout", str(timeout)] + cmd + [str(program)], stdin=i, stdout=o, stderr=e, env=env, pass_fds=(rw, lw, mw, hw))
            for x in (rw, lw, mw, hw): os.close(x)
            p.wait()
            m = os.read(mr, 999).split(); live = os.read(lr, 8192); h = os.read(hr, 999).split()
            for x in (rr, lr, mr, hr): os.close(x)
            size = o.seek(0, 2); o.seek(max(0, size - 5000000)); tail = o.read(); e.seek(0); err = e.read()
        if not m:
            return dict(exit="killed at %d s" % timeout, bytes=size)
        if not heap:
            lines = tail.splitlines()
            res.update(exit=int(m[0]), rss=int(m[1]), cpu=float(m[2]), bytes=size, err=err.decode(errors="replace")[-300:], last=lines[-1] if lines else b"",
                       lastlen=len(lines[-1]) + 1 if lines else 0, live=json.loads(live) if live.endswith(b"}\n") else None)
        elif h:
            res.update(heap=int(h[0]), leaked=int(h[1]), big=int(h[2]), allocs=int(h[3]))
    return res
