#!/usr/bin/env python3
"""plants.py ANSWERS EXPECTED RECORDS DOCUMENTS: plants one change at a time in the stored set, in memory,
and checks that compare.py names exactly the changed answer. With `+hash` the stored hash is changed too, so that only my own record can find it."""
import sys, copy, json
import compare as K
ans, exp, rec, docs = K.load(sys.argv[1]), K.load(sys.argv[2]), K.load(sys.argv[3]), sys.argv[4]
def run(e, r): return K.compare(ans, e, r, docs)[0]
assert run(exp, rec) == [], 'the unplanted set must agree'
def rtext(n, o, f, rehash=True):
    e, r = copy.deepcopy(exp), [list(x) for x in rec]
    for x in r:
        if (x[0], x[1]) == (n, o):
            t = f(x[2]); assert t != x[2], 'plant changed nothing'; x[2] = t
            if rehash:
                for y in e:
                    if y['name'] == n: y['decided'][o]['sha256'] = K.sha(t)
    return e, r
def exptext(n, o, k, f):
    e = copy.deepcopy(exp)
    for y in e:
        if y['name'] == n: v = f(y['decided'][o][k]); assert v != y['decided'][o][k]; y['decided'][o][k] = v
    return e, rec
once = lambda a, b: lambda t: (t.replace(a, b, 1) if t.count(a) else t)
last = lambda a, b: lambda t: b.join(t.rsplit(a, 1))
def swap(t): L = t.split('\n'); L[2], L[3] = L[3], L[2]; return '\n'.join(L)
lx, od = 'linked-exact', 'ordinary'; P = [
 ('reference ["formed",2] -> ["formed",1] once +hash', 'a-formed-case-shares-no-name', od, rtext('a-formed-case-shares-no-name', od, last('["formed",2]', '["formed",1]'))),
 ('deficit image of an add of width two +hash', 'cut-of-work-in-add-of-width-two', od, rtext('cut-of-work-in-add-of-width-two', od, once('"members":[3]', '"members":[2]'))),
 ('two lines change places +hash', 'stop-commit-at-sub', lx, rtext('stop-commit-at-sub', lx, swap)),
 ('one line is missing (the cut line) +hash', 'stop-after-commit-in-a-subject', od, rtext('stop-after-commit-in-a-subject', od, lambda t: '\n'.join(l for l in t.split('\n') if 'analysis-subject-cut' not in l))),
 ('member interned added +hash', 'one-formed-value-twice-in-a-tuple-a-case-and-a-call', od, rtext('one-formed-value-twice-in-a-tuple-a-case-and-a-call', od, once('"initial":', '"interned":true,"initial":'))),
 ('a space after a comma +hash', 'the-entry-is-written-second', od, rtext('the-entry-is-written-second', od, once(',', ', '))),
 ('available pair of the sample +hash', 'the-selection-names-a-definition-too', lx, rtext('the-selection-names-a-definition-too', lx, last('"selected_debit":[1,0]', '"selected_debit":[1,1]'))),
 ('last LF is missing +hash', 'cut-of-work-at-the-entry', od, rtext('cut-of-work-at-the-entry', od, lambda t: t[:-1])),
 ('a visit +hash', 'an-origin-counts-the-visits-of-the-analysis', od, rtext('an-origin-counts-the-visits-of-the-analysis', od, last('"visit":2', '"visit":1'))),
 ('payload_depth of a failed head +hash', 'four-heads-fail-and-a-self-call-starts-at-the-first-again', od, rtext('four-heads-fail-and-a-self-call-starts-at-the-first-again', od, last('"payload_depth":1', '"payload_depth":0'))),
 ('record changed, hash kept', 'cut-of-work-in-get', od, rtext('cut-of-work-in-get', od, once('"visit":1', '"visit":2'), False)),
 ('hash alone changed', 'stop-hold-at-tuple', od, exptext('stop-hold-at-tuple', od, 'sha256', lambda h: ('0' if h[0] != '0' else '1') + h[1:])),
 ('ending', 'cut-of-construction-in-compare', od, exptext('cut-of-construction-in-compare', od, 'ending', lambda h: 'cut work')),
 ('byte in the words', 'reader-no-leading-zero', od, exptext('reader-no-leading-zero', od, 'words', once('277', '276'))),
 ('exit', 'the-pool-has-no-cycle', lx, exptext('the-pool-has-no-cycle', lx, 'exit', lambda h: 0)),
 ('locus of a report +hash', 'report-a-branch-number-out-of-range', od, rtext('report-a-branch-number-out-of-range', od, once('"position":1', '"position":0'))),
 ('record left out', 'reader-64-open-containers', od, (exp, [x for x in rec if (x[0], x[1]) != ('reader-64-open-containers', od)])),
 ('record given to a refusal', 'a-grant-is-required', od, (exp, rec + [['a-grant-is-required', od, '{}\n']])),
]
if any(e[0] == 'seven-grounds-in-heads' for e in ans): P.append(('count of grounds', 'seven-grounds-in-heads', od, exptext('seven-grounds-in-heads', od, 'words', once('7', '6'))))
bad = 0
for what, n, o, (e, r) in P:
    d = run(e, r); ok = [(x[0], x[1]) for x in d] == [(n, o)]; bad += not ok
    print('found ' if ok else 'MISSED', what, '|', n, o, '|', d[0][2][:150] if d else '')
print(len(P) - bad, 'of', len(P), 'plants found, each alone and at its place'); sys.exit(bad)
