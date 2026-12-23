"""Static analysis of the C text of Loom images.  LOOM_LAB=<scratch> python3 analyse.py [TOOL ...]   (default: every tool)

The units come from ../tools/lab.py, so they are the bytes that the repository's own bundle makes. One start for each edition, one more
with an analysis (`case_of`), both modes, and the M1 files of the same folder with the program of shape P01 (see m1_lab.py). Equal units are analysed once. A finding is keyed by tool, warning, file, line and text, and the
line is the line in the repository: the bundle's prefix of #define lines is taken off. Findings go to <scratch>/static/findings.json, and
a summary to stdout. LOOM_MINGW=<path of x86_64-w64-mingw32-gcc> adds the tools `mingw` and `mingw-analyzer`, with the real Windows headers.

`python3 analyse.py --self-test` plants one fault for each tool in a scratch copy and asks whether that tool names it.
"""
import collections, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import lab, m1_lab  # noqa: E402
import a1_bundle  # noqa: E402

STARTS = {"E1": "E1/mixed/MIX3.json", "E2": "E2/mixed/LC1u.json", "E3": "E3/mixed/MixA.json", "E3-case_of": "E3/mixed/BareArg.json"}
OUT = lab.SCRATCH / "static"
SHIM = ["-isystem", str(lab.SHIM)]
GCCW = """-Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Warith-conversion -Wshadow -Wcast-qual -Wcast-align=strict -Wnull-dereference
 -Wformat=2 -Wformat-truncation=2 -Wformat-overflow=2 -Wformat-signedness -Wstrict-overflow=5 -Wshift-overflow=2 -Wstringop-overflow=4
 -Wstringop-truncation -Warray-bounds=2 -Wuse-after-free=3 -Wdangling-pointer=2 -Wuninitialized -Wmaybe-uninitialized -Wpointer-arith
 -Wlogical-op -Wduplicated-cond -Wduplicated-branches -Wswitch-enum -Wswitch-default -Wundef -Wvla -Walloca -Walloc-zero -Wfloat-equal
 -Wdouble-promotion -Wbad-function-cast -Wjump-misses-init -Wstrict-prototypes -Wmissing-prototypes -Wredundant-decls -Wunused-macros
 -Wunused-parameter -Wattribute-alias=2 -Warray-parameter=2""".split()
# Purely about style: where a declaration stands, padding, which C a feature came with, C++, the count of pointer uses.
STYLE = """declaration-after-statement padded unsafe-buffer-usage reserved-identifier reserved-macro-identifier pre-c11-compat c++98-compat
 c++-compat covered-switch-default gnu-zero-variadic-macro-arguments c23-extensions pre-c23-compat""".split()
CHECKERS = """core unix security nullability deadcode alpha.core alpha.unix alpha.security alpha.deadcode""".split()
MINGW = os.environ.get("LOOM_MINGW")
GNU = re.compile(r"^(?P<file>[^:\n]+):(?P<line>\d+):(?P<col>\d+): (?P<kind>warning|error|style|performance|portability|information): (?P<msg>.*?) \[(?P<id>[^\]\s]+)\]$", re.M)
TOOLS = {
    "gcc-W": lambda c, h: ["gcc", "-std=c11", "-O2", *GCCW, *SHIM, "-I", h, "-c", c, "-o", "/dev/null"],
    "gcc-analyzer": lambda c, h: ["gcc", "-std=c11", "-O1", "-fanalyzer", "-Wanalyzer-too-complex", *SHIM, "-I", h, "-c", c, "-o", "/dev/null"],
    # Larger bounds, so fewer functions are cut short. One at a time, production only, and at most 3 GB of memory.
    "gcc-deep": lambda c, h: ["prlimit", "--as=3000000000", "gcc", "-std=c11", "-O1", "-fanalyzer", "-Wanalyzer-too-complex", "--param", "analyzer-bb-explosion-factor=30",
                              "--param", "analyzer-max-enodes-per-program-point=48", *SHIM, "-I", h, "-c", c, "-o", "/dev/null"],
    "clang-W": lambda c, h: ["clang", "-std=c11", "-O2", "-Weverything", *["-Wno-" + s for s in STYLE], *SHIM, "-I", h, "-c", c, "-o", "/dev/null"],
    "clang-analyze": lambda c, h: ["clang", "--analyze", "-std=c11", "--analyzer-output", "text", *[x for k in CHECKERS for x in ("-Xclang", "-analyzer-checker=" + k)],
                                   "-Xclang", "-analyzer-config", "-Xclang", "crosscheck-with-z3=false,max-nodes=1000000", *SHIM, "-I", h, c, "-o", "/dev/null"],
    "clang-tidy": lambda c, h: ["clang-tidy", "--quiet", "--checks=-*,bugprone-*,cert-*", "--header-filter=.*", c, "--", "-std=c11", *SHIM, "-I", h],
    "cppcheck": lambda c, h: ["cppcheck", "--enable=all", "--inconclusive", "--std=c11", "--platform=win64", "--check-level=exhaustive", "--suppress=missingIncludeSystem", "-DCPPCHECK=1",
                              "--template={file}:{line}:{column}: {severity}: {message} [{id}]", "-I", h + "-cppcheck", "-I", str(lab.SHIM), "--suppress=*:" + str(lab.SHIM) + "/*", *readable(h)],
}


def readable(folder):
    """cppcheck 2.13 gives up a file at `?(pair_t){0}:`. It gets a copy with parentheses there, which means the same."""
    copy = Path(folder + "-cppcheck")
    copy.mkdir(exist_ok=True)
    for f in Path(folder).iterdir():
        (copy / f.name).write_bytes(f.read_bytes().replace(b"?(pair_t){0}:", b"?((pair_t){0}):"))
    return sorted(map(str, copy.glob("*.c")))


if MINGW:
    TOOLS["mingw"] = lambda c, h: [MINGW, "-std=c11", "-O2", *GCCW, "-I", h, "-c", c, "-o", "/dev/null"]
    TOOLS["mingw-team"] = lambda c, h: [MINGW, "-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror", "-I", h, "-c", c, "-o", "/dev/null"]
    TOOLS["mingw-analyzer"] = lambda c, h: [MINGW, "-std=c11", "-O1", "-fanalyzer", "-I", h, "-c", c, "-o", "/dev/null"]


def write(folder, units):
    folder.mkdir(parents=True, exist_ok=True)
    for n, b in units.items():
        if not (folder / n).exists() or (folder / n).read_bytes() != b:   # another run may be reading it
            (folder / n).write_bytes(b)
    return folder


def prefix_lines(body):
    """The bundle puts its #define lines first. The repository's file starts after the last A1_DEPTH line."""
    head, found, _ = body.partition(b"#define A1_DEPTH ")
    return head.count(b"\n") + 1 if found else 0


def findings(text, offset):
    """Each finding, with the name of the file in the repository. A line of the bundle's prefix gets the line 0."""
    source = {k + ".c": Path(v).name for k, v in a1_bundle.UNITS.items()} if offset > 1 else {}   # an M1 unit has one line more at most
    for m in GNU.finditer(text):
        name, unit = Path(m["file"]).name, m["file"].endswith(".c")
        yield m["id"], source.get(name, name), max(0, int(m["line"]) - offset * unit), re.sub(r"/\S*/", "", m["msg"]), m["kind"]


def jobs(edits=()):
    seen = {}
    for label, path in STARTS.items():
        raw = (lab.M2 / "editions" / path).read_bytes()
        for mode in ("production", "development"):
            units, _ = lab.units_of(raw, mode, edits=edits)
            folder = write(OUT / "units" / f"{label}-{mode}{'-planted' if edits else ''}", units)
            headers = tuple(units[n] for n in sorted(units) if n.endswith(".h"))
            for n in sorted(units):
                if n.endswith(".c"):
                    seen.setdefault((n, units[n], headers), (folder, n, prefix_lines(units[n]), [])) [3].append(f"{label}/{mode}")
    for mode in ("production", "development"):
        units = m1_lab.m1_units("P01", mode)
        if mode == "development":
            units = {n: b'#define M1_DEVELOPMENT 1\n' + b if n.endswith(".c") else b for n, b in units.items()}
        folder = write(OUT / "units" / f"M1-{mode}", units)
        for n in sorted(units):
            if n.endswith(".c"):
                seen[(n, "M1", mode)] = (folder, n, int(mode == "development"), [f"M1/{mode}"])
    return list(seen.values())


def one(tool, job, limit=600):
    folder, name, offset, where = job
    begun = time.time()
    try:
        done = subprocess.run(TOOLS[tool](str(folder / name), str(folder)), capture_output=True, text=True, timeout=limit, env=dict(os.environ, LC_ALL="C"))
        text, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        text, code = "", "timeout"
    return folder, name, where, code, text, list(findings(text, offset)), time.time() - begun


def main(tools):
    rows, todo = collections.OrderedDict(), jobs()
    print(len(todo), "different units of", len(STARTS), "starts and one M1 program, in two modes")
    for tool in tools:
        begun, failed = time.time(), []
        picked = [j for j in todo if tool != "cppcheck" or j[1] == "program.c"]   # cppcheck gets the whole folder at once
        picked = [j for j in picked if tool != "gcc-deep" or j[0].name.endswith("production")]
        with ThreadPoolExecutor(1 if tool == "gcc-deep" else 2) as pool:
            for folder, name, where, code, text, found, _ in pool.map(lambda j: one(tool, j), picked):
                if code not in (0,):
                    failed.append((folder.name, name, code, text[-300:]))
                for ident, file, line, msg, kind in found:
                    rows.setdefault((tool, ident, file, line, msg), set()).update(where)
        kinds = collections.Counter(k[1] for k in rows if k[0] == tool)
        print(f"{tool}: {sum(kinds.values())} findings, {len(failed)} units with a nonzero exit, {time.time()-begun:.0f} s", dict(kinds.most_common()))
        for f in failed[:3]:
            print("   nonzero:", *f)
    out = [dict(tool=t, id=i, file=f, line=n, msg=m, where=sorted(w)) for (t, i, f, n, m), w in rows.items()]
    old = json.loads((OUT / "findings.json").read_text()) if (OUT / "findings.json").exists() else []
    out += [r for r in old if r["tool"] not in tools]
    (OUT / "findings.json").write_text(json.dumps(out, indent=0))


# One fault for each tool, of a kind that this tool claims to see. (unit, old, new, id that must appear)
PLANTS = {
    "gcc-W": ("live.c", "char digits[20];", "char digits[20]; { long long big=(long long)n; int small=big; (void)small; }", "-Wconversion"),
    "clang-W": ("live.c", "char digits[20];", "char digits[20]; { long long big=(long long)n; int small=big; (void)small; }", "-Wshorten-64-to-32"),
    "gcc-analyzer": ("m1_nat.c", "if (status != NAT_OK) { free(s); return status; }", "if (status != NAT_OK) return status;", "-Wanalyzer-malloc-leak"),
    "gcc-deep": ("m1_nat.c", "if (status != NAT_OK) { free(s); return status; }", "if (status != NAT_OK) return status;", "-Wanalyzer-malloc-leak"),
    "clang-analyze": ("m1_nat.c", "if (status != NAT_OK) { free(s); return status; }", "if (status != NAT_OK) return status;", "unix.Malloc"),
    "clang-tidy": ("m1_nat.c", "char *s = malloc(10 * n->count + 1);", "int small = 10; long wide = small * small; char *s = malloc(10 * n->count + (size_t)wide);", "bugprone-implicit-widening-of-multiplication-result"),
    "cppcheck": ("m1_nat.c", "if (status != NAT_OK) { free(s); return status; }", "if (status != NAT_OK) return status;", "memleak"),
    "mingw": ("live.c", "char digits[20];", "char digits[20]; { long small=(long)0+n; (void)small; }", "-Wconversion"),
    "mingw-analyzer": ("m1_nat.c", "if (status != NAT_OK) { free(s); return status; }", "if (status != NAT_OK) return status;", "-Wanalyzer-malloc-leak"),
    "mingw-team": ("live.c", "char digits[20];", "char digits[20]; int never_used;", "-Werror=unused-variable"),
}


def self_test(tools):
    good = True
    for tool in tools:
        unit, old, new, ident = PLANTS[tool]
        folder, name, _, _ = job = next(j for j in jobs([(unit, old, new)]) if j[1] == unit)
        clean = {f[:2] + f[3:] for f in one(tool, next(j for j in jobs() if j[1] == unit))[5]}   # without the line: the plant may move it
        seen = {f[:2] + f[3:] for f in one(tool, job)[5]} - clean
        hit = any(ident in s[0] for s in seen)
        good &= hit
        print(f"{tool}: planted {ident} {'seen' if hit else 'NOT SEEN: ' + str(sorted(seen))}")
    return good


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--self-test"]:
        sys.exit(not self_test(args[1:] or list(TOOLS)))
    main(args or list(TOOLS))
