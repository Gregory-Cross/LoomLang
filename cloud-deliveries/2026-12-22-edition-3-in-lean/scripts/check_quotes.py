"""Look up every sentence quoted after SOURCE in the Lean files and in CHOICES.md.

Usage: check_quotes.py [file ...]   (default: the delivery's own files). Exit 1 if one is not found."""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
QUOTE = re.compile(r'SOURCE ([A-Za-z0-9_./-]+): "(.*?)"\s*(?=$|-/|SOURCE|`|\*|CHOICE)', re.S | re.M)

def squeeze(text):
    return " ".join(text.split())

def main(names):
    files = [Path(n) for n in names] or sorted([*HERE.glob("LoomE3/**/*.lean"), HERE / "Main.lean", HERE / "CHOICES.md"])
    pages, good, bad = {}, 0, 0
    for file in files:
        text = file.read_text(encoding="utf-8")
        # A quotation that runs over several comment lines keeps no comment marks.
        marks = text.count("SOURCE ")
        text = re.sub(r"\n\s*-- ", "\n", text)
        found = 0
        for page, sentence in QUOTE.findall(text):
            found += 1
            if page not in pages:
                path = ROOT / page
                pages[page] = squeeze(path.read_text(encoding="utf-8")) if path.is_file() else ""
            if squeeze(sentence) in pages[page]:
                good += 1
            else:
                bad += 1
                print(f"NOT FOUND {file.name}: {page}: {sentence[:120]}")
        if found != marks:
            print(f"note {file.name}: {marks} marks, {found} quotations read")
    print(f"{good} found, {bad} not found, {len(pages)} pages")
    return 1 if bad or not good else 0

sys.exit(main(sys.argv[1:]))
