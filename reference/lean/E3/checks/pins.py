#!/usr/bin/env python3
"""Check 2: the two pages that this text follows are the ones it was read against.

pins.json has the SHA-256 of EDITION.md and descriptor.json. If one changed, read what changed, bring the text and its
quotations up to it, and only then write the new digest into pins.json. The digest of the descriptor must also be the one
that EDITION.md names. Exit 1 on any difference."""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EDITION, DESCRIPTOR = "compiler/m2/editions/E3/EDITION.md", "compiler/m2/editions/E3/descriptor.json"

pins = json.loads((HERE / "pins.json").read_text(encoding="utf-8"))
now = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() if (ROOT / p).is_file() else "no such file" for p in (EDITION, DESCRIPTOR)}
faults = [f"{p}: {now[p]}, pinned {pins.get(p)}" for p in now if now[p] != pins.get(p)] + [f"{p}: pinned, but not read" for p in pins if p not in now]
if (ROOT / EDITION).is_file() and f"SHA-256 `{now[DESCRIPTOR]}`" not in (ROOT / EDITION).read_text(encoding="utf-8"):
    faults.append("EDITION.md names another digest for descriptor.json")
print("\n".join(faults) if faults else "pins: EDITION.md and descriptor.json are the pinned ones")
sys.exit(1 if faults else 0)
