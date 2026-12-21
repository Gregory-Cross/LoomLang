#!/usr/bin/env python3
"""Write only the two packet bindings, last; no repository operations."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource

ROOT = Path(".")
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
PUBLIC = (
    ("compiler/fixtures/primitives/cases.jsonl", "4c1e4356da34db6cf6c1995fc69c275b96005ca408bf03b2529f90f013c77c20"),
    ("compiler/PRIMITIVES.md", "6e53046fbd457ccd7f6ff010e7fdfaa02109f9d2664cb50a1bc733a66ca2cf88"),
    ("compiler/EVALUATOR.md", "a84ba535eb2361742d38b7d1a3954fb59ae6a77ced49f3d7b05e00229b9a33b2"),
    ("compiler/METER.md", "5f327b6146edfadadd34c789c95bf825ecbb4b42069cae1dd96838414a32172c"),
    ("compiler/src/eval.ml", "08f5d8f2f5b833f87ae29f50c12eb3437ea328d5e46e1ad9bf8de158c29749f3"),
    ("compiler/src/primitives.ml", "59d8efa4a200c684f760f6a56ed750267ffd9440120aee630e3ba238d147de05"),
    ("compiler/src/meter.ml", "8f0f8152ff60fa9b8124b203381f40c9ba6dd44201cf6ec3c1b4f513d01dc3a1"),
    ("compiler/src/natural.ml", "c9daba2f8925ada42019bd530172c22180bc65be2f1cf66bb266ca95bf5db69a"),
)

def digest(path):
    b = path.read_bytes()
    return len(b), sha256(b).hexdigest()

def write(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(obj, indent=2) + "\n")

def main():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    bound = min(n for n in (1 << 30, soft, hard) if n != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (bound, bound))
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("public_blobs", type=Path)
    pin = args.parse_args().public_blobs
    inputs = []
    for path, expected in PUBLIC:
        _, hashed = digest(pin / path)
        if hashed != expected:
            raise SystemExit("STOP: public input changed: " + path)
        inputs.append({"path": path, "sha256": hashed})
    in_path = ROOT / "INPUT_BINDINGS.json"
    out_path = ROOT / "OUTPUT_BINDINGS.json"
    if in_path.exists() or out_path.exists():
        raise SystemExit("STOP: bindings already exist; seal a fresh packet")
    if not all(p.is_file() and not p.is_symlink() for p in ROOT.iterdir()):
        raise SystemExit("STOP: unexpected seal input")
    write(in_path, {"repository": "Gregory-Cross/LoomLang", "commit": PIN, "files": inputs})
    files = []
    for p in sorted(ROOT.iterdir()):
        size, hashed = digest(p)
        files.append({"path": p.name, "bytes": size, "sha256": hashed})
    write(out_path, {"sealed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "hash_algorithm": "SHA-256", "files": files})
    print(f"SEALED: {len(inputs)} public inputs, {len(files)} packet file bindings; "
          f"OUTPUT_BINDINGS.json {digest(out_path)[1]}")

if __name__ == "__main__":
    main()
