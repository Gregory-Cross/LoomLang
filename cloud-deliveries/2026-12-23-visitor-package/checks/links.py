#!/usr/bin/env python3
"""Every link, heading link and path of the pages. usage: links.py CLONE [--plant]   (--plant adds a wrong path, a wrong heading and a wrong path in backticks)"""
import pathlib, re, sys
R = pathlib.Path(sys.argv[1]).resolve(); plant = "--plant" in sys.argv
OLD = ["docs/about/DESIGN-EXPLAINED.md", "docs/about/HOW-IT-WAS-BUILT.md", "docs/about/WHERE-TO-PICK-UP.md", "reference/ocaml/README.md"]
NEW = ["README.md", *sorted(str(p.relative_to(R)) for p in (R / "docs/start").glob("*.md")), *sorted(str(p.relative_to(R)) for p in (R / "examples").rglob("*.md"))]
def heads(p):
    seen, out, fence = {}, set(), False
    for line in p.read_text().splitlines():
        if re.match(r"(```|~~~)", line): fence = not fence
        m = re.match(r"#{1,6} (.*)", line)
        if fence or not m: continue
        s = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", m[1]).replace("`", "").replace("*", "").strip().lower()
        s = "".join(c for c in s if c.isalnum() or c in " -_").replace(" ", "-"); k = seen.get(s, 0); seen[s] = k + 1; out.add(s if not k else f"{s}-{k}")
    return out
count = {}; bad = []; web = set()
def ok(kind, cond, what): count[kind] = count.get(kind, 0) + 1; cond or bad.append((kind, *what))
for f in NEW + OLD:
    p = R / f; t = re.sub(r"^(```|~~~).*?^\1", "", p.read_text(), flags=re.S | re.M)
    if plant and f == "README.md": t += "\n[a](docs/start/RUNN.md) [b](docs/start/RUN.md#nowhere) `docs/start/none.json`\n"
    for target in re.findall(r"\]\(([^)\s]+)\)", t):
        if target.startswith("http"): web.add(target); continue
        a, _, h = target.partition("#"); q = (p.parent / a).resolve() if a else p
        ok("files and folders", q.exists() and q.is_relative_to(R), (f, target))
        if h and q.is_file(): ok("headings", h in heads(q), (f, target))
    if f in NEW:
        for x in re.findall(r"`([\w.\-/]+/[\w.\-/]*|[\w\-]+\.(?:json|md|py|html))`", t):
            if x.startswith(("/", "a2-")) or x in ("my.json",): continue
            ok("paths in backticks", any((d / x).exists() for d in (R, p.parent)), (f, x))
print(count, "| broken:", bad); print("on the web, not followed here:", *sorted(web)); sys.exit(bool(bad))
