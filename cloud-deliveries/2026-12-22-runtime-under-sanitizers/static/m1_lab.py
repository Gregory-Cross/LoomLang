"""The M1 files of compiler/m2/runtime (M2-live-1: no LOOM_A1) under the sanitizers.
LOOM_LAB=<scratch> python3 m1_lab.py CONFIG [--mode production|development] [--part driver|driver-alloc|grants|alloc|sink|wire|wraps|plants]

The sealed packet that make_inputs.py wants is not in the repository. So the five shapes P1, P2, P4, P01 and P02 are written here as forms,
the repository's own printer (compiler/m1/printer/m1_emit.py) prints program.c from each, and the repository's own runtime_driver.c gets
a table of inputs made here. An image is that program.c with child.c, live.c and the m1_*.c files of compiler/m2/runtime.
What a run must give is worked out here from the shape and the grant, apart from the code under test.
"""
import argparse, collections, hashlib, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "tools")]
import lab  # noqa: E402
sys.path.insert(0, str(lab.REPO / "compiler/m1/printer"))
from m1_emit import emit  # noqa: E402
RUNTIME = lab.M2 / "runtime"
DRIVER = lab.REPO / "compiler/m1/runtime/tests/runtime_driver.c"
WIDE = 2**200 + 12345
NAMES = "m1_open m1_admit m1_enter m1_arguments m1_local m1_literal m1_call m1_return_value m1_leave m1_release m1_project m1_diagnostic m1_close".split()
UNITS = ("m1_admission.c", "m1_runtime.c", "m1_records.c", "m1_nat.c", "live.c")
HEADERS = ("m1_runtime.h", "m1_internal.h", "m1_nat.h", "m1_dev.h", "live.h")


def sane(result):
    """None if this run is well: a known exit, no word from a sanitizer, and the account of owners and blocks closes."""
    code, _, err, live = result
    if any(m in err for m in lab.MARKS):
        return "sanitizer: " + next(x for x in err.decode(errors="replace").splitlines() if any(m.decode() in x for m in lab.MARKS))[:300]
    if code not in (0, 2, 3, 4):
        return f"exit {code}: " + err.decode(errors="replace")[:200]
    if live is None or live["evidence"] != "ok":
        return f"account {live}"
    if live["blocks_allocated"] != live["blocks_freed"] or live["final_acquired"] != live["final_released"]:
        return "account does not close: " + json.dumps(live)
    return None


def shape(name):
    """(form, labels) of one shape. P1 reads its parameter, P2 and P4 a literal, P01 and P02 call `first` with a parameter and a literal."""
    subject = hashlib.sha256(name.encode()).hexdigest()
    first = {"id": 0, "label": "d", "entry_site": "d.entry", "parameters": ["p"], "sites": ["n0"]}
    if name in ("P1", "P2", "P4"):
        op = "local" if name == "P1" else "literal"
        constants = [] if name == "P1" else [["v1", 5 if name == "P2" else WIDE]]
        defs = [[0, 1, [["enter", 0], [op, 0, 1, 0]], ["return", 0]]]
        origins = [[0, None, "entry", []], [0, 0, op, []]]
        labels, rows = [first], [[0, 0, None, "entry", "d.entry"], [1, 0, 0, "n0", "d.n0"]]
    else:
        constants = [["v1", 5]]
        a, b = (1, 2) if name == "P01" else (2, 1)   # argument positions of the local and of the literal
        reads = [["local", 0, 2, 0], ["literal", 1, 3, 0]]
        order = reads if name == "P01" else [["literal", 0, 3, 0], ["local", 1, 2, 0]]
        defs = [[0, 1, [["enter", 0], *order, ["call", 2, 1, 1, [0, 1]]], ["return", 2]], [1, 2, [["local", 0, 4, 0]], ["return", 0]]]
        origins = [[0, None, "entry", []], [0, 0, "call", []], [0, 1, "local", [[0, 0, a, 1]]], [0, 2, "literal", [[0, 0, b, 2]]], [1, 0, "local", []]]
        first = dict(first, sites=["n0", "n1", "n2"])
        labels = [first, {"id": 1, "label": "first", "entry_site": "first.entry", "parameters": ["x", "y"], "sites": ["m0"]}]
        rows = [[0, 0, None, "entry", "d.entry"], [1, 0, 0, "n0", "d.n0"], [2, 0, 1, "n1", "d.n1"], [3, 0, 2, "n2", "d.n2"], [4, 1, 0, "m0", "first.m0"]]
    form = {"format": "M1-form-1", "subject": subject, "defs": defs, "origins": origins, "constants": constants, "entry": 0}
    return form, {"format": "M1-labels-1", "subject": subject, "definitions": labels, "origins": rows, "constants": [k for k, _ in constants]}


SHAPES = {n: shape(n) for n in ("P1", "P2", "P4", "P01", "P02")}
FULL = {"P1": 2, "P2": 2, "P4": 2, "P01": 5, "P02": 5}   # commits of a whole run
EVENTS = {n: ["entry", {"P1": "local"}.get(n, "literal")] for n in ("P1", "P2", "P4")}
EVENTS |= {"P01": ["entry", "local", "literal", "call", "local"], "P02": ["entry", "literal", "local", "call", "local"]}


def m1_units(name, mode="production", edits=()):
    form, labels = SHAPES[name]
    units = {n: (RUNTIME / n).read_bytes() for n in (*UNITS, *HEADERS)}
    units["child.c"] = (lab.M2 / "integration/child.c").read_bytes()
    units["program.c"] = emit(form, labels, "b3-pair", NAMES)[0]
    if mode == "development":
        units["m1_dev.c"] = (RUNTIME / "m1_dev.c").read_bytes()
    for file, old, new in edits:
        if units[file].count(old.encode()) != 1:
            raise ValueError(f"the planted edit fits {units[file].count(old.encode())} times: {old}")
        units[file] = units[file].replace(old.encode(), new.encode())
    return units


def compiled(units, config, mode, wraps=()):
    argv, _ = lab.CONFIGS[config]
    define = ["-DM1_DEVELOPMENT"] if mode == "development" else []
    key = hashlib.sha256(json.dumps([argv, define, wraps, sorted((n, hashlib.sha256(b).hexdigest()) for n, b in units.items())]).encode()).hexdigest()[:24]
    folder = lab.SCRATCH / "m1" / key
    with lab.lock(key):
        if not (folder / "image").exists():
            folder.mkdir(parents=True, exist_ok=True)
            for n, b in units.items():
                (folder / n).write_bytes(b)
            sources = [folder / n for n in units if n.endswith(".c")] + [lab.SHIM / "shim.c", HERE / "m1_shim.c"]
            objects = [folder / (s.stem + ".o") for s in sources]
            for s, o in zip(sources, objects):
                lab.call([*argv, *lab.TEAM, *define, "-I", lab.SHIM, "-I", folder, "-c", s, "-o", o])
            lab.call([*argv, *objects, lab.WRAP + ",--wrap=fwrite,--wrap=fflush", "-o", folder / "image.tmp"])
            (folder / "image.tmp").rename(folder / "image")
    return folder / "image"


def document(name, w=9, c=7, observer="ordinary", selection=("d", "n0", 1), **more):
    form = SHAPES[name][0]
    pool = {"v0": 0, **dict(form["constants"]), "big": 10**40}
    d = {"batch": "b\u00e9\"\\\n\u0001\U0001f9f5", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B",
         "descriptors": {"canonical": "K0", "hash": "H0", "profile": "b3-pair"}, "export": "b", "program": name,
         "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": pool, "admissions": {"h0": "big", "h1": "v0"}, "offered": ["h0"], "grant": {k: v for k, v in (("W", w), ("C", c)) if v is not None},
         "declarations": {}, "selection": list(selection)}
    d.update(more)
    d.update(format="M1-offer-1", subject=form["subject"], observer=observer)
    return d


def wire(d, ascii=False):
    return json.dumps(d, separators=(",", ":"), ensure_ascii=ascii).encode() + b"\n"


def expected(name, w, value):
    """The kinds of the records of a run without a fault, and the projection's result or stop."""
    full = FULL[name]
    kinds = ["private-event"] * min(w, full) + ["private-event"] * (w < full) + ["public-projection"]
    return kinds, None if w < full else value


def judge(name, w, got):
    v = sane(got)
    if v:
        return v
    code, out, err, live = got
    kinds, value = expected(name, w, 10**40 if name in ("P1", "P01") else dict(SHAPES[name][0]["constants"])["v1"])
    rows = [json.loads(x) for x in out.splitlines()]
    if code or live["status"] != "done" or live["stdout_bytes"] != len(out) or live["held_before_close"] or live["edition"] != "M2-live-1":
        return f"exit {code}, account {live}"
    if [r["kind"] for r in rows] != kinds or [r["event"] for r in rows[:-1]] != EVENTS[name][:len(kinds) - 1]:
        return "records " + str([r.get("event") for r in rows])
    if rows[-1]["projection"].get("result") != value or ("stop" in rows[-1]["projection"]) != (value is None):
        return "projection " + str(rows[-1]["projection"])
    paid = min(w, FULL[name])
    if live["owners_acquired"] != sum(e in ("local", "literal") for e in EVENTS[name][:paid]) or live["blocks_allocated"] != live["pool_acquired"]:
        return f"owners {live}"
    return None


def grants(config, mode, edits=()):
    """Grants 0 to whole+1, both observers, every selection of the shape and four that a report or a refusal answers."""
    for name in SHAPES:
        image = compiled(m1_units(name, mode, edits), config, mode)
        rows = SHAPES[name][1]["origins"]
        where = [(SHAPES[name][1]["definitions"][r[1]]["label"], r[3], v) for r in rows for v in (1, 2)]
        for w in range(FULL[name] + 2):
            for observer, chosen in (("ordinary", where[:1]), ("linked-exact", where)):
                for s in chosen:
                    yield f"{name} W={w} {observer} {s}", judge(name, w, lab.run(image, wire(document(name, w, 7, observer, s))))
        yield f"{name} wide grant", judge(name, 9, lab.run(image, wire(document(name, 2**130, 2**70, "linked-exact", ("d", "n0", 2**64 + 1)), True)))
        for label, d, code in (("no W", document(name, None), 0), ("no C", document(name, 9, None), 0), ("neither", document(name, None, None), 0),
                               ("not admitted", document(name, offered=["x"]), 0), ("two grounds", document(name, None, offered=["x"]), 2),
                               ("unknown", document(name, 9, 7, "linked-exact", ("d", "zz", 1)), 0), ("visit 0", document(name, 9, 7, "linked-exact", ("d", "n0", 0)), 0),
                               ("structural", document(name, 9, 7, "linked-exact", ("first", "entry", 1)), 0),
                               ("dangling", document(name, admissions={"h0": "nowhere"}), 2), ("two of one value", document(name, pool={"v1": 5, "a": 5}), 2),
                               ("empty pool", document(name, pool={}, admissions={}), 0 if name == "P1" else 2)):
            got = lab.run(image, wire(d))
            yield f"{name} {label}", sane(got) or (None if got[0] == code else f"exit {got[0]}, {code} expected: {got[2][:100]}")


def starts():
    for name in SHAPES:
        for w in (0, FULL[name] - 1, FULL[name]):
            yield name, w, wire(document(name, w, 7, "linked-exact", ("d", "n0", 1)))
    yield "P01", 9, wire(document("P01", 9, 7, "linked-exact", ("d", "zz", 1)))     # a report


def failing(image, name, w, offer, n, switch, count):
    """A refusal of the host at n: exit 3, the account closes, and what was sent is the first whole records of the full stream."""
    full = lab.run(image, offer)
    for k in range(1, n + 1):
        for more in ({}, {"LOOM_FAIL_ALLOC_ON": 1}) if switch == "LOOM_FAIL_ALLOC" else ({},):
            got = lab.run(image, offer, **{switch: k}, **more)
            v = sane(got)
            if not v and got[0] != 3:
                v = f"exit {got[0]}, 3 expected"
            half = switch == "LOOM_HALF_FWRITE"
            if not v and not (full[1].startswith(got[1]) and (half or got[1] == b"" or got[1].endswith(b"\n"))):
                v = "the output is not a prefix of whole records"
            sent = got[1].count(b"\n")
            if not v and switch != "LOOM_FAIL_ALLOC" and sent != (k if switch == "LOOM_FAIL_FFLUSH" else k - 1):
                v = f"{sent} whole records at refusal {k}"
            if not v and got[3]["status"] != "incomplete":
                v = "status " + got[3]["status"]
            count[(switch, got[2].decode().strip())] += 1
            yield f"{name} W={w} {switch}={k} {more}", v


def alloc(config, mode, edits=(), count=None):
    count = collections.Counter() if count is None else count
    for name, w, offer in starts():
        image = compiled(m1_units(name, mode, edits), config, mode)
        with tempfile.TemporaryDirectory() as t:
            lab.run(image, offer, LOOM_COUNT=t + "/n")
            n = int(Path(t + "/n").read_text().split()[0])
        yield from failing(image, name, w, offer, n, "LOOM_FAIL_ALLOC", count)


def sink(config, mode, edits=(), count=None):
    count = collections.Counter() if count is None else count
    for name, w, offer in starts():
        image = compiled(m1_units(name, mode, edits), config, mode)
        n = lab.run(image, offer)[1].count(b"\n")
        for switch in ("LOOM_FAIL_FWRITE", "LOOM_HALF_FWRITE", "LOOM_FAIL_FFLUSH"):
            yield from failing(image, name, w, offer, n, switch, count)


# The child's buffer grows by doubling, so AddressSanitizer can't see a read just past the text: it lies in the block. This gives the text a block of its size.
TIGHT = ("child.c", "    unsigned char *text = malloc(length + 1);", "    { unsigned char *exact = malloc(length); if (exact) { memcpy(exact, bytes, length); free(bytes); bytes = exact; } }\n    unsigned char *text = malloc(length + 1);")


def wire_faults(config, mode, edits=()):
    """The offer cut after each byte, and each byte changed to one of six others in turn. No answer is foretold, only a known exit and a closed account."""
    image = compiled(m1_units("P01", mode, [TIGHT, *edits]), config, mode)
    offer = wire(document("P01", 5, 7, "linked-exact"), True)
    cases = [(f"cut {k}", offer[:k]) for k in range(len(offer))]
    cases += [(f"byte {k}", offer[:k] + bytes([b'"\\\xe2\x00}9'[k % 6]]) + offer[k + 1:]) for k in range(len(offer))]
    for label, text in cases:
        yield label, sane(lab.run(image, text))


def q(s):
    return "NULL" if s is None else '"' + "".join(chr(b) if 32 <= b < 127 and b not in (34, 63, 92) else f"\\{b:03o}" for b in str(s).encode()) + '"'


def inputs():
    """m1_test_inputs.h for the repository's own driver, in the layout that make_inputs.py gives."""
    out, cases, tags = [], [], {}
    for name, (form, labels) in SHAPES.items():
        ds = ",".join("{%s,%d,{%s}}" % (q(d["label"]), len(d["parameters"]), ",".join(map(q, d["parameters"]))) for d in labels["definitions"])
        call = next((c for c in form["defs"][0][2] if c[0] == "call"), None)
        kids = "0,0" if not call else ("2,3" if name == "P01" else "3,2")
        operand = lambda o: {"call": 1}.get(form["origins"][o][2], 0)
        os_ = ",".join("{M1_%s,%d,%s,%s,%d,{%s}}" % (form["origins"][r[0]][2].upper(), r[1], q(r[3]), q(r[4]), operand(r[0]), kids if form["origins"][r[0]][2] == "call" else "0,0") for r in labels["origins"])
        out.append(f"static const m1_definition defs_{name}[]={{{ds}}};\nstatic const m1_origin origins_{name}[]={{{os_}}};")
        if form["constants"]:
            out.append(f"static const m1_natural_entry constants_{name}[]={{{','.join('{%s,%s}' % (q(k), q(v)) for k, v in form['constants'])}}};")
        out.append(f"static const m1_image image_{name}={{{q(form['subject'])},\"b3-pair\",0,defs_{name},{len(labels['definitions'])},origins_{name},{len(form['origins'])},"
                   + (f"constants_{name}" if form["constants"] else "NULL") + f",{len(form['constants'])}}};")
    def case(name, w, c, observer, selection, tag=None, offered="i1"):
        i = len(cases)
        pool = {"v0": 0, **({} if tag == "LOCAL" else {"v1": 5} if name != "P4" else {"v1": WIDE})}
        out.append(f"static const m1_natural_entry pool_{i}[]={{{','.join('{%s,%s}' % (q(k), q(v)) for k, v in pool.items())}}};")
        out.append(f"static const m1_admission ads_{i}[]={{{{\"i1\",{q(list(pool)[-1])}}}}};")
        names = ("subject_sha256 batch start observer admission admission_map build canonical hash profile export_name program schedule scope offered "
                 "select_definition select_occurrence select_visit work construction").split()
        values = [SHAPES[name][0]["subject"], "b", "s", observer, "A", "M", "B", "K0", "H0", "b3-pair", "b", name, "no-external-interruption", "serial-root", offered, *selection, w, c]
        cases.append("{&image_%s,TEST_%s,{%s,.pool=pool_%d,.pool_count=%d,.admissions=ads_%d,.admission_count=1}}" % (name, name, ",".join(f".{n}={q(v)}" for n, v in zip(names, values)), i, len(pool), i))
        if tag:
            tags[tag] = i
    case("P01", 5, 7, "linked-exact", ("d", "n2", 1), "ALIAS"); case("P01", 7, 7, "linked-exact", ("d", "n1", 1), "EARLY")
    case("P1", 9, 7, "ordinary", ("d", "n0", 1), "LOCAL"); case("P2", 9, 7, "ordinary", ("d", "n0", 1), "LITERAL")
    for name in SHAPES:
        for w in range(FULL[name] + 2):
            case(name, w, 0, "ordinary", ("d", "n0", 1)); case(name, w, 7, "linked-exact", ("d", "n0", 1))
        case(name, None, 7, "ordinary", ("d", "n0", 1)); case(name, 9, 7, "linked-exact", ("d", "zz", 1)); case(name, 9, 7, "ordinary", ("d", "n0", 1), None, "absent")
    return ("\n".join(out + [f"#define CASE_{t} {i}" for t, i in tags.items()]) + "\nstatic const test_case cases[]={" + ",\n".join(cases) + "};\n").encode(), len(cases)


def driver_image(config, mode, edits):
    units = {n: b for n, b in m1_units("P1", mode, edits).items() if n not in ("child.c", "program.c")}
    units["runtime_driver.c"] = DRIVER.read_bytes()
    units["m1_test_inputs.h"], roster = inputs()
    return compiled(units, config, mode), roster + (30 if mode == "development" else 29)


def drive(image, **env):
    with tempfile.TemporaryDirectory() as t:
        done = subprocess.run([image], cwd=t, env=dict(lab.ENV, LOOM_COUNT=t + "/n", **{k: str(v) for k, v in env.items()}), capture_output=True, timeout=60)
        n = Path(t + "/n")
        count = int(n.read_text().split()[0]) if n.exists() else 0
    v = next((x for x in done.stderr.decode(errors="replace").splitlines() if any(m.decode() in x for m in lab.MARKS)), None)
    return v or (None if done.returncode in (0, 1) else f"exit {done.returncode}"), done.returncode, len(done.stdout.splitlines()), count


def driver(config, mode, edits=()):
    """The repository's driver. It judges the status of each case itself, and gives 1 if one is wrong."""
    image, want = driver_image(config, mode, edits)
    v, code, lines, _ = drive(image)
    yield f"driver, {lines} cases of {want}", v or (None if code == 0 and lines == want else f"exit {code}, {lines} cases")


def driver_alloc(config, mode, edits=()):
    """The driver with one allocation refused, at 300 places spread over all of them. Only a sanitizer or a broken exit counts: a case may well fail."""
    image, _ = driver_image(config, mode, edits)
    n = drive(image)[3]
    for k in range(1, n + 1, max(1, n // 300)):
        v, code, _, _ = drive(image, LOOM_FAIL_ALLOC=k)
        yield f"driver, allocation {k} of {n} refused", v


def wraps(config, mode, edits=()):
    """Not a check: every unsigned wrap and changing conversion that clang can name in the M1 files, over the grants of all shapes. `config` is not used."""
    lab.CONFIGS["wraps"] = (["clang", "-O1", "-g", "-fsanitize=undefined,integer,implicit-conversion"], [])
    seen = collections.Counter()
    for name in SHAPES:
        image = compiled(m1_units(name, mode, edits), "wraps", mode)
        for w in range(FULL[name] + 2):
            for more in ({}, {"LOOM_FAIL_FWRITE": w + 1}):
                err = lab.run(image, wire(document(name, w, 2**70, "linked-exact"), True), **more)[2].decode(errors="replace")
                seen.update((Path(x.split(":")[0]).name, x.split(":")[1], x.split("runtime error: ")[1]) for x in err.splitlines() if "runtime error:" in x)
    for k, n in sorted(seen.items()):
        print("  ", n, *k)
    yield "wraps", None


PARTS = {"driver": driver, "driver-alloc": driver_alloc, "grants": grants, "alloc": alloc, "sink": sink, "wire": wire_faults, "wraps": wraps}
# (name, part that must see it, configs that can, edit)
PLANTS = [
    ("a frame leaks when its record can't be sent", "sink", "gcc-asan clang-asan", ("m1_runtime.c", "{ free(next); cancel(r, &e); return r->status; }", "{ cancel(r, &e); return r->status; }")),
    ("a pool box leaks when its natural has no storage", "alloc", "gcc-asan clang-asan", ("m1_admission.c", "if (s != NAT_OK) { m1_nat_clear(&b->payload); free(b); live_freed();", "if (s != NAT_OK) { m1_nat_clear(&b->payload); live_freed();")),
    ("the audit keeps its text when the second one has no storage", "driver-alloc", "gcc-asan clang-asan", ("m1_dev.c", "    free(w); free(c);\n", "    if (ok) { free(w); free(c); }\n")),
    ("a box is used after its end", "grants", "gcc-asan clang-asan", ("m1_runtime.c", "    ++box->refs; live_acquire();", "    live_acquire();")),
    ("too few limbs for a long numeral", "grants", "gcc-asan clang-asan", ("m1_nat.c", "1 + (length - 1) / 8", "1 + (length - 1) / 16")),
    ("a decimal text without its end", "grants", "clang-msan", ("m1_nat.c", "    s[length] = '\\0';\n", "")),
    ("a field of the event is not set", "grants", "clang-msan", ("m1_runtime.c", "    m1_event e = {.origin = id, .incoming = caller->activation};", "    m1_event e; e.origin = id; e.incoming = caller->activation; e.staged = NULL; e.available_after = (m1_nat){0};")),
    ("a shift by the width of the type", "grants", "gcc-asan clang-asan", ("m1_nat.c", "carry = v >> 32;", "carry = v >> (n.count > 1 ? 64 : 32);")),
    ("a freed block is not counted", "grants", "*", ("m1_runtime.c", "free(b); live_freed(); }", "free(b); }")),
    ("a failed record is taken as sent", "sink", "*", ("m1_records.c", "return ok ? M1_OK :", "return ok || l ? M1_OK :")),
    ("a full store is taken as a record", "alloc", "*", ("m1_records.c", "return ok ? M1_OK :", "return ok || l ? M1_OK :")),
    ("a grant of one too many", "grants", "*", ("m1_runtime.c", "if (m1_nat_zero(&r->w)) {", "if (m1_nat_zero(&r->w) && r->prefix) {")),
    ("a wire reader runs past the end", "wire", "gcc-asan clang-asan", ("child.c", "return w->next == w->end ? EOF : *w->next;", "return w->next == w->end + 1 ? EOF : *w->next;")),
    ("the driver's own case: a borrowed argument is released", "driver", "gcc-asan clang-asan clang-msan", ("m1_runtime.c", "if (f->borrowed[i] == t->ordinal) return invalid(r, \"argument still borrowed by frame\");", "(void)f, (void)i;")),
]


def main():
    a = argparse.ArgumentParser(); a.add_argument("config"); a.add_argument("--mode", default="production"); a.add_argument("--part", default="all")
    a = a.parse_args()
    if a.part == "plants":
        missed = 0
        for label, part, configs, edit in PLANTS:
            if edit[0] == "m1_dev.c" and a.mode != "development" or configs != "*" and a.config not in configs.split():
                continue
            begun = time.time()
            first = next(((c, v) for c, v in PARTS[part](a.config, a.mode, [edit]) if v), None)
            missed += first is None
            print(f"{'seen  ' if first else 'MISSED'} {part}: {label}: {first and (first[0] + ': ' + first[1])[:170]} ({time.time()-begun:.0f} s)")
        sys.exit(missed > 0)
    bad = False
    for part in [p for p in PARTS if p != "wraps"] if a.part == "all" else [a.part]:
        begun, runs, faults, count = time.time(), 0, [], collections.Counter()
        for label, v in PARTS[part](a.config, a.mode, **({"count": count} if part in ("alloc", "sink") else {})):
            runs += 1
            if v:
                faults.append((label, v))
        bad |= bool(faults)
        print(f"{a.config} {a.mode} {part}: {runs} judged, {len(faults)} faults, {time.time()-begun:.0f} s", dict(count) if count else "")
        for f in faults[:6]:
            print("   ", *f)
    sys.exit(bad)


if __name__ == "__main__":
    main()
