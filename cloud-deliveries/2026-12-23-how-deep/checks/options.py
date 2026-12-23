"""What do the other ways cost?        LOOM_OLD=COPY LOOM_TREE=COPY python3 -B options.py [PART]
Seconds are the least of several runs, the stream goes to a file in memory (LOOM_WORK should lie on a tmpfs for steady numbers)."""
import json, os, re, subprocess, sys
import lab, programs
SPARE = [("a1.h", "    size_t level;   /* frames from the root, which is 1 */\n", "    size_t level;   /* frames from the root, which is 1 */\n    size_t wide;\n")]


PLAIN = lab.edited


def least(program, offer, times=5, **more):
    got = [lab.run(program, offer, **more) for _ in range(times)]
    return min(g["cpu"] for g in got), got[0]


def ordinary():
    """Programs that stay above 64 neither way: does the patch cost them anything? One process for each side, since the compiler's modules have one name."""
    cases = dict(tree=programs.tree(9), loop=programs.loop(1500), chain=programs.chain(60), both=programs.both(60), rules=__import__("make_deep").cases(60, True))
    for name, d in cases.items():
        data = lab.raw(d)
        for level in ("-O0", "-O2"):
            t, g = least(lab.image(data, full=True, level=level)[0], lab.a1_emit.prepare(data, "ordinary")[1], 9)
            print(json.dumps([name, level, round(t, 3), g["out"].count(b"\n"), lab.closed(g["live"])]), flush=True)


def deep():
    """The limit alone, with the runtime as it was, against the runtime of the patch: the same depth, the same bytes."""
    for name, d in dict(lets=__import__("make_deep").lets(800), lets2=__import__("make_deep").lets(400), chain=programs.chain(400), subject=programs.subject(400)).items():
        data = lab.raw(d)
        if os.environ["LOOM_SIDE"] == "old":
            for m in (lab.a1_emit, lab.a1_bundle, sys.modules["calls"] if "calls" in sys.modules else __import__("calls")):
                m.DEPTH = 2100
            program = lab.image(data)
        else:
            program = lab.image(data, depth=2100)
        t, g = least(program, lab.a1_emit.prepare(data, "ordinary")[1], 1)
        import hashlib
        print(json.dumps([name, "-O0", round(t, 3), g["out"].count(b"\n"), hashlib.sha256(g["out"]).hexdigest()[:12]]), flush=True)


def own(units, depth):
    """Cells and activations in an array of the image's own. What stays on the machine stack is the pass array, the arguments and what gcc keeps."""
    text = units["program.c"].decode()
    wide = max(int(n) for n in re.findall(r"^cell frame\[(\d+)\]", text, re.M))
    text = re.sub(r"^cell frame\[(\d+)\]=\{0\}; activation f=\{\.cells=frame\};", lambda m: f"cell *frame=own_cells; memset(frame,0,{m[1]}*sizeof *frame); activation *f=own_frames; *f=(activation){{.cells=frame,.wide={m[1]}}};", text, flags=re.M)
    text = re.sub(r"^cell frame\[(\d+)\]=\{0\};\nactivation f=\{(.*?),\.level=caller->level\+1\};",
                  lambda m: f"cell *frame=caller->cells+caller->wide; memset(frame,0,{m[1]}*sizeof *frame);\nactivation *f=caller+1; *f=(activation){{{m[2]},.level=caller->level+1,.wide={m[1]}}};", text, flags=re.M)
    text = text.replace("&f,", "f,").replace("&f)", "f)")
    text = text.replace('#include "a1.h"\n', f'#include "a1.h"\n#include <string.h>\nstatic cell own_cells[{wide * depth}]; static activation own_frames[{depth}];\n', 1)
    units["program.c"] = text.encode()
    return PLAIN(units, SPARE)


THREAD = [("m1_runtime.c", "    else status=a1_root(&r);\n", "    else { pthread_attr_t a; pthread_t t; pthread_attr_init(&a); pthread_attr_setstacksize(&a,OWN_STACK); if (pthread_create(&t,&a,whole,&r)) abort(); void *s; pthread_join(t,&s); status=(m1_status)(intptr_t)s; }\n"),
          ("m1_runtime.c", "m1_status m1_program_run(const m1_offer *o,FILE *sink,const char **why) {\n", "#include <pthread.h>\n#include <stdlib.h>\n#define OWN_STACK (256u<<20)\nstatic void *whole(void *r) { return (void *)(intptr_t)a1_root(r); }\nm1_status m1_program_run(const m1_offer *o,FILE *sink,const char **why) {\n")]


def ways():
    """The same programs with the frames of today, with cells and activations in an array, and on a thread that has 256 MiB of its own."""
    plain = lab.edited
    for name, d in dict(tree=programs.tree(9), lets=__import__("make_deep").lets(2000), nothing=programs.nothing(0)).items():
        data = lab.raw(d); depth = 2100
        for way in ("machine stack", "own array", "own thread"):
            lab.edited = (lambda units, edits: own(units, depth)) if way == "own array" else (lambda units, edits: plain(units, THREAD)) if way == "own thread" else plain
            units = lab.edited(lab.a1_bundle.bundle(data, "production", None, 0, depth=depth)[0], ())
            frames, windows = lab.sizes(units), None
            if way != "own thread":
                windows = max(lab.sizes(units, lab.WIN).values())
            for level in ("-O0", "-O2"):
                t, g = least(lab.image(data, depth=depth, level=level), lab.a1_emit.prepare(data, "ordinary")[1], 5)
                print(f"{name:8} {way:14} {level} {t:.3f} s, largest frame {max(frames.values())} (Windows {windows}), {g['out'].count(bytes([10]))} lines, exit {g['exit']}, account closes: {lab.closed(g['live'])}", flush=True)
    lab.edited = lambda units, edits: plain(units, THREAD)
    data = lab.raw(programs.nothing(0))
    for depth in (10000, 40000):
        t, g = least(lab.image(data, depth=depth), lab.a1_emit.prepare(data, "ordinary")[1], 1)
        print(f"nothing on a thread, limit {depth}: {t:.2f} s, {g['out'].count(bytes([10]))} lines, {len(g['out'])} bytes, {lab.ending(g['out'])}, account closes: {lab.closed(g['live'])}", flush=True)
    lab.edited = plain


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else ""
    if part in ("ordinary", "deep") and "LOOM_SIDE" in os.environ:
        globals()[part](); sys.exit()
    for p in ("ordinary", "deep") if not part else (part,) if part != "ways" else ():
        sides = [[json.loads(x) for x in subprocess.run([sys.executable, "-B", __file__, p], env=dict(os.environ, LOOM_SIDE=s, LOOM_TREE=t), stdout=subprocess.PIPE, check=True, text=True).stdout.splitlines()]
                 for s, t in (("old", os.environ["LOOM_OLD"]), ("new", os.environ["LOOM_TREE"]))]
        for a, b in zip(*sides, strict=True):
            print(f"{p}: {a[0]:8} {a[1]} before {a[2]:7.3f} s, after {b[2]:7.3f} s, {b[3]} lines, the same: {a[3:] == b[3:]}", flush=True)
    if part in ("", "ways"):
        ways()
