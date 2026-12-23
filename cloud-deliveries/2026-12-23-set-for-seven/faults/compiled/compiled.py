"""Which start documents can compiled programs run on Linux, do they say what the evaluator says, and would the gate let them?
python3 compiled.py STARTS.jsonl OUT.json      (see NOTES.md; common.py says which tree and evaluator)

Each start: both observers and both build modes, against the evaluator, exit and stdout byte for byte.
The verdict of a run: match | DIFFERENT | refused (both exit 2, no record: no match) | incomplete (a limit or a time was met: failed, no match).
The class of a document:
  runs          every run ended, and an image wrote a full record: it ends with the projection
  reports       every run ended, and all that a run gave was the pre-entry report (or, for the other observer, a refusal)
  refused       the compiler (or the image that it made: "by") refuses the document, and so does the evaluator (evaluator_refuses)
  not-compiled  the compiler, or the image that it made, refuses the document, and the evaluator takes it. In the second case the runs are DIFFERENT
  incomplete    a run met a limit
Under a gate a withheld run is FAILED, whatever it printed here."""
import collections, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import common
from common import MODES, OBSERVERS, TREE, WORK, gcc, kept, sha
SECONDS = 20
PATCH = common.HERE.parent / "p/gate-for-seven/cloud-deliveries/2026-12-23-gate-for-seven/patches/optional-three-forms.patch"
GATES = {"as_it_is": "the installed tree", "with_optional_three_forms": "the installed tree with optional-three-forms.patch"}


def image(units):
    """A whole program linked as the kept test links it. The runtime's objects are made once for each text of the units."""
    program = units.pop("program.c"); base = sha(repr(sorted(units.items())).encode())[:16]

    def objects(t):
        (t / "o").mkdir()
        for n, b in units.items(): (t / "o" / n).write_bytes(b)
        for n in units:
            if n.endswith(".c"): gcc(*common.FLAGS, "-O1", "-I", t / "o", "-c", t / "o" / n, "-o", t / "o" / (n[:-2] + ".o"))
        gcc(*common.FLAGS, "-O1", "-c", common.HERE / "shim/shim.c", "-o", t / "o/shim.o")
        return t / "o"
    at = kept(WORK / "objects" / base, objects)

    def link(t):
        (t / "program.c").write_bytes(program)
        gcc(*common.FLAGS, "-O1", "-I", at, t / "program.c", *sorted(at.glob("*.o")), "-o", t / "x"); return t / "x"
    return kept(WORK / "images" / base / sha(program)[:32], link)


def second_tree():
    """A copy of the compiler with the optional patch."""
    def make(t):
        subprocess.run(["cp", "-r", str(TREE), str(t / "tree")], check=True)
        p = subprocess.run(["patch", "-p1", "-s", "-d", str(t / "tree"), "-i", str(PATCH)], capture_output=True, text=True)
        if p.returncode: raise RuntimeError("the optional patch doesn't apply: " + p.stdout[:500])
        return t / "tree"
    return kept(WORK / ("tree-optional-" + sha(PATCH.read_bytes())[:12]), make)


def gates(path):
    """{gate: {(key, observer, mode): answer}}"""
    def ask(job):
        tree, k = job
        p = subprocess.run([sys.executable, str(common.HERE / "gate_worker.py"), str(tree), str(path), str(k), str(common.JOBS)], capture_output=True, text=True)
        if p.returncode: raise RuntimeError("the gate's worker stopped: " + p.stderr[-800:])
        return [json.loads(x) for x in p.stdout.splitlines()]
    out = {}
    with ThreadPoolExecutor(common.JOBS) as ex:
        for name, tree in zip(GATES, (TREE, second_tree())):
            out[name] = {(k, o, m): a for rows in ex.map(ask, [(tree, k) for k in range(common.JOBS)]) for k, o, m, a in rows}
    return out


def kind(r, text):
    """What a run gave: record, report, refused or incomplete, and why."""
    if r.exit == "2": return "refused", r.err
    if r.exit != "0": return "incomplete", ("no answer in %d s" % SECONDS if r.exit == "T" else f"exit {r.exit}: {r.err}")
    first, last = text
    if first == "pre-entry": return "report", ""
    if last == "public-projection": return "record", ""
    return "incomplete", "exit 0 without a projection"


def main(path, out):
    begun = time.time(); a1_bundle, a1_emit = common.compiler(TREE)
    documents = common.starts(path); compiled, why, emitted, jobs = {}, {}, {}, []
    for key, raw in documents:
        try:
            offers = {o: common.stored(a1_emit.prepare(raw, o)[1]) for o in OBSERVERS}
            for mode in MODES:
                units, meta = a1_bundle.bundle(raw, mode, None, int(mode == "development"))
                units = {n: (b if n == "program.c" else b.replace(b"#define A1_FILL 1\n", b"#define A1_FILL 0\n")) for n, b in units.items()} # as the earlier review built it
                emitted[key, mode] = units, meta["export"]
            compiled[key] = offers
        except Exception as e:
            why[key] = f"{type(e).__name__}: {e}" if not isinstance(e, ValueError) else str(e)
        size = str(len(raw)); given = common.stored(raw)
        jobs += [(f"{key}\t{o}".replace("\t", " "), given, common.EVALUATOR, key, o, "program-stdin", size) for o in OBSERVERS]
    print(f"{time.time()-begun:6.0f} s  {len(compiled)} of {len(documents)} taken by the compiler", flush=True)
    keys = {}
    for (key, mode), (units, _) in emitted.items(): keys.setdefault(sha(repr(sorted(units.items())).encode()), []).append((key, mode))
    paths = {}
    # the objects of the runtime first, by one thread each, then the programs
    seen, first, rest = set(), [], []
    for h, users in keys.items():
        base = sha(repr(sorted((n, b) for n, b in emitted[users[0]][0].items() if n != "program.c")).encode())
        (rest if base in seen else first).append(users); seen.add(base)
    for group in (first, rest):
        with ThreadPoolExecutor(common.JOBS) as ex:
            for users, p in zip(group, ex.map(lambda users: image(dict(emitted[users[0]][0])), group)): paths.update(dict.fromkeys(users, p))
    print(f"{time.time()-begun:6.0f} s  {len(keys)} images", flush=True)
    for key, offers in compiled.items(): jobs += [(f"{key} {o} {m}", offers[o], paths[key, m], "image") for o in OBSERVERS for m in MODES]
    ran = common.run(jobs, SECONDS); byid = {j[0]: j for j in jobs}
    print(f"{time.time()-begun:6.0f} s  {len(jobs)} runs", flush=True)
    kinds = ends(ran, byid)
    gate = gates(path); rows = {}; summary = collections.defaultdict(collections.Counter); reasons = collections.Counter(); different = []
    print(f"{time.time()-begun:6.0f} s  gate asked", flush=True)
    for key, raw in documents:
        row = dict(runs=[]); ev = {}
        for o in OBSERVERS:
            i = f"{key} {o}"; k, text = kind(ran[i], kinds[ran[i].out]); ev[o] = k
            row.setdefault("evaluator", {})[o] = dict(exit=ran[i].exit, gives=k, **({"why": text} if text else {}), stdout=ran[i].out)
        taken = sum(k in ("record", "report") for k in ev.values())
        if key in why:
            row["class"] = "not-compiled" if taken else "refused" if all(k == "refused" for k in ev.values()) else "incomplete"
            row.update(by="compiler", why=why[key], evaluator_refuses=all(k == "refused" for k in ev.values()))
            reasons[row["class"], why[key]] += 1
            for o in OBSERVERS:
                for m in MODES: row["runs"].append(dict(observer=o, mode=m, gives="no image", verdict="incomplete" if ev[o] == "incomplete" else "refused" if ev[o] == "refused" else "not-compiled"))
        else:
            gave = []
            for o in OBSERVERS:
                for m in MODES:
                    i = f"{key} {o} {m}"; r, e = ran[i], ran[f"{key} {o}"]; k, text = kind(r, kinds[r.out]); gave.append(k)
                    if "incomplete" in (k, ev[o]): verdict = "incomplete"
                    elif (r.exit, r.out) != (e.exit, e.out): verdict = "DIFFERENT"
                    else: verdict = "refused" if k == "refused" else "match"
                    one = dict(observer=o, mode=m, exit=r.exit, gives=k, verdict=verdict, **({"why": text} if text else {}))
                    if verdict == "incomplete" and (r.exit, r.out) != (e.exit, e.out) and ev[o] in ("record", "report"): one["note"] = prefix(byid[f"{key} {o}"], byid[i])
                    if verdict == "DIFFERENT": one["difference"] = where(byid[f"{key} {o}"], byid[i]); different.append([key, o, m, one["difference"]])
                    live = json.loads(r.live) if r.live != "-" else None
                    if live and k in ("record", "report") and not (live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["final_acquired"] == live["final_released"]):
                        one["account"] = "open"; different.append([key, o, m, "the live record is open"])
                    row["runs"].append(one)
            only = emitted[key, "production"][1].startswith("none")
            if "incomplete" in gave or "incomplete" in ev.values(): row["class"] = "incomplete"
            elif "record" in gave: row["class"] = "runs"
            elif "report" in gave: row["class"] = "reports"; row["why"] = "the program has a ground of its own, so nothing of it is compiled" if only else "the offer or the selection has a ground"
            else: row["class"] = "not-compiled" if taken else "refused"; row.update(by="image", why=next(x.get("why", "") for x in row["runs"]), evaluator_refuses=all(k == "refused" for k in ev.values()))
            if row["class"] == "incomplete": row["why"] = next((x["why"] for x in row["runs"] if x["gives"] == "incomplete"), next((e.get("why") for e in row["evaluator"].values() if e["gives"] == "incomplete"), ""))
            if row["class"] != "runs": reasons[row["class"], row["why"]] += 1
        row["gate"] = {"today": "withheld: there is no table of stored starts E4-A4 in this tree" if key not in why else "no image"}
        for name in GATES:
            said = {(o, m): gate[name][key, o, m] for o in OBSERVERS for m in MODES}
            row["gate"][name] = next(iter(said.values())) if len(set(said.values())) == 1 else {f"{o} {m}": a for (o, m), a in said.items()}
            for x in row["runs"]:
                a = said[x["observer"], x["mode"]]
                x.setdefault("under_gate", {})[name] = "FAILED: incomplete" if x["verdict"] == "incomplete" else x["verdict"] if a.startswith("released") or x["gives"] == "no image" else "FAILED: withheld"
                summary["runs, gate " + name][x["under_gate"][name]] += 1
            summary["documents, gate " + name][("released" if all(a.startswith("released") for a in said.values()) else sorted(a for a in said.values() if not a.startswith("released"))[0])] += 1
        for x in row["runs"]:
            summary["runs, without a gate"][x["verdict"] if x["verdict"] != "incomplete" else "FAILED: incomplete"] += 1
            summary["runs, gate today (no table)"]["FAILED: withheld" if x["gives"] != "no image" else x["verdict"]] += 1
        summary["documents by class"][row["class"]] += 1; rows[key] = row
    result = dict(starts=str(path), sha256=sha(Path(path).read_bytes()), tree=str(TREE), documents=len(documents), images=len(keys),
                  note="The table of stored starts E4-A4 is missing in the tree, so today the gate withholds every run. The two other gates are asked as if the table had each start.",
                  summary={k: dict(sorted(v.items())) for k, v in summary.items()}, reasons=[[*k, n] for k, n in reasons.most_common()], different=different, by_start=rows)
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    for k, v in result["summary"].items(): print(k, v)
    print("DIFFERENT:", len(different), different[:3]); print(f"{time.time()-begun:6.0f} s")


def ends(ran, byid):
    """{stdout's hash: (the kind of its first line, of its last)}. Read once for each stdout."""
    want = {}
    for i, r in ran.items(): want.setdefault(r.out, i)
    out, todo = {}, [byid[i] for i in want.values()]

    def part(k):
        import tempfile
        mine = todo[k::common.JOBS]; got = {}
        for n in range(0, len(mine), 200):
            with tempfile.TemporaryDirectory(dir=WORK) as t:
                text = "".join("\t".join(map(str, j)) + "\n" for j in mine[n:n + 200])
                p = subprocess.run([str(common.runner()), str(SECONDS), t], input=text, capture_output=True, text=True, errors="replace")
                for at, line in enumerate(p.stdout.splitlines()):
                    b = (Path(t) / str(at)).read_bytes(); lines = b.splitlines()
                    try: got[line.split("\t")[2]] = tuple(json.loads(x).get("kind") for x in (lines[0], lines[-1])) if lines else (None, None)
                    except ValueError: got[line.split("\t")[2]] = (None, None)
        return got
    common.runner()
    with ThreadPoolExecutor(common.JOBS) as ex:
        for got in ex.map(part, range(common.JOBS)): out.update(got)
    return collections.defaultdict(lambda: (None, None), out)


def prefix(e, c):
    """Of an image that met a limit where the evaluator ended: are its lines the evaluator's first lines?"""
    a, b = common.output(e, SECONDS), common.output(c, SECONDS)
    return "the image's lines are the evaluator's first lines" if a.startswith(b) else "THE IMAGE'S LINES DIFFER: " + where(e, c)


def where(e, c):
    a, b = (common.output(x, SECONDS).splitlines() for x in (e, c))
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    x, y = (a[n] if n < len(a) else b""), (b[n] if n < len(b) else b""); k = next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), min(len(x), len(y)))
    return f"line {n + 1} of {len(a)}/{len(b)}, byte {k}: evaluator {x[max(0, k-40):k+60].decode(errors='replace')!r}, image {y[max(0, k-40):k+60].decode(errors='replace')!r}"


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
