"""PROPOSED. Turns the draft's 120 questions and the reader's 30 into the rules of PAGE.md, adds 30 of its own, answers all from
ops.py and says which answer changes with which choice. usage: python3 questions.py DRAFT-CASES.tsv READER-QUESTIONS.tsv FOLDER"""
import csv, re, sys
import ops
from ops import NONE, Quote, h, is_num, quote, settle, ends
from run import Run, UNDEF, text

NAMES = {'iadd': 'add', 'isub': 'minus', 'imul': 'mul', 'icmp': 'compare', 'idiv': 'divmod', 'iand': 'and', 'ior': 'or',
         'ixor': 'xor', 'ishl': 'shl', 'ishr': 'shr'}
OWN = '''sub 3 5|sub 5 -3|sub -5 3|sub -3 -5|sub -5 -3|sub 5 -3 (99,3)|minus 3 5|minus -5 -5|minus 5 3|add -1 1|mul -4 -4|mul -8 0|divmod -4 -3|divmod -1 8|
divmod -1 -8|divmod -3 5|divmod 7 -8|divmod 5 5|divmod 7 0|shl 5 -1|shl -5 -1|shr 5 -2|shr -1 -3|shr 0 -5|shl 0 -5|shr -9 9|and -4 6|or -4 6|
get T(5,6) -1|compare -3 5'''

def value(s):
    s = s.strip()
    if s == 'T()': return ('T', ())
    if s == 'T(N(5))' or s == 'T(5)': return ('T', (5,))
    if s == 'T(5,6)': return ('T', (5, 6))
    m = re.fullmatch(r'[IN]\((.*)\)|(-?\d+)', s); n = m[1] or m[2]
    return int(n) if re.fullmatch(r'0|-?[1-9]\d*', n) else None

def load(cases, reader):
    out = []
    for name, path in (('D', cases), ('R', reader)):
        for r in csv.DictReader(open(path), delimiter='\t'):
            op, a = r['op'], [r[k] for k in 'xy' if r[k] != '-']
            v = [value(s) for s in a]
            if op == 'ineg': op, v = 'minus', [0] + v
            out.append((name + r['id'].zfill(3), NAMES.get(op, op), v, r['grant'], ' '.join([r['op']] + a)))
    for i, q in enumerate(OWN.replace('\n', '').split('|')):
        p = q.split(' '); out.append(('N%03d' % (i + 1), p[0], [value(s) for s in p[1:3]], p[3] if len(p) > 3 else '-', q))
    return out

def one(op, v, W):
    if op in ('int', 'nat'): return 'gone'
    if None in v: return 'refused'
    if op == 'get':
        t, i = v
        if ops.FAULT == 'get-counts-from-the-end' and is_num(i) and i < 0: i += len(t[1])
        if is_num(t) or t[0] != 'T' or not is_num(i): return Quote('get.wrong-kind', 'work', h(t) + h(i) + 1, 0, NONE)
        if 0 <= i < len(t[1]): return Quote('get.inside', 'work', 2 + h(i), 0, t[1][i])
        return Quote('get.outside', 'work', h(t) + h(i) + 1, 0, NONE)
    return quote(op, *v, W)

def answer(op, v, grant, change=None):
    W, C = map(int, grant[1:-1].split(',')) if grant != '-' else (None, None)
    if change == 'keep the size': ops.FAULT = 'sign-and-size'
    if change == 'sub below 0': ops.FAULT = 'sub-goes-below'
    q = one(op, v, W)
    if change in ('keep the size', 'sub below 0'): ops.FAULT = None
    if isinstance(q, str): return ({'gone': 'no such operation: with one kind of number nothing is to be converted', 'refused': 'the document is refused: exit 2'}[q], '-', '-', '-')
    byzero = op == 'divmod' and v[1] == 0 and is_num(v[0])
    if byzero and change in ('undefined', 'stop'): q = Quote('divmod.zero', 'work', h(v[0]) + 2, 0, UNDEF)
    nums = [z for z in v if is_num(z)]
    if change == 'no digits below 0' and op in ('shl', 'shr', 'and', 'or', 'xor') and min(nums) < 0:
        q = Quote(op + '.wrong-kind', 'work', sum(map(h, v)) + 1, 0, NONE)
    said = 'the run stops: division by zero' if byzero and change == 'stop' else text(q.result) if q.result is not None else 'not formed'
    if W is None: how = 'paid'
    else:
        what, more = settle(q, W, C)
        if what == 'paid': how = 'paid, left (%d,%d)' % more
        else:
            how = 'refused at %s, short by (%s,%s)' % (what, *('null' if m is None else m for m in more))
            if q.kind == 'sized' and what == 'WorkCheck': how += ', possible constructions %d..%d' % ends(q.S)
    return said, str(q.w) if q.w else 'not written', str(q.c) if q.c is not None else '-', how

def two_kinds(id, op, asked, grant):
    """The draft's own way of asking: I(3) and N(3) are two values. Only for D and R."""
    p = asked.split(' ')
    if p[0] == 'ineg': p = ['isub', 'I(0)', p[1]]
    v = [('Z', value(s)) if s[0] == 'I' else value(s) for s in p[1:]]
    if any(x is None or x == ('Z', None) for x in v): return None
    r = Run.__new__(Run); r.zero, r.kinds = 'pair', 'two'
    if p[0] in ('int', 'nat'): q = r.turn(p[0], v[0])
    elif p[0] in ('get', 'add'): 
        if p[0] == 'get': q = Quote('get.wrong-kind', 'work', 3, 0, NONE)
        else: q = r.prim('add', *v, None)
    else: q = r.prim({'minus': 'sub'}.get(NAMES[p[0]], NAMES[p[0]]), *v, None)
    return (text(q.result) if q.result is not None else 'not formed', str(q.w), str(q.c)) if q.w else None

CHANGES = ('undefined', 'stop', 'sub below 0', 'keep the size', 'no digits below 0')
def table(cases, reader):
    rows = []
    for id, op, v, grant, asked in load(cases, reader):
        base = answer(op, v, grant); other = []
        if id[0] != 'N':
            t = two_kinds(id, op, asked, grant)
            strip = lambda s: re.sub(r'\+(\d)', r'\1', s)
            if t and (strip(t[0]), *t[1:]) != base[:3]: other.append('two kinds: %s [%s,%s]' % t)
        for ch in CHANGES:
            a = answer(op, v, grant, ch)
            if a != base: other.append('%s: %s [%s,%s]%s' % (ch, *a[:3], '' if a[3][:4] == 'paid' else ' ' + a[3]))
        now = ' '.join([op] + ['refused text' if x is None else text(x) for x in v])
        rows.append((id, asked, now, grant, *base, '; '.join(other) or '-'))
    return rows

if __name__ == '__main__':
    rows = table(*sys.argv[1:3]); folder = sys.argv[3]
    with open(folder + '/answers.tsv', 'w') as f:
        print('id', 'as asked', 'here', 'grant', 'result', 'work', 'construction', 'what happens', 'other answers with other choices', sep='\t', file=f)
        for r in rows: print(*r, sep='\t', file=f)
    count = {k: sum(k + ':' in r[-1] for r in rows) for k in ('two kinds',) + CHANGES}
    print(len(rows), 'questions; answers that change:', count, '; that change with no choice:', sum(r[-1] == '-' for r in rows))
