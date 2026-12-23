"""The page's format to an E3 start, and a run of an evaluator image on it. Paths of images are arguments, never written here."""
import json, subprocess, os, hashlib
N = {'option': 2, 'truth': 2, 'order': 3}
def start(d, profile='a3b-pair', schedule='no-external-interruption'):
    pool = {k: v if isinstance(v, int) or v[0] == 'tuple' else ['case', v[1], N[v[1]], v[2], v[3]] for k, v in d['pool'].items()}
    e = next((k for k, v in pool.items() if v == ['tuple', []]), None)
    if e is None: e = 'E0'; pool[e] = ['tuple', []]
    n = next((k for k, v in pool.items() if v == ['case', 'option', 2, 0, e]), None)
    if n is None: n = 'N0'; pool[n] = ['case', 'option', 2, 0, e]
    defs = {}
    for f, z in d['defs'].items():
        S = {}; out = {'parameters': z['params'], 'sites': S}
        def walk(k, env):
            a = z['sites'][k]; t = a[0]
            if t == 'local': a = [t, env[a[1]]]
            elif t == 'let': walk(a[2], env); walk(a[3], {**env, a[1]: f + '.' + k}); a = [t, a[2], a[3]]
            elif t == 'analysis':
                walk(a[1], env)
                for i, (c, x, b) in enumerate(a[3]): walk(b, {**env, x: '%s.%s.b%d' % (f, k, i)})
                if a[4] is not None: walk(a[4], env)
                a = ['case_of', a[1], a[2], [[c, b] for c, _, b in a[3]], a[4]]
            else:
                for y in a[1] if t == 'tuple' else a[2] if t in ('call', 'prim') else a[3:] if t == 'case' else a[1:] if t in ('length', 'get') else []: walk(y, env)
            S[k] = a
        if 'root' in z: walk(z['root'], {p: f + '.' + p for p in z['params']}); out['root'] = z['root']
        else:
            out['rules'] = []
            for r, u in enumerate(z['rules']):
                env = {}
                def pat(p):
                    if p[0] == 'var': env[p[1]] = '%s.r%d.%s' % (f, r, p[1]); return p
                    return ['con', p[1], p[2], [] if p[3] is None else [pat(p[3])]]
                ps = [pat(p) for p in u['patterns']]; walk(u['body'], env); out['rules'].append({'patterns': ps, 'body': u['body']})
        defs[f] = out
    i = d['id']
    return {'admissions': {'h0': d['arg']}, 'batch': 'E3', 'builtin_pool': [e, n], 'declarations': [], 'grant': {'W': d['W'], 'C': d['C']}, 'offered': ['h0'], 'pool': pool,
            'selection': [d['entry'], 'entry', 1], 'start': i, 'program': {'entry': d['entry'], 'definitions': defs},
            'context': {'admission': 'A0', 'admission_map': 'M' + i, 'build': 'B0', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': profile}, 'export': 'b', 'program': 'P' + i, 'schedule': schedule, 'scope': 'serial-root'}}
def call(exe, doc, on=False, limit=None, obs='ordinary', timeout=60, mode='program-stdin', image='E3'):
    b = json.dumps(doc, separators=(',', ':')).encode(); env = {k: v for k, v in os.environ.items() if not k.startswith('LOOM_LIVE')}
    if on:
        env['LOOM_LIVE_PROFILE'] = 'live-room-trial'
        if limit is not None: env['LOOM_LIVE_LIMIT'] = str(limit)
    try: r = subprocess.run([exe, doc['batch'] + '/' + doc['start'], obs, mode, str(len(b))], input=b, capture_output=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired: return {'timeout': True, 'rc': None, 'sha': None, 'peak': None, 'live': [], 'end': 'timeout', 'err': [], 'out': b'', 'paid': None, 'raw': b''}
    peak, live, err = None, [], []
    for l in r.stderr.decode(errors='replace').splitlines():
        w = l.split()
        if l.startswith('LIVE '): live.append([w[1], w[2], int(w[3]), int(w[4]), int(w[5]), w[7]])
        elif l.startswith('PEAK '): peak = int(w[1])
        else: err.append(l)
    end = 'other'; led = None; lines = []
    for l in r.stdout.splitlines():
        try: lines.append(json.loads(l))
        except ValueError: pass
    for x in lines:
        if x.get('kind') == 'pre-entry': end = 'pre-entry:' + str(x['report'].get('cause', x['report'].get('category', '?')))
        if x.get('kind') == 'public-projection':
            p = x['projection']; end = p['stop'].get('axis') or json.dumps(p['stop'], sort_keys=True) if 'stop' in p else 'no-rule' if 'failure' in p else 'return'
        if 'settled' in x: led = x['settled']
    return {'rc': r.returncode, 'sha': hashlib.sha256(r.stdout).hexdigest(), 'peak': peak, 'live': live, 'end': end, 'err': err, 'lines': lines, 'paid': led, 'raw': r.stdout}
