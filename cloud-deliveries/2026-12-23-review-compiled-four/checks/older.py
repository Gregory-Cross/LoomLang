"""What older programs become, in one tree. older.py TREE OUT.json K/N : for each start of an older profile in TREE's own files, digests of the generated units and of their assembly.
Compare two outputs with older.py --compare A B."""
import collections, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
H = lambda b: hashlib.sha256(b).hexdigest()[:16]
if sys.argv[1] == "--compare":
    a, b = ({k: v for f in p.split(",") for k, v in json.load(open(f)).items()} for p in sys.argv[2:4]); count = collections.Counter()
    print("starts", len(a), len(b), "same keys", a.keys() == b.keys())
    for k in a:
        x, y = a[k], b[k]
        if isinstance(x, str) or isinstance(y, str): count["refused alike" if x == y else "REFUSAL DIFFERS"] += 1; (x != y) and print(k, x, y); continue
        for u in x["units"]: count[x["profile"], u, "same" if x["units"][u] == y["units"].get(u) else "DIFFERS"] += 1
        for u in y["units"].keys() - x["units"].keys(): count[x["profile"], u, "NEW UNIT"] += 1
        for q in ("frames", "D", "body"): count[x["profile"], q, "same" if x[q] == y[q] else "DIFFERS"] += 1
    for k, v in sorted(count.items(), key=str): print(k, v)
    sys.exit()
tree, out, (k, n) = Path(sys.argv[1]).resolve(), sys.argv[2], map(int, sys.argv[3].split("/"))
sys.path.insert(0, str(tree / "compiler/m2/machine")); import a1_bundle, re
SHIM = str(Path(__file__).resolve().parent / "shim")
def docs(x):
    if isinstance(x, dict):
        if "program" in x and "context" in x and "pool" in x: yield x; return
        for v in x.values(): yield from docs(v)
    elif isinstance(x, list):
        for v in x: yield from docs(v)
found = {}; docs_tree = Path(os.environ["DOCS"])  # one source of documents for both trees
listing = sorted(p for top in ("compiler", "reference", "examples") for p in (docs_tree / top).rglob("*.json*") if "E4" not in str(p) and "a4" not in p.name and p.suffix in (".json", ".jsonl"))
for p in listing:
    t = p.read_bytes()
    for part in ([t] if p.suffix == ".json" else t.splitlines()):
        try: x = json.loads(part)
        except ValueError: continue
        for d in docs(x):
            try: prof = d["context"]["descriptors"]["profile"]
            except (KeyError, TypeError): continue
            try: raw = json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
            except UnicodeEncodeError: continue
            if prof != "a4-pair": found[H(raw)] = (prof, raw)
FLAGS = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra".split(); memo = {}
def asm(units, folder):
    r = {}
    for u, b in units.items(): (folder / u).write_bytes(b)
    heads = b"".join(b for u, b in sorted(units.items()) if u.endswith(".h"))
    for u in units:
        if not u.endswith(".c"): continue
        key = H(u.encode() + units[u] + heads)
        if key not in memo:
            subprocess.run(["gcc", *FLAGS, "-fstack-usage", "-I", SHIM, "-I", ".", "-S", u, "-o", "x.s"], cwd=folder, check=True, capture_output=True)
            su = {l.split("\t")[0].rsplit(":", 1)[1]: int(l.split("\t")[1]) for l in (folder / "x.su").read_text().splitlines()} if u == "program.c" else {}
            memo[key] = H((folder / "x.s").read_bytes()), {f: v for f, v in su.items() if re.fullmatch(r"root|definition_\d+|group_\d+|fill", f)}
        r[u] = memo[key]
    return r
res = {}; print("documents", collections.Counter(p for p, _ in found.values()))
with tempfile.TemporaryDirectory(dir=os.environ["WORK"]) as t:
    for key in sorted(found)[k::n]:
        prof, raw = found[key]
        try:
            units, _ = a1_bundle.bundle(raw, "production", None, 0)
            first = asm(units, Path(t)); fr = dict(first["program.c"][1]); fr.pop("fill", 0)
            units, meta = a1_bundle.finish(raw, "production", None, fr, 0)
            done = asm(units, Path(t))
            body = units["program.c"].split(b"\n", 6); 
            res[key] = dict(profile=prof, units={u: d for u, (d, _) in done.items()}, frames=fr, D=meta["stack"]["D"], body=H(re.sub(rb"#define A1_DEPTH \d+", b"", units["program.c"])))
        except Exception as e: res[key] = f"{prof} {type(e).__name__} {str(e)[:100]}"
json.dump(res, open(out, "w"))
