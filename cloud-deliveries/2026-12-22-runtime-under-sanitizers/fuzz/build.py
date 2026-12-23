"""Builds the fuzz drivers from the C text that the repository's a1_bundle.py makes. All output goes to the scratch folder LOOM_LAB/fuzz.

nat(config, edits) and reader(edition, config, edits, kind) give the path of a program. `edits` are planted faults, as in ../tools/lab.py:
(unit, old text, new text); each old text must occur once. They change the scratch copy only."""
import concurrent.futures, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
sys.dont_write_bytecode = True
import lab  # noqa: E402

OUT = lab.SCRATCH / "fuzz"
INVENTORY = ["clang", "-O1", "-g", "-fsanitize=unsigned-integer-overflow,implicit-conversion,unsigned-shift-base"]  # goes on after each report
FUZZ = {
    "fuzz-asan": ["clang", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=fuzzer-no-link,address,undefined,nullability,local-bounds", lab.SAN],
    "fuzz-msan": ["clang", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=fuzzer-no-link,memory", "-fsanitize-memory-track-origins"],
}
NO_ALIAS = ["-Wno-unused-function", "-Wno-unused-const-variable"]


def argv_of(config):
    if config in FUZZ:
        return FUZZ[config]
    if config == "inventory":
        return INVENTORY
    if config == "coverage":
        return ["clang", "-O0", "-g", "-fprofile-instr-generate", "-fcoverage-mapping"]
    return lab.CONFIGS[config][0]


def make(name, argv, files, sources, link=(), include=()):
    """files: name -> bytes, written to one folder. sources: (file, extra flags). Built once for the same bytes."""
    key = hashlib.sha256(json.dumps([argv, sources, list(link), sorted((n, hashlib.sha256(b).hexdigest()) for n, b in files.items())]).encode()).hexdigest()[:20]
    folder = OUT / f"{name}-{key}"
    target = folder / "program"
    if target.exists():
        return target
    folder.mkdir(parents=True, exist_ok=True)
    for n, b in files.items():
        (folder / n).write_bytes(b)
    def one(item):
        k, (src, flags) = item
        out = folder / f"{k}-{Path(src).stem}.o"
        lab.call([*argv, *lab.TEAM, *NO_ALIAS, *flags, "-I", folder, "-I", lab.SHIM, "-c", folder / src, "-o", out])
        return out
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        objects = list(pool.map(one, enumerate(sources)))
    lab.call([*argv, *objects, *link, "-o", folder / "program.tmp"])
    (folder / "program.tmp").rename(target)
    return target


def own(*names):
    return {n: (HERE / n).read_bytes() for n in names}


def nat(config, edits=()):
    raw = (lab.M2 / "editions/E3/derived/W1.json").read_bytes()
    units, _ = lab.units_of(raw, edits=edits)
    files = {**units, **own("nat_driver.c", "nat_driver.h", "nat_runtime.c", "nat_records.c", "nat_child.c"), "shim.c": (lab.SHIM / "shim.c").read_bytes()}
    sources = [(n, []) for n in ("nat_driver.c", "nat_runtime.c", "nat_records.c", "nat_child.c", "m1_nat.c", "m1_admission.c", "live.c", "program.c", "shim.c")]
    return make(f"nat-{config}", argv_of(config), files, sources, [lab.WRAP])


NAMES = ["a1_image", "a1_root", "a1_empty", "a1_full", "a1_cell_name", "a1_cell_full"]


def dispatch(count, head):
    """The six functions of a program, for `count` programs in one image: each call goes to the one in reader_current."""
    out = [head, '#include "a1.h"', "size_t reader_current;", f"const size_t reader_programs={count};"]
    for k in range(count):
        out.append(f"const image *a1_image_{k}(void); m1_status a1_root_{k}(run *); const char *a1_empty_{k}(size_t,bool); const char *a1_full_{k}(size_t);"
                   f" const char *a1_cell_name_{k}(size_t,size_t,bool); const char *a1_cell_full_{k}(size_t,size_t);")
    def table(name, kind):
        return f"static {kind}={{" + ",".join(f"{name}_{k}" for k in range(count)) + "};"
    out += [table("a1_image", "const image *(*const images[])(void)"), table("a1_root", "m1_status (*const roots[])(run *)"),
            table("a1_empty", "const char *(*const empties[])(size_t,bool)"), table("a1_full", "const char *(*const fulls[])(size_t)"),
            table("a1_cell_name", "const char *(*const cells[])(size_t,size_t,bool)"), table("a1_cell_full", "const char *(*const cell_fulls[])(size_t,size_t)"),
            "const image *reader_image(size_t k) { return images[k](); }",
            "const image *a1_image(void) { return images[reader_current](); }", "m1_status a1_root(run *r) { return roots[reader_current](r); }",
            "const char *a1_empty(size_t i,bool b) { return empties[reader_current](i,b); }", "const char *a1_full(size_t i) { return fulls[reader_current](i); }",
            "const char *a1_cell_name(size_t c,size_t i,bool b) { return cells[reader_current](c,i,b); }",
            "const char *a1_cell_full(size_t c,size_t i) { return cell_fulls[reader_current](c,i); }"]
    return ("\n".join(out) + "\n").encode()


FROZEN, EDITIONS = "frozen/A1/", "editions/"
PROGRAMS = {  # the programs of each edition's harness, chosen so that together they have every operation, a loop, a let, a report and a missing row
    1: ["batch-C/reference-inputs/TJ35", "batch-C/reference-inputs/DC7", "batch-B/reference-inputs/CB1", "batch-A/reference-inputs/MR-two", "batch-A/reference-inputs/NM2",
        "addenda/POP2/reference-inputs/G21", "addenda/POP2/reference-inputs/IX0L", "addenda/POP5/reference-inputs/LET3", "addenda/POP/reference-inputs/T17", "batch-A/reference-inputs/AG05",
        "addenda/WP1/reference-inputs/WP1u", "batch-A/reference-inputs/MR", "batch-A/reference-inputs/MR-unknown"],
    2: ["E2/mixed/PGA22C", "E2/mixed/PGSEQ", "E2/mixed/LC1u", "E2/mixed/PGLEN", "E2/mixed/PGSLT", "E2/mixed/Call2", "E2/mixed/WS2", "E2/mixed/PGSGP", "E2/mixed/PGSAD", "E2/mixed/E2Case",
        "addenda/E2-A2B/reference-inputs/RCall", "addenda/E2-A2A/reference-inputs/Nested7"],
    3: ["E3/derived/W1", "E3/derived/T2", "E3/derived/T4", "E3/derived/DC", "E3/mixed/MixA", "E3/mixed/ZeroNew", "E3/mixed/BareArg", "E3/mixed/ThroughLet", "E3/mixed/Direct",
        "E3/mixed/NoRules", "E3/mixed/Entry", "E3/gaps/Gap33", "E3/gaps/Gap11", "E3/prices/subEdge1-F",
        "E3/prices/Inside-F", "E3/prices/GetCase-F", "E3/prices/CaseLen-F", "E3/prices/Slots-W", "E3/mixed/BarePayload", "E3/mixed/BareField"],
}


LOOPS = {  # our own: a loop whose value grows with each turn until the grant ends. (edition, the start that gives the rest) -> name, body, pool
    1: [("E1/mixed/MIX4", "doubling", ["prim", "add", ["n2", "n3"]], {"v0": 0, "v1": 1}, ["local", "d.p"])],
    2: [("E2/mixed/WS1", "doubling", ["add", "n2", "n3"], {"v0": 0, "v1": 1}, ["local", "d.p"]),
        ("E2/mixed/WS1", "nesting", ["tuple", ["n2", "n3"]], {"v0": 0, "v1": 1}, ["literal", "v0"])],
    3: [("E3/mixed/Entry", "doubling", ["prim", "add", ["n2", "n3"]], {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 0, "v1": 1}, ["local", "d.p"]), ("E3/mixed/Entry", "nesting", ["tuple", ["n2", "n3"]], None, ["literal", "v0"]),
        ("E3/mixed/Entry", "cases", ["case", "option", 1, "n2"], None, None)],
}


def loop(row):
    """A start whose program is d(p) = d(step), as bytes."""
    base, name, step, pool, last = row
    d = json.loads(program_path(base).read_bytes())
    sites = {"n0": ["call", "d", ["n1"]], "n1": step, "n2": ["local", "d.p"]}
    if last:
        sites["n3"] = last
    d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n0", "sites": sites}}}
    if pool:
        d["pool"] = pool
    d.update(selection=["d", "n1", 3], grant={"W": 3000, "C": 3000}, offered=["h0"], admissions={"h0": "v0" if name != "doubling" or not pool else "v1"})
    d["context"]["program"] = "P" + name
    return (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def program_path(name):
    folder = EDITIONS if name[0] == "E" else FROZEN
    return lab.M2 / (folder + name + ".json")


def programs(edition):
    """(name, start text) without two starts of one subject."""
    seen, out = set(), []
    for name, raw in [(n, program_path(n).read_bytes()) for n in PROGRAMS[edition]] + [(row[1], loop(row)) for row in LOOPS[edition]]:
        subject = json.loads(lab.offer_of(raw, mixed=True))["subject"]
        if subject not in seen:
            seen.add(subject)
            out.append((name, raw))
    return out


def reader(edition, config, edits=(), mode="production"):
    """`config` fuzz-asan or fuzz-msan gives a libFuzzer program, any other a batch program (reader_harness.c)."""
    files, sources, base = {}, [], None
    chosen = programs(edition)
    for k, (name, raw) in enumerate(chosen):
        own_edits = [e for e in edits if e[0] != "reader_harness.c"]
        units, _ = lab.units_of(raw, mode, edits=own_edits if not k else [e for e in own_edits if e[0] == "program.c"])
        files[f"program{k}.c"] = units.pop("program.c")
        if base is None:
            base = units  # the same for each program of an edition, apart from A1_FILL, which program.c alone reads
            files.update(base)
        rename = [f"-D{n}={n}_{k}" for n in (*NAMES, "loom_a1_tickets", "loom_a1_visits", "loom_a1_projection", "loom_a1_sets", "loom_a1_positions", "loom_a1_subjects")]
        sources.append((f"program{k}.c", rename))
    macros = "\n".join(l for l in base["live.c"].decode().split("\n")[:8] if l.startswith("#define ") and "WIN32" not in l)
    files.update(own("reader_harness.c", "reader_live.c", "reader_shim.c"))
    for e in edits:
        if e[0] == "reader_harness.c":
            assert files[e[0]].count(e[1].encode()) == 1, e
            files[e[0]] = files[e[0]].replace(e[1].encode(), e[2].encode())
    files["reader_dispatch.c"] = dispatch(len(chosen), macros)
    fuzz = config in FUZZ
    files["reader_harness.c"] = macros.encode() + b"\n" + files["reader_harness.c"]
    sources += [(n, []) for n in ("m1_nat.c", "m1_admission.c", "m1_runtime.c", "m1_records.c", "reader_live.c", "reader_shim.c", "reader_dispatch.c")]
    sources.append(("reader_harness.c", [] if fuzz else ["-DREADER_BATCH"]))
    return make(f"reader-E{edition}-{config}-{mode}", argv_of(config), files, sources, ["-fsanitize=fuzzer", lab.WRAP] if fuzz else [lab.WRAP])
