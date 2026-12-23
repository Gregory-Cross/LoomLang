#!/usr/bin/env python3
"""compareA.py ANSWERS-A RECORDS EXPECTED: the facts frozen at A against the stored records, member by member, by a fixed table of names."""
import sys, json, gzip, collections
load = lambda p: [json.loads(l) for l in (gzip.open(p, 'rt') if p.endswith('.gz') else open(p))]
def pe(p): return None if p is None else [p['site'], p['visit'], p['activation'], p.get('ordinal', p.get('commit_ordinal'))]
def oo(p): return None if p is None else [p['site'], p['visit'], p['activation']]
def ch(c): return [c['reference'], None if c['bare'] else pe(c['paid']), oo(c['origin'])]
def chs(c): return [c['reference'], pe(c.get('paid_event')), oo(c.get('origin'))]
def rch(c): return [c['reference'], pe(c['paid']), oo(c['origin'])]
def eventfacts(F, L):
    i = F['info']; ph = {f['phase']: f for f in L['fragments']}; S = L['source']
    yield 'kind of event', F['kind'], L['event']
    for a, b in (('site',) * 2, ('visit',) * 2, ('activation',) * 2, ('committed_prefix', 'committed_prefix_before'), ('available_before', 'balances_before'), ('available_after', 'settled'), ('debit', 'event_debit'), ('requested',) * 2): yield a, F[a], L[b]
    yield 'deficits', F.get('deficits', None if F.get('stop', {}).get('after') == 'before-quote' else [0, 0]), L['deficits']
    yield 'paid before', [F['committed_pair'][k] + F['debit'][k] for k in (0, 1)], L['committed_pair']
    yield 'last debit', F['debit'] if 'commit' in F else (F['last_commit'] or {'debit': [0, 0]})['debit'], L['latest_debit']
    yield 'fragments', [f[0] for f in F['fragments']], [f['phase'] for f in L['fragments'] if f['phase'] != 'PositionCheck']
    yield 'commit ordinal', F.get('commit'), L['terminal'].get('commit', {}).get('commit_ordinal')
    for f, g in zip(F['fragments'], [f for f in L['fragments'] if f['phase'] != 'PositionCheck']):
        if f[0] in ('WorkHold', 'FullHold', 'Release'): yield 'pair of ' + f[0], f[1], g['pair']; yield 'replaces', len(f) > 2, 'replaces' in g
        if f[0] == 'Quote': yield 'quoted', f[1], g['requested']
        if f[0] == 'SizePass': yield 'size', f[1], g['construction']
        if f[0] == 'WorkCheck': yield 'work affordable', f[1], g['affordable']
    st = F.get('stop'); T = L['terminal'].get('stop')
    yield 'stop there', st is None, T is None
    if st:
        if st['phase'] == 'HostStop': yield 'stop', st, T
        else: yield 'cut', [st[k] for k in ('phase', 'axis', 'site', 'definition', 'occurrence', 'visit')], [T[k] for k in ('phase', 'axis', 'site', 'definition', 'occurrence', 'visit')]
    if F.get('result') is not None: yield 'result', F['result'], L['fragments'][-1]['publication']['reference']
    if 'callee_activation' in F: yield 'activation opened', F['callee_activation'], L['fragments'][-1]['publication']['activation']
    if 'reference' in i: yield 'reference read', i['reference'], S['reference']
    if 'binder' in i: yield 'binder', i['binder'], S['binder']
    if 'bound' in i:
        for k, v in i['bound'].items(): yield k, v, S.get(k)
    ops = i.get('operands') or i.get('fields') or ([i['payload']] if 'payload' in i else None)
    if ops: yield 'operands', [ch(c) for c in ops], [chs(c) for c in S['operands']]
    if 'arguments' in i: yield 'target', i['target'], S['target']
    if 'arguments' in i and 'Quote' in ph: yield 'prepayment', [rch(c) for c in i['arguments']], [chs(c) for c in ph['Quote']['prepayment']]
    if ops and 'Quote' in ph: yield 'contributions', [c['h'] for c in ops], [r['contribution'] for r in ph['Quote'].get('operand_headers', ph['Quote'].get('contribution_reads'))]
    if 'sizes' in F:
        w = ph['WorkCheck']['width_evidence']; q = w['possible_widths']; q = q.get('members') or [q['lower'], q['upper']]; d = w['deficit_image']; d = d.get('members') or [d['lower'], d['upper']]
        yield 'widths', F['sizes'], [q[0], q[-1]]; yield 'deficits by width', [F['deficit_sizes'][0], F['deficit_sizes'][-1]], [d[0], d[-1]]
    w = ph.get('Stage', {}).get('order_witness')
    if 'scan' in i and w: yield 'digits compared', [x for x in i['scan'] for _ in (1, 2)], [r['index'] for r in w['digit_reads']]
    if 'relation' in i and w: yield 'relation', ['less', 'equal', 'greater'].index(i['relation']), ph['Stage']['header']['alternative']
    if 'inside' in i and 'PositionCheck' in ph: yield 'inside', i['inside'], ph['PositionCheck']['in_range']
    for k, m in (('argument', 'pending_arguments'), ('formation', 'pending_construction'), ('primitive', 'pending_primitives')):
        yield 'pending ' + k, [[x['site'], x['activation'], x['position'] + 1, x['child'], [ch(c) for c in x['done']]] for x in F['frames'] if x['stack'] == k], [[x['site'], x['activation'], x['position'], x['child'], [chs(c) for c in x['completed']]] for x in L.get(m, [])]
def acc(a):
    d = {'header': ('pattern-header', 'empty-payload-header'), 'slot': ('pattern-payload-reference',)}[a[0]]
    return a[1:]
def sacc(a): return [a['parameter_position'], a['payload_depth'], a['reference']] + ([a['obtained_reference']] if 'obtained_reference' in a else [])
def structfacts(F, L):
    for k in ('transition', 'available', 'committed_prefix', 'activation', 'definition', 'occurrence', 'site', 'visit', 'choice', 'subject_prefix_before', 'subject_reference', 'binder', 'bound_at_prefix', 'reference', 'target', 'phase', 'callee_activation', 'call_commit_ordinal', 'failure'):
        if k in F or k in L: yield k, F.get(k), L.get(k)
    if 'subject_site' in F: yield 'subject_site', F['subject_site'], L['subject_site']['site']
    if 'let_site' in F: yield 'let_site', F['let_site'], L['let_site']['site']; yield 'initializer', [pe(F.get('initializer_paid_event')), oo(F.get('initializer_origin'))], [pe(L.get('initializer_paid_event')), oo(L.get('initializer_origin'))]
    if 'subject' in F: c = F['subject']; s = L['subject_origin']; yield 'subject origin', oo(c['origin']) if c['bare'] else pe(c['paid']), oo(s) if c['bare'] else pe(s); yield 'accesses', 2 if F['slot'] else 1, len(L['accesses'])
    if 'ready_arguments' in F: yield 'ready_arguments', [rch(c) for c in F['ready_arguments']], [chs(c) for c in L['ready_arguments']]
    s = F.get('selection'); t = L.get('selection')
    if isinstance(s, dict):
        yield 'selection', [s['kind'], s.get('position'), s.get('body'), s.get('reference'), (s.get('binding') or {}).get('reference'), (s.get('binding') or {}).get('binder')], [t['kind'], t.get('position'), (t.get('body') or {}).get('site'), t.get('reference'), (t.get('binding') or {}).get('reference'), (t.get('binding') or {}).get('binder')]
    elif s: yield 'selection', s, t
    b = lambda x: [x['binder'], x['reference'], x['position'], x['depth'], x['argument']['reference'], pe(x['argument']['paid']), oo(x['argument']['origin'])]
    c = lambda x: [x['binder'], x['reference'], x['parameter_position'], x['payload_depth'], x['argument_reference'], pe(x['argument_paid_event']), oo(x.get('argument_origin'))]
    if 'rejected' in F:
        f = lambda j: [j['rule'], j['failing_position'], j['failure']['payload_depth'], j['failure']['reason'], [[q[0], q[-1]] for q in (j['failure'].get('expected'), j['failure'].get('observed')) if q]]
        yield 'rejected', [f(j) for j in F['rejected']], [f(j) for j in L['rejected']]
        yield 'head accesses', [[acc(a) for a in j['accesses']] for j in F['rejected']], [[sacc(a) for a in j['accesses']] for j in L['rejected']]
        yield 'discarded', [[b(x) for x in j['discarded_bindings']] for j in F['rejected']], [[c(x) for x in j['discarded_bindings']] for j in L['rejected']]
    if 'selected' in F: x, y = F['selected'], L['selected']; yield 'selected', [x['rule'], x['body'], [acc(a) for a in x['accesses']], [b(q) for q in x['substitution']]], [y['rule'], y['body']['site'], [sacc(a) for a in y['accesses']], [c(q) for q in y['substitution']]]
    if 'stop' in F: yield 'stop of a cut line', F['stop']['site'], L['stop']['site']
def main():
    E = {e['name']: e['decided'] for e in load(sys.argv[3])}; R = {(n, o): t for n, o, t in load(sys.argv[2])}; facts = same = runs = whole = other = 0; bad = []; by = collections.Counter()
    for n, o, a in load(sys.argv[1]):
        x = E[n][o]
        if a['ending'] == 'refusal':
            ok = x['exit'] == 2 and ('byte' not in a or 'at byte %d ' % a['byte'] in x['words']) and (a['stage'] == 'screen') == (x['ending'] == 'analysis as operand'); other += ok; ok or bad.append((n, o, 'refusal')); continue
        t = R[n, o]
        if a['ending'] == 'report': ok = a['line'] == t; other += ok; ok or bad.append((n, o, 'report')); continue
        L = [json.loads(l) for l in t.rstrip('\n').split('\n')]; runs += 1; good = True
        def see(k, m, s):
            nonlocal facts, same, good
            facts += 1; by[k] += 1
            if m == s: same += 1
            else: good = False; bad.append((n, o, k, m, s))
        see('number of lines', a['lines'], len(L)); see('projection', a['projection'], L[-1]['projection'])
        see('projection accesses', [[z for z in q if not isinstance(z, dict)] + [z['failure_argument'] for z in q if isinstance(z, dict)] for q in a['projection_accesses']],
            [[q['access'], q['reference']] + ([q['position'] - 1, q['obtained_reference']] if 'position' in q else []) + ([q['failure_argument']] if 'failure_argument' in q else []) for q in L[-1]['private_projection_accesses']])
        see('start_context', a['start_context'], L[0]['start_context'])
        for F, l in zip(a['facts'], L):
            see('kind of line', F['line'] == 'event', l['kind'] == 'private-event')
            if (F['line'] == 'event') == (l['kind'] == 'private-event'):
                for q in (eventfacts if F['line'] == 'event' else structfacts)(F, l): see(*q)
        whole += good
    for b in bad[:40]: print('DIFFERS', *b)
    print('runs', runs, 'with every fact equal', whole, '; facts compared', facts, 'equal', same, '; refusals and reports equal', other, '; differ', len(bad))
    if 'by' in sys.argv: print(dict(by))
main()
