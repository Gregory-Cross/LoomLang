#!/usr/bin/env python3
"""fuzz.py SEED COUNT DOCS > FILE : a few bytes of a right document changed, put in or cut out, so that most become wrong UTF-8."""
import random, sys
from pathlib import Path
R = random.Random(int(sys.argv[1])); out = sys.stdout.buffer
docs = [b for b in (p.read_bytes().replace(b"\n", b" ") for p in sorted(Path(sys.argv[3]).iterdir())) if len(b) < 3000]
def scalar(): return chr(R.choice([R.randrange(0x80, 0x800), R.randrange(0x800, 0xd800), R.randrange(0xe000, 0x10000), R.randrange(0x10000, 0x110000)])).encode()
for i in range(int(sys.argv[2])):
    b = bytearray(R.choice(docs)); marks = [m for m in range(len(b)) if b[m] == 34]
    at = R.choice(marks) + 1 if marks and R.random() < .5 else b.find(b'"build":"') + 9 if R.random() < .8 else R.randrange(len(b))
    c = scalar(); k = R.randrange(5)
    if k == 1: c = c[:-1]
    elif k == 2: c = c[1:]
    elif k == 3: c = bytes([c[0]]) + bytes(R.randrange(0x70, 0xd0) for _ in c[1:])
    elif k == 4: c = bytes(R.randrange(0x20, 0x100) for _ in range(R.randrange(1, 5)))
    b[at:at] = c
    out.write(bytes(b).replace(b"\n", b" ") + b"\n")
