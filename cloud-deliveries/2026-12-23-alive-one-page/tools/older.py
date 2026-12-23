"""Edition 3's two profiles, drawn programs: the image before and after the patches give the same bytes, messages and exit codes. older.py BASE NEW FROM TO"""
import sys, collections, lang, image
b, n, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); c = collections.Counter()
for s in range(lo, hi):
    defs, arg = lang.draw(s)
    for prof in ('a3b-pair', 'a3a-pair'):
        for g in ({'W': 300, 'C': 10**6}, {'W': 60, 'C': 25}, {'W': 300, 'C': 9, 'L': 5}):
            d = lang.doc(defs, arg, g, profile=prof); o = 'linked-exact' if s % 2 else 'ordinary'; x, y = image.raw(b, d, o), image.raw(n, d, o)
            c['same' if x == y else 'DIFFERENT'] += 1; c['exit %d' % x[0]] += 1
print(dict(c))
