"""The gate's own functions on a real Windows image of `pass-on`, with GCC 13.2 in place of the pinned 16.2.
python whole_gate.py NEW_FOLDER.   Real: a1_bundle.finish, production_profile.edition (every hash of units, manifest and build report), parse_map,
link_bytes, collect, compare_source, check_unwind, control_edges, and check_image.main with all that it calls but `decode`.
In place of `decode` stands the loop over the units of production.compare_production, and objdump's text in dumpbin's spelling."""
import env, sys, json, re, subprocess, hashlib
from pathlib import Path
import a1_hand as H, a1_bundle as A, a1_emit
import check_image as CI
import production as P, production_profile as PP
from image import PE, COFF, GateError, digest
from assembly import dump_rows, FIRST
from production_objects import parse_map
out = Path(sys.argv[1]).resolve(); out.mkdir()
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror",
         "-mmemset-strategy=libcall:-1:noalign"]  # else 13.2 clears a frame by `rep stosq`, which the reader refuses and 16.2 does not write
raw = a1_emit.encode(H.STARTS["pass-on"])
def run(cwd, *a):
    p = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True)
    if p.returncode: raise SystemExit(" ".join(map(str, a)) + "\n" + p.stderr[-1500:])
    return p.stdout
def bind(p): b = Path(p).read_bytes(); return dict(path=str(p), bytes=len(b), sha256=digest(b))
UNITS = P.UNITS

def ms(text):
    """objdump -M intel in the spelling that dumpbin has."""
    rows = []
    for line in text.splitlines():
        m = re.match(r"\s*([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t?(.*)$", line)
        if not m or not m[3]: continue
        body = m[3]
        far = re.search(r"# ([0-9a-f]+)", body)
        body = re.sub(r"\s*(#|<).*$", "", body)
        if far: body = re.sub(r"\[rip[^\]]*\]", "[%sh]" % far[1].zfill(16), body)
        op, _, rest = body.partition(" ")
        while op in ("cs", "data16", "rep", "ds", "repz", "bnd", "rex.w"): op, _, rest = rest.strip().partition(" ")
        rest = rest.strip()
        if op == "xchg" and rest == "ax,ax": op = "nop"
        op = {"movabs": "mov"}.get(op, op)
        if op == "mul" and "," not in rest: rest = "rax," + rest  # dumpbin names it
        rest = re.sub(r"0x([0-9a-f]+)", lambda k: "0" + k[1].upper() + "h", rest)
        row = "  %s: %s  %s  %s" % (m[1].zfill(16).upper(), m[2].strip().upper(), op, rest)
        if FIRST.fullmatch(row): rows.append(row)  # else a prefix alone, in the C runtime
    return ("\n".join(rows) + "\n").encode("ascii")

def build(name, edit=None):
    """A build report of the seven units, linked. edit: a change of the assembly that the compiler gave, before the assembler reads it."""
    at = out / name; at.mkdir()
    units, manifest = A.bundle(raw, "production", None, 0)
    for n, b in units.items(): (at / n).write_bytes(b)
    run(at, env.GCC, *FLAGS, "-S", "program.c", "-o", "program.s")
    frames, f = {}, None
    for line in (at / "program.s").read_text().splitlines():
        w = line.split()
        if w[:1] == [".seh_proc"]: f = w[1]; frames[f] = 8
        elif w[:1] == [".seh_pushreg"]: frames[f] += 8
        elif w[:1] == [".seh_stackalloc"]: frames[f] += int(w[1])
    frames = {k: v for k, v in frames.items() if CI.GENERATED.fullmatch(k)}
    units, manifest = A.finish(raw, "production", None, frames, 0)
    for n, b in units.items(): (at / n).write_bytes(b)
    for u in UNITS:
        run(at, env.GCC, *FLAGS, "-MD", "-MF", u + ".d", "-S", u + ".c", "-o", u + ".s")
        if edit and u == "program":
            old = (at / "program.s").read_text(); new = edit(old); assert new != old
            (at / "program.s").write_text(new)
        run(at, env.GCC, "-c", u + ".s", "-o", u + ".o")
    run(at, env.GCC, "-fno-lto", "-fno-use-linker-plugin", *(u + ".o" for u in UNITS), "-Wl,-Map,program.map,--cref,--no-insert-timestamp", "-o", "program.exe")
    return at, manifest, frames

def plan_of(at, manifest, frames, image, exe):
    (at / "source.json").write_bytes(raw); (at / "expected").write_bytes(b""); (at / "manifest.json").write_text(json.dumps(manifest))
    def deps(u):
        words = (at / (u + ".d")).read_text().replace("\\\n", " ").split(":", 1)[1].split()
        return [bind(at / w if not w.startswith("/") else w) for w in words]
    report = dict(format="m1-integrated-build-1", outputs={"program.exe": bind(exe), "program.map": bind(at / "program.map"), **{u + e: bind(at / (u + e)) for u in UNITS for e in (".s", ".o")}},
                  inputs={u: bind(at / (u + ".c")) for u in UNITS}, units={u: dict(dependencies=deps(u)) for u in UNITS})
    (at / "report.json").write_text(json.dumps(report))
    objects = {u + ".o": dict(symbols={}) for u in UNITS}
    for u in UNITS:
        text = (at / (u + ".s")).read_text()
        procs = set(re.findall(r"\.seh_proc\t(\S+)", text))
        objects[u + ".o"]["symbols"] = {n: "code" if n in procs else "data" for n in re.findall(r"^([A-Za-z_][\w.$]*):", text, re.M)}
    return dict(format="m1-machine-plan-1", image=bind(exe), build=bind(at / "report.json"), objects=objects, input_transport="M2-offer-1", subject=dict(sha256=manifest["subject"]),
                g2=dict(image_sha256=digest(exe.read_bytes()), manifest=bind(at / "manifest.json"), variant="v", observer="ordinary", control=None, arm=None, answer=PP.ONLINE),
                a1=dict(source=bind(at / "source.json"), mode="production", plant=None, frames=frames, S_fill=0, descriptor=manifest["descriptor"], variant="v", observer="ordinary", answer=PP.ONLINE))

def decode(plan, _):
    """production.compare_production's loop over the units, on the same functions."""
    report = json.loads(CI.checked_file(plan["build"]))
    data = CI.checked_file(plan["image"]); pe = PE(data)
    rows = dump_rows(ms(run(out, env.OBJDUMP, "-d", "-M", "intel", "--insn-width=15", "-j", ".text", plan["image"]["path"])), pe.base)
    parts, symbols, loads, fills = parse_map(CI.checked_file(report["outputs"]["program.map"]), pe.base)
    relocs, ex = set(pe.relocations()), {}
    start, length = pe.dirs[3]
    for offset in range(0, length, 12):
        b, e, u = pe.values(start + offset, "<III"); ex[b] = (e, u)
    imports, units = pe.imports(), {}
    objs = {u + ".o": COFF(CI.checked_file(report["outputs"][u + ".o"])) for u in UNITS}
    owns = {o: {p["section"]: p for p in parts if p["owner"] == o and p["rva"] >= 0} for o in objs}
    for u in WANTED:
        owner = u + ".o"; own = owns[owner]
        source = CI.checked_file(report["outputs"][u + ".s"])
        text, _ = P.link_bytes(pe, objs[owner], own[".text"], own, symbols, relocs, {})
        trace = P.collect(source, objs[owner], own, rows, pe, owner, text, symbols, ex)
        labels, code, literals, functions, unwind, cursor = trace
        got = P.compare_source(pe, owner, trace, own, symbols, ex)
        P.check_unwind(pe, functions, unwind, ex)
        got["control_edges"] = P.control_edges(code, labels, symbols, rows, functions, imports, pe, relocs, [], set())
        units[owner] = got
    for owner in sorted(objs.keys() - units.keys()):  # of these only the places of the functions are asked for
        kinds = plan["objects"][owner]["symbols"]
        units[owner] = dict(functions={n: [symbols[n], symbols[n] + 1] for n, k in kinds.items() if k == "code" and n in symbols}, frames={}, named_labels=dict.fromkeys(kinds, 0), control_edges=[])
    nt = int.from_bytes(data[60:64], "little")
    return dict(status="MATCH", owned_assembly=units, instructions=len(units["program.o"]["control_edges"]), ranges=[dict(field="SizeOfStackReserve", actual=int.from_bytes(data[nt + 24 + 72:nt + 24 + 80], "little"), **{"class": "compared"})])
WANTED = sys.argv[2:] or ["program", "m1_nat", "m1_runtime", "live"]  # in the others 13.2 writes sections of the C library's headers, which this loop has no place for

def gate(name, plan):
    path, receipt = out / (name + ".plan.json"), out / (name + ".receipt.json")
    path.write_text(json.dumps(plan))
    CI.decode, sys.argv = decode, ["check_image.py", str(path), digest(path.read_bytes()), str(out / "x"), str(receipt)]
    code = CI.main(); got = json.loads(receipt.read_text())
    print("%-62s %d %s %s" % (name, code, got["status"], {k: got[k] for k in ("check", "symbol", "unit", "actual", "expected", "rva") if k in got} or "taken"), flush=True)

CARRY = "\tcall\ta1_carry\n"
OPEN = "\tleaq\t-80(%rbp), %r8\n\tmovq\t40(%rbp), %rcx\n"
def skip(t):
    assert t.count(CARRY) == 1 and t.count(OPEN) == 1
    return t.replace(OPEN, "\tcmpq\t$3, 32(%rbp)\n\tje\t.L9\n" + OPEN)
def in_driver(old, new):
    def edit(t):
        a = t.index("\ngroup_1:"); b = t.index(".seh_endproc", a)
        assert old in t[a:b], old
        return t[:a] + t[a:b].replace(old, new, 1) + t[b:]
    return edit
NO = "\tje\t.L5\n\tmovl\t$0, %eax\n"
healthy = build("healthy")
gate("healthy", plan_of(*healthy, None, healthy[0] / "program.exe"))
wrong = build("carry-skipped", skip)
# (a) the image of the changed text beside the text, objects, map and frames of the unchanged one; every hash is made anew, so that only the reading can see it
gate("a: image changed, text not, hashes made anew", plan_of(*healthy, None, wrong[0] / "program.exe"))
# (a) one byte of a jump's distance
raw_exe = bytearray((healthy[0] / "program.exe").read_bytes())
pe = PE(bytes(raw_exe)); sym = parse_map((healthy[0] / "program.map").read_bytes(), pe.base)[1]
dump = run(out, env.OBJDUMP, "-d", healthy[0] / "program.exe")
at = next(int(m[1], 16) for m in re.finditer(r"^\s*([0-9a-f]+):\t[^\t]*\tjne ", dump[dump.index("<group_1>:"):], re.M))
raw_exe[pe.offset(at - pe.base + 1, 1)] ^= 4
(healthy[0] / "patched.exe").write_bytes(raw_exe)
gate("a: one byte of a branch patched, hashes made anew", plan_of(*healthy, None, healthy[0] / "patched.exe"))
stale, good = plan_of(*healthy, None, healthy[0] / "program.exe"), (healthy[0] / "program.exe").read_bytes()
(healthy[0] / "program.exe").write_bytes(raw_exe)
gate("a: the same, hashes of the good image", stale)
(healthy[0] / "program.exe").write_bytes(good)
import shutil  # (a) object, map and image changed, only the assembly is the old one
half = out / "half"; shutil.copytree(wrong[0], half); shutil.copy(healthy[0] / "program.s", half / "program.s")
gate("a: image, object and map changed, assembly not", plan_of(half, *wrong[1:], None, half / "program.exe"))
gate("b: the carry is jumped over, text and image agree", plan_of(*wrong, None, wrong[0] / "program.exe"))
for name, edit in (
        ("b: the way of a refusal may turn for ever", in_driver(NO, "\tje\t.L5\n.L990:\n\tcmpq\t$0, 32(%rbp)\n\tjne\t.L990\n\tmovl\t$0, %eax\n")),
        ("b: one way of a refusal leaves without its answer", in_driver(NO, "\tje\t.L5\n\tcmpq\t$0, 32(%rbp)\n\tjne\t.L10\n\tmovl\t$0, %eax\n")),
        ("b: the answer of a1_lost is written over", in_driver("\tcall\ta1_lost\n", "\tcall\ta1_lost\n\tmovl\t$1, %eax\n")),
        ("b: the carry has room for 2 and not 3", in_driver("\tmovq\t$3, 32(%rsp)\n", "\tmovq\t$2, 32(%rsp)\n")),
        ("b: the driver reads another member of the run", in_driver("\tmovq\t144(%rax), %rax\n", "\tmovq\t136(%rax), %rax\n"))):
    b = build(re.sub(r"\W+", "-", name), edit)
    gate(name, plan_of(*b, None, b[0] / "program.exe"))
def early(t):
    a = t.index("\ndefinition_1:"); b = t.index(".seh_endproc", a); body = t[a:b]
    i = body.index("\tcall\ta1_tail\n"); m = re.compile(r"\tj\w+\t(\.L\d+)\n").search(body, i)
    ends = re.search(r"\n(\.L\d+):\n(?:\taddq\t\$\d+, %rsp\n|\tsubq\t\$-128, %rsp\n|(?:\tpopq\t\S+\n)|\tleaq\t[^\n]*, %rsp\n)*\tret\n", body)[1]
    return t[:a] + body[:m.end()] + "\tcmpq\t$0, 32(%rbp)\n\tje\t.L991\n\tmovl\t$1, %eax\n\tjmp\t" + ends + "\n.L991:\n" + body[m.end():] + t[b:]
b = build("early", early)
gate("b: a paid call says yes without release and hand over", plan_of(*b, None, b[0] / "program.exe"))
def nothing(t):
    a = t.index("\ndefinition_1:"); b = t.index(".seh_endproc", a); body = t[a:b]
    i = body.index("\tcall\ta1_close\n") + len("\tcall\ta1_close\n")
    ends = re.search(r"\n(\.L\d+):\n(?:\taddq\t\$\d+, %rsp\n|\tsubq\t\$-128, %rsp\n|(?:\tpopq\t\S+\n)|\tleaq\t[^\n]*, %rsp\n)*\tret\n", body)[1]
    return t[:a] + body[:i] + "\tcmpq\t$0, 32(%rbp)\n\tje\t.L991\n\tmovl\t$1, %eax\n\tjmp\t" + ends + "\n.L991:\n" + body[i:] + t[b:]
b = build("nothing", nothing)
gate("b: a definition says yes before its first step", plan_of(*b, None, b[0] / "program.exe"))
