#!/usr/bin/env python3
"""holes.py CLONE NEW_FOLDER : two kinds of C text that the delivered `accepts` takes and the compiler never writes, and what the real runtime does with them (Linux, gcc).
CLONE has reference/lean/E4-text with `textcheck4` built. 1: a choice declared twice. 2: a driver's array with a size that C reads otherwise."""
import copy, json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
R, D = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
M, F = R / "compiler/m2", R / "reference/lean/E4-text"
sys.path.insert(0, str(M / "machine"))
import a1_bundle, a1_emit
TC = str(F / ".lake/build/bin/textcheck4")
raw = lambda d: (json.dumps(d, ensure_ascii=False) + "\n").encode()
said = lambda *a: subprocess.run([TC, *map(str, a)], capture_output=True, text=True).stdout.split("\n")[0].split(" /")[0]
digest = lambda b: a1_emit.prepare(b, "ordinary")[2]["subject"].encode()

def image(name, by, doc, edit, *flags):
    """The text that the compiler writes for `by`, changed, as the text of `doc`."""
    d = D / name; d.mkdir(parents=True)
    units = a1_bundle.bundle(by, "production", None, 0)[0]
    units["program.c"] = edit(units["program.c"])
    for n, b in units.items(): (d / n).write_bytes(b)
    t = units["program.c"]; (d / "text").write_bytes(t[t.index(b'#include "a1.h"'):]); (d / "doc").write_bytes(doc); (d / "list").write_text(f"{d}/doc {d}/text\n")
    p = subprocess.run(["gcc", "-w", *(flags or ["-O2"]), "-I" + str(M / "editions/E3/tests/linux"), "-I" + str(d), "-o", str(d / "image"), *map(str, d.glob("*.c"))], capture_output=True, text=True)
    assert not p.returncode, p.stderr[-900:]
    print(f"{name}: textcheck4 says: {said(d / 'list')}")
    return d

def run(d, start):
    wire = a1_emit.prepare(start, "ordinary")[1]; (d / "offer").write_bytes(wire); (d / "begins").write_text(f"{d}/offer {d}/text\n")
    r, w = os.pipe(); p = subprocess.run([str(d / "image")], input=wire, capture_output=True, pass_fds=(w,), env={"LOOM_M1_READY": str(w)}); os.close(r); os.close(w)
    last = json.loads(p.stdout.splitlines()[-1]) if p.stdout else {}
    err = next((l for l in p.stderr.decode().splitlines() if l.strip("= ")), "")[:110]
    print(f"    exit {p.returncode}, last line {last.get('kind')} {last.get('report', {}).get('cause', '')}{str(last.get('projection', {}).get('result', ''))[:60]} {err} | Begins.lean says: {said('--begins', d / 'begins')}")

base = dict(batch="b", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
    program=dict(entry="main", definitions=dict(main=dict(parameters=["x"], root="r", sites=dict(r=["local", "main.x"])))), declarations=[["p", 2], ["q", 3]], pool=dict(one=1, input=["case", "p", 2, 0, "one"]), admissions=dict(h="input"), offered=["h"], grant=dict(W=1000, C=1000), selection=["main", "r", 1], builtin_pool=[])
two = copy.deepcopy(base); two["declarations"][1][0] = "p"
d = image("choice-twice", raw(base), raw(two), lambda t: t.replace(digest(raw(base)), digest(raw(two))).replace(b'{"q","3"}', b'{"p","3"}'))
for k in (2, 3):
    two["pool"]["input"][2] = k; print(f"  input of the choice p with {k} alternatives"); run(d, raw(two))
turns = (F / "texts/turns.json").read_bytes()
run(image("as-written", turns, turns, lambda t: t), turns)
for n in (1, 2):
    size = lambda t: t.replace(b"cell pass[2];", b"cell pass[%d];" % (2**64 + n)).replace(b"given,pass,2)", b"given,pass,%d)" % (2**64 + n))
    run(image(f"room-2^64+{n}", turns, turns, size), turns)
run(image("room-2^64+1-sanitized", turns, turns, lambda t: t.replace(b"cell pass[2];", b"cell pass[%d];" % (2**64 + 1)).replace(b"given,pass,2)", b"given,pass,%d)" % (2**64 + 1)), "-O1", "-fsanitize=address"), turns)
