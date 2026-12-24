#!/usr/bin/env python3
"""Check 1: every quotation written in this folder stands in its page.

    quotes.py [--pages ROOT]       ROOT: another copy of the repository, in which the pages are looked up

The quotations of borrowed text are looked at by check 1 of ../../E3, whose way of reading them this one uses. Exit 1 on a fault, also if
the page of edition 4 isn't there."""
import argparse, importlib.util, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("quotes3", HERE.parent / "E3/checks/quotes.py")
old = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(old)
PAGE = "compiler/m2/editions/E4/EDITION.md"


class Folder(type(HERE)):
    """This folder; the files of the library stand in LoomE4."""
    def glob(self, pattern):
        return Path(self).glob(pattern.replace("LoomE3", "LoomE4"))


old.HERE = Folder(HERE)
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pages", type=Path, default=old.ROOT)
    old.ROOT = p.parse_args().pages.resolve()
    code = old.main()
    if not (old.ROOT / PAGE).is_file():
        print(f"{PAGE} isn't in {old.ROOT}: install the page of edition 4 first, or name a copy of the repository that has it with --pages")
    sys.exit(code)
