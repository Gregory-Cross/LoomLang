"""python3 frozen.py OUT     what the writer says to every start document that the repository holds (compiler/m2, reference/ocaml). Run it for two trees and compare"""
import hashlib, json, sys
from pathlib import Path
import compare, rig

seen, out = set(), {}


def starts(x):
    if isinstance(x, dict):
        if {"program", "context", "pool", "selection"} <= x.keys() and isinstance(x["program"], dict):
            yield x
        for v in x.values():
            yield from starts(v)
    elif isinstance(x, list):
        for v in x:
            yield from starts(v)


for root in (rig.M2, rig.M2.parents[1] / "reference/ocaml"):
    for f in sorted(root.rglob("*.json")):
        try:
            whole = json.loads(f.read_bytes())
        except (ValueError, RecursionError):
            continue
        for s in starts(whole):
            data = json.dumps(s, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "surrogatepass")
            h = hashlib.sha256(data).hexdigest()[:16]
            if h not in seen:
                seen.add(h)
                p = s["context"].get("descriptors", {}).get("profile") if isinstance(s["context"], dict) else None
                out[h] = [str(p), compare.says(lambda: rig.a1_emit.prepare(data, "ordinary")), compare.says(lambda: rig.a1_bundle.bundle(data, "production", None, 0))]
Path(sys.argv[1]).write_text(json.dumps(out))
print(len(out), "starts,", sum(not a and not b for _, a, b in out.values()), "taken")
