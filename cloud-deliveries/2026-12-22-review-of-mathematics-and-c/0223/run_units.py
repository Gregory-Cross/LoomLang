"""Build printed bundles on Linux with sanitizers, run them, compare their stream with the reference evaluator byte for byte.
usage: python3 -B run_units.py <bundles> <shim folder> <cache folder> <evaluator> [name part] [extra gcc flag]...
The live line (owners, blocks) is read as well: it must say ok and as many owners released as acquired.
Planted faults: --plant=release drops the last release, --plant=step the last step, --plant=frame makes each frame one cell shorter."""
import re, sys, json, subprocess, hashlib, os, collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
args = [a for a in sys.argv[1:] if not a.startswith("--plant")]; plant = "".join(a[8:] for a in sys.argv if a.startswith("--plant"))
root, shim, cache, ev = map(Path, args[:4]); part = args[4] if len(args) > 4 else ""; extra = args[5:]
cache.mkdir(exist_ok=True)
FLAGS = ["-std=c11", "-O1", "-g", "-Wall", "-Wextra", "-fsanitize=undefined,address", "-fno-sanitize-recover=undefined",
         "-fno-omit-frame-pointer", "-D_GNU_SOURCE", "-I" + str(shim), *extra]
UNITS = ["m1_nat", "m1_admission", "m1_runtime", "m1_records", "child", "live", "program"]
READY = os.open("/dev/null", os.O_WRONLY)
def compiled(d, unit, text):
    heads = b"".join(p.read_bytes() for p in sorted(d.glob("*.h")))
    o = cache / (hashlib.sha256(text + heads + repr(FLAGS).encode()).hexdigest() + ".o")
    if not o.exists():
        c = d / (unit + ("-plant" if plant else "") + ".c"); c.write_bytes(text)
        t = o.with_suffix(".tmp")
        subprocess.run(["gcc", *FLAGS, "-c", str(c), "-o", str(t)], check=True, capture_output=True, text=True); t.rename(o)
    return o
def one(d):
    try:
        objects = []
        for u in UNITS:
            text = (d / (u + ".c")).read_bytes()
            if plant and u == "program":
                lines = text.split(b"\n")
                if plant == "frame": lines = [re.sub(rb"(cell frame\[)(\d+)", lambda m: m[1] + b"%d" % (int(m[2]) - 1), x) for x in lines]
                else:
                    mark = b",false)) return" if plant == "release" else b"!a1_step("
                    del lines[[i for i, x in enumerate(lines) if mark in x and b"SIZE_MAX" not in x][-1]]
                text = b"\n".join(lines)
            objects.append(compiled(d, u, text))
        exe = d / "run"; subprocess.run(["gcc", "-fsanitize=undefined,address", *map(str, objects), "-o", str(exe)], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        return [(d.name, "-", "BUILD-FAILED", str(e.stderr)[-300:])]
    rows = []
    for obs in ("ordinary", "linked-exact"):
        offer = d / (obs + ".offer")
        if not offer.exists(): rows.append((d.name, obs, "NO-OFFER", "")); continue
        get, put = os.pipe()
        env = dict(os.environ, LOOM_M1_READY=str(READY), LOOM_M2_LIVE=str(put), LOOM_M2_CHALLENGE="0" * 32, ASAN_OPTIONS="detect_leaks=1")
        try: r = subprocess.run([str(exe)], input=offer.read_bytes(), capture_output=True, env=env, timeout=60, pass_fds=(READY, put))
        except subprocess.TimeoutExpired: rows.append((d.name, obs, "TIMEOUT", "")); continue
        finally: os.close(put); live = os.read(get, 5000); os.close(get)
        w = json.loads(live) if live else {}
        level = w.get("evidence") == "ok" and w["owners_acquired"] == w["owners_released"] + w["backstop_releases"] and w["blocks_allocated"] == w["blocks_freed"] and not w["backstop_releases"]
        raw = (d / "start.json").read_bytes(); s = json.loads(raw)
        e = subprocess.run([str(ev), s.get("fixture_key", s["batch"] + "/" + s["start"]) + ("/" + s["reading"] if "reading" in s else ""), obs, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
        same = r.stdout == e.stdout
        bad = b"runtime error" in r.stderr or b"Sanitizer" in r.stderr
        verdict = ("SANITIZER" if bad else "OWNERS " + str(live)[:400] if not level else "SAME" if same and r.stdout else "BOTH-EMPTY" if same else "REFERENCE-REFUSES" if not e.stdout else "DIFFERS")
        rows.append((d.name, obs, verdict, "exit %d ref %d lines %d %s" % (r.returncode, e.returncode, r.stdout.count(b"\n"),
                     (r.stderr or e.stderr).decode("utf8", "replace")[:160].replace("\n", " ") if verdict != "SAME" else "")))
    exe.unlink()
    return rows
ds = [d for d in sorted(root.iterdir()) if part in d.name and (d / "program.c").exists()]
tally = collections.Counter()
with ThreadPoolExecutor(1) as pool:
    for rows in pool.map(one, ds):
        for r in rows:
            tally[r[2].split()[0]] += 1
            if r[2] != "SAME": print(*r)
print("TOTAL starts", len(ds), dict(tally))
