"""Every start document that a tree keeps, once each: python3 -I -B collect.py TREE > starts.jsonl     Looks into .json, .jsonl, their .gz and .xz, and texts inside."""
import collections, gzip, json, lzma, subprocess, sys
from pathlib import Path
sys.set_int_max_str_digits(0); sys.setrecursionlimit(100000)
tree = Path(sys.argv[1]); seen, where = {}, collections.Counter()


def look(x, name, depth=0):
    if isinstance(x, dict):
        if {"batch", "start", "program", "pool", "context"} <= set(x) and isinstance(x["program"], dict):
            t = json.dumps(x, ensure_ascii=False, separators=(",", ":"))
            try: t.encode()
            except UnicodeEncodeError: t = json.dumps(x, separators=(",", ":"))              # half a letter: only an escape can write it
            if t not in seen:
                seen[t] = name; where[name] += 1
        else:
            for v in x.values(): look(v, name, depth)
    elif isinstance(x, list):
        for v in x: look(v, name, depth)
    elif isinstance(x, str) and depth < 2 and x.lstrip()[:1] == "{" and '"program"' in x:
        try: look(json.loads(x), name, depth + 1)
        except ValueError: pass


for name in subprocess.run(["git", "-C", str(tree), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0"):
    if not name or not any(name.endswith(e + z) for e in (".json", ".jsonl") for z in ("", ".gz", ".xz")): continue
    raw = (tree / name).read_bytes(); raw = gzip.decompress(raw) if name.endswith(".gz") else lzma.decompress(raw) if name.endswith(".xz") else raw
    try: look(json.loads(raw), name); continue
    except ValueError: pass
    for line in raw.splitlines():
        try: look(json.loads(line), name)
        except ValueError: pass
for t, name in seen.items(): print(json.dumps([name, t], ensure_ascii=False))
print(len(seen), "documents from", len(where), "files", file=sys.stderr)
