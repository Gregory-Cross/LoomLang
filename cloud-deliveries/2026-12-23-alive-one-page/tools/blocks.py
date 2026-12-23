"""The list of blocks against one.py's own value, written from PAGE.md A-e 5, and against the tree that TREE_IMAGE prints.
blocks.py TREE_IMAGE LIST_IMAGE FROM TO"""
import sys, collections, lang, one, image, printing
def expect(vals):
    out, seen = [], {}
    def go(v):
        k = ('natural', v.data) if v.kind == 'nat' else ('tuple', tuple(go(x) for x in v.data)) if v.kind == 'tuple' else ('case', v.data[0], {'option': 2, 'order': 3}[v.data[0]], v.data[1], go(v.data[2]))
        if k not in seen: seen[k] = len(out); out.append([list(x) if type(x) is tuple else x for x in k])
        return seen[k]
    return [go(v) for v in vals], out
def main():
    t, l, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); c = collections.Counter()
    for s in range(lo, hi):
        d = lang.doc(*lang.draw(s), {'W': 400, 'C': 10**6, 'L': 10**6}); m = one.Run(d).run()
        if m['end'] != 'result': c[m['end']] += 1; continue
        a, b = image.run(t, d)['rows'][-1]['projection'], image.run(l, d)['rows'][-1]['projection']
        (r,), out = expect([m['value']]); shared = len(a['result']) if isinstance(a['result'], str) else 1
        ok = (r, out) == (b['result'], b['blocks']) and str(a['result']) == printing.tree(b['blocks'], b['result'])
        c['result same' if ok else 'DIFFERENT'] += 1; c['with more than 5 blocks'] += len(out) > 5
    print(dict(c))
one.deep(main)
