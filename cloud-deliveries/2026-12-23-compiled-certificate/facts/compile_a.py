from compile import *
u = units(); C = [n for n in u if n.endswith(".c")]
assert u["program.c"] == PRE + (docs.S / "c/0438/EXAMPLES/leaf.c").read_bytes()
A3, A2 = "#define LOOM_A3 1\n", "#define LOOM_A2 1\n"
trial("as it is", u, run=[LEAF])
trial("program.c without LOOM_A3", prefix(u, ["program.c"], A3, ""))
trial("program.c without LOOM_A2 and A3", prefix(prefix(u, ["program.c"], A3, ""), ["program.c"], A2, ""))
trial("all units without LOOM_A3", prefix(u, C, A3, ""))
for n in C:
    if n != "program.c": trial(n + " without LOOM_A3", prefix(u, [n], A3, ""))
for n in C: trial(n + " without LOOM_A1", prefix(u, [n], "#define LOOM_A1 1\n", ""))
trial("program.c with A1_OBSERVE (run gets members)", prefix(u, ["program.c"], A3, A3 + "#define A1_OBSERVE 1\n"))
trial("program.c with A1_FAIL_KIND (line, run)", prefix(u, ["program.c"], A3, A3 + "#define A1_FAIL_KIND 1\n#define A1_FAIL_AT 1\n"))
trial("program.c includes the development a1.h (own copy)", {**prefix(u, ["program.c"], '#include "a1.h"', '#include "b1.h"'), "b1.h": u["a1.h"].replace(b"#if 0\n#define A1_GUARD", b"#if 1\n#define A1_GUARD")})
trial("program.c -fpack-struct", u, extra={"program.c": ["-fpack-struct"]})
trial("program.c -fshort-enums", u, extra={"program.c": ["-fshort-enums"]})
D = "#define A1_DEPTH 64\n"
deep = witness.deep(125)
v = units(deep)
trial("deep, as it is", v, run=[deep])
trial("A1_DEPTH 65 in program.c only", prefix(v, ["program.c"], D, "#define A1_DEPTH 65\n"), run=[deep])
trial("A1_DEPTH 8 in m1_runtime.c only, leaf", prefix(u, ["m1_runtime.c"], D, "#define A1_DEPTH 8\n"), run=[LEAF])
trial("A1_DEPTH 8 in m1_runtime.c only, 62 frames deep", prefix(v, ["m1_runtime.c"], D, "#define A1_DEPTH 8\n"), run=[deep])
trial("A1_FILL 0 missing in program.c", prefix(u, ["program.c"], "#define A1_FILL 0\n", ""), run=[LEAF])
trial("-DLOCAL=2 before program.c", u, extra={"program.c": ["-DLOCAL=2"]})
trial("a system header's macro after a1.h: #define LOCAL LITERAL", edit(u, "program.c", '#include "a1.h"\n', '#include "a1.h"\n#define LOCAL LITERAL\n'), run=[LEAF])
trial("... #define false true after a1.h", edit(u, "program.c", '#include "a1.h"\n', '#include "a1.h"\n#undef false\n#define false true\n'), run=[LEAF])
