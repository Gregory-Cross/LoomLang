"""reader.py EVALUATOR : what the reader takes, names, live sites, uses. Own evaluator (from the page) against the reference; the third column is what the page says to me."""
import sys, json, subprocess, copy
import e4
EV = sys.argv[1]; cases = []
base = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {"x": 13, "y": 3}, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": 900, "C": 90}, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["prim", "divmod", ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]}}}}, "selection": ["d", "n", 1]}
def dm(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
def raw(n, b): cases.append((n, b))
def doc(n, f):
    D = copy.deepcopy(base); r = f(D, D['program']['definitions'], D['program']['definitions']['d']['sites']); cases.append((n, dm(D if r is None else r)))
def setp(path, v):
    def f(D, F, S):
        o = D
        for k in path[:-1]: o = o[k]
        if v is None and path[-1] in o and v is DEL: del o[path[-1]]
        o[path[-1]] = v
    return f
DEL = object(); b = dm(base)
for n, w in (('space', b' '), ('tab', b'\t'), ('LF', b'\n'), ('CR', b'\r'), ('VT', b'\x0b'), ('FF', b'\x0c'), ('NBSP', '\u00a0'.encode()), ('BOM', b'\xef\xbb\xbf'), ('NEL', b'\xc2\x85'), ('NUL', b'\0')):
    raw(f'ws {n} before', w + b); raw(f'ws {n} after', b + w); raw(f'ws {n} after a brace', b[:1] + w + b[1:]); raw(f'ws {n} round colon', b.replace(b'"batch":', b'"batch"' + w + b':' + w)); raw(f'ws {n} in list', b.replace(b'["a","b"]', b'[' + w + b'"a"' + w + b',' + w + b'"b"' + w + b']')); raw(f'ws {n} in empty list', b.replace(b'"builtin_pool":[]', b'"builtin_pool":[' + w + b']'))
raw('ws in a string', b.replace(b'"batch":"B"', b'"batch":"B B"')); raw('tab in a string', b.replace(b'"batch":"B"', b'"batch":"B\tB"')); raw('DEL in a string', b.replace(b'"batch":"B"', b'"batch":"B\x7f"')); raw('0x1f in a string', b.replace(b'"batch":"B"', b'"batch":"\x1f"')); raw('no-character U+FFFF', b.replace(b'"batch":"B"', '"batch":"\uffff"'.encode()))
raw('backslash', b.replace(b'"batch":"B"', b'"batch":"\\n"')); raw('bad utf-8', b.replace(b'"batch":"B"', b'"batch":"\xff"')); raw('surrogate', b.replace(b'"batch":"B"', b'"batch":"\xed\xa0\x80"')); raw('overlong', b.replace(b'"batch":"B"', b'"batch":"\xc0\xaf"'))
for t in ('013', '-3', '3.0', '3e0', 'true', 'null', '"3"', '+3', '0', '00', '-0'): raw('number ' + t, b.replace(b'"y":3', b'"y":' + t.encode()))
raw('member twice', b.replace(b'"y":3', b'"y":3,"y":3')); raw('member twice deep', b.replace(b'"canonical":"K0"', b'"canonical":"K0","canonical":"K0"')); raw('two documents', b + b); raw('empty', b''); raw('only space', b' '); raw('list', b'[]'); raw('trailing comma', b.replace(b'["a","b"]', b'["a","b",]'))
raw('8,000,000 bytes', b + b' ' * (8000000 - len(b))); raw('8,000,001 bytes', b + b' ' * (8000001 - len(b)))
def nest(k, q0=None):
    def f(D, F, S):   # sites hold no nesting; patterns do: rules>rule>patterns>con>children
        q = q0 or ['var', 'v']
        for _ in range(k): q = ['con', 'option', 1, [q]]
        F['e'] = {'parameters': ['q'], 'rules': [{'patterns': [q], 'body': 'r'}], 'sites': {'r': ['literal', 'y']}}
    return f
for k in range(26, 31): doc(f'nest con {k}', nest(k))
for k in (27, 28): doc(f'nest con {k}, odd', nest(k, ['con', 'option', 0, []]))
# names
def ren(old, new):
    def f(D, F, S): return json.loads(dm(D).replace(old, new))
    return f
def ruled(D, F, S, var='v', name='f', par='q', extra=None):
    D['pool']['c'] = ['case', 'option', 2, 1, 'x']; S.clear(); S.update(n=['call', name, ['a']], a=['literal', 'c'])
    F[name] = {'parameters': [par], 'rules': [{'patterns': [['con', 'option', 1, [['var', var]]]], 'body': 'r'}], 'sites': {'r': ['local', f'{name}.r0.{var}']}}
    if extra: extra(F[name], F)
doc('definition entry', lambda D, F, S: (F.__setitem__('entry', F.pop('d')), D['program'].__setitem__('entry', 'entry'), D.__setitem__('selection', ['entry', 'entry', 1]), F['entry']['sites'].__setitem__('a', ['local', 'entry.p']))[0:0] or None)
doc('called definition entry', lambda D, F, S: ruled(D, F, S, name='entry')); doc('pattern variable entry', lambda D, F, S: ruled(D, F, S, var='entry')); doc('parameter entry in rules', lambda D, F, S: ruled(D, F, S, par='entry'))
doc('parameter entry', lambda D, F, S: (F['d'].__setitem__('parameters', ['entry']), S.__setitem__('a', ['local', 'd.entry']))[0:0] or None)
doc('site entry', lambda D, F, S: (S.__setitem__('entry', S.pop('n')), F['d'].__setitem__('root', 'entry'))[0:0] or None)
doc('site entry elsewhere', lambda D, F, S: F.__setitem__('g', {'parameters': ['q'], 'root': 'entry', 'sites': {'entry': ['local', 'g.q']}}))
for nm in ('', 'a.b', 'ü', ' ', '('):
    doc(f'site name {nm!r}', lambda D, F, S: (S.__setitem__(nm, S.pop('b')), S['n'].__setitem__(2, ['a', nm]))[0:0] or None)
    doc(f'definition name {nm!r}', lambda D, F, S: F.__setitem__(nm, {'parameters': ['q'], 'root': 'l', 'sites': {'l': ['literal', 'y']}}))
    doc(f'parameter name {nm!r}', lambda D, F, S: F.__setitem__('g', {'parameters': [nm], 'root': 'l', 'sites': {'l': ['literal', 'y']}}))
    doc(f'variable name {nm!r}', lambda D, F, S: ruled(D, F, S, var=nm))
    doc(f'label {nm!r}', lambda D, F, S: (D['pool'].__setitem__(nm, D['pool'].pop('y')), S.__setitem__('b', ['literal', nm]))[0:0] or None); doc(f'choice {nm!r}', lambda D, F, S: D.__setitem__('declarations', [[nm, 2]])); doc(f'batch {nm!r}', lambda D, F, S: D.__setitem__('batch', nm))
doc('parameter is a site', lambda D, F, S: F.__setitem__('g', {'parameters': ['l'], 'root': 'l', 'sites': {'l': ['literal', 'y']}})); doc('parameter is a site, rules', lambda D, F, S: ruled(D, F, S, par='r')); doc('variable is a site', lambda D, F, S: ruled(D, F, S, var='r')); doc('variable is a parameter', lambda D, F, S: ruled(D, F, S, var='q')); doc('parameter twice', lambda D, F, S: F.__setitem__('g', {'parameters': ['q', 'q'], 'root': 'l', 'sites': {'l': ['literal', 'y']}}))
# trees
def two(D, F, S, b2='r'): ruled(D, F, S, extra=lambda f, F: f['rules'].append({'patterns': [['var', 'z']], 'body': b2}))
def share(D, F, S): two(D, F, S); F['f']['sites']['r'] = ['literal', 'y']
def inside(D, F, S): two(D, F, S, 'r2'); F['f']['sites'].update(r=['length', 'r2'], r2=['literal', 'y'])
doc('two rules, one body', share); doc('body inside another rule', inside)
def erule(D, F, S): ruled(D, F, S); D['program']['entry'] = 'f'
doc('entry with rules', erule); doc('entry with two parameters', lambda D, F, S: F['d'].__setitem__('parameters', ['p', 'q'])); doc('entry with none', lambda D, F, S: (F['d'].__setitem__('parameters', []), S.__setitem__('a', ['literal', 'y']))[0:0] or None)
doc('uncalled definition without parameters', lambda D, F, S: F.__setitem__('g', {'parameters': [], 'root': 'l', 'sites': {'l': ['literal', 'y']}})); doc('call without arguments', lambda D, F, S: (F.__setitem__('g', {'parameters': [], 'root': 'l', 'sites': {'l': ['literal', 'y']}}), S.__setitem__('b', ['call', 'g', []]))[0:0] or None)
for op in ('mul', 'compare', 'add'): doc(f'one site twice in {op}', lambda D, F, S: (S.__setitem__('n', ['prim', op, ['a', 'a']]), S.pop('b'))[0:0] or None)
doc('one site twice in get', lambda D, F, S: (S.__setitem__('n', ['get', 'a', 'a']), S.pop('b'))[0:0] or None); doc('one site twice in tuple', lambda D, F, S: (S.__setitem__('n', ['tuple', ['a', 'a']]), S.pop('b'))[0:0] or None); doc('site on no path', lambda D, F, S: S.__setitem__('z', ['literal', 'y'])); doc('root as a child', lambda D, F, S: S.__setitem__('a', ['length', 'n'])); doc('both rules and root', lambda D, F, S: F['d'].__setitem__('rules', []))
doc('let out of scope', lambda D, F, S: (S.__setitem__('n', ['let', 'a', 'b']), S.__setitem__('a', ['local', 'd.n']), S.__setitem__('b', ['local', 'd.n']))[0:0] or None)
# members and values
for k in list(base): doc(f'without {k}', lambda D, F, S: D.pop(k) and None)
for k in list(base['context']): doc(f'context without {k}', lambda D, F, S: D['context'].pop(k) and None)
for path, v in ((['grant'], {}), (['grant'], {'W': 9}), (['grant'], {'W': '9', 'C': 1}), (['grant', 'X'], 1), (['x'], 1), (['format'], 'x'), (['divmod'], 'x'), (['context', 'x'], 'x'), (['context', 'export'], 'a'), (['context', 'scope'], 'x'), (['context', 'descriptors', 'canonical'], 'K1'), (['context', 'descriptors', 'hash'], 'H1'), (['context', 'build'], 3), (['context', 'admission'], None), (['batch'], 3),
                (['builtin_pool'], ['y']), (['builtin_pool'], ['y', 'y']), (['builtin_pool'], ['q']), (['builtin_pool'], {}), (['offered'], []), (['offered'], ['h', 'h']), (['offered'], ['g']), (['offered'], 'h'), (['admissions'], {'h': 'q'}), (['admissions'], {'h': 'x', 'g': 'y'}), (['admissions'], []), (['selection'], ['d', 'n']), (['selection'], ['d', 'n', '1']), (['selection'], ['d', 'n', 0]), (['selection'], ['d', 'z', 1]), (['selection'], ['d', 'z', 0]), (['selection'], ['q', 'n', 1]), (['selection'], ['d', 'entry', 1]),
                (['declarations'], {}), (['declarations'], [['a', 2], ['a', 2]]), (['declarations'], [['option', 2]]), (['declarations'], [['b', 1], ['option', 2]]), (['declarations'], {'z': 1, 'option': 2}), (['declarations'], {'option': 2, 'z': 1}), (['declarations'], [['a']]), (['declarations'], [['a', '2']]), (['declarations'], None),
                (['pool', 'z'], ['natural', 3, '000']), (['pool', 'z'], ['natural', 3, '110']), (['pool', 'z'], ['natural', 3, '001']), (['pool', 'z'], ['natural', 2, '001']), (['pool', 'z'], ['natural', 0, '']), (['pool', 'z'], ['natural', 1, '0']), (['pool', 'z'], ['natural', 2, '11']), (['pool', 'z'], ['natural', 3, [0, 1, 1]]), (['pool', 'z'], ['tuple', ['z']]), (['pool', 'z'], ['tuple', ['q']]), (['pool', 'z'], ['tuple', ['x', 'x']]), (['pool', 'z'], ['case', 'option', 2, 5, 'x']), (['pool', 'z'], ['case', 'nope', 2, 1, 'x']), (['pool', 'z'], ['set', 'x']), (['pool', 'z'], []),
                (['context', 'descriptors', 'profile'], 'a3b-pair'), (['context', 'descriptors', 'profile'], 'a3a-pair'), (['context', 'descriptors', 'profile'], 'a2-pair'), (['context', 'descriptors', 'profile'], 'a4'), (['context', 'descriptors', 'profile'], 'zz')):
    doc(f'{".".join(path)} = {json.dumps(v)}', setp(path, v))
for x in ([['d', 'n', 1], 'commit', 'c'], [['d', 'entry', 1], 'commit', 'c'], [['d', 'entry', 1], 'hold', 'c'], [['d', 'entry', 2], 'hold', 'c'], [['d', 'n', 0], 'commit', 'c'], [['d', 'z', 1], 'commit', 'c'], [['q', 'n', 1], 'commit', 'c'], [['g', 'entry', 1], 'commit', 'c'], [['g', 'l', 1], 'commit', 'c'], [['g', 't', 1], 'commit', 'c'], [['g', 'k', 1], 'before-quote', 'c'], [['d', 'n', 1], 'release', 'c'], [['d', 'n', 1], 'hold', ''], [['d', 'n', 1], 'hold', 3], [['d', 'n', 99], 'hold', 'c']):
    doc('schedule ' + json.dumps(x), lambda D, F, S: (F.__setitem__('g', {'parameters': ['q'], 'root': 't', 'sites': {'t': ['let', 'l', 'k'], 'l': ['local', 'g.q'], 'k': ['case_of', 'm', 'truth', [], 'o'], 'm': ['literal', 'y'], 'o': ['literal', 'y']}}), D['context'].__setitem__('schedule', dict(zip(('selection', 'after', 'cause'), x))))[0:0] or None)
doc('schedule other text', setp(['context', 'schedule'], 'none')); doc('schedule extra member', setp(['context', 'schedule'], {'selection': ['d', 'n', 1], 'after': 'hold', 'cause': 'c', 'x': 'y'})); doc('schedule member missing', setp(['context', 'schedule'], {'selection': ['d', 'n', 1], 'after': 'hold'}))
# live sites: an analysis as operand of mul at different places
AN = {'m': ['prim', 'mul', ['k', 'z']], 'k': ['case_of', 'k1', 'truth', [], 'k2'], 'k1': ['literal', 'y'], 'k2': ['literal', 'y'], 'z': ['literal', 'y']}
def g(**k): return {'parameters': ['q'], 'root': k.get('root', 'm'), 'sites': dict(copy.deepcopy(AN), **k.get('more', {}))}
doc('live: uncalled', lambda D, F, S: F.__setitem__('g', g()))
doc('live: called', lambda D, F, S: (F.__setitem__('g', g()), S.__setitem__('b', ['call', 'g', ['c']]), S.__setitem__('c', ['literal', 'y']))[0:0] or None)
doc('live: called only by an uncalled one', lambda D, F, S: (F.__setitem__('g', g()), F.__setitem__('e', {'parameters': ['q'], 'root': 'r', 'sites': {'r': ['call', 'g', ['l']], 'l': ['local', 'e.q']}}))[0:0] or None)
doc('live: called in a branch not taken', lambda D, F, S: (F.__setitem__('g', g()), S.clear(), S.update(n=['case_of', 'a', 'truth', [[0, 'c'], [1, 'e']], None], a=['literal', 'y'], c=['call', 'g', ['c1']], c1=['literal', 'y'], e=['literal', 'y']))[0:0] or None)
doc('live: through two lets', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': dict(AN, m=['prim', 'mul', ['t', 'z']], t=['let', 't1', 't2'], t1=['literal', 'y'], t2=['let', 't3', 'k'], t3=['literal', 'y'])}))
doc('live: in the initializer of a let', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': dict(AN, m=['prim', 'mul', ['t', 'z']], t=['let', 'k', 't2'], t2=['literal', 'y'])}))
doc('live: behind a call', lambda D, F, S: (F.__setitem__('g', {'parameters': ['q'], 'root': 'k', 'sites': {k: v for k, v in AN.items() if k[0] == 'k'}}), S.__setitem__('b', ['call', 'g', ['c']]), S.__setitem__('c', ['literal', 'y']))[0:0] or None)
for op in ('add', 'compare', 'divmod', 'shl', 'shr', 'and', 'or', 'xor'):
    for sw in (0, 1): doc(f'live: {op} operand {sw + 1}', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': dict(AN, m=['prim', op, ['z', 'k'] if sw else ['k', 'z']])}))
doc('live: length', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': {k: v for k, v in dict(AN, m=['length', 'k']).items() if k != 'z'}})); doc('live: get index', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': dict(AN, m=['get', 'z', 'k'])}))
doc('live: tuple field is no operand', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': dict(AN, m=['tuple', ['k', 'z']])})); doc('live: case payload is no operand', lambda D, F, S: F.__setitem__('d', {'parameters': ['p'], 'root': 'm', 'sites': {k: v for k, v in dict(AN, m=['case', 'option', 1, 'k']).items() if k != 'z'}}))
def rules(heads, bad):
    def f(D, F, S):
        ruled(D, F, S); f = F['f']; f['rules'] = []; f['sites'] = {}
        if len(heads[0]) == 2: f['parameters'] = ['q', 'w']; S['n'] = ['call', 'f', ['a', 'a2']]; S['a2'] = ['literal', 'y']
        for i, h in enumerate(heads):
            f['rules'].append({'patterns': h, 'body': f'm{i}'})
            f['sites'].update({k + str(i): ([v[0], v[1], [x + str(i) for x in v[2]]] if v[0] == 'prim' else ['case_of', 'k1' + str(i), 'truth', [], 'k2' + str(i)] if v[0] == 'case_of' else v) for k, v in AN.items()} if i == bad else {f'm{i}': ['literal', 'y']})
    return f
V = lambda x: ['var', x]; O = ['con', 'option', 0, []]
for heads, t in (([[V('a')], [V('a')]], 'after a head of variables'), ([[O], [V('a')]], 'in the head of variables'), ([[O], [O]], 'no head of variables'), ([[V('a'), O], [V('a'), V('b')]], 'after a half variable head'), ([[V('a'), V('b')], [V('a'), V('b')]], 'after two variables'), ([[V('a'), V('a')], [V('a'), V('b')]], 'after a head with one variable twice'), ([[['con', 'option', 1, [V('a')]]], [V('a')]], 'after a wrapped variable')):
    doc('live: rule ' + t, rules(heads, 1))
# uses: which literal, handle, pool entry makes the pool's empty tuple and none the admitted ones
def usefn(how):
    def f(D, F, S):
        D['pool'].update(e=['tuple', []], o=['case', 'option', 2, 0, 'e']); S['b'] = ['tuple', []]
        if how == 'literal in an uncalled definition': F['g'] = {'parameters': ['q'], 'root': 'l', 'sites': {'l': ['literal', 'o']}}
        if how == 'builtin_pool': D['builtin_pool'] = ['o']
        if how == 'inside a used value': D['pool']['t'] = ['tuple', ['o', 'x']]; D['builtin_pool'] = ['t']
        if how == 'only the empty tuple': D['builtin_pool'] = ['e']
        if how == 'another handle': D['admissions']['g'] = 'o'
        if how == 'pattern': F['g'] = {'parameters': ['q'], 'rules': [{'patterns': [['con', 'option', 0, []]], 'body': 'l'}], 'sites': {'l': ['literal', 'y']}}
        if how == 'written case': F['g'] = {'parameters': ['q'], 'root': 'l', 'sites': {'l': ['case', 'option', 0, 'm'], 'm': ['tuple', []]}}
        if how == 'literal in a dead rule': F['g'] = {'parameters': ['q'], 'rules': [{'patterns': [V('a')], 'body': 'l'}, {'patterns': [V('a')], 'body': 'm'}], 'sites': {'l': ['literal', 'y'], 'm': ['literal', 'o']}}
    return f
for h in ('nothing', 'literal in an uncalled definition', 'builtin_pool', 'inside a used value', 'only the empty tuple', 'another handle', 'pattern', 'written case', 'literal in a dead rule'): doc('use: ' + h, usefn(h))
doc('zero unused in the pool', lambda D, F, S: D['pool'].__setitem__('z', 0)); doc('zero used by its label', lambda D, F, S: (D['pool'].__setitem__('z', ['natural', 1, '0']), S.__setitem__('b', ['literal', 'z']))[0:0] or None); doc('zero offered', lambda D, F, S: D.__setitem__('pool', {'x': 0, 'y': 3})); doc('zero inside', lambda D, F, S: D.__setitem__('pool', {'z': 0, 'x': ['tuple', ['z', 'y']], 'y': 3}))
if __name__ == '__main__':
    n = bad = 0; ends = {}
    for name, d in cases:
        for obs in ('ordinary', 'linked-exact'):
            try: k = json.loads(d); key = k['batch'] + '/' + k['start']; key.encode()
            except Exception: key = 'B/s'
            p = subprocess.run([EV, key, obs, 'program-stdin', str(len(d))], input=d, capture_output=True); c, out, why = e4.evaluate(d, obs); n += 1; ends[c, why if c == 0 else ''] = ends.get((c, why if c == 0 else ''), 0) + 1
            if (c, out.encode()) != (p.returncode, p.stdout): bad += 1; print('DIFF', name, obs, '| page (mine):', c, why, '| evaluator:', p.returncode, p.stderr.decode(errors='replace').strip()[:160], len(out), len(p.stdout))
    print(len(cases), 'documents,', n, 'runs,', bad, 'different', ends)
    if len(sys.argv) > 2:               # the outcome of each document, by the reference, and why by mine
        with open(sys.argv[2], 'w') as f:
            for name, d in cases: c, out, why = e4.evaluate(d, 'linked-exact'); f.write(f'{name}\t{c}\t{why if c or why == "ground" else json.loads(out.splitlines()[-1])["projection"].get("result", "stop")}\n')
