"""bytes.py PC-CLONE NEW-FOLDER : after the rehearsal: is every file of the tree byte for byte the one that a clone with Linux's settings has? Exit 1 if not, if a file is missing or too many, or if nothing was compared."""
import hashlib, os, subprocess, sys
from pathlib import Path
a, b = Path(sys.argv[1]), Path(sys.argv[2]); env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_CONFIG_GLOBAL": "/dev/null"}
subprocess.run(["git", "-c", "core.autocrlf=false", "clone", "-q", str(a), str(b)], check=True, env=env)
def files(t): return {p.relative_to(t).as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), bool(p.stat().st_mode & 64)) for p in t.rglob("*") if p.is_file() and p.relative_to(t).parts[0] != ".git" and ".lake" not in p.parts and "__pycache__" not in p.parts}
x, y = files(a), files(b); bad = sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k)); print(len(y), "files,", len(bad), "differ", bad[:10]); sys.exit(bool(bad) or len(y) < 10000)
