"""The reviewer's own harness: build an image on Linux from a tree, run it, run the evaluator, compare whole records.
Environment: TREE (the tree with the patches), EVAL (the evaluator's folder), WORK (a scratch folder)."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
TREE, EVAL, WORK = (Path(os.environ[k]) for k in ("TREE", "EVAL", "WORK"))
sys.path.insert(0, str(TREE / "compiler/m2/machine"))
sys.dont_write_bytecode = True
import a1_bundle, a1_emit
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]  # those of c_forms.py
WRAP = ["-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free"]
FAULT = json.loads(os.environ.get("PLANT", "[]"))  # [[file, old, new], ...] in the emitted units
def gcc(args, cwd, flags=FLAGS):
    p = subprocess.run(["gcc", *flags, "-I", str(HERE / "shim"), "-I", ".", *args], cwd=cwd, capture_output=True, text=True)
    if p.returncode: raise RuntimeError("gcc: " + p.stderr[:3000])
def frames(units, folder, flags):
    folder.mkdir(parents=True, exist_ok=True)
    for k, b in units.items(): (folder / k).write_bytes(b)
    gcc(["-fstack-usage", "-S", "program.c", "-o", "program.s"], folder, flags)
    rows = [l.split("\t") for l in (folder / "program.su").read_text().splitlines()]
    sizes = {r[0].rsplit(":", 1)[1]: int(r[1]) for r in rows}
    return {k: v for k, v in sizes.items() if re.fullmatch(r"root|definition_\d+|group_\d+", k)}, sizes.get("fill", 0)
SAN = ("-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all") if os.environ.get("SAN") else ()
def build(raw, mode="production", flags=FLAGS, extra=SAN, plant=FAULT):
    tag = hashlib.sha256(raw + repr((mode, flags, extra, plant, str(TREE))).encode()).hexdigest()[:20]
    out = WORK / "img" / tag
    if (out / "image").exists(): return out / "image", json.loads((out / "meta.json").read_text())
    dev = mode == "development"
    units, _ = a1_bundle.bundle(raw, mode, None, 1 if dev else 0)
    sizes, fill = frames(units, out, FLAGS)
    if dev:
        units, _ = a1_bundle.bundle(raw, mode, None, max(sizes.values()))
        sizes, fill = frames(units, out, FLAGS)
    units, meta = a1_bundle.finish(raw, mode, None, sizes, fill)
    for name, old, new in plant:
        t = units[name].decode()
        assert t.count(old) == 1, (name, old, t.count(old))
        units[name] = t.replace(old, new).encode()
    for k, b in units.items(): (out / k).write_bytes(b)
    (out / "meta.json").write_text(json.dumps(meta, default=str))
    heads = b"".join(b.encode() if isinstance(b, str) else b for k, b in sorted(units.items()) if k.endswith(".h"))
    objects = []
    for k in [k for k in units if k.endswith(".c")]:   # the runtime's units are the same for most images: compile each once
        b = units[k] if isinstance(units[k], bytes) else units[k].encode()
        o = WORK / "obj" / (hashlib.sha256(k.encode() + b + heads + repr((flags, extra)).encode()).hexdigest()[:24] + ".o")
        if k == "program.c" or not o.exists():
            o.parent.mkdir(parents=True, exist_ok=True); part = o.with_suffix(f".{os.getpid()}")
            gcc(["-c", k, "-o", str(part), *extra], out, flags); os.replace(part, o)
        if k == "program.c": os.replace(o, out / "program.o"); o = out / "program.o"
        objects.append(str(o))
    gcc([*objects, str(HERE / "shim/wrap.c"), "-o", "tmp", *WRAP, *extra], out, flags)
    os.replace(out / "tmp", out / "image")
    return out / "image", meta
def offer(raw, observer): b = a1_emit.prepare(raw, observer)[1]; return b if b.endswith(b"\n") else b + b"\n"
def run(image, frame, timeout=120, log=False, **env):
    a, b = os.pipe(); c, d = os.pipe(); e, f = os.pipe() if not log else (None, None)
    path = None
    if log:
        path = WORK / f"heap{os.getpid()}"; f = os.open(path, os.O_RDWR | os.O_CREAT | os.O_TRUNC)
    E = dict(ASAN_OPTIONS="detect_leaks=0", LOOM_M1_READY=str(b), LOOM_M2_LIVE=str(d), LOOM_M2_CHALLENGE="0" * 32, HEAP_LOG=str(f) if log else "-1", **{k: str(v) for k, v in env.items()})
    if not log: os.close(e); os.close(f)
    p = subprocess.run([str(image)], input=frame, capture_output=True, env=E, pass_fds=[b, d] + ([f] if log else []), timeout=timeout)
    os.close(b); os.close(d)
    live = b""
    while chunk := os.read(c, 65536): live += chunk
    os.close(a); os.close(c)
    if log: os.close(f)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace"), json.loads(live) if live else None, path.read_text().splitlines() if log else None
def evaluator(raw, observer, timeout=300):
    d = json.loads(raw)
    p = subprocess.run([str(EVAL / "evaluator"), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")
def clean(live):
    """Everything taken was given back. An empty list if so."""
    if not live: return ["no live record"]
    bad = []
    if live["evidence"] != "ok": bad.append("evidence " + live["evidence"])
    if live["blocks_allocated"] != live["blocks_freed"]: bad.append("blocks")
    if live["final_acquired"] != live["final_released"]: bad.append("owners")
    if live["held_before_close"] != live["held_by_walk"]: bad.append("walk")
    return bad
def first_difference(a, b):
    for i, (x, y) in enumerate(zip(a.splitlines(), b.splitlines())):
        if x != y:
            k = next((j for j, (u, v) in enumerate(zip(x, y)) if u != v), min(len(x), len(y)))
            return i, x[max(0, k - 80):k + 80].decode(errors="replace"), y[max(0, k - 80):k + 80].decode(errors="replace")
    return "length", len(a), len(b)
