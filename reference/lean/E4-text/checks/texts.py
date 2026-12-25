#!/usr/bin/env python3
"""Are the C texts of ../texts what the compiler of this repository writes for the documents beside them?  Needs no Lean, a second.

    python3 -B checks/texts.py

compiler/m2/machine/a1_emit.py prints each text again, for NAME.json, and it must be NAME.c.txt byte for byte. Exit 1 if one differs."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def check(root=HERE.parents[2], place=HERE):
    sys.path.insert(0, str(root / "compiler/m2/machine"))
    try:
        import a1_emit
    except ImportError:
        print(f"texts: no compiler in {root}: this check needs the whole repository")
        return False
    documents = sorted((place / "texts").glob("*.json"))
    other = [d.stem for d in documents if a1_emit.emit(d.read_bytes(), "production")[0] != d.with_suffix(".c.txt").read_bytes()]
    names = {d.stem for d in documents} ^ {f.name[:-6] for f in (place / "texts").glob("*.c.txt")}
    print(f"texts: {len(documents)}, " + (f"other than the compiler writes: {', '.join(other)}" if other else "all as the compiler writes them") + (f"; without a partner: {names}" if names else ""))
    return bool(documents) and not other and not names


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(0 if check() else 1)
