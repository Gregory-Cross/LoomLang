"""prep.py START.json OUT.txt: write the admitted input of a Loom start document as plain text.
Prefix order, blank separated: `N 7` a number, `T 3` a tuple and then its 3 fields,
`C 1` case number 1 and then its content (the name of the choice is not kept)."""
import json, sys

def text(doc):
    pool = doc['pool']
    out = []
    def walk(name):
        v = pool.get(name, ['tuple', []] if name == 'empty' else None)
        if isinstance(v, int):
            out.append('N %d' % v)
        elif v[0] == 'natural':
            out.append('N %d' % int('0' + v[2][::-1], 2))
        elif v[0] == 'tuple':
            out.append('T %d' % len(v[1]))
            for f in v[1]:
                walk(f)
        elif v[0] == 'case':
            out.append('C %d' % v[3])
            walk(v[4])
        else:
            raise ValueError('unknown pool entry ' + name)
    walk(doc['admissions'][doc['offered'][0]])
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    sys.setrecursionlimit(100000)
    sys.set_int_max_str_digits(0)
    with open(sys.argv[1], encoding='utf-8') as f:
        s = text(json.load(f))
    with open(sys.argv[2], 'w') as f:
        f.write(s)
