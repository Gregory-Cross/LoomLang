#!/usr/bin/env python3
"""Independent limited B8 audit: no imports of prior or revised evaluator."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DOCS = BASE / 'inputs/docs/spec/evaluator'
OLD = BASE / 'inputs/prior'


def tables():
    naturals, maps, programs, starts = {}, {}, {}, {}
    load = lambda s: json.loads(s.strip('\x60'))
    for line in (DOCS / 'CASES-DIVMOD-COMPARE.md').read_text().splitlines():
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        key = cells[0]
        if re.fullmatch(r'v\d+', key):
            n, w = map(int, cells[2:4])
            assert w == max(1, n.bit_length())
            naturals[key] = n
        elif re.fullmatch(r'A\d+', key):
            maps[key] = load(cells[1])
        elif re.fullmatch(r'P\d+', key):
            programs[key] = load(cells[6])
        elif re.fullmatch(r'G\d+', key):
            starts[key] = cells[1], cells[3], load(cells[4])
    assert (len(naturals), len(maps), len(programs), len(starts)) == (9, 8, 13, 51)
    return naturals, maps, programs, starts


def operands(naturals, maps, p, a):
    out = []
    for site in p['n0'][2]:
        form = p[site]
        if form[0] == 'literal':
            ref = form[1]
        elif form == ['local', 'd0.p0']:
            ref = maps[a].get('h0')
        elif form == ['tuple', []]:
            ref = None
        else:
            raise AssertionError(form)
        out.append((ref, naturals.get(ref)))
    return out


def width(n):
    return max(1, n.bit_length())


def natural_quote(op, x, y):
    """B8 positive/zero/compare rows; no prior model reused."""
    a, b = width(x), width(y)
    p = width(2 * (a + b + 2))
    if op == 'compare':
        work = a + b + 4 + 4*p + (2*a if a == b else 0)
        return ('cmp_equal' if a == b else 'cmp_different', work, 2)
    assert op == 'divmod'
    if y == 0:
        return ('zero', a+b+4, 3)
    # Algebraically simplify K+L to a+1, so R=a+4.
    tmp = a+b + 3*(a+4) + 8*p
    if a < b:
        return ('short', tmp, a+4)
    q, r = divmod(x, y)
    return ('funded', tmp + (b+1)*(8*a+1), 3+width(q)+width(r))


def anchor(naturals, maps, programs, starts, gid, override=None):
    """Only audited starts with either plain unary or P12 comparison prefix."""
    name, map_name, grant = starts[gid]
    if override is not None:
        grant = override
    w, c = grant['W'], grant['C']
    if not w:
        return {'stage': 'unvisited', 'before': (w, c), 'remaining': (w, c)}
    w -= 1
    if name == 'P12':
        assert w >= 4 and c >= 3
        w, c = w-4, c-3  # n5 tuple[] (1,1), n4 written case (3,2)
    if w < 2:
        return {'stage': 'visited-unquoted', 'before': (w, c), 'remaining': (0, c)}
    w -= 2
    p = programs[name]
    (_, x), (_, y) = operands(naturals, maps, p, map_name)
    arm, work, cells = natural_quote(p['n0'][1], x, y)
    if w < work:
        stage = 'work refusal'
    elif c < cells:
        stage = 'construction refusal'
    else:
        stage = 'commit'
    before = w, c
    return {
        'stage': stage, 'before': before, 'arm': arm, 'x': x, 'y': y,
        'widths': (width(x), width(y)), 'invoice': (work, cells),
        'remaining': (w-work, c-cells) if stage == 'commit' else before,
    }


def strict_width_control(naturals, maps, programs, starts, t):
    candidates = []
    for gid, (pid, amap, g) in starts.items():
        p = programs[pid]
        if p['n0'][1] != 'compare':
            continue
        (_, x), (_, y) = operands(naturals, maps, p, amap)
        if x is None or y is None or width(x) != width(y) or x == y:
            continue
        for w in t[gid]['W']:
            for c in t[gid]['C']:
                q = anchor(naturals, maps, programs, starts, gid, {'W': w, 'C': c})
                if q['stage'] == 'commit':
                    candidates.append(((len(p), w+c, w, pid, gid), q))
    key, q = min(candidates)
    assert key == (3, 45, 43, 'P08', 'G45')
    assert q['x'] == 9 and q['y'] == 8
    first = (q['x'] ^ q['y']).bit_length()-1
    higher = width(q['x']) - 1 - first
    assert (first, higher, q['remaining']) == (0, 3, (0, 0))
    print('cheapest paid strict equal-width comparison within old bounded axes:',
          key, q, 'first differing digit', first, 'higher positions equal', higher)


def main():
    data = tables()
    naturals, maps, programs, starts = data
    fixed = json.loads((OLD/'FIXED.json').read_text())['cases']
    matrix = json.loads((OLD/'MATRIX.json').read_text())['clauses']
    thresholds = json.loads((OLD/'THRESHOLDS.json').read_text())['rows']
    missing = sum(r['alternative'] == '—' for r in csv.DictReader(
        (OLD/'CLAUSES.tsv').open(encoding='utf-8'), delimiter='\t'))
    assert missing == 37
    # Strict phases or operand premises, not a generic terminal tag.
    predicates = {
        'R24': lambda a: a.get('arm') in {'zero','short','cmp_equal','cmp_different'}
        and a['stage'].endswith('refusal'),
        'R25': lambda a: a.get('arm') in {'zero','short','cmp_equal','cmp_different'}
        and a['stage'] == 'commit',
        'Z09': lambda a: a.get('arm') == 'zero' and a['stage'] == 'commit',
        'D12': lambda a: a.get('arm') == 'funded' and a['stage'] == 'commit',
        'C08': lambda a: a.get('arm') == 'cmp_equal' and a['stage'] == 'commit',
        'C12': lambda a: a.get('arm', '').startswith('cmp_') and a['stage'] == 'commit',
        'C10': lambda a: a.get('arm', '').startswith('cmp_') and a['stage'].endswith('refusal'),
        'R21': lambda a: a.get('arm') in {'funded','short'} and a['widths'][1] >= 2,
        'R45': lambda a: a['stage'] == 'unvisited',
    }
    suspects = {
        ('G04','R24'):'P', ('G04','R25'):'R', ('G07','Z09'):'R',
        ('G24','D12'):'R', ('G49','C08'):'R', ('G49','C12'):'R',
        ('G43','C10'):'R', ('G23','R21'):'P', ('G02','R45'):'X', ('G24','R45'):'X',
    }
    positives = {
        ('G07','R24'), ('G11','R25'), ('G11','Z09'), ('G25','D12'),
        ('G45','C08'), ('G43','C12'), ('G49','C10'), ('G19','R21'), ('G04','R45'),
    }
    for (gid, clause), prior in suspects.items():
        a = anchor(*data, gid)
        old = matrix[clause]
        assert old['codes'][old['row_order'].index(gid)] == prior
        assert not predicates[clause](a), (gid, clause, a)
        print(f'{gid}/{clause}: {prior} -> premise absent at compared event; {a}')
    for gid, clause in sorted(positives):
        assert predicates[clause](anchor(*data, gid)), (gid, clause)
    print('positive scope counterparts:', len(positives))
    for gid in sorted({gid for gid,_ in suspects} | {g for g,_ in positives} | {'G05','G06','G50'}):
        a = anchor(*data, gid)
        ordinary, exact = fixed[gid]
        reaches = [r for r in ordinary['reached'] if r[:2] == ['n0',1]]
        attempts = [r for r in ordinary['attempts'] if (r['site'],r['visit']) == ('n0',1)]
        assert bool(reaches) == (a['stage'] != 'unvisited')
        assert bool(attempts) == ('invoice' in a)
        if attempts:
            q, = attempts
            assert q['before'] == list(a['before']) and q['row'] == a['arm']
            assert q['work'] == a['invoice'][0]
            assert q.get('measured_construction', q.get('quoted_construction')) == a['invoice'][1]
            assert ('Commit' in q['phases']) == (a['stage'] == 'commit')
        s = exact['projection']['purchased']
        assert s['debit'] == list(a['invoice'] if a['stage'] == 'commit' else (0,0))
        assert s['available'] == list(a['remaining'])
    print('independent selected-event arithmetic agrees on control reaches, settlement and samples')
    pairs = Counter()
    for gid, (pid, map_name, grant) in starts.items():
        p = programs[pid]
        if p['n0'][1] == 'divmod':
            (_, x), (_, y) = operands(naturals, maps, p, map_name)
            if x is not None and y is not None and y > 0:
                pairs[x,y] += 1
    eq = sorted(p for p in pairs if width(p[0]) == width(p[1]))
    assert eq == [(7,7)] and not any(x < y for x,y in eq)
    mins = [(x,y) for x in range(4) for y in range(1,4) if x < y and width(x) == width(y)]
    assert min(mins) == (0,1) and min((x,y) for x,y in mins if x > 0) == (2,3)
    print('equal-width positive-divisor pairs in fixed syntax/map roster:',eq,
          '; minima outside it: all naturals (0,1), positive dividend (2,3)')
    strict_width_control(*data, thresholds)
    assert all(c in thresholds['G24']['C'] for c in (0,5,6,7))
    assert 3 in thresholds['G24']['W']
    for c, endpoints, sign in [(0,(5,7),'short'),(5,(0,2),'undetermined'),
                               (6,(0,1),'undetermined'),(7,(0,0),'sufficient')]:
        q = anchor(*data,'G24',{'W':3,'C':c})
        assert q['stage']=='work refusal'
        e = max(0,5-c), max(0,7-c)
        s = 'sufficient' if e[1] == 0 else 'short' if e[0] > 0 else 'undetermined'
        assert (e,s)==(endpoints,sign)
    print('G24 at W=3 exercises all three clipped signs and a singleton without size access')
    g30, _ = fixed['G30']
    n4 = next(x for x in g30['attempts'] if x['site']=='n4')
    assert n4['quoted_construction']==3 and n4['before'][1]==2
    assert len({x['reference'] for x in n4['args']})==1 and len(n4['args'])==2
    assert n4['terminal']=={'kind':'allowance','cause':'construction','at':'PairCheck'}
    print('G30 repeated-reference slot count alone separates 1+unique refs from 1+positions')
    print('PASS: 10 old-credit defects, 9 positive scopes, 37 old missing competitors')


if __name__ == '__main__':
    main()
