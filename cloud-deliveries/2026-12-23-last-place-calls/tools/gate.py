"""gate.py TREE WORK [--levels] : the build's own checks on what mingw's GCC makes of printed programs that hand calls over (Linux, no image is linked).
For each start: checked_sites on the assembly of every generated function against a1_bundle.call_sites, the calls in code order against
a1_bundle.generated, and stack_walk on GCC's own frame sizes against a second computation, which follows chains of calls from the program's text.
Then wrong texts, each of which the check must refuse; with --levels also at -O1, -Os, -O2 and -O3, where a right text may be refused, a wrong one never
taken, unless it is no wrong program there. The pinned compiler is not here, so this shows the check's logic, not the pinned image."""
import functools, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
TREE, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path[:0] = [str(Path(__file__).parent), str(TREE / "compiler/m2/machine")]
import a1_bundle, a1_emit, draw  # noqa: E402
import check_image as CI  # noqa: E402
GCC = "x86_64-w64-mingw32-gcc"
FLAGS = ["-std=c11", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]


def functions(folder, units, text, level):
    folder.mkdir(parents=True)
    for n, b in units.items():
        if n.endswith(".h"):
            (folder / n).write_bytes(b)
    (folder / "program.c").write_text(text)
    p = subprocess.run([GCC, *FLAGS, level, "-fstack-usage", "-S", "program.c", "-o", "program.s"], cwd=folder, capture_output=True, text=True)
    if p.returncode:
        return None, p.stderr
    lines, found, name = [x.strip() for x in (folder / "program.s").read_text().splitlines()], {}, None
    for x in lines:
        if x.endswith(":") and CI.GENERATED.fullmatch(x[:-1]):
            name = x[:-1]; found[name] = []
        elif x == ".seh_endproc":
            name = None
        elif name:
            found[name].append(x)
    sizes = {r.split(":")[-1].split("\t")[0]: int(r.split("\t")[1]) for r in (folder / "program.su").read_text().splitlines()}
    return found, {n: sizes[n] for n in found}


def verdicts(raw, found):
    result = {}
    for name, planned in a1_bundle.call_sites(raw).items():
        if name not in found:
            result[name] = "absent"
            continue
        try:
            CI.checked_sites(name, CI.Body(found[name], dict(symbol=name)), planned)
            result[name] = "good"
        except CI.GateError as e:
            result[name] = e.record["check"]
    return result


def deepest(sizes, found, depth):
    """The largest stack over chains of calls, found from the assembly alone, top down. A driver's frame counts, but it is no call of the depth."""
    calls = {f: {x.split()[1] for x in body if x.startswith("call") and CI.GENERATED.fullmatch(x.split()[-1])} for f, body in found.items()}
    @functools.lru_cache(None)
    def most(f, left):
        if f.startswith("group_"):
            return sizes[f] + max(most(g, left) for g in calls[f])
        return sizes[f] + (max((most(g, left - 1) for g in calls[f]), default=0) if left > 1 else 0)
    for left in range(1, depth):  # the short ones first, so that no question goes deep
        for f in calls:
            most(f, left)
    return most("root", depth)


def one(job):
    k, raw = job
    units, _ = a1_bundle.bundle(raw, "production", None, 0)
    found, sizes = functions(WORK / str(k), units, units["program.c"].decode(), "-O0")
    if found is None:
        return k, sizes[:500]
    bad = {n: v for n, v in verdicts(raw, found).items() if v != "good"}
    listed = {f: [x.split()[1] for x in body if x.startswith("call") and CI.GENERATED.fullmatch(x.split()[-1])] for f, body in found.items()}
    if listed != a1_bundle.generated(raw):
        bad["calls"] = "another list of calls"
    bound, walk = a1_bundle.stack_walk(sizes, a1_bundle.generated(raw))
    if bound != deepest(sizes, found, a1_bundle.DEPTH):
        bad["stack"] = [bound, deepest(sizes, found, a1_bundle.DEPTH)]
    a1_bundle.finish(raw, "production", None, sizes, 0)
    return k, bad or None


def wrong(raw):
    """(name, edit) for a program whose first hand over is that of the site `i`."""
    text = a1_bundle.bundle(raw, "production", None, 0)[0]["program.c"].decode()
    hand = re.search(r"if\(!a1_tail\(r,&f,(\d+)\)\) goto stop;\n((?:if\(!a1_release\(r,&f,\d+,false\)\) return false;\n)+)if\(!a1_hand\(r,&f,\1,pass\)\) goto stop;\nreturn true;\n", text)
    ways = re.findall(r"if\(call==\d+\) \{ if\(!definition_\d+\(r,caller,\d+,pass\)\) return false; \}", text)
    i, whole, tail = hand[1], hand[0], "if(!a1_tail(r,&f,%s)) goto stop;\n" % hand[1]
    move = "if(!a1_hand(r,&f,%s,pass)) goto stop;\n" % i
    first = hand[2].splitlines(True)[0]
    sub = lambda old, new: text.replace(whole, whole.replace(old, new))
    other = next(w for w in ways if "definition_" + re.search(r"definition_(\d+)", ways[0])[1] + "(" not in w)
    f, g = re.search(r"definition_\d+", ways[0])[0], re.search(r"definition_\d+", other)[0]
    a, b = re.search(r"caller,(\d+)", ways[0])[1], re.search(r"caller,(\d+)", other)[1]
    yield "the call is not paid", sub(tail, "")
    yield "the call is paid as a step", sub(tail, tail.replace("a1_tail", "a1_step"))
    yield "another site is handed over", sub(move, move.replace("&f,%s," % i, "&f,%d," % (int(i) + 1)))
    yield "a release is missing", sub(first, "")
    yield "a release comes after the hand over", sub(whole, whole.replace(first, "").replace("return true;\n", first + "return true;\n"))
    yield "the function goes on after the hand over", sub("return true;\n", "a1_close(r,&f);\nreturn true;\n")
    yield "the definition calls the driver itself", sub(move, "{ cell more[9]={{0}}; if(!group_%s(r,&f,%s,more)) goto stop; }\n" % (re.search(r"group_(\d+)", text)[1], i))
    yield "a way calls another definition", text.replace(ways[0], ways[0].replace(f, g))
    yield "two ways change places", text.replace(ways[0], "@").replace(other, ways[0].replace(f, g)).replace("@", other.replace(g, f)).replace("caller,%s,pass" % a, "caller,#,pass").replace("caller,%s,pass" % b, "caller,%s,pass" % a).replace("caller,#,pass", "caller,%s,pass" % b)
    yield "a way has another site's number", text.replace(ways[0], ways[0].replace("caller,%s," % a, "caller,%s," % b))
    yield "a way is missing", text.replace(ways[0], "if(call==%s) return a1_lost(r);" % a)
    yield "the driver goes on after a refusal", text.replace(ways[0], ways[0].replace("return false;", "continue;"))
    yield "the driver turns without a call", text.replace("else return a1_lost(r);", "else continue;")


def twin(job):
    k, raw, name, text, level = job
    found, words = functions(WORK / ("w%d%s" % (k, level)), a1_bundle.bundle(raw, "production", None, 0)[0], text, level)
    if found is None:
        return name, level, "GCC: " + words[:200]
    bad = {v for v in verdicts(raw, found).values() if v != "good"}
    return name, level, sorted(bad) or "TAKEN"


if __name__ == "__main__":
    starts = [a1_emit.written(draw.make(s)) for s in range(1, 401)]
    starts = [s for s in starts if any(n.startswith("group_") for n in a1_bundle.generated(s))][:150]
    with ThreadPoolExecutor(2) as pool:
        rows = list(pool.map(one, enumerate(starts)))
        base = next(s for s in starts if len({f for c in a1_bundle.call_sites(s).values() for _, f in c["calls"] if f.startswith("def")}) > 2 and "\nif(!a1_hand" in a1_emit.emit(s, "production")[0].decode())
        levels = ("-O0", "-O1", "-Os", "-O2", "-O3") if "--levels" in sys.argv else ("-O0",)
        right = a1_bundle.bundle(base, "production", None, 0)[0]["program.c"].decode()
        jobs = [(n, base, name, text, level) for n, (name, text) in enumerate([("the right text", right), *wrong(base)]) for level in levels]
        twins = list(pool.map(twin, jobs))
    failed = [r for r in rows if r[1]] + [t for t in twins if (t[2] == "TAKEN") != (t[0] == "the right text") and (t[1] == "-O0" or t[0] != "the right text")]
    for t in twins:
        print(*t, sep=" | ")
    print(json.dumps(dict(programs=len(rows), wrong_texts=len({t[0] for t in twins}) - 1, failed=failed)))
    sys.exit(bool(failed))
