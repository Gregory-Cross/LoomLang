"""Shared parts of the checks of 0301: the starts, an image with a plant or an edit, one run as a comparable tuple.

Import only. TOOLS is the folder with compiled.py. No repository file changes: the check is an edit of a copied unit, and
healthy.py proves that this edit gives the bytes that `git apply` gives."""
import hashlib, json, pathlib, subprocess, sys
RUNTIME, NAT, M1, RECORDS = "m1_runtime.c", "m1_admission.c", "m1_nat.c", "m1_records.c"
FILL = '        m1_nat_width(&b->n,&b->width)!=NAT_OK) return fail(r,"digit fill");\n'
LINE = '    if (width!=b->width || e->request.c!=b->width) return fail(r,"digit width");\n'
CHECK = (RUNTIME, FILL, FILL + LINE)
PLANTS = ("A1", "A2", "A3", "A16_ROUND", "A16_COUNT")  # the frozen rows of these five plants need the wrong paid record
REPAIRED = (RUNTIME, FILL, FILL + "#if " + " && ".join("!defined(A1_PLANT_%s)" % p for p in PLANTS) + "\n" + LINE + "#endif\n")
OBSERVERS = ("ordinary", "linked-exact")
text = lambda d: d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()

def tools(folder):
    sys.path.insert(0, str(folder)); import compiled; return compiled

def add_check(edits):
    """The edits and the check. The check may stand beside an edit of the same text."""
    return tuple(edits) + (CHECK,)

def build(c, raw, mode="production", edits=(), plant=None, flags=("-O0",)):
    """As Compiler.build, and with a plant of the repository's own list."""
    if plant is None and flags == ("-O0",): return c.build(raw, mode, edits)
    units, _ = c.b.bundle(raw, mode, plant, 160 if mode == "development" else 0)
    for unit, old, new in edits:
        t = units[unit].decode(); assert t.count(old) == 1, old; units[unit] = t.replace(old, new).encode()
    key = hashlib.sha256(raw + repr((mode, edits, plant, flags)).encode()).hexdigest()[:20]
    if flags == ("-O0",):
        objects = [c.unit(units, n) for n in sorted(units) if n.endswith(".c")]
    else:
        folder = c.out / ("t" + key); folder.mkdir(exist_ok=True)
        for n, b in units.items(): (folder / n).write_bytes(b)
        objects = [str(folder / n) for n in sorted(units) if n.endswith(".c")]
    program = c.out / (key + ".plant")
    r = subprocess.run(["gcc", "-std=gnu11", *(flags if flags != ("-O0",) else ()), "-I", str(c.shim), *objects, "-o", str(program)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    return program

def repository(repo, group):
    """name, raw start. group: E3, E2, E1 (also the frozen starts of A-1 and E2)."""
    m2 = pathlib.Path(repo) / "compiler/m2"
    folders = {"E3": [m2 / "editions/E3" / x for x in ("mixed", "derived", "gaps", "prices")],
               "E2": [m2 / "editions/E2/mixed", *(m2 / "frozen/A1/addenda" / x / "starts" for x in ("E2-A2A", "E2-A2B"))],
               "E1": [m2 / "editions/E1/mixed", *sorted((m2 / "frozen/A1").glob("batch-*/starts")),
                      *(p for p in sorted((m2 / "frozen/A1/addenda").glob("*/starts")) if "E2" not in str(p))]}[group]
    seen = {}
    for folder in folders:
        for f in sorted(folder.glob("*.json")):
            raw = f.read_bytes(); seen.setdefault(raw, str(f.relative_to(m2)))
    return [(n, raw) for raw, n in seen.items()]

def start(pool, sites, root, w, c, offered=None, name="s", schedule="no-external-interruption", select=None, definitions=None):
    """One start of edition 3. pool: label -> natural or entry. The entry d has one parameter p."""
    d = definitions or {"d": dict(parameters=["p"], root=root, sites=sites)}
    return dict(admissions={"h0": offered or next(iter(pool))}, batch="E3", builtin_pool=["e", "none"],
        context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3a-pair"),
                     export="b", program="P", schedule=schedule, scope="serial-root"),
        declarations=[], grant=dict(C=c, W=w), offered=["h0"],
        pool=dict(pool, e=["tuple", []], none=["case", "option", 2, 0, "e"]),
        program=dict(definitions=d, entry="d"), selection=select or ["d", root, 1], start=name)

def pair(op, x, y, w=10**9, c=10**9, name="s", schedule="no-external-interruption", shared=False):
    """x op y with literals. Equal values are one pool entry, so both reads give one block. shared: one written child for both."""
    pool = {"x": x} if x == y else {"x": x, "y": y}
    sites = {"n0": ["prim", op, ["n1", "n1" if shared else "n2"]], "n1": ["literal", "x"]}
    if not shared: sites["n2"] = ["literal", "x" if x == y else "y"]
    return start(pool, sites, "n0", w, c, name=name, schedule=schedule)

def seen(t, program, c, raw):
    """Both observers: (exit, stdout, stderr, live line). The live line has no time and no address."""
    return [t.run(program, c.wire(raw, o)) for o in OBSERVERS]

def reference(exe, raw, observer):
    """As compiled.reference, with the fixture key of the starts of edition 1."""
    raw = raw.rstrip(b"\n"); d = json.loads(raw); key = (d.get("fixture_key") or d["batch"] + "/" + d["start"]) + ("/" + d["reading"] if d.get("reading") else "")
    r = subprocess.run([str(exe), key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace")

def same(a, b): return a[0] == b[0] and a[1] == b[1]
