"""collect.py TREE OUT : every start document that main keeps, wherever it stands in a JSON, JSONL or gzip file; each once."""
import gzip, hashlib, json, sys
from pathlib import Path
sys.set_int_max_str_digits(0); tree, out = Path(sys.argv[1]), open(sys.argv[2], "w", encoding="utf-8"); seen = set()
def walk(x, where):
    if isinstance(x, dict):
        if {"batch", "start", "context", "program", "pool"} <= set(x):
            t = json.dumps(x, ensure_ascii=False, separators=(",", ":")); h = hashlib.sha256(t.encode("utf-8", "surrogatepass")).hexdigest()
            if h not in seen and "\ud800" not in t: seen.add(h); out.write(json.dumps([where, t]) + "\n")
        for v in x.values(): walk(v, where)
    elif isinstance(x, list):
        for v in x: walk(v, where)
    elif isinstance(x, str) and '"program"' in x and x.lstrip().startswith("{"):
        try: walk(json.loads(x), where)
        except (ValueError, RecursionError): pass
for p in sorted(tree.rglob("*")):
    if ".git" in p.parts or not p.is_file() or p.suffix not in (".json", ".jsonl", ".gz", ".ndjson"): continue
    b = p.read_bytes(); b = gzip.decompress(b) if p.suffix == ".gz" else b
    try: walk(json.loads(b), str(p.relative_to(tree)))
    except (ValueError, RecursionError):
        for l in b.splitlines():
            try: walk(json.loads(l), str(p.relative_to(tree)))
            except (ValueError, RecursionError): pass
print(len(seen))
