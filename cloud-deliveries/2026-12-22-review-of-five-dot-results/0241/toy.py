"""Shared by check_kinds.py: a harmless toy for the image check, made on Linux.

The project's own printer makes program.c for starts of a1_jumps.json. The local gcc compiles it at -O0 with the
Windows calling convention (-mabi=ms), text only: nothing is linked and nothing is run. A record like the reader's is
made from that text (functions, frames, calls), and the image check's own functions compare it with the plan.
This does not test the reader, the decoder, the linker, or the real mingw compiler."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
M2 = Path(__file__).resolve().parents[3] / "compiler/m2"
sys.path[:0] = [str(M2 / "machine")]
import a1_bundle, a1_emit, arms, calls
import check_image as CI

STARTS = {}
for row in json.loads((M2 / "development/a1_jumps.json").read_bytes()):
    STARTS[row["name"]] = row["start"] if "start" in row else dict(STARTS[row["of"]], grant=row["grant"], start=row["name"])
GCC = ["gcc", "-std=c11", "-O0", "-fno-inline", "-mabi=ms", "-fno-pic", "-fno-pie", "-fcf-protection=none",
       "-fno-stack-protector", "-fno-asynchronous-unwind-tables", "-w", "-S", "program.c", "-o", "program.s"]


def raw(name):
    return a1_emit.encode(STARTS[name])


def compiled(name, edits=(), function=None):
    """The assembly text, after replacing text in one function of the printed C (each old text must occur once there)."""
    units, _ = a1_bundle.bundle(raw(name), "production", None, 0)
    text = units["program.c"].decode()
    if edits:
        head = text.index({"root": " m1_status root(run *r) {"}.get(function, " bool %s(run *r," % function))
        end = text.index("\n}\n", head)
        body = text[head:end]
        for old, new in edits:
            assert body.count(old) == 1, (name, function, old, body.count(old))
            body = body.replace(old, new)
        text = text[:head] + body + text[end:]
    with tempfile.TemporaryDirectory() as d:
        for n, b in units.items():
            if n.endswith(".h"):
                Path(d, n).write_bytes(b)
        Path(d, "program.c").write_text(text)
        done = subprocess.run(GCC, cwd=d, capture_output=True, text=True, timeout=60)
        assert not done.returncode, done.stderr[-1500:]
        return Path(d, "program.s").read_text()


def functions(assembly):
    """Each function's lines, without what ELF adds."""
    found, name = {}, None
    kinds = set(re.findall(r"\.type\s+([\w.]+), @function", assembly))
    for line in map(str.strip, assembly.splitlines()):
        if line[:-1] in kinds and line.endswith(":"):
            name = line[:-1]
            found[name] = []
        elif line.startswith(".size") and name:
            name = None
        elif name:
            found[name].append(line)
    return found


def record(assembly):
    """What the reader would report of a faithful image of this text. An address is the place of an instruction."""
    code = functions(assembly)
    at, spans, frames, edges = 0, {}, {}, []
    for name, lines in code.items():
        start, frame = at, 8
        for line in lines:
            if line.endswith(":") or line.startswith("."):
                continue
            if at < start + 6:  # the entry's own instructions, as the unwind directives name them
                if m := re.fullmatch(r"subq\s+\$(\d+), %rsp", line):
                    frame += int(m[1])
                frame += 8 * line.startswith("pushq")
            if line.split()[0] == "call":
                edges.append((at, line.split(None, 1)[1]))
            at += 1
        spans[name], frames[name] = (start, at), frame
    others = sorted({t for _, t in edges} - set(spans) - {"memset"})
    helpers = {t: (at + 10 * k + 10, at + 10 * k + 20) for k, t in enumerate(others)}
    place = {**{n: s[0] for n, s in spans.items()}, **{n: s[0] for n, s in helpers.items()}}
    named = lambda f: {n: s[0] for n, s in f.items()}
    return dict(owned_assembly={
        "program.o": dict(functions=spans, frames=frames, named_labels=named(spans),
                          control_edges=[dict(rva=a, operation="call", target_rva=place.get(t, -1)) for a, t in edges]),
        "m1_runtime.o": dict(functions=helpers, frames={}, named_labels=named(helpers), control_edges=[])},
        ranges=[dict(field="SizeOfStackReserve", actual=2 << 20, **{"class": "compared"})])


def planned(name, right):
    """The plan and manifest: calls, jumps and B from the program; frames and labels as measured on the right text."""
    r, made = raw(name), record(right)
    unit = made["owned_assembly"]["program.o"]
    called = a1_bundle.generated(r)
    frames = {f: unit["frames"][f] for f in called}
    plan = dict(a1=dict(mode="production"), objects={o: dict(symbols=dict.fromkeys(u["named_labels"], "code"))
                                                     for o, u in made["owned_assembly"].items()})
    return plan, dict(frames=frames, S_fill=0, calls=called, jumps=a1_bundle.jumping(r), B=a1_bundle.stack_bound(frames, called)), a1_bundle.call_sites(r)


def image_check(name, right, text):
    """The order of check_image.main after the reader. "passes", or the name of the refusal."""
    plan, manifest, sites = planned(name, right)
    made = record(text)
    # The reader finds the same functions of the runtime whatever this unit calls.
    first = record(right)["owned_assembly"]["m1_runtime.o"]
    for n in plan["objects"]["m1_runtime.o"]["symbols"]:
        made["owned_assembly"]["m1_runtime.o"]["named_labels"].setdefault(n, first["named_labels"][n])
    try:
        CI.planned_labels(plan, made)
        CI.planned_frames(plan, manifest, made)
        CI.planned_bound(plan, manifest, made)
        CI.planned_jumps(plan, manifest, made, text.replace("\t.size", "\t.seh_endproc\n\t.size"), sites)
        CI.planned_reserve(plan, manifest, made)
    except CI.GateError as error:
        return "refused: " + error.record["check"]
    return "passes"
