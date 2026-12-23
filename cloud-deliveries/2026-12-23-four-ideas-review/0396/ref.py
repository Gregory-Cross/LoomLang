"""Turns a self-call program (study's JSON lists) into an E3 start and runs it on the reference evaluator."""
import json, os, subprocess, sys
IMG = os.environ.get('E3_IMAGE', '')
def doc(defs, x, W=10**9, C=10**9):
    pool = {'e': ['tuple', []], 'none': ['case', 'option', 2, 0, 'e']}; seen = {}
    def nat(v):
        q = json.dumps(v)
        if q not in seen:
            if isinstance(v, int): lab = f'v{v}'; pool[lab] = v
            elif not v: lab = 'e'
            else: kids = [nat(y) for y in v]; lab = f't{len(seen)}'; pool[lab] = ['tuple', kids]
            seen[q] = lab
        return seen[q]
    def case(name, j):
        pool[f'{name}{j}'] = ['case', name, {'order': 3, 'truth': 2, 'option': 2}[name], j, 'e']; return f'{name}{j}'
    out = {}
    for f, d in defs.items():
        sites = {}; cnt = [0]
        def go(e, env):
            o = f'n{cnt[0]}'; cnt[0] += 1; k = e[0]; sites[o] = None
            if k == 'var': r = ['local', env[e[1]]]
            elif k == 'lit': r = ['literal', nat(e[1])]
            elif k == 'caseLit': r = ['literal', case(e[1], e[2])]
            elif k == 'let': a = go(e[2], env); r = ['let', a, go(e[3], {**env, e[1]: f'{f}.{o}'})]
            elif k == 'call': r = ['call', e[1], [go(y, env) for y in e[2:]]]
            elif k == 'tuple': r = ['tuple', [go(y, env) for y in e[1:]]]
            elif k == 'choose': r = ['case_of', go(e[1], env), e[2], [[j, go(t, env)] for j, t in e[3]], go(e[4], env) if e[4] is not None else None]
            elif k in ('add', 'sub', 'compare'): r = ['prim', k, [go(e[1], env), go(e[2], env)]]
            elif k == 'length': r = ['length', go(e[1], env)]
            elif k == 'get': r = ['get', go(e[1], env), go(e[2], env)]
            else: raise ValueError(k)
            sites[o] = r; return o
        root = go(d['body'], {p: f'{f}.{p}' for p in d['params']})
        out[f] = {'parameters': d['params'], 'root': root, 'sites': sites}
    h0 = nat(x)
    return {'admissions': {'h0': h0}, 'batch': 'R', 'builtin_pool': ['e', 'none'], 'context': {'admission': 'A0',
        'admission_map': 'M', 'build': 'B0', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'a3b-pair'}, 'export': 'b',
        'program': 'P', 'schedule': 'no-external-interruption', 'scope': 'serial-root'}, 'declarations': [], 'grant': {'C': C, 'W': W},
        'offered': ['h0'], 'pool': pool, 'program': {'definitions': out, 'entry': 'main'}, 'selection': ['main', 'n0', 1], 'start': 'S'}
def ref(defs, x, **kw):
    b = json.dumps(doc(defs, x, **kw), ensure_ascii=False).encode()
    p = subprocess.run([IMG, 'R/S', 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: raise SystemExit(p.stderr.decode()[:400] or p.stdout.decode()[:400])
    ev = []; res = None; stop = None
    for l in p.stdout.splitlines():
        r = json.loads(l)
        if r['kind'] == 'private-event':
            if r['phase'] == 'Commit': ev.append((r['event'], *r['event_debit']))
            else: stop = r['event']
        if r['kind'] == 'public-projection': res = r['projection'].get('result'); res = res if res is None else str(res)
    return res, sum(e[1] for e in ev), sum(e[2] for e in ev), len(ev), ev, stop
