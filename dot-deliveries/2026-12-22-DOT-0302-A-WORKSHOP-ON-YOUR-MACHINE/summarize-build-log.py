"""Keep full raw hash, step exit/time/RSS, bounded diagnostics and tail.
Redact only the local workspace prefix, not public source names or facts.
"""
from pathlib import Path
import hashlib, sys
root=Path(sys.argv[1]).resolve()
for arg in sys.argv[2:]:
    p=root/arg
    b=p.read_bytes()
    lines=b.decode("utf-8","replace").splitlines()
    print(f"=== {p.name} ===")
    print(f"raw_bytes={len(b)} raw_sha256={hashlib.sha256(b).hexdigest()}")
    print("full raw build output retained in workshop; this is a diagnostic extract")
    for l in lines:
        if l.startswith('{"exit":') or "configure: error:" in l or "fatal error:" in l or l.startswith("m4 (GNU M4)") or l.startswith("gmp:") or l.startswith("GMP:"):
            print(l.replace(str(root),"<WORKSHOP>"))
    print("--- final 12 lines ---")
    for l in lines[-12:]:
        print(l.replace(str(root),"<WORKSHOP>"))
