"""Make images of Loom starts on Linux and run them. Everything built goes to a scratch folder outside the repository.

The repository's own a1_bundle.py makes the C text (the seven units and the headers). This file only compiles it, with the
stand-ins of ../shim for <windows.h> and <io.h>. The runtime's units are the same for all programs of one edition and mode,
apart from A1_FILL, which program.c alone reads. So their objects are made once, and each program costs one small unit and a link.
"""
import hashlib, json, os, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
M2 = REPO / "compiler/m2"
SHIM = HERE.parent / "shim"
SCRATCH = Path(os.environ.get("LOOM_LAB", tempfile.gettempdir() + "/loom-lab"))
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle, a1_emit  # noqa: E402

TEAM = ["-std=c11", "-fno-inline", "-fno-lto", "-Wall", "-Wextra"]
SAN = "-fno-sanitize-recover=undefined"
CONFIGS = {
    "gcc-plain": (["gcc", "-O0"], []),
    "gcc-asan": (["gcc", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined,float-cast-overflow,pointer-compare,pointer-subtract", SAN], []),
    "clang-asan": (["clang", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined,nullability,local-bounds", SAN], []),
    "clang-int": (["clang", "-O1", "-g", "-fsanitize=undefined,integer,implicit-conversion", SAN], []),
    "clang-msan": (["clang", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=memory", "-fsanitize-memory-track-origins"], []),
    "gcc-cov": (["gcc", "-O0", "--coverage"], []),
    "gcc-O2": (["gcc", "-O2"], []), "clang-O3": (["clang", "-O3"], []),
}
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"
ENV = dict(PATH=os.environ["PATH"], ASAN_OPTIONS="detect_leaks=1:detect_invalid_pointer_pairs=2:detect_stack_use_after_return=1:allocator_may_return_null=1:exitcode=99",
           UBSAN_OPTIONS="print_stacktrace=1:exitcode=98", MSAN_OPTIONS="exitcode=97", LSAN_OPTIONS="exitcode=96")
_locks, _guard = {}, threading.Lock()


def lock(key):
    with _guard:
        return _locks.setdefault(key, threading.Lock())


def call(argv, **more):
    done = subprocess.run([str(a) for a in argv], capture_output=True, **more)
    if done.returncode:
        raise RuntimeError(" ".join(map(str, argv)) + "\n" + done.stderr.decode(errors="replace")[:4000])
    return done.stderr.decode(errors="replace")


# With LOOM_TIGHT=1 every array that the reader and the printer grow by doubling has its exact size (up to 2,000 items and records of 4,000 bytes, for time), so that a sanitizer sees a read
# past its last item. (file, old text, new text). The slack of one item in the runtime's own tables of the catalogue stays.
TIGHT = [] if not os.environ.get("LOOM_TIGHT") else [
    ("child.c", "size_t next = *capacity ? *capacity * 2 : 16;", "size_t next = item_size > 1 && *capacity < 2000 ? *capacity + 1 : *capacity ? *capacity * 2 : 16;"),
    ("child.c", "    unsigned char *text = malloc(length + 1);", "    { unsigned char *exact = malloc(length); if (exact) { memcpy(exact, bytes, length); free(bytes); bytes = exact; } }\n    unsigned char *text = malloc(length + 1);"),
    ("m1_records.c", "if (cap < need) cap = need;", "if (cap < need || need < 4000) cap = need;"),
    ("m1_records.c", "size_t more=capacity?2*capacity:16;", "size_t more=capacity<2000?capacity+1:2*capacity;")]


def units_of(raw, mode="production", plant=None, edits=()):
    """The bundle, with planted edits: (file, old text, new text). Each old text must occur once."""
    units, meta = a1_bundle.bundle(raw, mode, plant, 1 if mode == "development" else 0)
    for name, old, new in [*TIGHT, *edits]:
        if (name, old, new) in TIGHT and units[name].count(old.encode()) == 0 and b"LOOM_A2" not in units["program.c"]:
            continue  # E1 has no path of open tuples
        if units[name].count(old.encode()) != 1:
            raise ValueError(f"the planted edit fits {units[name].count(old.encode())} times: {old}")
        units[name] = units[name].replace(old.encode(), new.encode())
    return units, meta


def compile_units(units, config, names=None):
    """Objects of the runtime's units, by content. Gives (folder with headers, objects)."""
    argv, _ = CONFIGS[config]
    names = names or [n for n in units if n.endswith(".c") and n != "program.c"]
    body = {n: (b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n") if n != "program.c" else b) for n, b in units.items()}
    key = hashlib.sha256(json.dumps([argv, TEAM, [(SHIM / n).read_text() for n in ("shim.c", "windows.h", "io.h")], sorted((n, hashlib.sha256(b).hexdigest()) for n, b in body.items() if n != "program.c")]).encode()).hexdigest()[:20]
    folder = SCRATCH / "objects" / key
    with lock(key):
        if not (folder / "done").exists():
            folder.mkdir(parents=True, exist_ok=True)
            for n, b in body.items():
                if n != "program.c":
                    (folder / n).write_bytes(b)
            jobs = [folder / n for n in names] + [SHIM / "shim.c"]
            with ThreadPoolExecutor(4) as pool:
                list(pool.map(lambda c: call([*argv, *TEAM, "-I", SHIM, "-I", folder, "-c", c, "-o", folder / (Path(c).stem + ".o")]), jobs))
            (folder / "done").write_text("")
    return folder, [folder / (Path(n).stem + ".o") for n in names] + [folder / "shim.o"]


def build(raw, config="gcc-asan", mode="production", plant=None, edits=()):
    """The path of the image. Built once for the same C text, compiler and flags."""
    units, meta = units_of(raw, mode, plant, edits)
    folder, objects = compile_units(units, config)
    argv, _ = CONFIGS[config]
    key = hashlib.sha256(units["program.c"] + folder.name.encode()).hexdigest()[:24]
    out = SCRATCH / "images" / key
    with lock(key):
        if not (out / "image").exists():
            out.mkdir(parents=True, exist_ok=True)
            (out / "program.c").write_bytes(units["program.c"])
            call([*argv, *TEAM, "-I", folder, "-I", SHIM, "-c", out / "program.c", "-o", out / "program.o"])
            call([*argv, out / "program.o", *objects, WRAP, "-o", out / "image.tmp"])
            (out / "image.tmp").rename(out / "image")
    return out / "image", meta


def offer_of(raw, observer="ordinary", mixed=False, grant=None):
    if grant is not None:
        d = json.loads(raw)
        d["grant"] = grant
        raw = a1_emit.written(d)
    return a1_emit.prepare(raw, observer, mixed)[1]


def run(image, offer, timeout=60, most=400_000_000, **env):
    """(exit code, stdout, stderr, the account of the live channel). The code is "long" after `most` bytes of stdout, "timeout" after
    `timeout` seconds; then the child is killed. LOOM_* names go to the stand-ins."""
    ready_r, ready_w = os.pipe()
    live_r, live_w = os.pipe()
    try:
        child = subprocess.Popen([str(image)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(ready_w, live_w),
                                 env=dict(ENV, LOOM_M1_READY=str(ready_w), LOOM_M2_LIVE=str(live_w), LOOM_M2_CHALLENGE="0" * 32, **{k: str(v) for k, v in env.items()}))
        os.close(ready_w); os.close(live_w); ready_w = live_w = None
        try:
            parts, errors, ended = [], [], []
            stop = threading.Timer(timeout, lambda: (ended.append("timeout"), child.kill()))

            def feed():
                try:
                    child.stdin.write(offer); child.stdin.close()
                except BrokenPipeError:
                    pass
            helpers = [threading.Thread(target=feed), threading.Thread(target=lambda: errors.append(child.stderr.read()))]
            for t in (stop, *helpers):
                t.start()
            size = 0
            while block := child.stdout.read(1 << 20):
                parts.append(block); size += len(block)
                if size > most and not ended:
                    ended.append("long"); child.kill()
            child.wait()
            for t in helpers:
                t.join()
            out, err, code = b"".join(parts), errors[0], ended[0] if ended else child.returncode
        finally:
            stop.cancel()
        live = os.read(live_r, 8192)
    finally:
        for fd in (ready_r, ready_w, live_r, live_w):
            if fd is not None:
                os.close(fd)
    return code, out, err, json.loads(live) if live.endswith(b"}\n") else None


# What an image may say with exit 2: a fault of the document or the start. Any other text is a check of the runtime that caught an inner fault.
REFUSALS = ("catalogue", "invalid M1-offer-1 envelope", "image or offer", "pre-entry faults; the pages", "the walk of the admitted roots",
            "a scheduled stop in E3 is not supported", "Admission shape", "expected one nonempty JSON frame", "analysis as a live primitive operand")
MARKS = (b"AddressSanitizer", b"runtime error:", b"MemorySanitizer", b"LeakSanitizer", b"==ERROR", b"UndefinedBehavior")


def verdict(result):
    """None if this run is well: a known exit, no word from a sanitizer, and the account of owners and blocks closes."""
    code, out, err, live = result
    if any(m in err for m in MARKS):
        return "sanitizer: " + next(x for x in err.decode(errors="replace").splitlines() if any(m.decode() in x for m in MARKS))[:300]
    if code not in (0, 2, 3, 4):
        return f"exit {code}: " + err.decode(errors="replace")[:200]
    if code == 2 and not any(x in err.decode(errors="replace") for x in REFUSALS):
        return "inner fault: " + err.decode(errors="replace")[:200]
    if live is None:
        return "no live record"
    if live["evidence"] != "ok":
        return "evidence " + live["evidence"]
    if live["blocks_allocated"] != live["blocks_freed"] or live["final_acquired"] != live["final_released"]:
        return "account does not close: " + json.dumps(live)
    return None
