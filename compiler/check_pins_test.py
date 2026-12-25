#!/usr/bin/env python3
"""Does check_pins.py leave out what Lake built, and nothing beside it?  python -B compiler/check_pins_test.py     a second; writes only in a temporary folder

Lake writes C files under .lake, and those of reference/lean/E4-text hold digests from its texts. They are made files, so no digest in them is a pin.
A digest in a folder whose name only looks like .lake must still be found."""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pins

DIGEST = "ab" * 32  # not written out: check_pins.py reads this file too


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        scanner = root / "scanner.py"
        scanner.write_text("", encoding="utf-8")
        for name in ("proofs/.lake/build/ir/made.c", "proofs/written.c", "proofs/lake/written.c", "proofs/.lake2/written.c"):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("// " + DIGEST + "\n", encoding="utf-8")
        found = sorted(check_pins.discover(root, 100, scanner)[0])
    due = ["proofs/.lake2/written.c", "proofs/lake/written.c", "proofs/written.c"]
    print("as it should be" if found == due else f"WRONG: found {found}, due {due}")
    return found != due


if __name__ == "__main__":
    sys.exit(main())
