"""How small a stack still carries a run at the bound? The runtime's own need below the last frame, on Linux."""
import resource, subprocess, sys, rc
from last import program, less
from deep import P
raw = program(P["direct"], n=2836); image, meta = rc.build(program(P["direct"], n=10**6)); D = meta["stack"]["D"]
lo, hi = meta["B"], 2 << 20
while hi - lo > 1024:
    mid = (lo + hi) // 2; resource.setrlimit(resource.RLIMIT_STACK, (mid, 2 << 21))
    if rc.run(image, rc.offer(raw, "ordinary"))[0] == 0: hi = mid
    else: lo = mid
print("D", D, "B", meta["B"], "least stack", hi, "over B", hi - meta["B"], "margin", 1 << 20)
