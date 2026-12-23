"""Build E3-format start documents from small expression trees (reviewer 0273).
expr: str = variable; int = literal; ('call',f,*a); (op,x,y) for add/sub/compare/and/xor/shl/shr; ('get',t,i); ('len',t);
('let',name,init,body); ('case',subj,choice,[(j,var|None,body)..]); ('tup',*f); ('mk',choice,j,payload)."""
import copy
from graphs import RAW
OPS = {'add', 'sub', 'compare', 'and', 'xor', 'shl', 'shr', 'or'}
def build(defs, entry, name, cap=17, declarations=None):
    d = copy.deepcopy(RAW); d['start'] = name; d['context']['program'] = name
    pool = {'empty': ['tuple', []], 'none': ['case', 'option', 2, 0, 'empty'], 'nil': ['case', 'list', 2, 0, 'empty'],
            't0': ['case', 'truth', 2, 0, 'empty'], 't1': ['case', 'truth', 2, 1, 'empty']}
    out = {}
    for fn, (params, body) in defs.items():
        sites = {}; cnt = [0]
        def new(node):
            cnt[0] += 1; k = 's%d' % cnt[0]; sites[k] = node; return k
        def comp(e, env):
            if isinstance(e, str):
                if e in ('nil', 't0', 't1'): return new(['literal', e])
                return new(['local', env[e]])
            if isinstance(e, int):
                lab = str(e); pool.setdefault(lab, e); return new(['literal', lab])
            t = e[0]
            if t == 'call': return new(['call', e[1], [comp(a, env) for a in e[2:]]])
            if t in OPS: return new(['prim', t, [comp(e[1], env), comp(e[2], env)]])
            if t == 'get': return new(['get', comp(e[1], env), comp(e[2], env)])
            if t == 'len': return new(['length', comp(e[1], env)])
            if t == 'tup': return new(['tuple', [comp(a, env) for a in e[1:]]])
            if t == 'mk': return new(['case', e[1], e[2], comp(e[3], env)])
            if t == 'let':
                cnt[0] += 1; k = 's%d' % cnt[0]; sites[k] = None
                i = comp(e[2], env); env2 = dict(env); env2[e[1]] = fn+'.'+k; b = comp(e[3], env2)
                sites[k] = ['let', i, b]; return k
            if t == 'case':
                cnt[0] += 1; k = 's%d' % cnt[0]; sites[k] = None
                s = comp(e[1], env); arms = []
                for idx, (j, var, body) in enumerate(e[3]):
                    env2 = dict(env)
                    if var: env2[var] = fn+'.'+k+'.b%d' % idx
                    arms.append([j, comp(body, env2)])
                sites[k] = ['case_of', s, e[2], arms, None]; return k
            raise KeyError(t)
        root = comp(body, {p: fn+'.'+p for p in params})
        out[fn] = {'parameters': params, 'sites': sites, 'root': root}
    d['pool'] = pool; d['program'] = {'entry': entry, 'definitions': out}
    d['declarations'] = declarations if declarations is not None else [['list', 2]]
    return d
MAXF = (['k', 'b'], ('case', ('compare', 'k', 'b'), 'order', [(0, None, 'b'), (1, None, 'b'), (2, None, 'k')]))
def mask_prog(arm, cap=17):
    """the report's programs A, B, C (REPORT section 1), written by the reviewer from the pseudocode"""
    if arm == 'A': low = ('case', ('compare', ('and', 'p', ('shl', 1, 'i')), 0), 'order', [(1, None, ('call', 'lowest', 'p', ('add', 'i', 1))), (2, None, 'i')])
    if arm == 'B': low = ('case', ('compare', ('and', 'p', 1), 0), 'order', [(1, None, ('call', 'lowest', ('shr', 'p', 1), ('add', 'i', 1))), (2, None, 'i')])
    if arm == 'C': low = ('case', ('compare', ('and', ('shr', 'p', 'i'), 1), 0), 'order', [(1, None, ('call', 'lowest', 'p', ('add', 'i', 1))), (2, None, 'i')])
    start = ('call', 'expand', 'g', ('sub', ('shl', 1, 'n'), 1), 0, 0)
    defs = {
     'main': (['g'], ('let', 'n', ('len', 'g'), ('case', ('compare', 'n', cap), 'order', [(0, None, start), (1, None, start), (2, None, 0)]))),
     'maxf': MAXF,
     'expand': (['g', 'p', 'k', 'b'], ('call', 'siblings', 'g', 'p', 'k', ('call', 'maxf', 'k', 'b'))),
     'siblings': (['g', 'p', 'k', 'b'], ('case', ('compare', 'p', 0), 'order', [(1, None, 'b'), (2, None,
         ('let', 'u', ('call', 'lowest', 'p', 0), ('let', 't', ('xor', 'p', ('shl', 1, 'u')),
          ('let', 'imp', ('call', 'expand', 'g', ('and', 't', ('get', 'g', 'u')), ('add', 'k', 1), 'b'),
           ('call', 'siblings', 'g', 't', 'k', 'imp')))))])),
     'lowest': (['p', 'i'], low)}
    return build(defs, 'main', 'mask-'+arm)
def cursor_prog(cap=17):
    """D (reviewer's better number program): the cursor walks the siblings loop; rows are upper rows u_i = row_i >> (i+1),
    so the child set is and(shr(c,1), u_i) in the frame of i+1; no lowest search restarts, no singleton, no xor."""
    start = ('call', 'expand', 'g', ('sub', ('shl', 1, 'n'), 1), 0, 0, 0)
    defs = {
     'main': (['g'], ('let', 'n', ('len', 'g'), ('case', ('compare', 'n', cap), 'order', [(0, None, start), (1, None, start), (2, None, 0)]))),
     'maxf': MAXF,
     'expand': (['g', 'c', 'i', 'k', 'b'], ('call', 'sib', 'g', 'c', 'i', 'k', ('call', 'maxf', 'k', 'b'))),
     'sib': (['g', 'c', 'i', 'k', 'b'], ('case', ('compare', 'c', 0), 'order', [(1, None, 'b'), (2, None,
         ('let', 'c1', ('shr', 'c', 1), ('let', 'i1', ('add', 'i', 1),
          ('case', ('compare', ('and', 'c', 1), 0), 'order', [
             (1, None, ('call', 'sib', 'g', 'c1', 'i1', 'k', 'b')),
             (2, None, ('let', 'imp', ('call', 'expand', 'g', ('and', 'c1', ('get', 'g', 'i')), 'i1', ('add', 'k', 1), 'b'),
                        ('call', 'sib', 'g', 'c1', 'i1', 'k', 'imp')))]))))]))}
    return build(defs, 'main', 'cursor-D')
def truth_raw():
    """E3 today: 0264 raw with matrix entries as truth cases; filter analyses the edge directly (no Compare, no literal 0)."""
    d = copy.deepcopy(RAW); f = d['program']['definitions']['filter']['sites']
    f['s4'] = ['case_of', 's6', 'truth', [[0, 's14'], [1, 's20']], None]
    for k in ('s5', 's12', 's13'): del f[k]
    d['start'] = 'truth-raw'; d['context']['program'] = 'truth-raw'
    return d
def upper(A):
    n = len(A); return [[A[i][j] for j in range(i+1, n)] for i in range(n)]
def bsearch_prog(top=32, cap=17):
    """E (reviewer): cursor frame as in D, but the next member is found by binary search with pooled masks 2^h-1,
    h=top..1 (and + compare per level, shr + add only where the low h digits are zero)."""
    start = ('call', 'expand', 'g', ('sub', ('shl', 1, 'n'), 1), 0, 0, 0)
    hs = []; h = top
    while h >= 1: hs.append(h); h //= 2
    nxt = lambda k: 'lv%d' % hs[k+1] if k+1 < len(hs) else 'member'
    defs = {
     'main': (['g'], ('let', 'n', ('len', 'g'), ('case', ('compare', 'n', cap), 'order', [(0, None, start), (1, None, start), (2, None, 0)]))),
     'maxf': MAXF,
     'expand': (['g', 'c', 'i', 'k', 'b'], ('call', 'sib', 'g', 'c', 'i', 'k', ('call', 'maxf', 'k', 'b'))),
     'sib': (['g', 'c', 'i', 'k', 'b'], ('case', ('compare', 'c', 0), 'order', [(1, None, 'b'), (2, None, ('call', 'lv%d' % hs[0], 'g', 'c', 'i', 'k', 'b'))])),
     'member': (['g', 'c', 'i', 'k', 'b'], ('let', 'c1', ('shr', 'c', 1), ('let', 'i1', ('add', 'i', 1),
             ('let', 'imp', ('call', 'expand', 'g', ('and', 'c1', ('get', 'g', 'i')), 'i1', ('add', 'k', 1), 'b'),
                        ('call', 'sib', 'g', 'c1', 'i1', 'k', 'imp')))))}
    for k, h in enumerate(hs):
        defs['lv%d' % h] = (['g', 'c', 'i', 'k', 'b'], ('case', ('compare', ('and', 'c', 2**h-1), 0), 'order', [
            (1, None, ('call', nxt(k), 'g', ('shr', 'c', h), ('add', 'i', h), 'k', 'b')),
            (2, None, ('call', nxt(k), 'g', 'c', 'i', 'k', 'b'))]))
    return build(defs, 'main', 'bsearch-E')
