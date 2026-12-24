"""check_pages.py on the pages whose names are given only."""
import sys, re, pathlib
p = pathlib.Path(sys.argv[1]) / "docs/start/check_pages.py"; s = p.read_text(); names = sys.argv[2:]
s = s.replace("text = {p:", f"PAGES = PAGES[:2] + [p for p in PAGES if any(n in p for n in {names!r})]\ntext = {{p:", 1).replace("__file__", repr(str(p)))
exec(compile(s, "check_pages", "exec"))
