#!/usr/bin/env python3
"""compare.py ANSWERS.jsonl EXPECTED.jsonl RECORDS.jsonl.gz DOCUMENTS [quiet] [--all] [--plant KIND NAME OBSERVER]
Compares the desk answers with the stored set: ending, exit, SHA-256 and bytes of every record,
count and byte of every refusal, and the document's own hash. Words of a refusal are listed, not compared."""
import sys, json, gzip, re, hashlib, os
def ending(a):
    """my ending in the set's words: with the axis of a cut, the boundary of a stop, the stage of a refusal"""
    if a['ending'] == 'refusal': return {'screen': 'analysis as operand', 'grounds': '%s grounds' % a.get('count')}.get(a['stage'], 'document error')
    if a['ending'] in ('cut', 'stop'):
        last = [json.loads(l) for l in a['text'].rstrip('\n').split('\n')]; st = [d for d in last if d['kind'] == 'private-event'][-1]['terminal']['stop']
        return a['ending'] + ' ' + (st['axis'] if a['ending'] == 'cut' else st['after'])
    return a['ending']
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
def load(p): return [json.loads(l) for l in (gzip.open(p, 'rt') if p.endswith('.gz') else open(p))]
def stored_kind(w):
    """what the stored words say: reader byte, count of grounds, screen or document"""
    m = re.search(r'at byte (\d+)', w)
    if m: return ('reader', int(m[1]))
    m = re.search(r'(\d+) independent|(\d+) (?:[\w-]+ )*(?:grounds|faults|refusals)', w)
    if m: return ('grounds', int(m[1] or m[2]))
    return ('other', None)
def compare(ans, exp, rec, docs, names=None):
    A = {(n, o): a for n, o, a in ans}; E = {e['name']: e for e in exp}; R = {(n, o): t for n, o, t in rec}
    out, words, n_ok = [], [], {'record': 0, 'refusal': 0}
    if len(R) != len(rec): out.append(('-', '-', 'a record is stored twice'))
    for (n, o), a in A.items():
        if n not in E: out.append((n, o, 'the set lacks this document')); continue
        x = E[n]['decided'][o]; bad = []
        raw = open(os.path.join(docs, n + '.json'), 'rb').read()
        if E[n]['document'] not in (hashlib.sha256(raw).hexdigest(), hashlib.sha256(raw.rstrip(b'\n')).hexdigest()): bad.append('hash of the document')
        if ending(a) != x['ending']: bad.append('ending %s, stored %s' % (ending(a), x['ending']))
        if a['exit'] != x['exit']: bad.append('exit')
        t = R.get((n, o))
        if a['ending'] == 'refusal':
            if t is not None: bad.append('a record is stored for a refusal')
            k, v = stored_kind(x.get('words', '')); mine = {'reader': ('reader', a.get('byte')), 'grounds': ('grounds', a.get('count'))}.get(a['stage'], ('other', None))
            if (k, v) != mine: bad.append('words say %s %s, mine %s %s' % (k, v, *mine))
            words.append((n, o, a['stage'], a['reason'], x.get('words')))
        else:
            if t is None: bad.append('no record stored')
            else:
                if sha(t) != x.get('sha256'): bad.append('stored hash is not the hash of the stored record')
                if a['sha256'] != x.get('sha256'): bad.append('sha256 differs from mine')
                if t != a['text']: bad.append('bytes differ: ' + where(a['text'], t))
        if bad: out.append((n, o, '; '.join(bad)))
        else: n_ok['refusal' if a['ending'] == 'refusal' else 'record'] += 1
    return out, words, n_ok
def where(m, s):
    A, B = m.split('\n'), s.split('\n')
    if len(A) != len(B): return '%d lines, stored %d' % (len(A) - 1, len(B) - 1)
    for i, (x, y) in enumerate(zip(A, B)):
        if x != y:
            try: return 'line %d %s' % (i, member(json.loads(x), json.loads(y)) or 'only the spelling')
            except ValueError: return 'line %d is no JSON' % i
def member(a, b, p=''):
    if type(a) != type(b): return '%s mine %s stored %s' % (p, str(a)[:80], str(b)[:80])
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if (k in a) != (k in b): return '%s/%s only in %s' % (p, k, 'mine' if k in a else 'the set')
            r = member(a[k], b[k], p + '/' + k)
            if r: return r
        return None
    if isinstance(a, list):
        if len(a) != len(b): return '%s has %d parts, stored %d' % (p, len(a), len(b))
        for i, (x, y) in enumerate(zip(a, b)):
            r = member(x, y, '%s/%d' % (p, i))
            if r: return r
        return None
    return None if a == b else '%s mine %s stored %s' % (p, a, b)
if __name__ == '__main__':
    d, w, ok = compare(load(sys.argv[1]), load(sys.argv[2]), load(sys.argv[3]), sys.argv[4])
    for x in d: print('DIFFERS', *x)
    if 'words' in sys.argv:
        for x in w:
            if x[1] == 'ordinary' or (x[0], 'ordinary') not in {(y[0], y[1]) for y in w}: print(' | '.join(map(str, x)))
    print('agree: %(record)d records byte for byte, %(refusal)d refusals' % ok, '; differ:', len(d)); sys.exit(1 if d else 0)
