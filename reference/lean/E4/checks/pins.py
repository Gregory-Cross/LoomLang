#!/usr/bin/env python3
"""Check 2: the pages that this text follows are the ones it was read against.

    pins.py [--pages ROOT]         ROOT: another copy of the repository, in which the pages are looked up

pins.json has the SHA-256 of the page of edition 4 and of the three files of its folder that it counts in. If one changed, read what
changed, bring the text, the stored answers and the quotations up to it, and only then write the new digest into pins.json. The page itself
names the digests of the three others and of the page of edition 3; they must be the ones that are there. Exit 1 on any difference."""
import argparse, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
E4, E3 = "compiler/m2/editions/E4/", "compiler/m2/editions/E3/EDITION.md"
FILES = [E4 + "EDITION.md", E4 + "MEMBERS.md", E4 + "DIVISION-PRICE.md", E4 + "descriptor.json"]

p = argparse.ArgumentParser()
p.add_argument("--pages", type=Path, default=HERE.parents[3])
ROOT = p.parse_args().pages.resolve()
sys.stdout.reconfigure(encoding="utf-8")
pins = json.loads((HERE / "pins.json").read_text(encoding="utf-8"))
now = {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() if (ROOT / f).is_file() else "no such file" for f in [*FILES, E3]}
faults = [f"{f}: {now[f]}, pinned {pins.get(f)}" for f in FILES if now[f] != pins.get(f)] + [f"{f}: pinned, but not read" for f in pins if f not in FILES]
if (ROOT / FILES[0]).is_file():
    page = (ROOT / FILES[0]).read_text(encoding="utf-8")
    faults += [f"the page of edition 4 names another digest for {f}" for f in [*FILES[1:], E3] if f"[`{f}`]" not in page or f"`{now[f]}`" not in page]
print("\n".join(faults) if faults else f"pins: the {len(FILES)} files of edition 4 are the pinned ones, and the page of edition 3 is the one that they name")
sys.exit(1 if faults else 0)
