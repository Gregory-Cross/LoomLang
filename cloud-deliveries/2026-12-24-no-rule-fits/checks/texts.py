"""texts.py TREE OUT PART/OF : the C text (or the refusal) of every kept start, both modes, one line each: name, mode, SHA-256 of the text and of its manifest, or the words."""
import sys, json, hashlib, pathlib, types, gzip
tree, out, part = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]; k, n = map(int, part.split("/"))
sys.set_int_max_str_digits(0); sys.setrecursionlimit(50000)
sys.path[:0] = [str(tree/"compiler/m2/machine"), str(tree/"compiler/m2")]
import a1_emit
m2 = tree/"compiler/m2"
def starts():
    def inside(x):
        if isinstance(x, dict):
            if "program" in x and "pool" in x and "context" in x: yield x
            else:
                for v in x.values(): yield from inside(v)
        elif isinstance(x, list):
            for v in x: yield from inside(v)
    for p in sorted([*(m2/"frozen").rglob("starts/*.json"), *(m2/"editions").rglob("*.json"), *(m2/"development").glob("*.json"), *(tree/"examples").rglob("*.json"), *(tree/"contrib/second-set").rglob("*.json")]):
        raw = p.read_bytes(); name = str(p.relative_to(tree))
        if "a1_unmatched" in name: continue
        if "tests/documents" in name or "/starts/" in name: yield name, raw; continue
        try: x = json.loads(raw)
        except Exception: continue
        for i, d in enumerate(inside(x)): yield f"{name}#{i}", json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
    for i, l in enumerate((m2/"editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")[:-1]): yield f"E4set#{i}", l + b"\n"
with open(out, "w") as f:
    for i, (name, raw) in enumerate(starts()):
        if i % n != k: continue
        for mode in ("production", "development"):
            try: t, meta = a1_emit.emit(raw, mode); row = hashlib.sha256(t).hexdigest() + " " + hashlib.sha256(json.dumps(meta, sort_keys=True, default=str).encode()).hexdigest()
            except (ValueError, KeyError, RecursionError) as e: row = "NO " + str(e)[:200].replace("\n", " ")
            f.write(f"{name} {mode} {row}\n")
