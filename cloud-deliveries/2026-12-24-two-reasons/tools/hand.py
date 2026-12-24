"""Records written from the page of edition 4 alone (EDITION.md, MEMBERS.md, E3's page).

Written before any evaluator, runtime or stored record was opened. It covers what
starts.py needs: entry, literal, local of a parameter or a rule variable, call, tuple,
case, length, get, the ten operations, an analysis with a branch, and every stop.
Not covered: let, else, a bare none, digits of more than one shared site."""
import json, copy

NONE = 'none'
def bits(n): return max(1, n.bit_length())
def dumps(o): return json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n'
class End(Exception): pass

class Val:
    def __init__(s, name, kind, v): s.name, s.kind, s.v = name, kind, v
    def h(s): return bits(s.v) if s.kind == 'natural' else 1
    def header(s, number=False):
        if s.kind == 'natural': return {'kind': 'natural'}
        if s.kind == 'tuple': return {'kind': 'tuple', 'arity': len(s.v)}
        ch, n, j, _ = s.v
        return {'kind': 'case', 'choice': ch, 'count': n, 'alternative': j}
    def slots(s): return [] if s.kind == 'natural' else list(s.v) if s.kind == 'tuple' else [s.v[3]]
    def text(s):
        if s.kind == 'natural': return str(s.v)
        if s.kind == 'tuple': return '⟨' + ','.join(x.text() for x in s.v) + '⟩'
        return '%s.%d(%s)' % (s.v[0], s.v[2], s.v[3].text())
    def shown(s): return s.v if s.kind == 'natural' else s.text()

def sd(row, a, b, C):
    """S and D of table E4-b, plain numbers"""
    m, u, l = max(a, b), 2**b - 1, (0 if b == 1 else 2**(b-1))
    iv = lambda p, q: ('interval', [p, q])
    st = lambda *x: ('set', sorted(set(x)))
    k, x = {
     'add': lambda: st(a+1) if a == b >= 2 else st(m, m+1),
     'sub': lambda: iv(1, 1) if a < b else iv(1, max(1, a-1)) if a == b else iv(1, a) if a == b+1 else st(a-1, a),
     'mul.natural': lambda: st(1, m) if min(a, b) == 1 else st(a+b-1, a+b),
     'divmod.funded': lambda: iv(a+4, a+4) if b == 1 else iv(max(5, a-b+4), a+4),
     'shl.natural': lambda: iv(a+l, a+u),
     'near': lambda: iv(max(1, a-u), max(1, a-l)),
     'far': lambda: iv(1, 1),
     'and.natural': lambda: st(a) if a == b else iv(1, min(a, b)),
     'or.natural': lambda: st(m),
     'xor.natural': lambda: st(m) if a != b else iv(1, max(1, a-1))}[row]()
    d = [max(0, s-C) for s in x]
    if k == 'set': d = sorted(set(d))
    return k, x, d

EXPR = {'add': 'bits(left+right)', 'sub': 'bits(max(left-right,0))', 'mul': 'bits(left*right)',
        'divmod': '3+bits(quotient)+bits(remainder)', 'shl': 'bits(left<<right)', 'shr': 'bits(left>>right)',
        'and': 'bits(left&right)', 'or': 'bits(left|right)', 'xor': 'bits(left^right)'}
KIND = {'add': 'constructed-sum', 'sub': 'constructed-difference', 'compare': 'order-case', 'mul': 'constructed-product',
        'divmod': 'formed-tuple', 'shl': 'constructed-shift', 'shr': 'constructed-shift',
        'and': 'constructed-bits', 'or': 'constructed-bits', 'xor': 'constructed-bits'}
PRIM = set(KIND)

class Run:
    def __init__(s, doc, obs):
        s.d, s.obs, s.out = doc, obs, []
        s.W, s.C = doc['grant']['W'], doc['grant']['C']
        s.grant = [s.W, s.C]; s.commits = 0; s.paid = [0, 0]; s.last = [0, 0]
        s.k = 0; s.act = 0; s.visits = {}; s.args = []; s.prims = []; s.cons = []; s.open = []
        s.sample = None; s.rules_line = None
        s.defs = doc['program']['definitions']; s.pool = doc['pool']
        s.choices = {'option': 2, 'order': 3, 'truth': 2, **dict(doc['declarations'])}
        used = set(doc['builtin_pool']) | {doc['admissions'][doc['offered'][0]]}
        for f in s.defs.values(): used |= {n[1] for n in f['sites'].values() if n[0] == 'literal'}
        todo = list(used)
        while todo:
            p = s.pool[todo.pop()]
            for q in (p[1] if isinstance(p, list) and p[0] == 'tuple' else [p[4]] if isinstance(p, list) and p[0] == 'case' else []):
                if q not in used: used.add(q); todo.append(q)
        s.empty = Val(['builtin', 'empty-tuple'], 'tuple', [])
        s.none = None
        for l in used:
            if s.pool[l] == ['tuple', []]: s.empty = s.value(l)
        for l in used:
            v = s.value(l)
            if v.text() == 'option.0(⟨⟩)': s.none = v
        s.none = s.none or Val(['builtin', 'none'], 'case', ('option', 2, 0, s.empty))
        ctx = dict(doc['context'])
        ctx.update(admitted_input=s.value(doc['admissions'][doc['offered'][0]]).name, choices=s.choices,
                   entry=doc['program']['entry'], grant=doc['grant'], offered=doc['offered'], selection=doc['selection'])
        cov = {}
        for n, f in s.defs.items():
            if 'rules' in f: cov[n] = 'all-variable-head' if any(all(p[0] == 'var' for p in r['patterns']) for r in f['rules']) else 'coverage-unestablished'
        ctx['meaning_manifest'] = {'head_coverage': cov, 'possible_effects': ['unmatched-call'] if 'coverage-unestablished' in cov.values() else []}
        if any(s.num(l) == 0 for l in s.pool): ctx['canonical_zero'] = ['canonical', 'natural-zero']
        s.ctx = ctx
        sch = doc['context']['schedule']
        s.sch = sch if isinstance(sch, dict) else None

    def num(s, l):
        p = s.pool[l]
        return p if isinstance(p, int) else int(p[2][::-1], 2) if p[0] == 'natural' else None
    def value(s, l):
        n = s.num(l)
        if n is not None: return Val(['canonical', 'natural-zero'] if n == 0 else l, 'natural', n)
        p = s.pool[l]
        if p[0] == 'tuple': return Val(l, 'tuple', [s.value(x) for x in p[1]])
        return Val(l, 'case', (p[1], p[2], p[3], s.value(p[4])))

    # ---- one event
    def place(s, d, o): return {'definition': d, 'occurrence': o, 'site': d + '.' + o}
    def fresh(s): s.k += 1; return ['formed', s.k]
    def structure(s, d, o, trans, act, **m):
        s.out.append(dumps({'batch': s.d['batch'], 'start': s.d['start'], 'observer': s.obs, 'kind': 'private-structure',
            'start_context': s.ctx, 'transition': trans, 'available': [s.W, s.C], 'committed_prefix': s.commits,
            'activation': act, **s.place(d, o), **m}))

    def event(s, d, o, ev, act, source, price, publish, ops=None):
        """price: dict row, kind, w, c, quote (further members). publish(): (value, Stage members)"""
        site = (d, o); s.visits[site] = v = s.visits.get(site, 0) + 1
        plan = s.sch['after'] if s.sch and s.sch['selection'] == [d, o, v] else None
        W, C = s.W, s.C; before = [W, C]; pre = s.commits
        wc = [price['w'], price['c']]; w, c = wc; kind = price['kind']; row = price['row']
        frag, reached, released = [], [], []
        req, dfc, axis, stop, commit, value = wc, [0, 0], None, None, None, None
        base = {**s.place(d, o), 'visit': v}
        halt = lambda after, **m: {**base, 'after': after, 'cause': s.sch['cause'], 'phase': 'HostStop', **m}
        phase = 'Commit'; prim = None; route = 'unreached'
        if plan == 'before-quote':                                     # s1: before anything is quoted
            req = dfc = None; phase = 'HostStop'
            stop = halt(plan, committed_pair=s.paid[:], committed_prefix=pre, outstanding_at_stop=[0, 0])
        else:
            q = {'phase': 'Quote', 'requested': wc, **price['quote']}
            if kind in ('sized', 'far'): q['requested'] = [w, None]
            if row == 'certified': q['requested'] = [None, None]
            frag.append(q)
            if w is None or w > W:                                       # s3: work first
                axis = 'work'
                if kind == 'paired':
                    phase = 'PairCheck'; dfc = [w-W, max(0, c-C)]
                    frag.append({'phase': phase, 'work_affordable': False, 'construction_affordable': c <= C})
                else:
                    phase = 'WorkCheck'; f = {'phase': phase, 'affordable': False}; dfc = [None if w is None else w-W, 0]
                    if kind in ('sized', 'far'):
                        f['size_pass'] = 'unreached'; f['width_evidence'], one, short = s.evidence(price, C, base, ops)
                        if row == 'certified':
                            f['work_certificate'] = {'available': W, 'power': price['b']-1, 'row': 'shl.natural', 'width': price['b'],
                               'symbolic_deficit': {'W': W, 'expression': 'a+b+R+T+gamma-W', **s.sym(base, ops, 'shl.natural')}}
                        req = [w, one]; dfc[1] = short
                    frag.append(f)
            elif c > C:                                                  # then construction
                axis = 'construction'; dfc = [0, c-C]
                if kind == 'paired':
                    phase = 'PairCheck'; frag.append({'phase': phase, 'work_affordable': True, 'construction_affordable': False})
                else:
                    phase = 'ConstructionCheck'; s.workhold(frag, w, W, C, price); reached.append([w, 0])
                    frag += [{'phase': phase, 'affordable': False, 'deficit': c-C}, {'phase': 'Release', 'pair': [w, 0]}]; released.append([w, 0])
            if axis:
                stop = {**base, 'axis': axis, 'limiting_scope': 'serial-root', 'phase': phase}
            else:
                full = {'phase': 'FullHold', 'pair': wc, 'unreserved': [W-w, C-c]}
                if kind in ('sized', 'far'):
                    s.workhold(frag, w, W, C, price); reached.append([w, 0]); full['replaces'] = [w, 0]
                elif kind == 'paired': frag.append({'phase': 'PairCheck', 'work_affordable': True, 'construction_affordable': True})
                else: frag.append({'phase': 'WorkCheck', 'affordable': True})
                frag.append(full); reached.append(wc)
                if plan == 'hold':                                       # s4: after FullHold, before anything else
                    phase = 'HostStop'
                    frag += [{'phase': phase, 'after': 'hold', 'cause': s.sch['cause'], 'outstanding': wc}, {'phase': 'Release', 'pair': wc}]
                    released.append(wc); route = price['route'] if row in ('add', 'sub') else 'unreached'
                    stop = halt(plan, scheduled_stage='after_full_hold', committed_pair=s.paid[:], committed_prefix=pre, outstanding_at_stop=wc)
                else:
                    if 'position' in price: frag.append({'phase': 'PositionCheck', **price['position']})
                    s.commits += 1; s.W -= w; s.C -= c; s.paid = [s.paid[0]+w, s.paid[1]+c]; s.last = wc
                    commit = {**base, 'activation': act or 1, 'commit_ordinal': s.commits}
                    value, stage = publish(commit)
                    frag += [{'phase': 'Stage', **stage}, {'phase': 'Commit', 'debit': wc, 'paid_event': commit, 'publication': stage}]
                    if s.d['selection'] == [d, o, v]: s.sample = (wc, [s.W, s.C])
                    if plan == 'commit':                                   # s5
                        stop = halt(plan, scheduled_stage='after_commit', committed_pair=s.paid[:], committed_prefix=s.commits, outstanding_at_stop=[0, 0])
        line = {'batch': s.d['batch'], 'start': s.d['start'], 'observer': s.obs, 'kind': 'private-event', 'start_context': s.ctx,
            **s.place(d, o), 'visit': v, 'activation': act, 'event': ev, 'source': source, 'initial': s.grant, 'balances_before': before,
            'requested': req, 'deficits': dfc, 'settled': [s.W, s.C], 'attempted_debit': wc if commit else None, 'debit_attempted': bool(commit),
            'event_debit': wc if commit else [0, 0], 'latest_debit': s.last, 'committed_prefix_before': pre, 'committed_prefix_after': s.commits,
            'committed_pair': s.paid, 'fragments': frag, 'holds_reached': reached, 'holds_released': released,
            'holds_consumed': [wc] if commit else [], 'outstanding': [0, 0], 'held_account': [], 'request_prefix': [], 'trail_prefix': [],
            'pending_arguments': s.args, 'phase': phase,
            'terminal': {**({'commit': commit} if commit else {}), **({'stop': stop} if stop else {})}}
        if s.cons: line['pending_construction'] = s.cons
        if s.prims or plan == 'before-quote': line['pending_primitives'] = s.prims
        if plan == 'before-quote': line['pending_loops'] = []
        elif ev in PRIM:
            if commit:
                line['primitive'] = {'position_check': 'unreached', 'route': price['route'],
                                     'result_source': {'kind': 'admitted-none' if price['wrong'] else KIND[ev], 'reference': value.name}}
                if ev == 'compare' and not price['wrong']: del line['primitive']['position_check']
            else: line['primitive'] = {'position_check': 'unreached', 'result_source': 'unreached', 'route': route}
        s.out.append(dumps(line))
        if stop:
            if axis and s.rules_line: s.rules_line()                    # s11: before the cuts
            for a in reversed(s.open): s.structure(a['d'], a['o'], 'analysis-subject-cut', a['act'], stop=stop, **a['m'])
            s.project({'stop': {'axis': axis} if axis else {'cause': stop['cause']}}, [])
        return value, commit

    def sym(s, base, ops, row):
        return {**{k: base[k] for k in ('definition', 'occurrence', 'site', 'visit')}, 'operands': [x.name for x in ops],
                'price_row': row, 'profile': 'a4-pair'}
    def workhold(s, frag, w, W, C, price):
        frag += [{'phase': 'WorkCheck', 'affordable': True}, {'phase': 'WorkHold', 'pair': [w, 0], 'unreserved': [W-w, C]}]
        if price['kind'] == 'sized': frag.append({'phase': 'SizePass', 'construction': price['c'], 'digit_ranges': price['size'],
                                                  **({'widths': price['widths']} if 'widths' in price else {})})
    def evidence(s, price, C, base, ops):
        row, a, b = price['row'], price['a'], price['b']
        name = {'near': 'shr.natural', 'far': 'shr.natural', 'certified': 'shl.natural'}.get(row, row)
        k, S, D = sd('shl.natural' if row == 'certified' else row, a, b, C)
        smin, smax, dmin, dmax = S[0], S[-1], D[0], D[-1]
        ones, oned = (S[0] if len(set(S)) == 1 else None), (D[0] if len(set(D)) == 1 else None)
        if row == 'certified':
            lo, hi = {'minus': 0, 'plus': a, 'power': b-1}, {'minus': 1, 'plus': a, 'power': b}
            f = lambda e, n: 0 if n <= C else {**e, 'minus': e['minus'] + C}
            S, D = [lo, hi], [f(lo, smin), f(hi, smax)]; ones = None
        w = lambda x: {'kind': 'set', 'members': x} if k == 'set' else {'kind': 'interval', 'lower': x[0], 'upper': x[1]}
        op = name.split('.')[0]
        return ({'classification': 'sufficient' if dmax == 0 else 'short' if dmin > 0 else 'undetermined', 'deficit_image': w(D),
                 'exact_deficit': oned, 'exact_width': ones, 'minimum': D[0], 'possible_widths': w(S),
                 'symbolic_deficit': {'C': C, 'expression': 'max(0,%s-C)' % EXPR[op], **s.sym(base, ops, name)}}, ones, oned)

    def project(s, body, acc):
        p = {'later_readable_state': {}, 'public_actions': [], **body}
        if s.obs == 'linked-exact': p['selected_debit'], p['available'] = s.sample or ([0, 0], [s.W, s.C])
        s.out.append(dumps({'batch': s.d['batch'], 'start': s.d['start'], 'observer': s.obs, 'kind': 'public-projection',
                            'projection': p, 'private_projection_accesses': acc}))
        raise End
    def accesses(s, v, **m):
        b = {'phase': 'Projection', 'observer': s.obs, 'reference': v.name, **m}
        if v.kind == 'natural': return [{**b, 'access': 'natural-payload'}]
        r = [{**b, 'access': 'construction-header'}]
        for i, x in enumerate(v.slots(), 1): r += [{**b, 'access': 'construction-slot', 'position': i, 'obtained_reference': x.name}] + s.accesses(x, **m)
        return r

    # ---- the tree
    def run(s):
        try:
            e = s.d['program']['entry']; f = s.defs[e]; h = s.d['offered'][0]; v = s.value(s.d['admissions'][h])
            b = e + '.' + f['parameters'][0]
            def pub(c):
                s.act = 1
                return v, {'activation': 1, 'definition': e, 'bindings': [{'binder': b, 'bound_by_commit': c['commit_ordinal'], 'reference': v.name}]}
            _, c = s.event(e, 'entry', 'entry', None, {'binder': b, 'handle': h, 'reference': v.name}, ONE, pub)
            r, _ = s.tree(e, f['root'], 1, {b: (v, {'binder': b, 'bound_by_commit': c['commit_ordinal'], 'reference': v.name})})
            s.project({'result': r.shown()}, s.accesses(r))
        except End: return ''.join(s.out)

    def tree(s, d, o, act, env):
        n = s.defs[d]['sites'][o]; t = n[0]
        if t == 'literal':
            v = s.value(n[1]); return s.event(d, o, t, act, {'literal': n[1], 'reference': v.name}, ONE, lambda c: (v, {'reference': v.name}))
        if t == 'local':
            v, src = env[n[1]]; return s.event(d, o, t, act, src, ONE, lambda c: (v, {'reference': v.name}))
        if t == 'case_of': return s.analysis(d, o, n, act, env)
        kids = n[2] if t in ('call', 'prim') else n[1] if t == 'tuple' else [n[3]] if t == 'case' else [n[1]] + ([] if t == 'length' else [n[2]])
        ev = n[1] if t == 'prim' else t
        stack = s.args if t == 'call' else s.cons if t in ('tuple', 'case') else s.prims
        got, done, reads = [], [], []
        for i, k in enumerate(kids, 1):
            fr = {**s.place(d, o), 'activation': act, 'position': i, 'child': k, 'completed': list(done)}
            if t == 'call': fr['target'] = n[1]
            else: fr['event'] = ev
            if t in ('tuple', 'case'): fr['contribution_reads'] = list(reads)
            stack.append(fr); v, p = s.tree(d, k, act, env); stack.pop()
            got.append(v); it = {'position': i, 'reference': v.name, 'paid_event': p}
            if t != 'call': it['site'] = s.place(d, k)
            done.append(it)
            reads.append({'access': 'argument-contribution', 'contribution': v.h(), 'phase': 'OperandObtained', 'position': i, 'reference': v.name})
        if t == 'call': return s.call(d, o, n[1], kids, act, got, done)
        if t in ('tuple', 'case'):
            src = {'operands': done}
            j = len(got); w = sum(x.h() for x in got) + (j + 1 if t == 'tuple' else 2); c = j + 1
            if t == 'case': src.update(choice=n[1], count=s.choices[n[1]], alternative=n[2])
            def pub(_):
                x = Val(s.fresh(), t, got if t == 'tuple' else (n[1], s.choices[n[1]], n[2], got[0]))
                return x, {'header': x.header(), 'reference': x.name, 'slots': [y.name for y in got]}
            return s.event(d, o, t, act, src, dict(row=t, kind='paired', w=w, c=c, quote={'arity': j, 'contribution_reads': reads}), pub)
        heads = []
        for i, x in enumerate(got, 1):
            q = {'access': 'operand-header', 'contribution': x.h(), 'kind': x.kind, 'phase': 'Quote', 'position': i, 'reference': x.name}
            if x.kind == 'natural': q['width'] = bits(x.v)
            if t == 'length' and x.kind == 'tuple': q['arity'] = len(x.v)
            heads.append(q)
        price, pub = (s.selector if t in ('length', 'get') else s.op)(ev, got, heads)
        return s.event(d, o, ev, act, {'operands': done}, price, pub, got)

    def selector(s, t, g, heads):
        q = {'operand_headers': heads}; out = lambda v, kind, route, acc: (v, {'accesses': acc, 'reference': v.name, 'result_source': {'kind': kind, 'reference': v.name}, 'route': route})
        w = sum(x.h() for x in g) + 1
        if t == 'length' and g[0].kind == 'tuple':
            j = len(g[0].v)
            def pub(_):
                v = Val(s.fresh(), 'natural', j); r = out(v, 'arity', 'tuple', []); r[1].update(arity=j, width=bits(j)); return r
            return dict(row='length.tuple', kind='paired', w=1+bits(j), c=bits(j), quote=q), pub
        if t == 'length' or g[0].kind != 'tuple' or g[1].kind != 'natural':
            return dict(row=t + '.wrong-kind', kind='work', w=w, c=0, quote=q), lambda _: out(s.none, 'admitted-none', 'wrong-kind', [])
        i, j, T = g[1].v, len(g[0].v), g[0]
        pos = {'arity': j, 'in_range': i < j, 'index': g[1].name, 'tuple': T.name,
               'accesses': [{'access': 'index-value', 'phase': 'PositionCheck', 'position': 2, 'reference': g[1].name, 'value': i}] if j and bits(i) <= bits(j) else []}
        p = dict(row='get', kind='work', w=2+bits(i), c=0, quote=q, position=pos)
        if i >= j: return p, lambda _: out(s.none, 'admitted-none', 'out-of-range', [])
        f = T.v[i]
        return p, lambda _: out(f, 'field-slot', 'in-range', [{'access': 'field-slot', 'index': i, 'obtained_reference': f.name, 'phase': 'Stage', 'position': 1, 'reference': T.name}])

    def op(s, op, g, heads):
        x, y = g; q = {'operand_headers': heads}; old = op in ('add', 'sub', 'compare')
        if x.kind != 'natural' or y.kind != 'natural':
            r = 'wrong-kind' if old else op + '.wrong-kind'
            pr = {'R': 0, 'T': 0, 'alpha': x.h()+y.h(), 'contributions': [x.h(), y.h()], 'gamma': 1, 'route': r}
            q['b8_price' if op == 'compare' else 'wrong_kind_%s_price' % op if old else 'e4_price'] = pr
            return (dict(row=op + '.wrong-kind', kind='work', w=x.h()+y.h()+1, c=0, quote=q, route=r, wrong=True),
                    lambda _: (s.none, {'construction': 0, 'reference': s.none.name}))
        X, Y = x.v, y.v; a, b = bits(X), bits(Y); m = max(a, b); W = s.W
        rg = lambda pos, f, l, sw: {'first': f, 'last': l, 'position': pos, 'reference': g[pos-1].name, 'sweep': sw}
        both = [rg(1, 0, a-1, 'column'), rg(2, 0, b-1, 'column')]
        P = dict(a=a, b=b, wrong=False)
        def number(n, em):
            def pub(_):
                v = Val(s.fresh(), 'natural', n)
                return v, {'binary_digits': bin(n)[2:], 'digit_ranges': em, 'natural': n, 'reference': v.name, 'width': bits(n)}
            return pub
        p = bits(2*(a+b+2))
        if op in ('add', 'sub'):
            R = m+1 if op == 'add' else a; w = a+b+R+4*p+2*(m+1); n = X+Y if op == 'add' else max(0, X-Y)
            q['natural_%s_price' % op] = {'R': R, 'T': 4*p, 'left_width': a, 'right_width': b, 'm': m, 'p': p, 'work': w}
            return dict(P, row=op, kind='sized', w=w, c=bits(n), quote=q, size=both, route='natural-' + op), number(n, both)
        if op == 'compare':
            gm = 1 + (2*m if a == b else 0); w = a+b+3+4*p+gm
            q['b8_price'] = {'R': 3, 'T': 4*p, 'a': a, 'b': b, 'alpha': a+b, 'gamma': gm, 'm': m, 'p': p, 'route': 'natural-compare'}
            j = 0 if X < Y else 1 if X == Y else 2
            if a != b: wit = {'method': 'width', 'widths': [a, b], 'digit_ranges': []}
            else:
                fd = bits(X ^ Y) - 1 if X != Y else None
                wit = {'method': 'digits', 'first_difference': fd, 'digit_ranges': [rg(1, a-1, fd or 0, 'compare'), rg(2, a-1, fd or 0, 'compare')]}
            def pub(_):
                v = Val(s.fresh(), 'case', ('order', 3, j, s.empty))
                return v, {'construction': 2, 'header': v.header(), 'order_witness': wit, 'reference': v.name, 'slots': [s.empty.name],
                           'payload_source': {'kind': 'admitted-empty-tuple', 'reference': s.empty.name}}
            return dict(P, row='compare', kind='paired', w=w, c=2, quote=q, route='natural-compare'), pub
        e = {'a': a, 'b': b, 'alpha': a+b}
        def priced(row, kind, R, T, gm, p, c, **more):
            nm = {'near': 'shr.natural', 'far': 'shr.natural'}.get(row, row)
            e.update(R=R, T=T, gamma=gm, p=p, route=nm); q['e4_price'] = e
            return dict(P, row=row, kind=kind, w=a+b+R+T+gm, c=c, quote=q, route=nm, **more)
        if op == 'mul':
            R = a+b; return priced('mul.natural', 'sized', R, R+8*p, a*b+2*R, p, bits(X*Y), size=both), number(X*Y, [])
        if op == 'divmod':
            e['divisor_classification'] = {'classification': 'positive' if Y else 'zero', 'method': 'validated-width' if b >= 2 else 'zero-mark', 'reference': y.name}
            if Y == 0:
                z = Val(['canonical', 'natural-zero'], 'natural', 0)
                def pub(_):
                    v = Val(s.fresh(), 'tuple', [z, x])
                    return v, {'construction': 3, 'header': v.header(), 'reference': v.name, 'slots': [z.name, x.name],
                       'slot_origins': [{'reference': z.name, 'source': 'descriptor-canonical-zero'}, {'reference': x.name, 'source': 'obtained-dividend'}]}
                return priced('divmod.zero', 'paired', 3, 0, 1, p, 3), pub
            Q, r = divmod(X, Y); R, B, K = a+4, b+1, max(1, a-b+1); e['K'] = K; ws = {'quotient': bits(Q), 'remainder': bits(r)}
            c = 3 + bits(Q) + bits(r); em = [rg(1, a-1, 0, 'remainder-emission')] if a < b else []
            def pub(_):
                vs = [Val(s.fresh(), 'natural', n) for n in (Q, r)]; v = Val(s.fresh(), 'tuple', vs)
                return v, {'construction': c, 'digit_ranges': em, 'header': v.header(), 'reference': v.name, 'slots': [u.name for u in vs], 'widths': ws,
                   'natural_stages': [{'binary_digits': bin(u.v)[2:], 'natural': u.v, 'reference': u.name, 'role': rr, 'width': bits(u.v)} for u, rr in zip(vs, ('quotient', 'remainder'))]}
            if a < b: return priced('divmod.short', 'paired', R, 8*p, R, p, c), pub
            return priced('divmod.funded', 'sized', R, B+K+8*p, B+K*(B+1)+b+R, p, c, widths=ws,
                          size=[rg(1, a-1, 0, 'dividend'), rg(2, 0, b-1, 'divisor')]), pub
        amount = [rg(2, b-1, 0, 'amount')]; u, l = 2**b-1, (0 if b == 1 else 2**(b-1))
        if op == 'shl':
            if X == 0: p = bits(6); return priced('shl.zero', 'paired', 1, 4*p, 1, p, 1), number(0, [])
            if b >= bits(W) + 2:
                e['route'] = 'shl.natural'; q['e4_price'] = e
                return dict(P, row='certified', kind='sized', w=None, c=None, quote=q, route='shl.natural'), None
            R = a+u; p = bits(2*(R+2))
            return priced('shl.natural', 'sized', R, 4*p, b+R, p, a+Y, size=amount), number(X << Y, [rg(1, 0, a-1, 'copy')])
        if op == 'shr':
            p = bits(2*(a+2)); em = [] if Y >= a else [rg(1, Y, a-1, 'copy')]; n = X >> Y if Y < a else 0
            if b > bits(a):
                q['header_size'] = {'basis': 'headers', 'construction': 1, 'size_pass': 'unreached'}
                return priced('far', 'far', 1, 4*p, 1, p, 1), number(0, [])
            R = max(1, a-l); return priced('near', 'sized', R, 4*p, b+R, p, max(1, a-Y), size=amount), number(n, em)
        n = {'and': X & Y, 'or': X | Y, 'xor': X ^ Y}[op]; R = min(a, b) if op == 'and' else m; c = bits(n)
        size = [rg(i, min(R, v)-1, c-1, 'column') for i, v in ((1, a), (2, b)) if min(R, v) >= c]
        em = [rg(i, 0, min(c, v)-1, 'column') for i, v in ((1, a), (2, b))]
        return priced(op + '.natural', 'sized', R, 4*p, R+1, p, c, size=size), number(n, em)

    def call(s, d, o, f, kids, act, got, done):
        F = s.defs[f]; ps = [f + '.' + p for p in F['parameters']]; new = s.act + 1
        ready = [dict(x) for x in done]
        src = {'target': f, 'child_sites': list(kids), 'formals': ps}
        def pub(c):
            s.act += 1
            return None, {'activation': s.act, 'definition': f, 'bindings': [{'binder': b, 'bound_by_commit': c['commit_ordinal'], 'reference': v.name} for b, v in zip(ps, got)]}
        v = s.visits.get((d, o), 0) + 1
        if 'rules' in F: s.rules_line = lambda: s.structure(d, o, 'rule-selection', act, visit=v, target=f, phase='WorkCheck', ready_arguments=ready, selection='unreached')
        _, c = s.event(d, o, 'call', act, src, dict(row='call', kind='work', w=1, c=0, quote={'prepayment': ready}), pub)
        s.rules_line = None
        if 'root' in F:
            r, _ = s.tree(f, F['root'], new, {b: (x, {'binder': b, 'bound_by_commit': c['commit_ordinal'], 'reference': x.name}) for b, x in zip(ps, got)})
            return r, c
        rej = []; common = dict(visit=v, target=f, phase='RuleSelection', ready_arguments=ready, callee_activation=new, call_commit_ordinal=c['commit_ordinal'], rejected=rej)
        for i, r in enumerate(F['rules']):
            acc, sub, env, fail = [], [], {}, None
            for pos, (pat, arg) in enumerate(zip(r['patterns'], got), 1):
                fail = s.match(pat, arg, 0, pos, acc, sub, env, dict(rule=i, parameter_position=pos, activation=new, bound_at_prefix=c['commit_ordinal'],
                               argument_reference=arg.name, argument_paid_event=done[pos-1]['paid_event']), '%s.r%d.' % (f, i))
                if fail: break
            if not fail:
                s.structure(d, o, 'rule-selection', act, selection='matched', selected={'rule': i, 'body': s.place(f, r['body']), 'accesses': acc, 'substitution': sub}, **common)
                x, _ = s.tree(f, r['body'], new, env); return x, c
            rej.append({'rule': i, 'failing_position': pos, 'accesses': acc, 'discarded_bindings': sub, 'failure': fail})
        s.structure(d, o, 'rule-selection', act, selection='unmatched', failure={'definition': f, 'argument_references': [x.name for x in got], 'held': []}, **common)
        s.project({'failure': {'held': [], 'payload': {'definition': f, 'arguments': [x.shown() for x in got]}}},
                  [y for i, x in enumerate(got, 1) for y in s.accesses(x, failure_argument=i)])
    def match(s, pat, v, depth, pos, acc, sub, env, base, pre):
        if pat[0] == 'var':
            r = {**base, 'binder': pre + pat[1], 'payload_depth': depth, 'reference': v.name}; sub.append(r); env[pre + pat[1]] = (v, r); return None
        a = {'parameter_position': pos, 'payload_depth': depth, 'phase': 'RuleSelection', 'reference': v.name}
        acc.append({**a, 'access': 'pattern-header', 'header': v.header()})
        if v.kind != 'case': return {'payload_depth': depth, 'reason': 'non-case'}
        want = [pat[1], s.choices[pat[1]], pat[2]]
        if list(v.v[:3]) != want: return {'payload_depth': depth, 'reason': 'different-tag', 'expected': want, 'observed': list(v.v[:3])}
        x = v.v[3]; acc.append({**a, 'access': 'pattern-payload-reference', 'obtained_reference': x.name})
        if pat[3]: return s.match(pat[3][0], x, depth+1, pos, acc, sub, env, base, pre)
        acc.append({**a, 'access': 'empty-payload-header', 'payload_depth': depth+1, 'reference': x.name, 'header': x.header()})
        return None if x.kind == 'tuple' and not x.v else {'payload_depth': depth+1, 'reason': 'non-empty-payload'}

    def analysis(s, d, o, n, act, env):
        _, sub, ch, arms, els = n; key = ('analysis', d, o); s.visits[key] = v = s.visits.get(key, 0) + 1
        m = {'visit': v, 'choice': [ch, s.choices[ch]], 'subject_site': s.place(d, sub), 'subject_prefix_before': s.commits}
        s.structure(d, o, 'analysis-enter', act, **m)
        s.open.append({'d': d, 'o': o, 'act': act, 'm': m}); x, p = s.tree(d, sub, act, env); s.open.pop()
        assert x.kind == 'case' and x.v[0] == ch
        i = [a[0] for a in arms].index(x.v[2]); body = arms[i][1]; b = '%s.%s.b%d' % (d, o, i); y = x.v[3]
        bind = {'activation': act, 'analysis_site': s.place(d, o), 'analysis_visit': v, 'binder': b, 'bound_at_prefix': s.commits, 'branch_position': i,
                'reference': y.name, 'subject_origin': p, 'subject_reference': x.name}
        s.structure(d, o, 'analysis-select', act, **m, subject_header=x.header(), subject_origin=p, subject_reference=x.name,
            selection={'kind': 'branch', 'position': i, 'binding': bind, 'body': s.place(d, body)},
            accesses=[{'access': 'subject-header', 'phase': 'AnalysisSelection', 'reference': x.name},
                      {'access': 'payload-reference', 'phase': 'AnalysisSelection', 'reference': x.name, 'obtained_reference': y.name}])
        return s.tree(d, body, act, {**env, b: (y, bind)})

ONE = dict(row='one', kind='work', w=1, c=0, quote={})
def record(doc, obs): return Run(doc, obs).run()
