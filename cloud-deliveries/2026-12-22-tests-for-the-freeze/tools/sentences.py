"""The sentences of an EDITION.md with their lines.  python3 -B sentences.py EDITION.md > sentences.tsv
An id is L<line>.<n>: the n-th sentence of that line. A table row is one sentence. Headings, rulers and head rows are left out."""
import re, sys
STOP = re.compile(r"(?<=[.!?])\s+(?=[A-Z*“\[>])")
def sentences(text):
    for n, line in enumerate(text.split("\n"), 1):
        line = line.strip()
        if not line or line.startswith("#") or re.fullmatch(r"[|\-: ]+", line): continue
        if line.startswith("|"):
            if line.startswith(("| Row |", "| Category |")): continue
            yield "L%d" % n, line; continue
        line = re.sub(r"^>\s*", "", line); k = 0
        for part in STOP.split(line):
            k += 1; yield "L%d.%d" % (n, k), part
if __name__ == "__main__":
    for i, s in sentences(open(sys.argv[1], encoding="utf-8").read()): print(i, s, sep="\t")
