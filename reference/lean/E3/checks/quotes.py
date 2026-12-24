#!/usr/bin/env python3
"""Check 1: every quotation of this folder stands in its page.

A quotation is written SOURCE, the path of the page from the root of the repository, a colon, and the sentence in
straight quotes. White space is not compared; in a .json page there may be more or less of it between the signs. Exit 1 if a sentence is not in its page, or if a mark can't be read."""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
MARK = re.compile(r'SOURCE [\w./-]+\.\w+:')
QUOTE = re.compile(r'SOURCE ([\w./-]+\.\w+): "(.*?)"[ \t]*(?=$|-/)', re.S | re.M)


def squeeze(text, page=""):
    if page.endswith(".json"):                                  # none outside the texts of the document
        return re.sub(r'("(?:[^"\\]|\\.)*")|\s+', r"\1", text)
    return " ".join(text.split())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    files = sorted([*HERE.glob("*.lean"), *HERE.glob("*.md"), *HERE.glob("LoomE3/**/*.lean")])
    pages, good, bad = {}, 0, 0
    for file in files:
        text = re.sub(r"\n\s*-- ", "\n", file.read_text(encoding="utf-8"))      # a quotation over several -- lines
        found = QUOTE.findall(text)
        marks = len(MARK.findall(text))
        if len(found) != marks or any(MARK.search(s) for _, s in found):
            bad += 1
            print(f"{file.relative_to(HERE)}: {marks} marks, {len(found)} quotations could be read")
        for page, sentence in found:
            if page not in pages:
                path = ROOT / page
                pages[page] = squeeze(path.read_text(encoding="utf-8"), page) if path.is_file() else ""
            if squeeze(sentence, page) and squeeze(sentence, page) in pages[page]:
                good += 1
            else:
                bad += 1
                print(f"{file.relative_to(HERE)}: not in {page}: {squeeze(sentence)[:150]}")
    print(f"quotations: {good} found in {len(pages)} pages, {bad} faults")
    return 1 if bad or not good else 0


if __name__ == "__main__":
    sys.exit(main())
