"""Blind E2 desk model; semantic data model, not the historical decoder.

Authority: EDITION.md §§a,d,e; TUPLE, GET, LENGTH, LITERAL, LOCAL, LET,
CALL, ADD, SUB, LINKED-EXACT. Source locations and boundaries in PREDICTIONS.md.
Input is resolved JSON, not an installed image or native ownership transcript.
"""
from collections import Counter
from dataclasses import dataclass

PROFILES = ('a2-tuple-pair', 'a2-pair')
ARITH = ('add', 'sub')
A2B = ('add', 'sub', 'get', 'length')
LEAF = ('top', 'literal', 'local')
OPS = LEAF + ('call', 'let', 'tuple', 'case') + A2B
NONE = ('option-none',)
TOP = 'entry'
LIMIT = 10000


class Invalid(ValueError):
    pass


class ModelCap(ValueError):
    pass


class Cut(Exception):
    def __init__(self, row):
        self.row = row


def natural(x):
    return type(x) is int and x >= 0


def bits(x):
    return max(1, x.bit_length())


def h(x):
    return bits(x) if natural(x) else 1


def kind(x):
    return 'natural' if natural(x) else 'none' if x == NONE else 'tuple'


def public(v, fuel=None):
    if fuel is None:
        fuel = [LIMIT]
    fuel[0] -= 1
    if fuel[0] < 0:
        raise ModelCap('expanded terminal value')
    if natural(v):
        return v
    if v == NONE:
        return {'none': []}
    return [public(x, fuel) for x in v]


def event_key(d, s, visit, act):
    return (d, s, visit, act)


@dataclass(frozen=True)
class Value:
    content: object
    name: object
    origin: object = None


def children(t):
    op = t[0]
    n = {'local': 2, 'literal': 2, 'call': 3, 'let': 3, 'tuple': 2,
         'add': 3, 'sub': 3, 'get': 3, 'length': 2, 'case': 4}
    if op not in n or len(t) != n[op]:
        raise Invalid('operation or arity')
    if op in ('local', 'literal'):
        return []
    if op == 'tuple':
        return t[1]
    if op == 'call':
        return t[2]
    if op == 'case':
        return [t[3]]
    return t[1:]


def environment(doc):
    """Validate catalogue and used core syntax; derive all written roots and grounds."""
    try:
        p = doc['program']
        defs = p['definitions']
        entry = p['entry']
        source = doc['pool']
        offered = doc['offered']
        adm = doc['admissions']
        grant = doc['grant']
        sel = doc['selection']
        context = doc['context']
    except KeyError as e:
        raise Invalid('missing document member') from e
    if context.get('scope') != 'serial-root' or context.get('export') != 'b' or context.get(
            'schedule') != 'no-external-interruption':
        raise Invalid('admitted schedule/context')
    if doc.get('declarations') != {} or len(offered) != 1 or any(k in doc for k in (
            'admission_mode', 'reading', 'statement', 'builtin_pool', 'rule_mode',
            'guard_mode', 'fixture_key', 'result_maps')):
        raise Invalid('mode, declarations or offers')
    if not isinstance(sel, list) or len(sel) != 3 or not all(
            isinstance(k, str) for k in sel[:2]) or not natural(sel[2]):
        raise Invalid('selection shape')
    if any(k not in ('W', 'C') or not natural(x) for k, x in grant.items()):
        raise Invalid('grant shape')
    if entry not in defs or len(defs[entry]['parameters']) != 1:
        raise Invalid('entry')
    pool, visiting, contents = {}, set(), {}
    def decode(r):
        if r in pool:
            return pool[r]
        if r not in source or r in visiting:
            raise Invalid('dangling or cyclic pool')
        visiting.add(r)
        x = source[r]
        if isinstance(x, list) and len(x) == 2 and x[0] == 'tuple':
            x = tuple(decode(q) for q in x[1])
        elif not natural(x):
            raise Invalid('pool form')
        visiting.remove(r)
        if x in contents:
            raise Invalid('equal catalogue contents')
        contents[x] = r
        pool[r] = x
        return x
    for r in source:
        decode(r)
    if any(r not in pool for r in adm.values()):
        raise Invalid('dangling admitted root')
    literal_roots, unsupported, bad_cases = set(), [], []
    profile = context['descriptors']['profile']
    for d, fun in defs.items():
        pars, root, sites = (fun[k] for k in ('parameters', 'root', 'sites'))
        if len(set(pars)) != len(pars) or set(pars) & set(sites) or '.' in d or any(
                '.' in s for s in list(pars)+list(sites)):
            raise Invalid('name collision')
        seen = set()
        def walk(s, scope):
            if s not in sites or s in seen:
                raise Invalid('tree membership')
            seen.add(s)
            t = sites[s]
            if not isinstance(t, list) or not t or t[0] not in OPS or t[0] == 'top':
                raise Invalid('expression syntax')
            op = t[0]
            if profile not in PROFILES and op in (*A2B,'case'):
                raise Invalid('unknown profile disables non-core syntax')
            ch = children(t)
            if op == 'local' and t[1] not in scope:
                raise Invalid('local binding')
            if op == 'literal':
                if t[1] not in pool:
                    raise Invalid('literal label')
                literal_roots.add(t[1])
            if op == 'call' and (not ch or t[1] not in defs or
                                 len(ch) != len(defs[t[1]]['parameters'])):
                raise Invalid('call target or arity')
            if profile in PROFILES and (op == 'case' or (profile == PROFILES[0] and op in A2B)):
                unsupported.append((d,s,op))
            if op == 'case':
                if not isinstance(t[1], str) or not natural(t[2]):
                    raise Invalid('case shape')
                max_count = {'option': 2, 'truth': 2, 'order': 3}.get(t[1])
                if max_count is None:
                    bad_cases.append(('admission', 'undeclared-choice', d, s, t[1], t[2]))
                elif t[2] >= max_count:
                    bad_cases.append(('admission', 'case-number-out-of-range', d, s,
                                      t[1], t[2], max_count))
            for i, kid in enumerate(ch):
                walk(kid, scope | {d+'.'+s} if op == 'let' and i == 1 else scope)
        walk(root, {d+'.'+x for x in pars})
        if seen != set(sites):
            raise Invalid('unused unrooted sites')
    roots = literal_roots | {adm[x] for x in offered if x in adm}
    live = set()
    def seed(r):
        if r not in live:
            live.add(r)
            if not natural(source[r]):
                for q in source[r][1]:
                    seed(q)
    for r in roots:
        seed(r)
    return defs, entry, pool, live, profile, unsupported, bad_cases


def scope_grounds(doc, observer, defs, entry, profile, unsupported, bad_cases):
    g = []
    if 'W' not in doc['grant'] or 'C' not in doc['grant']:
        g.append(('configuration', 'missing-required-grant'))
    if doc['offered'][0] not in doc['admissions']:
        g.append(('admission', 'unadmitted-handle'))
    if profile not in PROFILES:
        g.append(('configuration', 'unknown-profile', profile))
    for d,s,op in unsupported:
        g.append(('profile','missing-operation-row',d,s,op))
    g.extend(bad_cases)
    if observer == 'linked-exact':
        d,s,n = doc['selection']
        if n == 0:
            g.append(('configuration', 'selection-visit-out-of-range'))
        if d not in defs or (s != TOP and s not in defs[d]['sites']):
            g.append(('configuration', 'unknown-selected-occurrence'))
        elif (s == TOP and d != entry) or (s != TOP and defs[d]['sites'][s][0] == 'let'):
            g.append(('admission', 'structural-selection'))
    return g


class Machine:
    def __init__(self, doc, env, observer):
        self.d = doc
        self.defs, self.entry, self.pool, live, profile, *_ = env
        self.canon = {x:r for r,x in self.pool.items() if natural(x) or r in live}
        if profile == 'a2-pair':
            self.canon.setdefault((), ('builtin','empty-tuple'))
            self.canon[NONE] = ('builtin','none')
        self.w, self.c = (doc['grant'][k] for k in ('W','C'))
        self.observer = observer
        self.number = self.paid = 0
        self.act = 1
        self.visits = Counter()
        self.reached = []
        self.rows = []
        self.used = set()
        self.sample = None

    def reach(self, d, site, act):
        self.visits[d,site] += 1
        if len(self.reached)>=LIMIT:
            raise ModelCap('reaches')
        e = event_key(d, site, self.visits[d,site], act)
        self.reached.append(e)
        return e

    def check_formed_shape(self, content):
        memo={}
        def size(v):
            if natural(v) or v==NONE:
                return 1
            k=id(v)
            if k not in memo:
                n=1
                for x in v:
                    n+=size(x)
                    if n>LIMIT:
                        raise ModelCap('expanded staged form before host content hashing')
                memo[k]=n
            return memo[k]
        size(content)

    def form(self, content):
        self.check_formed_shape(content)
        if content in self.canon:
            return (Value(content, self.canon[content]), True)
        self.number += 1
        name = ('formed', self.number)
        self.canon[content] = name
        return (Value(content, name), False)

    def leaf(self, content):
        return Value(content, self.canon[content])

    def charge(self, e, op, w, c, action, *, check='WorkCheck', operands=(),
               details=None, widths=None):
        phases = ['Quote',check]
        row = {'e':e,'op':op,'pre':(self.w,self.c),
               'q':[w,c if type(c) is int else None],'phases':phases,
               'operands':[(x.name,x.origin) for x in operands],
               'detail': details if details is not None else {},
               'prefix':self.paid}
        axis = None
        if self.w < w:
            axis = 'work'
            lo,hi = widths if widths is not None else (c,c)
            row['deficits'] = (w-self.w, (max(0,lo-self.c),max(0,hi-self.c)))
            if lo == hi:
                row['q'][1] = lo
            if widths is not None:
                row['width_enclosure'] = (lo,hi)
        else:
            if callable(c):
                phases.extend(['WorkHold','SizePass'])
                c = c()
                row['q'][1] = c
            if self.c < c:
                axis = 'construction'
                row['deficits'] = (0,(c-self.c,c-self.c))
                if widths is not None:
                    phases.extend(['ConstructionCheck','Release'])
        if axis is not None:
            row.update(axis=axis, debit=(0,0), post=(self.w,self.c))
            self.rows.append(row)
            raise Cut(row)
        phases.append('FullHold')
        v, disclosure = action(row)
        phases.extend(['Stage','Commit'])
        self.w,self.c = self.w-w,self.c-c
        self.paid += 1
        row.update(result=v.name, debit=(w,c), post=(self.w,self.c), **disclosure)
        if op=='tuple' and kind(v.content)=='tuple':
            row['slots']=tuple(self.canon[x] for x in v.content)
        if op in ('length','add','sub') and natural(v.content):
            row['computed_natural']=v.content
        self.rows.append(row)
        if tuple(self.d['selection']) == e[:3]:
            self.sample = ((w,c),(self.w,self.c))
        return Value(v.content, v.name, e)

    def run_site(self,d,s,env,act,depth=0):
        if depth >= 192:
            raise ModelCap('model evaluation stack')
        t = self.defs[d]['sites'][s]
        op = t[0]
        e = self.reach(d,s,act)
        get = lambda child: self.run_site(d,child,env,act,depth+1)
        if op in ('local','literal'):
            v = env[t[1]] if op=='local' else Value(self.pool[t[1]],t[1])
            return self.charge(e,op,1,0,lambda row:(v,{}),details={'source':t[1]})
        if op == 'let':
            first = get(t[1])
            return self.run_site(d,t[2],{**env,d+'.'+s:first},act,depth+1)
        vs = tuple(get(k) for k in children(t))
        x = tuple(v.content for v in vs)
        def reserve(content):
            v, hit = self.form(content)
            return v, {'interned':hit}
        if op == 'call':
            refs = [v.origin for v in vs]
            if None in refs or len(set(refs))!=len(refs) or self.used.intersection(refs):
                raise Invalid('call prepayment origin')
            self.used.update(refs)
            paid = self.charge(e,op,1,0,lambda row:(Value(None,None),{}),
                               operands=vs,details={'assigned':refs,'target':t[1]})
            target = self.defs[t[1]]
            binder = {t[1]+'.'+k:v for k,v in zip(target['parameters'],vs,strict=True)}
            self.rows[-1]['bound_positions']=tuple(v.name for v in binder.values())
            self.act += 1
            result = self.run_site(t[1],target['root'],binder,self.act,depth+1)
            return Value(result.content,result.name,paid.origin)
        if op == 'tuple':
            terms = tuple(h(k) for k in x)
            return self.charge(e,op,sum(terms)+len(x)+1,len(x)+1,
                               lambda row:reserve(x),check='PairCheck',operands=vs,
                               details={'contributions':terms,'arity':len(x),
                                        'slots':tuple(v.name for v in vs)})
        if op == 'get':
            def pick(row):
                if not isinstance(x[0],tuple) or x[0]==NONE or not natural(x[1]):
                    return self.leaf(NONE), {'route':'wrong-kind','accesses':()}
                row['phases'].append('PositionCheck')
                j,i = len(x[0]),x[1]
                accesses = () if j==0 or bits(i)>bits(j) else ('position-payload',)
                if i>=j:
                    return self.leaf(NONE), {'route':'outside','accesses':accesses}
                return self.leaf(x[0][i]), {'route':'inside','accesses':(*accesses,('slot',i))}
            return self.charge(e,op,sum(map(h,x))+1,0,pick,operands=vs,
                               details={'headers':tuple((kind(v),h(v)) for v in x)})
        if op == 'length':
            a=x[0]
            if isinstance(a,tuple) and a!=NONE:
                j=len(a)
                return self.charge(e,op,1+bits(j),bits(j),lambda row:reserve(j),
                                   check='PairCheck',operands=vs,details={'arity':j})
            return self.charge(e,op,h(a)+1,0,lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),
                               operands=vs,details={'headers':((kind(a),h(a)),)})
        if op in ARITH:
            if not all(map(natural,x)):
                return self.charge(e,op,sum(map(h,x))+1,0,
                                   lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),
                                   operands=vs,details={'headers':tuple((kind(v),h(v)) for v in x)})
            a,b = map(bits,x)
            m,p = max(a,b),bits(2*(a+b+2))
            if op=='add':
                r=m+1
                en=(r,r) if a==b and a>=2 else (m,r)
                val=lambda:x[0]+x[1]
            else:
                r=a
                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)
                val=lambda:max(0,x[0]-x[1])
            return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),
                               lambda row:reserve(val()),operands=vs,widths=en,
                               details={'headers':(('natural',a),('natural',b))})
        raise Invalid('no runtime row')

    def run(self):
        offer = self.d['admissions'][self.d['offered'][0]]
        fun = self.defs[self.entry]
        try:
            e=self.reach(self.entry,TOP,1)
            bound=self.charge(e,'top',1,0,lambda row:(Value(self.pool[offer],offer),{}))
            returned=self.run_site(self.entry,fun['root'],{self.entry+'.'+fun['parameters'][0]:bound},1)
            obs = {'result':public(returned.content)}
            first=None
        except Cut as e:
            obs = {'stop':e.row['axis']}
            first=e.row['e']
        if self.observer=='linked-exact':
            obs['sample']=self.sample if self.sample is not None else ((0,0),(self.w,self.c))
        return {'class':'run','public':obs,'paid':self.paid,'available':(self.w,self.c),
                'first_stop':first,'formed':self.number,'events':self.rows,'reaches':self.reached}


def evaluate(doc, observer='ordinary', model=Machine):
    """Observe a resolved core start. Host plumbing and raw byte fidelity are out."""
    try:
        env=environment(doc)
        grounds=scope_grounds(doc,observer,env[0],env[1],env[4],env[5],env[6])
        if grounds:
            if len(grounds)==1:
                return {'class':'pre-entry','grounds':grounds}
            return {'class':'multiple-grounds','count':len(grounds),'grounds':grounds}
        return model(doc,env,observer).run()
    except ModelCap as e:
        return {'class':'CAPPED','cause':str(e)}
    except RecursionError:
        return {'class':'CAPPED','cause':'Python recursion bound'}
    except (Invalid,KeyError,IndexError,TypeError,AttributeError) as e:
        return {'class':'document-error','cause':str(e)}
