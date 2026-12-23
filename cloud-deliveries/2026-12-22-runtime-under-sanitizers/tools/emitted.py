"""The emitted C itself.  python emitted.py
1. Every start of the repository and every program of own.py: program.c with the team's flags, gcc -std=c11 -O0 -Wall -Wextra -Werror, syntax only.
2. Names of edition 3 with marks that mean something to C: the names in the records must be the names of the start."""
import collections, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import lab, own, corpus

FLAGS = ["-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]


def check(x):
    name, raw = x
    try:
        units, _ = lab.units_of(raw)
    except ValueError as e:
        return "refused by the emitter: " + str(e)[:50], name, ""
    folder, _ = lab.compile_units(units, "gcc-plain")
    out = subprocess.run(["gcc", *FLAGS, "-I", folder, "-I", lab.SHIM, "-fsyntax-only", "-x", "c", "-"], input=units["program.c"], capture_output=True)
    return "clean" if not out.returncode else "WARNING", name, out.stderr.decode()[:400]


def odd():
    marks = ["??/", "??=", "%s%n", "'", "a\u00e9", "7", "*/", "//", "\u2028", "x" * 5000, ",", "}", "\x7f"]
    for m in marks:
        sites = {m + "r": ["let", m + "a", m + "b"], m + "a": ["prim", "add", [m + "x", m + "y"]], m + "x": ["local", "d" + m + "." + m + "p"], m + "y": ["literal", m + "k"], m + "b": ["local", "d" + m + "." + m + "r"]}
        name, raw = own.doc("odd", own.fn("n", dict(n=["local", "d.p"])), {m + "k": 6}, m + "k")
        d = json.loads(raw)
        d["program"] = dict(entry="d" + m, definitions={"d" + m: own.fn(m + "r", sites, m + "p")}); d["selection"] = ["d" + m, m + "a", 1]
        yield m, lab.a1_emit.written(d)


def main():
    t0 = time.time()
    jobs = [(str(p.name), r) for p, r in corpus.starts()] + list(own.programs()) + [x for x in own.large() if len(x[1]) < 10**6]
    kinds = collections.Counter()
    with ThreadPoolExecutor(2) as pool:
        for kind, name, text in pool.map(check, jobs):
            kinds[kind] += 1
            if kind == "WARNING": print("WARNING", name, text)
    print(dict(kinds), f"{time.time()-t0:.0f} s")
    for m, raw in odd():
        try:
            image, _ = lab.build(raw, "gcc-asan")
        except ValueError as e:
            print(repr(m[:12]), "refused by the emitter:", e); continue
        except RuntimeError as e:
            print(repr(m[:12]), "DOES NOT COMPILE", str(e)[-300:]); continue
        got = lab.run(image, lab.offer_of(raw, "linked-exact"))
        records = [json.loads(x) for x in got[1].splitlines()]
        named = {r.get("site") for r in records if r["kind"] == "private-event"}
        want = {"d" + m + "." + (m if s != "entry" else "") + s for s in ("entry", "a", "x", "y", "b")}
        print(repr(m[:12]), "exit", got[0], lab.verdict(got), "names kept" if named == want else f"NAMES DIFFER {sorted(map(repr, named))[:2]}")


main()
