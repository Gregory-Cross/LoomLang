"""Runs the suites of run.py on a Linux build and compares with the digests bound there.
suites.py TREE WORK_FOLDER [regular|probe] [SUITE ...]
Builds from TREE/reference/ocaml through run.py's own stage_sources, its pins checked as run.py's build checks them, in
WORK_FOLDER/<profile>; a second call with the same staged bytes uses that image again. No suite named: all of run.SUITES.
Records and diagnostics stay in WORK_FOLDER/<profile>/suites. Exit 1 if anything differs, 2 if the build is refused."""
import json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
args = sys.argv[1:]
if len(args) < 2: sys.exit(__doc__)
tree, work = Path(args[0]).resolve(), Path(args[1]).resolve(); rest = args[2:]
profile = rest.pop(0) if rest and rest[0] in ("regular", "probe") else "regular"; probe = profile == "probe"
sys.path.insert(0, str(tree / "reference/ocaml"))
import run
assert Path(run.__file__).resolve() == tree / "reference/ocaml/run.py"
unknown = [s for s in rest if s not in run.SUITES]
if unknown: sys.exit("no such suite: %s; there are %s" % (unknown, list(run.SUITES)))

# List functions that OCaml 4.14 lacks or that came later
SHIM = """module List = struct
  include Stdlib.List
  let filter_mapi f l =
    let rec go i = function [] -> [] | x :: r -> (match f i x with None -> go (i + 1) r | Some y -> y :: go (i + 1) r) in go 0 l
  let find_index p l = let rec go i = function [] -> None | x :: r -> if p x then Some i else go (i + 1) r in go 0 l
end
"""

def refuse(text): print("REFUSED:", text, flush=True); sys.exit(2)

def build():
    """The evaluator's path. What build() of run.py checks about sources is checked here in the same way."""
    out = work / profile; work.mkdir(parents=True, exist_ok=True)
    new = Path(tempfile.mkdtemp(prefix=profile + "-", dir=work))
    try:
        locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS[profile], 18); want = dict(locks)
        for name, bound in (run.PROBE_SOURCES if probe else run.REGULAR_SOURCES).items(): want[Path(name)] = run.expected_binding(name, bound)
        names = run.stage_sources(new, probe, locks)
        got = [run.binding(new / n, n) for n in names]
        wrong = [g["path"] for g in got if g != want[Path(g["path"])]]
        if wrong or len(got) != len(want): raise ValueError("staged sources differ from their pins: %s" % wrong)
    except (ValueError, KeyError) as e:
        shutil.rmtree(new); refuse(e)
    print("%s: %d staged sources equal their pins" % (profile, len(got)), flush=True)
    stamp = json.dumps(got)
    if (out / "built.json").is_file() and (out / "built.json").read_text() == stamp:
        shutil.rmtree(new); return out / "evaluator"
    if out.exists(): shutil.rmtree(new); refuse("%s holds a build of other sources" % out)
    began = time.time()
    (new / "newer.ml").write_text(SHIM)
    parts = [f for m in run.MODULES for f in (m + ".mli", m + ".ml") if (new / f).exists()]
    subprocess.run(["ocamlopt", "-w", "-a", "-c", "newer.ml"], cwd=new, check=True)
    p = subprocess.run(["ocamlopt", "-w", "-a", "-open", "Newer", "-o", "evaluator", "newer.cmx", *parts], cwd=new, capture_output=True, text=True)
    if p.returncode: refuse("ocamlopt: " + p.stderr[-3000:])
    (new / "built.json").write_text(stamp); new.rename(out)
    print("built in %.0f s" % (time.time() - began), flush=True)
    return out / "evaluator"

image = build(); keep = work / profile / "suites"; keep.mkdir(exist_ok=True)
LONGEST = 131000                                         # Linux takes no single argument of 128 KiB or more

def one(job):
    name, argv = job; data = None
    if max(map(len, argv)) > LONGEST:                    # the same document through standard input
        if argv[3] != "program" or len(argv) != 5: return name, b"", b"", "an argument is too long for Linux"
        data = bytes.fromhex(argv[4]); argv = [*argv[:3], "program-stdin", str(len(data))]
    try: p = subprocess.run(argv, cwd=keep, capture_output=True, timeout=60, **({"input": data} if data else {"stdin": subprocess.DEVNULL}))
    except subprocess.TimeoutExpired: return name, b"", b"", "took more than 60 s"
    return name, p.stdout, p.stderr, "" if p.returncode == 0 else "exit %d: %s" % (p.returncode, p.stderr[-200:].decode(errors="replace"))

bad = 0; chosen = rest or list(run.SUITES)
with ThreadPoolExecutor(4) as pool:
    for suite in chosen:
        began = time.time(); starts, count = run.SUITES[suite]; diffs = []
        jobs = [(n + "/" + ob, [str(image), n, ob, *more]) for n, allowed, *more in starts({}) for ob in allowed]
        if len(jobs) != count or len({n for n, _ in jobs}) != count: diffs.append("%d runs instead of %d" % (len(jobs), count))
        res = list(pool.map(one, jobs))
        failed = [(n, why) for n, _, _, why in res if why]
        if failed: diffs.append("%d runs failed, the first: %s %s" % (len(failed), *failed[0]))
        def compare(what, data, bound):
            if (len(data), run.sha256(data)) != tuple(bound): diffs.append("%s %d %s…, bound %d %s…" % (what, len(data), run.sha256(data)[:12], bound[0], bound[1][:12]))
        for ob, bound in run.REFERENCE_RECORDS[suite].items():
            mine = [r for r, (_, argv) in zip(res, jobs) if ob in (None, argv[2])]
            compare("records" + ("" if ob is None else " " + ob), b"".join(r[1] for r in mine), bound)
            table = run.REFERENCE_DIAGNOSTICS[profile]
            side = run.PROGRAM_DIAGNOSTICS[suite] if probe and suite in run.PROGRAM_DIAGNOSTICS else table[ob]
            compare("diagnostics" + ("" if ob is None else " " + ob), b"".join(r[2] for r in mine), side)
        (keep / (suite + ".records")).write_bytes(b"".join(r[1] for r in res)); (keep / (suite + ".diagnostics")).write_bytes(b"".join(r[2] for r in res))
        bad += bool(diffs)
        print("%-8s %-10s %3d runs %9d + %9d bytes  %s  %.1f s" % (profile, suite, len(jobs), sum(len(r[1]) for r in res), sum(len(r[2]) for r in res),
              "DIFFERS: " + "; ".join(diffs) if diffs else "equal", time.time() - began), flush=True)
print("%s: %d of %d suites equal" % (profile, len(chosen) - bad, len(chosen)))
sys.exit(1 if bad else 0)
