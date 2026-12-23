"""What is left when the check fires: address and undefined sanitizer, valgrind, live line, records, compile warnings and cost.

usage: python3 -B stop_place.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH"""
import json, pathlib, re, subprocess, sys
import widths as K
repo, exe, tools, shim, scratch = sys.argv[1:]
T = K.tools(tools); C = T.Compiler(repo, shim, pathlib.Path(scratch) / "place")
SAN = ("-g", "-O1", "-w", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined")
R, N = K.RUNTIME, K.NAT; SET = "    e->request.c=width;\n"
BIG = [(R, SET, "    width+=64;\n" + SET)]; SMALL = [(R, SET, "    width=width>1?width-1:1;\n" + SET)]; WORD = [(R, SET, "    width=width>32?width-32:1;\n" + SET)]
PRICE = [(R, SET, "    e->request.c=width+1;\n")]; ZERO = [(R, SET, "    width=0;\n" + SET)]
v = (1 << 64) - 1
sites = {"n1": ["literal", "x"], "n2": ["literal", "y"], "n4": ["literal", "x"], "n5": ["literal", "x"], "t": ["tuple", ["n4", "n5"]],
         "a": ["prim", "add", ["n1", "n2"]], "r": ["tuple", ["t", "a"]], "z": ["literal", "x"], "o": ["let", "z", "r"]}  # owners live: a binder, a tuple, two operands
nested = K.start({"x": v, "y": 5}, sites, "o", 10**6, 10**6, select=["d", "a", 1])
twice = K.start({"x": 5, "y": 1}, {"n1": ["literal", "x"], "n2": ["literal", "y"], "a": ["prim", "sub", ["n1", "n2"]], "n3": ["literal", "y"], "b": ["prim", "add", ["a", "n3"]]}, "b", 10**6, 10**6)
cases = [("healthy", ()), ("64 bits too much", BIG), ("one bit too few", SMALL), ("one word too few", WORD), ("only the price", PRICE), ("width 0", ZERO)]
for title, doc in (("nested", nested), ("twice", twice), ("sub 2^64-1 - 5", K.pair("sub", v, 5))):
    raw = K.text(doc)
    for name, edits in cases:
        for mode in ("production", "development") if title == "nested" else ("production",):
            for check in (False, True):
                e = tuple(edits) + ((K.CHECK,) if check else ())
                p = K.build(C, raw, mode, e, flags=SAN); a = T.run(p, C.wire(raw, "linked-exact")); live = a[3]; ref = K.reference(exe, raw, "linked-exact")[1]
                counts = {k: live.get(k) for k in ("status", "blocks_allocated", "blocks_freed", "final_acquired", "final_released", "held_before_close", "residual_blocks") if k in live}
                bad = "SANITIZER" if re.search("Sanitizer|runtime error", a[2]) else "clean"
                print("%-15s %-17s %-11s check %-5s exit %d %s stderr %r records %d of %d prefix %s projection %s %s" % (title, name, mode, check, a[0], bad, a[2].strip()[:60], a[1].count(b"\n"), ref.count(b"\n"), ref.startswith(a[1]), b"public-projection" in a[1], counts))
raw = K.text(nested)
for name, edits in cases[:3]:
    p = K.build(C, raw, "production", tuple(edits) + (K.CHECK,)); inner = pathlib.Path(scratch) / "vg.sh"
    inner.write_text('#!/bin/sh\nexec /usr/bin/valgrind -q --leak-check=full --show-leak-kinds=all --errors-for-leak-kinds=all --error-exitcode=99 %s\n' % p); inner.chmod(0o755)
    a = T.run(inner, C.wire(raw, "linked-exact")); print("valgrind,", name, "exit", a[0], repr(a[2].strip()[:200]))
warn = ["-std=c11", "-Wall", "-Wextra", "-O2"]
for flavour in (("production", K.text(nested)), ("development", K.text(nested))):
    for check in (False, True):
        units, meta = C.b.bundle(flavour[1], flavour[0], None, 160 if flavour[0] == "development" else 0)
        if check: units[R] = units[R].replace(K.FILL.encode(), (K.FILL + K.LINE).encode())
        folder = pathlib.Path(scratch) / ("w" + flavour[0] + str(check)); folder.mkdir(exist_ok=True)
        for n, b in units.items(): (folder / n).write_bytes(b)
        for cc in ("gcc", "clang"):
            r = subprocess.run([cc, *warn, "-D_GNU_SOURCE", "-I", str(shim), "-c", R, "-o", "r.o"], cwd=folder, capture_output=True, text=True)
            size = subprocess.run(["size", "r.o"], cwd=folder, capture_output=True, text=True).stdout.split()[6] if not r.returncode else "?"
            print("warnings", flavour[0], cc, "check", check, "exit", r.returncode, "warnings", sorted(set(re.findall(r"\[-W[a-z0-9=-]+\]", r.stderr))), r.stderr.count("warning:"), "text", size)
# cost: 800 sums of a small program, instructions by callgrind
sites, names = {}, []
for i in range(400):
    a, b, c = "a%d" % i, "b%d" % i, "s%d" % i; sites.update({a: ["literal", "x"], b: ["literal", "y"], c: ["prim", "add" if i % 2 else "sub", [a, b]]}); names.append(c)
sites["r"] = ["tuple", names]; raw = K.text(K.start({"x": 5, "y": 3}, sites, "r", 10**9, 10**9)); got = []
for e in ((), (K.CHECK,)):
    p = K.build(C, raw, "production", e, flags=("-O2", "-w")); inner.write_text('#!/bin/sh\nexec /usr/bin/valgrind --tool=callgrind --callgrind-out-file=/dev/null %s\n' % p)
    a = T.run(inner, C.wire(raw, "ordinary")); assert a[0] == 0; got.append(int(re.search(r"Collected : (\d+)", a[2])[1]))
print("cost: instructions of 400 Add and Sub events without %d, with %d, difference %d (%.5f %%), %.1f for each event" % (*got, got[1] - got[0], 100 * (got[1] - got[0]) / got[0], (got[1] - got[0]) / 400))
