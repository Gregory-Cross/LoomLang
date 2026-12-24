#!/usr/bin/env python3
"""Compile starts with several C compilers, run them, and hold each record against the evaluator's, byte for byte.

  python3 matrix.py TREE EVALUATOR FORTY_FOLDER WORK_FOLDER RESULT_FOLDER CONFIG...

CONFIG is COMPILER,FLAG,FLAG... for example gcc-9,-O2. The other options are those of linux-compile.py unless +plain stands
among the flags (then none of -fno-inline -fno-lto). +san: no limit on memory and 100 for each frame, for sanitizers. A runtime unit with equal text and equal options is compiled once."""
import collections, concurrent.futures as cf, hashlib, json, os, pathlib, re, resource, shutil, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
TREE, EV, FORTY, WORK, OUT = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:6])
sys.path.insert(0, str(TREE / "compiler/m2/machine"))
import a1_bundle, a1_emit
SHIM = str(TREE / "compiler/m2/editions/E3/tests/linux")
H = lambda b: hashlib.sha256(b).hexdigest()
SECONDS = float(os.environ.get("SECONDS_EACH", 60))
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
NO_REPORT = ("tcc", "pcc", "chibicc")          # they write no stack report: the frame is read from the code

def corpus():
    t = TREE / "compiler/m2/editions/E4/tests"; rows = []
    for x in json.loads((FORTY / "PLAN.json").read_text()): rows.append(("forty", x["name"], (FORTY / "starts" / (x["name"] + ".json")).read_bytes()))
    if os.environ.get("NO_E4"): return rows
    names = [l.split("\t", 1)[0] for l in (t / "SET.tsv").read_text().splitlines()[1:]]
    rows += [("e4", n, b + b"\n") for n, b in zip(names, (t / "starts.jsonl").read_bytes().split(b"\n"), strict=False)]
    return [r for r in rows if not ONLY or r[1] in ONLY]

def limit(): resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def run(command, given, env={}, fds=(), seconds=SECONDS, lim=limit):
    t = time.time()
    try: p = subprocess.run(command, input=given, capture_output=True, env=env, pass_fds=fds, preexec_fn=lim, timeout=seconds)
    except subprocess.TimeoutExpired: return dict(exit=None, out=b"", err=b"", s=time.time() - t)
    return dict(exit=p.returncode, out=p.stdout, err=p.stderr, s=time.time() - t)

def ending(out):
    if not out.endswith(b"\n"): return None
    try: last = json.loads(out[:-1].rsplit(b"\n", 1)[-1])
    except ValueError: return None
    if last.get("kind") == "pre-entry": return "report"
    p = last.get("projection", {})
    return next((k + (" " + str(p[k].get("axis") or p[k].get("cause")) if k == "stop" else "") for k in ("result", "stop", "failure") if k in p), None)

def evaluate(row):
    _, _, raw = row; r = {}
    d = json.loads(raw); key = d.get("fixture_key") or d["batch"] + "/" + d["start"]; key += "/" + d["reading"] if "reading" in d else ""
    for o in ("ordinary", "linked-exact"):
        x = run([str(EV), key, o, "program-stdin", str(len(raw))], raw)
        r[o] = dict(exit=x["exit"], size=len(x["out"]), sha=H(x["out"]), err=x["err"].decode("utf-8", "replace")[:200], end=ending(x["out"]))
    return r

def code_frames(obj):
    """Bytes that a function has on the stack at its first call, return address included, read from the machine code."""
    text = subprocess.run(["objdump", "-d", "--no-show-raw-insn", str(obj)], capture_output=True, text=True, check=True).stdout
    found, name, now, most, live = {}, None, 0, 0, False
    for line in text.splitlines():
        if m := re.match(r"[0-9a-f]+ <([^>]+)>:", line): name, now, most, live = m[1], 8, 8, True; found[name] = 8; continue
        if not live or "\t" not in line: continue
        ins = line.split("\t", 1)[1].split("#")[0].strip()
        if re.match(r"call", ins): live = False
        elif ins.startswith("push"): now += 8
        elif ins.startswith("pop"): now -= 8
        elif ins.startswith(("leave", "ret")): now = 8
        elif m := re.match(r"(sub|add)q?\s+\$(0x[0-9a-f]+|-?\d+),%rsp", ins):
            n = int(m[2], 0); n = n - (1 << 64) if n >= 1 << 63 else n; now += n if m[1] == "sub" else -n
        most = max(most, now); found[name] = most
    return found

def cc(config, args, cwd):
    name, *flags = config.split(","); extra = [f for f in flags if not f.startswith("+")]
    common = ["-std=c11", *extra, *([] if "+plain" in flags else ["-fno-inline", "-fno-lto"]), "-Wall", "-Wextra"]
    include = ["-isystem", SHIM]
    if name == "pcc": include += ["-D__attribute__(x)=", "-U__OPTIMIZE__"]          # it can't read the attributes of this system's stdio.h
    if name == "chibicc":                                           # its package lacks its own headers, and it has no _Static_assert
        own = pathlib.Path(__file__).resolve().parent / "chibicc"; common = [*extra, "-std=c11"]; include = ["-I" + SHIM, "-I" + str(own), "-include", str(own / "static.h")]
    p = subprocess.run([name, *common, *include, *args], cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stderr

def unit(config, units, name, cache):
    """An object of a runtime unit, made once for its text, its headers and the options."""
    k = H(config.encode() + b"".join(n.encode() + H(units[n]).encode() for n in sorted(units) if n.endswith(".h")) + units[name])[:32]
    obj = cache / (k + ".o")
    if not obj.exists():
        with tempfile.TemporaryDirectory(dir=WORK) as t:
            for n, b in units.items(): pathlib.Path(t, n).write_bytes(b)
            code, said = cc(config, ["-c", name, "-o", "x.o"], t)
            if code: raise RuntimeError(name + ": " + said[:300])
            if said: (cache / (k + ".warn")).write_text(name + "\n" + said)
            os.replace(pathlib.Path(t, "x.o"), obj)
    return obj

def subject(job):
    config, (group, name, raw), want = job; r = dict(config=config, group=group, name=name)
    cache = WORK / ("cache-" + H(config.encode())[:12]); cache.mkdir(exist_ok=True)
    try: a1_emit.prepare(raw, "ordinary"); units, _ = a1_bundle.bundle(raw, "production", None, 0); called = a1_bundle.generated(raw)
    except Exception as e: return dict(r, kind="no text", why=type(e).__name__ + ": " + str(e)[:160])
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        d = pathlib.Path(t)
        def write(u):
            for n, b in u.items(): (d / n).write_bytes(b)
        write(units); report = config.split(",")[0] not in NO_REPORT; begun = time.time()
        code, said = cc(config, [*(["-fstack-usage"] if report else []), "-c", "program.c", "-o", "program.o"], t)
        if code: return dict(r, kind="not compiled", why=said[:300])
        r["cc_s"] = round(time.time() - begun, 3)
        if said: r["warn"] = said[:600]
        real = code_frames(d / "program.o")
        if report:
            rows = re.findall(r"(?m)^\S+:([\w.$]+)\t(\d+)\t(\S+)", (d / "program.su").read_text())
            su = {f: int(n) for f, n, _ in rows}; r["su"] = {f: (su.get(f), real.get(f)) for f in called}; r["dyn"] = [x for x in rows if x[2] != "static"]
            r["clones"] = [f for f in {*su, *real} if "." in f and f.split(".")[0] in called and "cold" not in f]
        else: su = real; r["su"] = {f: (None, real.get(f)) for f in called}
        # linux-compile.py asks for each name as printed and refuses if one is missing: r["asked"] says so. Here a copy that gcc makes (f.constprop) counts
        # for f, several are added, and a function without a report has no frame: nothing calls it, or it lies in its caller's. clang leaves out the return address.
        r["asked"] = sorted(f for f in called if f not in su); back = 8 if report and config.startswith("clang") else 0
        frames = {f: 100 if "+san" in config else sum(n + back for g, n in su.items() if g.split(".")[0] == f) or 1 for f in called}
        try: final, meta = a1_bundle.finish(raw, "production", None, frames, 0)
        except ValueError as e: return dict(r, kind="frame refused", why=str(e)[:200])
        r["D"], r["B"] = meta["stack"]["D"], meta["B"]
        try:
            if final["program.c"] != units["program.c"]:
                write(final); code, said = cc(config, ["-c", "program.c", "-o", "program.o"], t)
                again = code_frames(d / "program.o")
                if code or any(again.get(f) != real.get(f) for f in called): return dict(r, kind="frame changed", why=said[:200])
            objects = [str(unit(config, final, n, cache)) for n in sorted(final) if n.endswith(".c") and n != "program.c"]
        except RuntimeError as e: return dict(r, kind="not compiled", why=str(e))
        code, said = cc(config, ["program.o", *objects, "-o", "program"], t)
        if code: return dict(r, kind="not linked", why=said[:300])
        if keep := os.environ.get("KEEP_PROGRAM"):
            os.makedirs(keep, exist_ok=True); shutil.copy(d / "program", pathlib.Path(keep, config.replace(",", "_") + "@" + name))
        r["runs"] = {}
        for o in want:
            f = os.open("/dev/null", os.O_WRONLY); x = run([str(d / "program")], a1_emit.prepare(raw, o)[1], {"LOOM_M1_READY": str(f)}, (f,), lim=None if "+san" in config else limit); os.close(f)
            w = want[o]; got = dict(exit=x["exit"], size=len(x["out"]), sha=H(x["out"]))
            if x["exit"] is None or w["exit"] is None: k = "not finished"
            elif all(got[z] == w[z] for z in got): k = "both refused" if w["exit"] == 2 else "same"
            else:                                              # a right beginning and an exit that says so is no other answer
                key = json.loads(raw); key = (key.get("fixture_key") or key["batch"] + "/" + key["start"]) + ("/" + key["reading"] if "reading" in key else "")
                whole = run([str(EV), key, o, "program-stdin", str(len(raw))], raw)["out"]
                k = "broken off" if x["exit"] not in (0, 2) and whole.startswith(x["out"]) else "different"
            end = ending(x["out"]); g = dict(kind=k, end=w["end"], exit=x["exit"], err=x["err"].decode("utf-8", "replace")[:300], s=round(x["s"], 3))
            if k in ("different", "broken off"):
                g.update(got_end=end, want=w, size=len(x["out"])); keep = OUT / "differ"; keep.mkdir(exist_ok=True)
                (keep / (H((config + name + o).encode())[:10] + ".txt")).write_bytes((config + " " + name + " " + o + "\n").encode() + x["out"][-3000:])
            r["runs"][o] = g
    return dict(r, kind="run")

def main():
    WORK.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True); rows = corpus(); n = int(os.environ.get("JOBS", 4))
    with cf.ProcessPoolExecutor(n) as pool:
        ref = OUT / "evaluator.json"
        if not ref.exists(): ref.write_text(json.dumps({g + "/" + name: x for (g, name, _), x in zip(rows, pool.map(evaluate, rows, chunksize=8))}))
        want = json.loads(ref.read_text())
        for config in sys.argv[6:]:
            begun = time.time(); done = list(pool.map(subject, [(config, r, want[r[0] + "/" + r[1]]) for r in rows], chunksize=4))
            (OUT / (config.replace(",", "_").replace("/", "-") + ".jsonl")).write_text("".join(json.dumps(x) + "\n" for x in done))
            c = collections.Counter(r["group"] + ":" + (x["kind"] if r["kind"] == "run" else r["kind"]) for r in done for x in (r["runs"].values() if r["kind"] == "run" else [0]))
            print(config, dict(c), "%.0f s" % (time.time() - begun), flush=True)
            shutil.rmtree(WORK / ("cache-" + H(config.encode())[:12]), ignore_errors=os.environ.get("KEEP") is None)
if __name__ == "__main__": main()
