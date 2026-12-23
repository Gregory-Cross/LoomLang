"""Which of the 22 paper starts does the compiler's front end take today? Pure Python: read, resolve, lower and the start's own reader. No C compiler, no image.
usage: python3 -B check_lowering.py REPOSITORY"""
import json, sys
sys.dont_write_bytecode = True
from common import *
sys.path.insert(0, sys.argv[1] + "/compiler/m2/machine")
import a1_emit, calls
for n, s in enumerate(json.load(open(AUTHOR / "PAPER-STARTS.json")), 1):
    raw = a1_emit.encode(s["document"]); raw = raw if isinstance(raw, bytes) else raw.encode()
    if not raw.endswith(b"\n"): raw += b"\n"
    out = []
    for name, f in (("reader", lambda: a1_emit.start(raw)), ("lowering", lambda: calls.lowered(raw)), ("emitted", lambda: calls.emit(raw, "development"))):
        try: r = f(); out.append(f"{name} ok")
        except Exception as e: out.append(f"{name} {type(e).__name__}: {e}")
    print(n, s["contrast_case"], s["document"]["grant"], "|", " | ".join(out))
