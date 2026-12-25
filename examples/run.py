"""Run the programs of the shelf and compare answer and price with answers.json. See README.md."""
import argparse
import contextlib
from fractions import Fraction
import hashlib
import json
from math import lcm
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parent
CAT_SHA = '4d9bd8b5c989e1a6cb1122168fc52d864d5918564395dfd94ba0e19ff39fa990'
MAX_INPUT = 8_000_000
MAX_STDOUT = 64 * 1024 * 1024
MAX_STDERR = 1 * 1024 * 1024
TIME = 30
MAX_GRANT = 1_000_000_000


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def raw(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def load(b):
    def unique(pairs):
        d = {}
        for k, v in pairs:
            require(k not in d, 'duplicate JSON key')
            d[k] = v
        return d
    require(len(b) <= MAX_INPUT, 'input too large')
    return json.loads(b, object_pairs_hook=unique,
                      parse_constant=lambda x: require(False, 'nonfinite number'))


def bounded_read(p, limit):
    with p.open('rb') as f:
        b=f.read(limit+1)
    require(len(b)<=limit,'file exceeds size limit: '+p.name)
    return b


def read(p, expected=None):
    b = bounded_read(p,MAX_INPUT)
    if expected is not None:
        require(sha(b) == expected, 'changed shelf file: ' + p.name)
    return load(b), sha(b)


def obj(x, keys):
    require(type(x) is dict and set(x) == set(keys.split()), 'expected keys: ' + keys)
    return x


def nat(x):
    require(type(x) is int and 0 <= x and x.bit_length() <= 4096, 'expected bounded natural')
    return x


def integer(x):
    require(type(x) is int and abs(x).bit_length() <= 4096, 'expected bounded integer')
    return x


def vec(x, f=nat):
    require(type(x) is list, 'expected array')
    return tuple(f(a) for a in x)


def mat(x, f=nat):
    return vec(x, lambda r: vec(r, f))


def tag(choice, number, payload=()):
    return ('case', choice, number, payload)


def signed(x):
    return tag('zrow', 0, integer(x)) if integer(x) >= 0 else tag('zrow', 1, -x-1)


def pair_sign(x):
    integer(x)
    return max(0, x), max(0, -x)


def nest(x):
    if type(x) is int:
        return nat(x)
    if type(x) is dict:
        obj(x, 'case number payload')
        require(type(x['case']) is str, 'expected case name')
        return tag(x['case'], nat(x['number']), nest(x['payload']))
    return vec(x, nest)


def linked(xs):
    tail = ()
    for x in reversed(xs):
        tail = x, tail
    return tail


def proof(p):
    if type(p) is dict and set(p) == {'leaf'}:
        require(p['leaf'] is True, 'prime leaf must be true')
        return tag('pcert', 0)
    obj(p, 'g factors')
    def row(r):
        obj(r, 'q k t proof')
        return nat(r['q']), nat(r['k']), nat(r['t']), proof(r['proof'])
    return tag('pcert', 1, (nat(p['g']), vec(p['factors'], row)))


def adapt(kind, data):
    # For the six checkers, question/evidence are separate: the claimed result
    # is checked against the actual expanded result, not a formed reference.
    if kind == 'value':
        return nest(data), None
    if kind == 'table':
        # A position becomes its digits in base 4, highest first, as a chain of cases: way.0 ends it, way.1 to way.4 name a branch.
        require(type(data) is list and len(data) == 3, 'expected [places, changes, reads]')
        n, changes, reads = nat(data[0]), mat(data[1]), vec(data[2])
        require(n >= 1 and all(len(c) == 2 and c[0] < n for c in changes) and all(q < n for q in reads), 'a position must be below the number of places')
        levels = 0
        while 4 ** levels < n: levels += 1
        def way(i):
            w = tag('way', 0)
            for _ in range(levels): i, digit = divmod(i, 4); w = tag('way', digit + 1, w)
            return w
        def chain(rows):
            rest = tag('list', 0)
            for r in reversed(rows): rest = tag('list', 1, (*r, rest))
            return rest
        return (levels, chain([(way(i), v) for i, v in changes]), chain([(way(q),) for q in reads])), None
    obj(data, 'question evidence')
    q, e = data['question'], data['evidence']
    if kind == 'prime':
        obj(q, 'n claim'); obj(e, 'proof')
        n = nat(q['n']); require(n >= 2 and q['claim'] == 'prime', 'only prime claims here')
        return (n, tag('claim', 0, proof(e['proof']))), 'prime.0(⟨⟩)'
    if kind == 'shortest':
        obj(q, 'n s t edges claim distance'); obj(e, 'S T P path')
        n, s, t = (nat(q[k]) for k in ('n', 's', 't'))
        require(1 <= s <= n and 1 <= t <= n and q['claim'] == 'distance', 'distance claim/domain')
        edges = mat(q['edges'], integer)
        require(all(len(r) == 3 and 1 <= r[0] <= n and 1 <= r[1] <= n for r in edges), 'edge shape')
        a, b = pair_sign(q['distance'])
        c = (0, vec(e['S']), vec(e['T']), vec(e['P'], pair_sign), vec(e['path']))
        return (n, s, t, tuple((u,v,pair_sign(w)) for u,v,w in edges), c), f'shortest.0(⟨{a},{b}⟩)'
    if kind == 'pell':
        obj(q, 'd claim x y'); obj(e, 'a0 period')
        from math import isqrt
        d, x, y = (nat(q[k]) for k in ('d', 'x', 'y'))
        require(q['claim']=='plus' and d>=2 and isqrt(d)**2!=d and x>0 and y>0, 'positive Pell domain')
        return (d,x,y,0,nat(e['a0']),mat(e['period'])), 'pell.0(⟨⟩)'
    if kind == 'planarity':
        obj(q, 'n edges claim'); obj(e, 'rotations darts faces forest')
        n=nat(q['n']); edges=mat(q['edges'])
        require(q['claim']=='planar' and all(len(r)==2 and all(v<n for v in r) for r in edges), 'planar shape')
        c=tuple(nest(e[k]) for k in ('rotations','darts','faces','forest'))
        return (n,edges,0,c), 'planar.0(⟨⟩)'
    if kind == 'polynomial':
        obj(q, 'coefficients claim')
        f=vec(q['coefficients'], integer)
        require(len(f)>=2 and f[-1]==1, 'monic nonconstant polynomial required')
        if q['claim']=='eisenstein':
            obj(e, 'prime shift')
            c=nat(e['prime']),nat(e['shift']); j=1
        elif q['claim']=='mod':
            obj(e, 'rows')
            def rr(r):
                obj(r, 'prime factors')
                return nat(r['prime']),linked(vec(r['factors'],lambda a:linked(vec(a))))
            c=linked(vec(e['rows'],rr)); j=2
        elif q['claim']=='product':
            obj(e, 'factors')
            c=mat(e['factors'],integer); j=0
            require(len(c)==2, 'two factors')
            c=tuple(linked(tuple(map(signed,a))) for a in c)
        else:
            raise ValueError('unsupported polynomial certificate')
        return (linked(tuple(map(signed,f))),tag('claim',j,c)),f'answer.{j}(⟨⟩)'
    if kind == 'code':
        obj(q, 'n G d claim'); obj(e, 'witness lower')
        n,d=nat(q['n']),nat(q['d']); G=mat(q['G'])
        require(q['claim']=='plain' and d>0 and all(len(r)==n and all(b in (0,1) for b in r) for r in G), 'plain binary code required')
        return (n,G,d,0,nest(e['witness']),nest(e['lower'])), 'code.0(⟨⟩)'
    if kind == 'bits':
        # '110=1' is x + y = 1 for three unknowns: digit i, from the left, becomes digit i of a number, from its low end.
        obj(q, 'unknowns equations claim'); obj(e, 'digits')
        n, rows, digits = nat(q['unknowns']), q['equations'], e['digits']
        require(type(rows) is list and all(type(r) is str and re.fullmatch('[01]{%d}=[01]' % n, r) for r in rows), 'an equation has one digit for each unknown, = and a digit')
        require(q['claim'] in ('solution', 'no solution'), 'claim: solution or no solution')
        j = int(q['claim'] == 'no solution')
        require(type(digits) is str and re.fullmatch('[01]{%d}' % (len(rows) if j else n), digits), 'one digit for each '+('equation' if j else 'unknown'))
        number = lambda s: int('0'+s[::-1], 2)
        return (n, tuple(number(r.replace('=', '')) for r in rows), j, number(digits)), f'linear.{j}(⟨⟩)'
    if kind == 'inequalities':
        # A row is [numbers, sign, right side]. Each is made whole by a number above 0, and >= and > are turned round; the multipliers follow, so that the sum stays the same.
        def number(x):
            require(type(x) is int or type(x) is str and re.fullmatch(r'-?[0-9]{1,1200}([/.][0-9]{1,1200})?', x) and not re.search(r'/0+$', x), 'write a number as 3, "-3/2" or "0.35"')
            return Fraction(x)
        def whole(xs):
            d = lcm(*(x.denominator for x in xs))
            return [int(x * d) for x in xs], d
        zs = lambda xs: tuple(tag('signed', int(x < 0), abs(integer(x))) for x in xs)
        claim, least = q.get('claim'), q.get('claim') == 'smallest'
        best = claim in ('largest', 'smallest')
        obj(q, 'unknowns rows claim' + ' of value' * best); obj(e, 'point' * (claim != 'no solution') + ' multipliers' * (claim != 'solution'))
        require(claim in ('solution', 'no solution') or best, 'claim: solution, no solution, largest or smallest')
        n, A, R, scale = nat(q['unknowns']), [], [], []
        require(type(q['rows']) is list, 'rows: a list')
        for r in q['rows']:
            require(type(r) is list and len(r) == 3 and type(r[0]) is list and len(r[0]) == n and r[1] in ('<=', '<', '=', '>=', '>'), 'a row is [one number for each unknown, "<=", "<", "=", ">=" or ">", right side]')
            row, d = whole([number(x) for x in [*r[0], r[2]]])
            turn = -1 if '>' in r[1] else 1
            A.append(zs([turn * x for x in row])); R.append(tag('relation', {'<=': 0, '>=': 0, '<': 1, '>': 1, '=': 2}[r[1]])); scale.append(Fraction(turn, d))
        if claim != 'no solution':
            require(type(e['point']) is list and len(e['point']) == n, 'point: one number for each unknown')
            w, d = whole([number(x) for x in e['point']]); point = zs(w), nat(d)
        if claim != 'solution':
            require(type(e['multipliers']) is list and len(e['multipliers']) == len(A), 'multipliers: one number for each row')
            y = [number(x) * s for x, s in zip(e['multipliers'], scale)]
        if claim == 'solution': c = tag('evidence', 0, point)
        elif not best: c = tag('evidence', 1, zs(whole(y)[0]))
        else:
            require(type(q['of']) is list and len(q['of']) == n, 'of: one number for each unknown')
            turn = -1 if least else 1
            g, d = whole([turn * number(x) for x in [*q['of'], q['value']]])
            y, _ = whole([*(turn * x for x in y), Fraction(1, d)])
            c = tag('evidence', 2, (zs(g), nat(y.pop()), zs(y), *point))
        return (n, tuple(A), tuple(R), c), f"system.{0 if claim == 'solution' else 2 if best else 1}(⟨⟩)"
    if kind == 'refutation':
        # [1, -3] is "x1 or not x3": two numbers whose binary digits say which variables stand in it, plain and with a not.
        obj(q, 'clauses'); obj(e, 'steps')
        def clause(c):
            require(all(v and abs(v) <= 4096 for v in vec(c, integer)), 'a variable has a number from 1 to 4096, with a minus sign for its negation')
            return tuple(sum({1 << (s*v-1) for v in c if s*v > 0}) for s in (1, -1))
        def step(r):
            require(type(r) is list and len(r) == 2, 'a step is [clause, [numbers of earlier clauses]]')
            return clause(r[0]) + vec(r[1])
        F = vec(q['clauses'], clause)
        return (len(F), F + vec(e['steps'], step)), 1
    if kind == 'squares':
        # A coefficient c becomes the two numbers max(0, c) and max(0, -c), a weight too. The program checks the two sizes h and s itself.
        obj(q, 'polynomial'); obj(e, 'squares')
        def poly(p):
            require(type(p) is list and all(type(t) is list and len(t) == 2 for t in p), 'a polynomial is a list of terms [coefficient, [exponents]]')
            return tuple((*pair_sign(c), vec(x)) for c, x in p)
        require(type(e['squares']) is list and all(type(r) is list and len(r) == 2 for r in e['squares']), 'a square is [weight, polynomial]')
        P, W = poly(q['polynomial']), tuple((*pair_sign(w), poly(p)) for w, p in e['squares'])
        top = lambda p: max((n for t in p for n in t[2]), default=0)
        size = lambda p: sum(a+b for a, b, _ in p)
        h = max(top(P)+1 >> 1, *(top(p) for _, _, p in W), 0) + 1
        return (h, (size(P) + sum((a+b)*size(p)**2 for a, b, p in W)).bit_length(), P, W), 1
    raise ValueError('unknown example kind')


# The proved caps: how much work and construction a question can cost at most, and what is always enough for an answer.
# run_test.py compares them with the numbers that Lean's kernel works out, and with the paid prices of the shelf.

def bits(n):return n.bit_length() or 1

def total(*rows):return sum(n*w for n,w,_ in rows),sum(n*c for n,_,c in rows)


def cap_walk(v):
    n,_,_,edges,(_,S,T,P,path)=v
    if n<1 or any(len(x)!=n for x in (S,T,P)):return None
    M=max(n,*S,*T,*path,*(a for p in P for a in p),*(a for e in edges for a in e[2]),0)
    B=bits(max(6,len(edges),(len(path)+3)*M));q=bits(4*B+4);k=9*len(edges)+3*n+2*len(path)+10
    return k*(25*B+18*q+55),k*(2*B+6)


def cap_code(v):
    n,G,d,_,witness,lower=v;m=len(G);rows=lambda x,count,size:type(x) is tuple and len(x)==count and all(type(r) is tuple and len(r)==size and all(b in (0,1) for b in r) for r in x)
    if m>64 or type(witness) is not tuple or len(witness)!=2 or not (rows(witness[:1],1,m) and rows(witness[1:],1,n) and rows(lower,2**m,n)):return None
    B=bits(max(6,n,m,2**m,d));q=bits(4*B+4);k=(n+2)*(2**m+2*m+4)
    return k*(25*B+20*q+62),k*(2*B+7)


def cap_pell(v):
    d,x,y,mode,a0,rows=v
    if any(len(r)!=3 for r in rows):return None
    q=lambda w:bits(4*w+4)
    B=bits(max(4,d,a0,len(rows),*(a for r in rows for a in r)));X=max(2*B+2,bits(max(x,y,mode)));s=B+1
    parts=[(1,1,0),(1,2*s*X+10*s+105*X+100*q(X)+195,2*s+6*X+42)];M=1
    for a in [a0,*(r[2] for r in rows[:-1])][:len(rows)]:
        M*=a+1;w=max(2*B+2,bits(M));parts.append((1,7*B*w+35*B+167*w+172*q(w)+227,7*B+18*w+50))
    Z=bits(M);w=max(X,2*Z+2)
    return total(*parts,(1,4*Z*w+20*Z+64*w+72*q(w)+79,4*Z+7*w+19))


def cap_refutation(v):
    m,rows=v;s=len(rows)-m;r=sum(len(c)-2 for c in rows[m:])
    B=max(2,bits(len(rows)),*(bits(a) for c in rows for a in c),*(bits(len(c)) for c in rows));p=bits(4*B+4)
    return total((m+1,25*B+20*p+38,3*B+6),(r+s+1,54*B+48*p+68,8*B+8),(s+1,17*B+12*p+40,2*B+4),(1,9*B+4*p+29,B+2))


def cap_squares(v):
    h,s,P,squares=v;t=2*h-1;Q=[u for r in squares for u in r[2]];size=lambda p:sum(a+b for a,b,_ in p);q=lambda w:bits(4*w+4)
    n=max((len(u[2]) for u in (*P,*Q)),default=0);E=s*(t**n-1);S=E//2;k=len(squares)
    K=max(size(P)+sum((a+b)*size(p)**2 for a,b,p in squares),*(size(p)**2 for _,_,p in squares),*(a+b for a,b,_ in squares),0)
    N=bits(max(4,2*h,s,E,t**n-1,n,K,len(P),k,*(len(p) for _,_,p in squares)));a,e=N+S,N+E
    def term(R):w,U=N+R,2**bits(R)-1;return N*N+44*N+32*q(N)+77+2*(3*N+2*bits(R)+2*U+4*bits(2*(N+U+2)))+10*w+8*q(w),6*N+4*w+6
    return total((sum(len(u[2]) for u in (*P,*Q)),N*N+29*N+24*q(N)+31,3*N+4),(len(P),*term(E)),(len(Q),*term(S)),
                 (k,2*N*N+66*N+40*q(N)+112+3*a*a+33*a+24*q(a)+2*N*e+30*e+32*q(e),6*N+9*e+12),(1,7*e+4*q(e)+47*N+32*q(N)+104,6*N+16))


CAPS={'09-shortest-walk':(cap_walk,'LoomE3.WalkAllowance.enough','E3-shelf','S, T and P need one entry for each point'),
      '10-pell-least-solution/edition-4':(cap_pell,'LoomE4.PellCap.capped','E4-shelf','each row of the period needs three numbers'),
      '13-code-distance':(cap_code,'LoomE3.CodeAllowance.enough','E3-shelf','every row needs its full length and only 0 and 1, and lower one row for each word'),
      '23-refutation':(cap_refutation,'LoomE4.RefuteCap.capped','E4-shelf',''),
      '25-never-negative':(cap_squares,'LoomE4.SquaresCap.capped','E4-shelf','')}
# Something is proved about how much is enough for these too, but not worked out here.
ELSEWHERE={'16-proth-prime':'E4-shelf','17-binary-equations':'E4-shelf','21-colours':'E4-shelf','14-changing-table':'E3-shelf',
           **{n:'E3-shelf' for n in ('01-add-and-budget','02-larger-number','03-recursive-sum','04-tuple-sum','05-first-rule','06-check-a-double','07-exact-difference')}}


def cap(name,value):return CAPS[name][0](value) if name in CAPS else None


def cap_line(name,kind,x,shown):
    said=name+' '+shown+' | '
    if name not in CAPS:
        return said+'no cap is worked out here'+('; what is proved about its price: reference/lean/'+ELSEWHERE[name]+'/README.md' if name in ELSEWHERE else ': none is proved for this program')
    _,theorem,folder,form=CAPS[name];c=cap(name,adapt(kind,x['data'])[0])
    if c is None:return said+'no cap is proved for this question: '+form
    W,C=x['grant']['W'],x['grant']['C'];enough=W>=c[0] and C>=c[1]
    if max(c)>MAX_GRANT:tail='more than run.py allows'
    else:tail='the file allows '+('that much' if enough else 'less, {} and {}'.format(W,C))
    return said+'at most {} work and {} construction, and that much is always enough for an answer | {} | proved: {} in reference/lean/{}'.format(*(str(n) if n.bit_length()<=4000 else '2^'+str(n.bit_length()) for n in c),tail,theorem,folder)      # Python writes no number of more than 4300 digits


def make_start(t, kind, x, profile='a3b-pair'):
    obj(x, 'data grant'); g=obj(x['grant'],'W C')
    require(all(nat(v)<=MAX_GRANT for v in g.values()),'grant exceeds shelf limit')
    value, claim=adapt(kind,x['data'])
    pool=t['pool'].copy()
    counts=dict(t['declarations'])
    counts.update(option=2,order=3,truth=2)
    def decode(k):
        v=pool[k]
        if type(v) is int:return v
        if v[0]=='tuple':return tuple(map(decode,v[1]))
        return tag(v[1],v[3],decode(v[4]))
    by={decode(k):k for k in pool}
    require(len(by)==len(pool),'duplicate catalogue contents')
    def install(v):
        if v in by:return by[v]
        if type(v) is int:node=nat(v)
        elif len(v)==4 and v[0]=='case':
            _,choice,j,payload=v
            require(choice in counts and 0<=j<counts[choice],'input case not declared')
            node=['case',choice,counts[choice],j,install(payload)]
        else:node=['tuple',[install(a) for a in v]]
        k='shelf_input_'+str(len(pool));require(k not in pool,'pool name collision')
        pool[k]=node;by[v]=k;return k
    root=install(value)
    # Bind actual program/data/grants rather than using a guessed display label.
    identity=sha(raw([t,kind,x]))
    entry=t['program']['entry']
    doc={'batch':'shelf','start':identity,
         'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build',
                    'descriptors':{'canonical':'K0','hash':'H0','profile':profile},
                    'export':'b','program':identity,'schedule':'no-external-interruption','scope':'serial-root'},
         'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':g,
         'declarations':t['declarations'],'program':t['program'],
         'selection':[entry,'entry',1],'builtin_pool':t['builtin_pool']}
    b=raw(doc)
    require(len(b)<=MAX_INPUT,'resolved start exceeds tool limit')
    return doc,b,claim


@contextlib.contextmanager
def lock(path):
    # One native process at a time for users of this lock. No global lock claim.
    with open(path,'a+b') as f:
        if os.name=='nt':
            import msvcrt
            if not f.seek(0,2):f.write(b'0');f.flush()
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_LOCK,1)
            try:yield
            finally:
                f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX)
            try:yield
            finally:fcntl.flock(f,fcntl.LOCK_UN)


def linux_limit():
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))


def acquire(image,digest,lockpath,doc,b):
    # Recheck while holding the slot; run a private exact byte snapshot.
    # This binds bytes, not the provenance or correctness of a supplied image.
    with lock(lockpath),tempfile.TemporaryDirectory(prefix='loom-shelf-') as tmp:
        data=bounded_read(image,64*1024*1024)
        require(sha(data)==digest,'evaluator image mismatch')
        copy=Path(tmp)/('evaluator.exe' if os.name=='nt' else 'evaluator')
        copy.write_bytes(data);copy.chmod(0o700)
        require(sha(copy.read_bytes())==digest,'private image mismatch')
        command=[str(copy),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))]
        with tempfile.TemporaryFile() as inp:
            inp.write(b);inp.seek(0)
            options={'preexec_fn':linux_limit} if sys.platform.startswith('linux') else {}
            start=time.monotonic()
            p=subprocess.Popen(command,stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**options)
            out=bytearray();err=bytearray();caps=[]
            def drain(f,d,cap,which):
                try:
                    with f:
                        while True:
                            block=f.read(65536)
                            if not block:return
                            remaining=cap-len(d)
                            d.extend(block[:remaining])
                            if len(block)>remaining:
                                caps.append(which+'-cap');p.kill();return
                except (OSError,ValueError) as exc:
                    caps.append(which+'-read-error')
                    try:p.kill()
                    except OSError:pass
            threads=[threading.Thread(target=drain,args=(p.stdout,out,MAX_STDOUT,'stdout')),
                     threading.Thread(target=drain,args=(p.stderr,err,MAX_STDERR,'stderr'))]
            for t in threads:t.start()
            try:p.wait(timeout=TIME)
            except subprocess.TimeoutExpired:
                caps.append('timeout');p.kill();p.wait()
            for t in threads:t.join()
            return bytes(out),bytes(err),p.returncode,caps,time.monotonic()-start


def observe(out,doc):
    require(out.endswith(b'\n'),'incomplete record')
    # Deliberately ignore value reference names, publication reference shape,
    # projections' private access names and any old formation ordinal.
    paid=[0,0]; prefix=0; final=None; stopped=False; grant=[doc['grant']['W'],doc['grant']['C']]
    ctx=None; first=True
    for line in out.splitlines():
        r=load(line)
        require(type(r) is dict and (r.get('batch'),r.get('start'),r.get('observer'))==(doc['batch'],doc['start'],'ordinary'),'record identity')
        require(final is None,'extra line after projection')
        k=r['kind']
        if k=='public-projection':
            final=r['projection'];continue
        require(k in ('private-event','private-structure'),'non-run record')
        c=r['start_context']
        if ctx is None:
            ctx=c
            require(c['program']==doc['context']['program'] and c['grant']==doc['grant'] and c['entry']==doc['program']['entry'] and c['descriptors']==doc['context']['descriptors'] and c['offered']==doc['offered'] and c['selection']==doc['selection'],'start context')
        require(c==ctx,'changed start context')
        left=[grant[i]-paid[i] for i in (0,1)]
        if k=='private-structure':
            require(r['available']==left and r['committed_prefix']==prefix,'structural balance')
            continue                        # such a line may still follow a stop, without a payment
        require(not stopped,'priced line after allowance stop')
        if first:require(r['event']=='entry','no entry');first=False
        d=r['event_debit']; require(type(d)is list and len(d)==2 and all(type(v)is int and v>=0 for v in d),'event debit')
        require(r['initial']==grant and r['balances_before']==left and r['committed_prefix_before']==prefix,'event before')
        terminal=r['terminal'];require(type(terminal)is dict and set(terminal) in ({'commit'},{'stop'},{'commit','stop'}),'event terminal')
        commits=[f for f in r['fragments'] if f['phase']=='Commit']
        if 'commit' in terminal:
            prefix+=1
            require(d[0]>0 and r['requested']==d and len(commits)==1 and commits[0]['debit']==d and terminal['commit']['commit_ordinal']==prefix,'commit accounting')
        else:require(d==[0,0] and not commits,'uncommitted debit')
        stopped='stop' in terminal
        paid=[paid[i]+d[i] for i in (0,1)]
        left=[grant[i]-paid[i] for i in (0,1)]
        require(min(left)>=0 and r['settled']==left and r['committed_pair']==paid and r['committed_prefix_after']==prefix,'event after')
    require(type(final)is dict and not first,'missing terminal')
    require(final.get('later_readable_state')=={} and final.get('public_actions')==[],'unexpected effect')
    end={k:final[k] for k in ('result','stop','failure') if k in final}
    require(len(end)==1 and set(final)==set(end)|{'later_readable_state','public_actions'},'terminal shape')
    require(stopped==('stop' in end),'stop mismatch')
    if stopped:require(type(end['stop'])is dict and end['stop'].get('axis') in ('work','construction'),'not an allowance stop')
    return end,paid,prefix


def meaning(end,claim):
    if 'result' not in end:return 'UNKNOWN' if claim else 'NO_RETURN'
    if claim is None:return 'RETURNED'
    if raw(end['result'])==raw(claim):return 'SHOWN'
    if claim==1:return 'NOT_SHOWN'          # 23 and 25 say with other numbers, or ⟨k⟩, what is wrong
    # Program 12 rejects with 0, and 13 answers option.0 to a table of the wrong shape.
    if end['result'] in ('truth.0(⟨⟩)','option.0(⟨⟩)',0):return 'NOT_SHOWN'
    return 'UNKNOWN'


def run_one(row,arg,records,answer=None,custom=None):
    name=row['name'];folder=ROOT/name
    t,_=read(folder/'program.json',row['program_sha256'])
    x,xx=read(custom if custom else folder/answer['input'],None if custom else answer['sha256'])
    doc,b,claim=make_start(t,row['kind'],x,row.get('profile','a3b-pair'))
    out,err,rc,caps,seconds=acquire(arg.evaluator,arg.sha256,arg.lock,doc,b)
    summary={'example':name,'input':custom.name if custom else Path(answer['input']).name,
             'input_sha256':xx,'start_sha256':sha(b),'image_sha256':arg.sha256,
             'exit':rc,'caps':caps,'stdout_sha256':sha(out),'stdout_bytes':len(out),
             'stderr_sha256':sha(err),'stderr_bytes':len(err),'child_seconds':round(seconds,6)}
    if records:
        label=name.replace('/','-')+'-'+('practice' if custom else Path(answer['input']).stem)
        for suffix,blob in (('.start.json',b),('.stdout.jsonl',out),('.stderr',err)):
            with (records/(label+suffix)).open('xb') as f:f.write(blob)
    if rc or caps or err:
        summary.update(status='UNKNOWN',claim=claim,meaning='NO_COMPLETE_RUN')
        if err:summary['diagnostic']=err[:300].decode('utf-8','replace')
        return summary,False
    try:end,paid,prefix=observe(out,doc)
    except (ValueError,KeyError,TypeError,IndexError) as exc:
        summary.update(status='UNKNOWN',claim=claim,meaning='UNRECOGNIZED_RECORD',diagnostic=str(exc))
        return summary,False
    summary.update(ending=end,paid=paid,paid_events=prefix,claim=claim,meaning=meaning(end,claim))
    if custom:
        summary['status']='PRACTICE_NOT_COMPARED'
        return summary,True
    ok=raw(end)==raw(answer['ending']) and paid==answer['paid']
    summary['status']='MATCH' if ok else 'MISMATCH'
    return summary,ok


def line(r):
    # One readable line per input, in the words of docs/start.
    e=r.get('ending')
    if e is None:said='No answer: '+(', '.join(r['caps']) or r.get('diagnostic','no complete run'))
    elif 'result' in e:said='Result: '+str(e['result'])
    elif 'stop' in e:said='Stopped: '+str(e['stop'].get('axis','cut off'))+' ran out'
    else:said='No rule fits: '+raw(e['failure']['payload']).decode()
    price='{} work and {} construction'.format(*r['paid']) if 'paid' in r else ''
    verdict={'SHOWN':'shown','NOT_SHOWN':'not shown'}.get(r['meaning'],'nothing shown') if r['claim'] else ''
    status={'PRACTICE_NOT_COMPARED':'','UNKNOWN':'NOT COMPARED'}.get(r['status'],r['status'])
    return ' | '.join(x for x in (r['example']+' '+r['input'],said,price,verdict,status) if x)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('example',help='all or a shelf directory name')
    p.add_argument('--evaluator',type=Path,default=ROOT.parent.parent/'loom-linux'/'evaluator',help='default: ../loom-linux/evaluator, beside the clone')
    p.add_argument('--prepare',action='store_true',help='run nothing; with --records, only write the start documents')
    p.add_argument('--cap',action='store_true',help='run nothing; print how much the question can cost at most and which theorem says so, if one does')
    p.add_argument('--sha256',help='refuse an evaluator with any other SHA-256')
    p.add_argument('--lock',type=Path,default=Path(tempfile.gettempdir())/'loom-examples.lock')
    p.add_argument('--input',type=Path,help='one edited input; no frozen comparison')
    p.add_argument('--records',type=Path,help='a new folder for the start documents and records')
    p.add_argument('--json',action='store_true',help='print everything that was measured')
    a=p.parse_args()
    try:
        require(a.sha256 is None or re.fullmatch('[0-9a-f]{64}',a.sha256) is not None,'invalid SHA-256')
        rows,_=read(ROOT/'catalogue.json',CAT_SHA)
        chosen=[r for r in rows if a.example=='all' or r['name']==a.example]
        require(chosen,'unknown example')
        require(not a.input or len(chosen)==1,'practice requires one example')
        if a.cap:
            for row in chosen:
                folder=ROOT/row['name'];t,_=read(folder/'program.json',row['program_sha256']);ans,_=read(folder/'answers.json',row['answers_sha256'])
                for answer in ([None] if a.input else ans):
                    inp=a.input if a.input else folder/answer['input'];x,_=read(inp,None if a.input else answer['sha256'])
                    make_start(t,row['kind'],x,row.get('profile','a3b-pair'))       # what run.py refuses to run gets no cap either
                    print(cap_line(row['name'],row['kind'],x,inp.name),flush=True)
            return 0
        if a.prepare:
            require(not a.records or not a.records.exists(),'the folder '+str(a.records)+' is there already: name a new one')
            if a.records:a.records.mkdir()
            for row in chosen:
                folder=ROOT/row['name']
                t,_=read(folder/'program.json',row['program_sha256'])
                ans,_=read(folder/'answers.json',row['answers_sha256'])
                for answer in ([None] if a.input else ans):
                    inp=a.input if a.input else folder/answer['input']
                    x,_=read(inp,None if a.input else answer['sha256'])
                    _,b,claim=make_start(t,row['kind'],x,row.get('profile','a3b-pair'))
                    if a.records:(a.records/(row['name'].replace('/','-')+'-'+inp.stem+'.start.json')).write_bytes(b)
                    if a.json:print(json.dumps({'example':row['name'],'input':inp.name,'status':'PREPARED_NOT_RUN','start_sha256':sha(b),'expected_not_observed':None if a.input else answer['ending'],'paid_not_observed':None if a.input else answer['paid'],'claim':claim},ensure_ascii=True),flush=True)
                    else:print(row['name'],inp.name,'| not run')
            return 0
        a.evaluator=a.evaluator.resolve()
        require(a.evaluator.is_file(),'there is no evaluator at '+str(a.evaluator)+': build it first, see docs/start/RUN.md')
        image=sha(bounded_read(a.evaluator,64*1024*1024))
        if a.sha256 is None:a.sha256=image
        require(image==a.sha256,'evaluator image mismatch')
        if not sys.platform.startswith('linux'):
            print('NOTE: no in-process memory limit on this OS; use an external memory supervisor. Not tried on Windows.',file=sys.stderr)
        require(not a.records or not a.records.exists(),'the folder '+str(a.records)+' is there already: name a new one')
        if a.records:a.records.mkdir()
        ok=True
        for row in chosen:
            ans,_=read(ROOT/row['name']/'answers.json',row['answers_sha256'])
            for answer in ([None] if a.input else ans):
                r,passed=run_one(row,a,a.records,answer,a.input)
                print(json.dumps(r,ensure_ascii=True) if a.json else line(r),flush=True)
                ok=ok and passed
        return 0 if ok else 1
    except (OSError,ValueError,KeyError,TypeError,IndexError,RecursionError,subprocess.SubprocessError,MemoryError) as exc:
        print('Nothing compared: '+str(exc),file=sys.stderr)
        return 2

if __name__=='__main__':sys.exit(main())
