"""Builds one image of the reference evaluator on Linux (OCaml 4.14.1) from a repository and patches of program.ml.
usage: stage.py REPO OUT regular|probe [PATCH ...]      OUT/ref is the image. A plant is a .patch too.
The staging is run.py's own (stage_sources). For a changed program.ml the two site tables of the probe image are shifted here:
a site keeps its number when its text survives; the others are retired (retired.json)."""
import difflib, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
repo, out, kind, patches = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3], [Path(p).resolve() for p in sys.argv[4:]]
out.mkdir(parents=True); tree = out / "tree/reference/ocaml"; probe = kind == "probe"
shutil.copytree(repo / "reference/ocaml", tree)
old = (tree / "src/program.ml").read_bytes()
for p in patches:
    subprocess.run(["patch", "-s", "-p1", "--fuzz=0", "-i", str(p)], cwd=out / "tree", check=True)
new = (tree / "src/program.ml").read_bytes()
sys.path.insert(0, str(tree)); import run
def shifter(a, b):
    """offset in a -> offset in b, by equal lines and, inside a changed piece, by equal characters."""
    la, lb = a.splitlines(True), b.splitlines(True); pa, pb = [0], [0]
    for l in la: pa.append(pa[-1] + len(l))
    for l in lb: pb.append(pb[-1] + len(l))
    blocks = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == "equal": blocks.append((pa[i], pa[j], pb[k]))
        elif tag == "replace":
            for x, y, n in difflib.SequenceMatcher(None, a[pa[i]:pa[j]], b[pb[k]:pb[l]], autojunk=False).get_matching_blocks():
                if n >= 8: blocks.append((pa[i] + x, pa[i] + x + n, pb[k] + y))
    def go(s, e):
        for lo, hi, to in blocks:
            if lo <= s < hi: ns = to + s - lo; break
        else: return None
        for lo, hi, to in blocks:
            if lo < e <= hi: ne = to + e - lo; break
        else: return None
        return (ns, ne) if ns < ne else None
    return go
locks = run.lock_entries(run.SOURCE_LOCK + run.SWITCH_LOCKS[kind], 18)
if new != old:
    locks[Path("program.ml")] = run.expected_binding("program.ml", (len(new), hashlib.sha256(new).hexdigest()))
    run.READ_REGIONS["program.ml"] = new.count(b"(* probe only *)")
    if probe:
        path = tree / "src/program-sites.json"; table = json.loads(path.read_bytes()); go = shifter(old, new)
        before = run.instrument_sites(run.program_profile(old, True, run.expected_binding("p", (len(old), hashlib.sha256(old).hexdigest()))), table, "program")
        kept, lost = [], []
        for s in table["sites"]:
            at = go(s["start"], s["end"])
            if at and (s["form"] == "arm" or new[at[0]:at[1]] == old[s["start"]:s["end"]] or s["end"] - s["start"] > 60): kept.append({**s, "start": at[0], "end": at[1]})
            else: lost.append({**s, "text": old[s["start"]:s["end"]].decode(), "line": old[:s["start"]].count(b"\n") + 1})
        table.update(source_sha256=hashlib.sha256(new).hexdigest(), sites=kept, retired_ids=sorted(table["retired_ids"] + [s["id"] for s in lost]))
        def put(p, t, name=None):
            data = json.dumps(t).encode(); p.write_bytes(data); return len(data), hashlib.sha256(data).hexdigest()
        run.SITE_TABLES["program"] = put(path, table)
        after = run.instrument_sites(run.program_profile(new, True, locks[Path("program.ml")]), table, "program")
        path = tree / "src/guard-sites.json"; guards = json.loads(path.read_bytes()); g = guards["modules"]["program.ml"]; go = shifter(before, after); rows = []; gone = []
        for row in g["sites"]:
            a, b, c, d = row["range"]; w = go(a, d); m = go(b, c)
            if w and m and after[w[0]:w[1]] == before[a:d]: rows.append({**row, "range": [w[0], m[0], m[1], w[1]]})
            else: gone.append(row["site"])
        g.update(source_sha256=hashlib.sha256(after).hexdigest(), sites=rows)
        run.GUARD_SITES = put(path, guards)
        (out / "retired.json").write_text(json.dumps(dict(reads=lost, guards=gone), indent=1))
staged = out / "src"; staged.mkdir(); names = run.stage_sources(staged, probe, locks)
if new == old:
    want = run.PROBE_SOURCES if probe else run.REGULAR_SOURCES
    for n in names: assert run.binding(staged / n, n) == (run.expected_binding(n, want[n]) if n in want else locks[Path(n)]), n
(staged / "compat.ml").write_text(re.search(r"<<'E2'\n(.*?)\nE2\n", (Path(__file__).parents[1] / "shared/build_reference.sh").read_text(), re.S)[1])
def sh(*a):
    p = subprocess.run(a, cwd=staged, capture_output=True, text=True)
    if p.returncode: sys.exit("REFUSED by %s: %s" % (" ".join(a[-2:]), p.stderr[-1500:]))
    return p.stderr
sh("ocamlopt", "-c", "compat.ml"); warn = ""
for m in run.MODULES:
    if (staged / (m + ".mli")).exists(): sh("ocamlopt", "-open", "Compat", "-w", "-a", "-c", m + ".mli")
    warn += sh("ocamlopt", "-open", "Compat", *(() if m == "program" else ("-w", "-a")), "-c", m + ".ml")   # default warnings for program.ml, as run.py
sh("ocamlopt", "-o", str(out / "ref"), "compat.cmx", *(m + ".cmx" for m in run.MODULES))
(out / "warnings.txt").write_text(warn); shutil.rmtree(out / "tree")
print(out.name, kind, "built; warnings of program.ml:", warn.count("Warning"), hashlib.sha256((out / "ref").read_bytes()).hexdigest()[:16])
