"""python3 older.py BASE NEW PROFILE FIRST COUNT : drawn programs under an older profile give the same bytes, exit and message in both images."""
import sys, random; sys.dont_write_bytecode = True
from draw import draw; from note import document; from image import record
n = off = 0; codes = {}
for seed in range(int(sys.argv[4]), int(sys.argv[4]) + int(sys.argv[5])):
    defs, x = draw(seed, sys.argv[3] == 'a4-pair'); r = random.Random(seed)
    for g in ({'W': 450, 'C': 10**5}, {'W': r.randint(1, 300), 'C': r.randint(0, 40)}, {'W': 300, 'C': 300, 'L': 5}):
        d = document(defs, x, g, sys.argv[3]); a, b = record(sys.argv[1], d), record(sys.argv[2], d); n += 1; off += a != b; codes[a[0]] = codes.get(a[0], 0) + 1
print(sys.argv[3], n, 'runs', off, 'differ; exits', codes)
