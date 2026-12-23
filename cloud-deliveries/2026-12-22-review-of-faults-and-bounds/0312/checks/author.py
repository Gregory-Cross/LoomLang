"""Bridge to the thing under attack (called on purpose, card 0312): the delivered calculator, checker and kernel. load(DELIVERY)."""
import sys, own
def load(path):
    sys.path.insert(0, path); sys.dont_write_bytecode = True
    import bounds, calculator, checker
    return bounds, calculator, checker
def conv(D): return frozenset(s if s[0] == 'n' else ('t', tuple(map(conv, s[1]))) if s[0] == 't' else ('c', s[1], s[2], conv(s[3])) for s in D)
def table(cert):                             # the delivered certificate in own terms; None if two rows collapse
    T = {(r['definition'], tuple(map(conv, r['args']))): (r['rank'], (conv(r['summary'][0]),)+tuple(r['summary'][1:])) for r in cert['table']}
    return T if len(T) == len(cert['table']) else None
def inside(p, b): return all(l <= x <= u for l, x, u in zip(b[0], p, b[1]))
