"""members.py EVALUATOR MEMBERS.md STARTS.jsonl... : walks the reference's records by the tables of MEMBERS alone.
Direction 1: every member of every object stands in its table, has the form of the table, and is there if "When" is empty; the order is that of the table.
Direction 2: every member of every table was seen; each with a "When" was seen there and seen missing, and the "When" that I wrote as a test (WHEN) agrees each time."""
import sys, re, json, subprocess, collections, concurrent.futures as F
EV, M = sys.argv[1], open(sys.argv[2]).read(); T = {}; sec = title = None
for l in M.splitlines():
    m = re.match(r'<a id="t-([^"]+)"></a>', l)
    if m: sec = m[1]; title = ''; T.setdefault(sec, {}); continue
    if l.startswith('#'): title = '' if sec in T and not T[sec] else title; continue
    m = re.match(r'\*\*(.+)\*\*$', l)
    if m: title = m[1]; continue
    if l.startswith('| `') and sec and title is not None:
        c = [x.strip() for x in re.split(r'(?<!\\)\|', l)[1:-1]]
        if len(c) == 4: T[sec].setdefault(title, []).append((c[0].strip('`'), c[1], c[2], c[3]))
SEVEN = {'mul', 'divmod', 'shl', 'shr', 'and', 'or', 'xor'}
def pick(sec, o, x):
    t = T[sec]
    if len(t) == 1: return next(iter(t))
    def st(s):
        g = [k for k in t if k.startswith(s)]
        assert len(g) == 1, (sec, s, g); return g[0]
    L = x['line']; ev = L.get('event'); q = next((f for f in L.get('fragments', []) if f['phase'] == 'Quote'), {})
    if sec == 'source': return st({'local': 'local, of a ' + ('rule' if 'rule' in o else 'branch' if 'analysis_site' in o else 'let' if 'let_site' in o else 'parameter')}.get(ev, ev if ev in ('entry', 'literal', 'call', 'case') else 'tuple, length'))
    wrong = any(isinstance(v, dict) and 'contributions' in v for v in q.values())
    if sec == 'fragment-quote':
        if ev in ('add', 'sub'): return st(f'{ev}.' + ('wrong' if wrong else 'natural'))
        return st({'entry': 'top.entry', 'literal': 'top.entry', 'local': 'top.entry', 'call': 'call', 'tuple': 'tuple', 'case': 'tuple', 'length': 'length', 'get': 'length', 'compare': 'compare'}.get(ev, 'the seven'))
    if sec == 'fragment-check':
        p = o['phase']
        return st({'WorkCheck': 'WorkCheck, refused' if 'size_pass' in o else 'WorkCheck, passed'}.get(p, p))
    if sec == 'stage':
        if ev in ('entry', 'call'): return st('top.entry')
        if ev in ('literal', 'local'): return st('literal.read')
        if ev in ('tuple', 'case'): return st('tuple.form')
        if ev == 'length': return st('length.tuple' if o['route'] == 'tuple' else 'length.wrong')
        if ev == 'get': return st('length.wrong')
        if wrong: return st('the wrong kind')
        if ev == 'compare': return st('compare of')
        if ev == 'divmod': return st('divmod.zero' if q['e4_price']['route'] == 'divmod.zero' else 'divmod.short')
        return st('the natural rows')
    if sec == 'header': return st(o['kind'])
    if sec == 'order_witness': return st('a = b' if o['method'] == 'digits' else 'a ≠ b')
    if sec == 'numbers': return st({'set': 'set', 'interval': 'interval', 'point-interval': 'point'}[o['kind']])
    if sec == 'stop': return st('interrupted' if 'cause' in o else 'refused')
    if sec == 'public_stop': return st('interrupted' if 'cause' in o else 'refused')
    if sec == 'private-structure': return st('`' + o['transition'] + '`')
    if sec == 'analysis_access': return st('first' if o['access'] == 'subject-header' else 'second')
    if sec == 'selection': return st({'branch': 'a branch', 'else': 'the else'}.get(o['kind'], 'the subject'))
    raise KeyError(sec)
SAME = {'branch_binding': ('source', 'local, of a branch'), 'rule_binding': ('source', 'local, of a rule')}
COMMON = ['activation', 'available', 'batch', 'committed_prefix', 'definition', 'kind', 'observer', 'occurrence', 'site', 'start', 'start_context', 'transition']
bare = lambda o, x: 'origin' in o or 'argument_origin' in o or 'initializer_origin' in o
row = lambda x: next((f['e4_price']['route'] for f in x['line']['fragments'] if 'e4_price' in f), '')
cert = lambda x: x['line'].get('requested') == [None, None]
com = lambda x: 'commit' in x['line']['terminal']
stopq = lambda x: x['line']['fragments'] == []
WHEN = {('private-event', 'pending_construction'): None, ('private-event', 'pending_loops'): lambda o, x: stopq(x), ('private-event', 'pending_primitives'): lambda o, x: stopq(x) or bool(o['pending_primitives']), ('private-event', 'primitive'): lambda o, x: o['event'] in SEVEN | {'add', 'sub', 'compare'} and not stopq(x),
        ('start_context', 'canonical_zero'): lambda o, x: any(v in (0, ['natural', 1, '0']) for v in x['doc']['pool'].values()), ('fragment-quote', 'header_size'): lambda o, x: row(x) == 'shr.natural' and o['e4_price']['b'] > max(1, o['e4_price']['a'].bit_length()),
        ('operand_header', 'arity'): lambda o, x: x['line']['event'] == 'length' and o['kind'] == 'tuple', ('operand_header', 'width'): lambda o, x: o['kind'] == 'natural', ('e4_price', 'K'): lambda o, x: o['route'] in ('divmod.short', 'divmod.funded'), ('e4_price', 'L'): lambda o, x: o['route'] in ('divmod.short', 'divmod.funded'),
        ('e4_price', 'R'): lambda o, x: not cert(x), ('e4_price', 'T'): lambda o, x: not cert(x), ('e4_price', 'gamma'): lambda o, x: not cert(x), ('e4_price', 'p'): lambda o, x: not cert(x), ('e4_price', 'divisor_classification'): lambda o, x: x['line']['event'] == 'divmod',
        ('fragment-check', 'work_certificate'): lambda o, x: cert(x), ('fragment-check', 'replaces'): lambda o, x: any(f['phase'] == 'WorkHold' for f in x['line']['fragments']), ('fragment-size', 'widths'): lambda o, x: row(x) == 'divmod.funded', ('primitive', 'position_check'): lambda o, x: not (com(x) and x['line']['event'] == 'compare' and x['line']['requested'][1] == 2),
        ('terminal', 'commit'): lambda o, x: x['line']['debit_attempted'], ('terminal', 'stop'): lambda o, x: x['line']['phase'] != 'Commit' or 'stop' in x['next'].get('projection', {}) or x['next'].get('transition') == 'analysis-subject-cut', ('stop', 'scheduled_stage'): lambda o, x: o['after'] != 'before-quote',
        ('projection', 'available'): lambda o, x: x['line']['observer'] == 'linked-exact', ('projection', 'selected_debit'): lambda o, x: x['line']['observer'] == 'linked-exact', ('projection', 'failure'): lambda o, x: 'result' not in o and 'stop' not in o, ('projection', 'result'): lambda o, x: 'failure' not in o and 'stop' not in o, ('projection', 'stop'): lambda o, x: 'failure' not in o and 'result' not in o,
        ('projection_access', 'failure_argument'): lambda o, x: 'failure' in x['line']['projection'], ('projection_access', 'obtained_reference'): lambda o, x: o['access'] == 'construction-slot', ('projection_access', 'position'): lambda o, x: o['access'] == 'construction-slot',
        ('match_access', 'header'): lambda o, x: o['access'] != 'pattern-payload-reference', ('match_access', 'obtained_reference'): lambda o, x: o['access'] == 'pattern-payload-reference', ('mismatch', 'expected'): lambda o, x: o['reason'] == 'different-tag', ('mismatch', 'observed'): lambda o, x: o['reason'] == 'different-tag',
        ('operand', 'origin'): lambda o, x: 'paid_event' not in o, ('operand', 'paid_event'): lambda o, x: 'origin' not in o, ('private-structure', 'call_commit_ordinal'): lambda o, x: o['selection'] != 'unreached', ('private-structure', 'callee_activation'): lambda o, x: o['selection'] != 'unreached', ('private-structure', 'rejected'): lambda o, x: o['selection'] != 'unreached', ('private-structure', 'failure'): lambda o, x: o['selection'] == 'unmatched', ('private-structure', 'selected'): lambda o, x: o['selection'] == 'matched'}
isn = lambda v: isinstance(v, int) and not isinstance(v, bool); pair = lambda v: isinstance(v, list) and len(v) == 2 and all(map(isn, v))
def ref(v): return isinstance(v, str) or v in (['canonical', 'natural-zero'], ['builtin', 'empty-tuple'], ['builtin', 'none']) or (isinstance(v, list) and len(v) == 2 and v[0] == 'formed' and isn(v[1]) and v[1] > 0)
FORM = {'number': isn, 'pair': pair, 'text': lambda v: isinstance(v, str), 'truth': lambda v: isinstance(v, bool), 'reference': ref, 'map': lambda v: isinstance(v, dict), 'list': lambda v: isinstance(v, list), '`null`': lambda v: v is None, 'list of pair': lambda v: isinstance(v, list) and all(map(pair, v)), 'list of text': lambda v: isinstance(v, list) and all(isinstance(z, str) for z in v), 'list of reference': lambda v: isinstance(v, list) and all(map(ref, v)), 'list of number': lambda v: isinstance(v, list) and all(map(isn, v))}
req = lambda v: isinstance(v, list) and len(v) == 2 and all(z is None or isn(z) for z in v); FORM['requested'] = FORM['deficits'] = req
seen, miss, bad, wrongs = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
def form(sec, mem, f, v, x):
    alts = re.split(r', (?=\[[A-Za-z])| or ', f.replace('list of [Quote', 'LIST [Quote')) if '[' in f else f.split(' or ')
    links = re.findall(r'\[[^\]]+\]\(#t-([^)]+)\)', f)
    for a in f.split(' or '):
        a = a.strip()
        if a in FORM and FORM[a](v): return
        if a.startswith('`') and a != '`null`' and json.dumps(v, separators=(',', ':'), ensure_ascii=False) == a.strip('`'): return
        if a == '`null`' and v is None: return
    if links and isinstance(v, (dict, list)):
        if 'list of' in f and isinstance(v, list):
            for z in v: child(links, z, x)
            return
        if isinstance(v, dict): return child(links, v, x)
    bad[f'form {sec}.{mem} = {json.dumps(v)[:80]} not {f}'] += 1
def child(links, v, x):
    if len(links) == 1: return walk(links[0], v, x)
    if 'fragment-quote' in links: return walk({'Quote': 'fragment-quote', 'SizePass': 'fragment-size', 'Commit': 'fragment-commit', 'Stage': 'stage'}.get(v['phase'], 'fragment-check'), v, x)
    if 'natural_header' in links: return walk('natural_header' if v['kind'] == 'natural' else 'header', v, x)
    if 'wrong_price' in links: return walk('wrong_price' if 'contributions' in v else [l for l in links if l != 'wrong_price'][0], v, x)
    bad['choice ' + str(links)] += 1
def walk(sec, o, x, pub=False):
    if sec == 'supplier': return walk('origin' if 'origin' in o else 'paid_event', o, x)
    s, t = SAME.get(sec) or (sec, None); t = t if t is not None else pick(s, o, x); R = T[s][t]
    names = [r[0] for r in R] + (COMMON if s == 'private-structure' else []) + (['phase'] if s == 'stage' and 'phase' in o else []); got = list(o)
    if got != sorted(names, key=str.encode) and got != [n for n in sorted(names, key=str.encode) if n in o]: bad[f'order or stranger {s}/{t}: {[g for g in got if g not in names]}'] += 1
    if s not in ('private-structure', 'report') and [r[0] for r in R] != sorted((r[0] for r in R), key=str.encode): bad['table out of order ' + s + t] += 1
    if s == 'stage' and ('phase' in o) == (x.get('pub', False)): bad['phase in publication'] += 1
    for n, w, f, v in R:
        k = (s, t, n); (seen if n in o else miss)[k] += 1
        if not w and n not in o: bad[f'missing {k}'] += 1
        test = WHEN.get((s, n))
        if w and test and test({**{'pending_primitives': []}, **o}, x) != (n in o): wrongs[f'{k} when {w!r}'] += 1
        if n in o: form(s, n, f, o[n], {**x, 'pub': n == 'publication'} if n == 'publication' else x)
    for n in COMMON if s == 'private-structure' else []:
        if n not in o: bad['missing common ' + n] += 1
    if s == 'private-structure': walk('start_context', o['start_context'], x)
def runs(raw):
    d = json.loads(raw); out = []
    for obs in ('ordinary', 'linked-exact'):
        p = subprocess.run([EV, d['batch'] + '/' + d['start'], obs, 'program-stdin', str(len(raw))], input=raw, capture_output=True); out.append([json.loads(l) for l in p.stdout.splitlines()] if p.returncode == 0 else [])
    return d, out
n = 0
if __name__ == '__main__':
    raws = [l.rstrip(b'\n') for f in sys.argv[3:] for l in open(f, 'rb')]
    with F.ThreadPoolExecutor(4) as X:
        for d, outs in X.map(runs, raws):
            for ls in outs:
                for i, l in enumerate(ls):
                    n += 1; x = {'line': l, 'doc': d, 'next': ls[i + 1] if i + 1 < len(ls) else {}}
                    walk(l['kind'], l, x) if l['kind'] != 'pre-entry' else walk('pre-entry', {**l, 'report': {k: v for k, v in l['report'].items() if k in ('category', 'cause', 'detail', 'locus', 'phase', 'subject')}}, x)
    print(n, 'lines;', len(T), 'sections;', sum(len(r) for t in T.values() for r in t.values()), 'members of tables')
    print('direction 1, faults:', dict(bad) or 'none'); print('conditions that disagree:', dict(wrongs) or 'none')
    keys = [((s, t, r[0]), r[1]) for s, q in T.items() for t, R in q.items() for r in R]
    print('direction 2, never seen:', [k for k, w in keys if not seen[k]] or 'none'); print('with a "When", never seen missing:', [(k, w) for k, w in keys if w and not miss[k]] or 'none')
    print('conditions tested:', sum(1 for k, w in keys if w and (k[0], k[2]) in WHEN and WHEN[k[0], k[2]]), 'of', sum(1 for k, w in keys if w), '; not tested:', [(k[0], k[2]) for k, w in keys if w and not WHEN.get((k[0], k[2]))])
