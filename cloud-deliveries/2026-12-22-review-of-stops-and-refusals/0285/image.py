"""The compiler's route for a start of E3, on Linux: a1_bundle.bundle and a1_emit.prepare as they are, then gcc with linux-shim, then one run.
This is not the pinned Windows build. refuse(raw, observer) -> (stage, exit, stdout, text). Stages: prepare, emit, image."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
class Image:
    def __init__(self, repo, folder):
        sys.path[:0] = [str(Path(repo) / "compiler/m2/machine"), str(Path(repo) / "compiler/m2/development")]
        import a1_bundle, a1_emit
        self.bundle, self.emit, self.folder = a1_bundle, a1_emit, Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.programs = 0
    def built(self, units):
        key = lambda names: hashlib.sha256(b"".join(n.encode() + units[n] for n in sorted(names))).hexdigest()[:24]
        heads = [n for n in units if n.endswith(".h")]
        inc = self.folder / ("h" + key(heads)); 
        if not inc.exists():
            inc.mkdir(); [(inc / n).write_bytes(units[n]) for n in heads]
        objects = []
        for n in sorted(units):
            if not n.endswith(".c"): continue
            o = self.folder / (key([*heads, n]) + ".o"); objects.append(str(o))
            if not o.exists():
                c = o.with_suffix(".c"); c.write_bytes(units[n])
                p = subprocess.run(["gcc", "-std=gnu11", "-O0", "-w", "-I", str(inc), "-I", str(HERE / "linux-shim"), "-c", str(c), "-o", str(o)], capture_output=True, text=True)
                assert p.returncode == 0, p.stderr[-2000:]
        exe = self.folder / (hashlib.sha256("".join(objects).encode()).hexdigest()[:24] + ".exe")
        if not exe.exists():
            p = subprocess.run(["gcc", *objects, "-o", str(exe)], capture_output=True, text=True); assert p.returncode == 0, p.stderr[-2000:]; self.programs += 1
        return exe
    def child(self, exe, offer):
        r, w = os.pipe()
        p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(w,), env={"LOOM_M1_READY": str(w)})
        os.close(w); out, err = p.communicate(offer, timeout=60); os.close(r)
        return p.returncode, out, err.decode("utf-8", "replace").strip()
    def refuse(self, raw, observer):
        try: offer = self.emit.prepare(raw, observer)[1]
        except Exception as e: return "prepare", None, b"", type(e).__name__ + ": " + str(e)[:200]
        try: units = self.bundle.bundle(raw, "production", None, 0)[0]
        except Exception as e: return "emit", None, b"", type(e).__name__ + ": " + str(e)[:200]
        return ("image", *self.child(self.built(units), offer))
