"""python3 ctrl_z.py TREE OUT: one image with a record of long lines (numbers of 3,000 digits), read slowly; while it waits for room it is stopped and sent on, as
with Ctrl-Z and fg. Is the record whole and the exit 0? Lines below 4,096 bytes can't show the fault: Linux writes them whole into a pipe."""
import hashlib, importlib.util, json, os, pathlib, signal, sys, time
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0); T, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
spec = importlib.util.spec_from_file_location("lc", T / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
d = json.loads((T / "docs/start/sum-4.json").read_bytes()); d["pool"].update(three=10**3000 + 3, two=10**2999 + 2); d["grant"] = {"W": 10**9, "C": 10**9}; raw = json.dumps(d).encode(); lc.build(raw, OUT)
def one(stops):
    s = lc.compiled(OUT, raw, "ordinary"); f = s.p.stdout.fileno(); got = hashlib.sha256(); n = 0
    for k in range(10**5):
        if stops and k < 40: time.sleep(.004); os.kill(s.p.pid, signal.SIGSTOP); time.sleep(.001); os.kill(s.p.pid, signal.SIGCONT); time.sleep(.001)
        b = os.read(f, 20000)
        if not b: break
        got.update(b); n += len(b)
    s.err.seek(0); return s.p.wait(), n, got.hexdigest()[:12], s.err.read(80)
want = one(False); rows = [one(True) for _ in range(10)]; bad = sum(r != want for r in rows)
print("undisturbed:", want, "| stopped and sent on: whole", 10 - bad, "broken", bad, next((r for r in rows if r != want), "")); sys.exit(bad > 0 or want[0] != 0)
