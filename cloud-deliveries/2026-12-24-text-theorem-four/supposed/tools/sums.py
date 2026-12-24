"""Adds the logs up."""
import re, glob, collections
for pat in ("walk-gcc*", "walk-clang*", "walk-own-gcc*", "walk-own-clang*", "text-gcc-*", "text-clang-*", "text-dev-*"):
    c = collections.Counter(); n = 0
    for f in sorted(glob.glob("../logs/%s.txt" % pat)):
        s = open(f).read(); m = re.search(r"programs (\d+) .*calls compared: (\d+) differences: (\d+)", s); assert m, f; n += 1
        c["PROGRAMS"] += int(m[1]); c["CALLS"] += int(m[2]); c["DIFFERENCES"] += int(m[3])
        for l in s[:m.start()].splitlines():
            q = re.fullmatch(r"(.*\S) +(\d+)", l)
            if not q: print("?", f, l); continue
            k = q[1]; v = int(q[2]); k = re.sub(r"^(r_step|p_step|p_tuple|p_case|p_get|p_length).*", "other events", k)
            c[k] = max(c[k], v) if "most" in k or "deepest" in k else c[k] + v
    print("==", pat, n, "logs"); print("; ".join("%s %d" % x for x in sorted(c.items())))
