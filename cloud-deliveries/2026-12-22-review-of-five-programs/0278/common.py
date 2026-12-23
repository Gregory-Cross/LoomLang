"""Shared by the checks. Own construction of the inputs; own translation of a delivered document's program into C, a fast meter.
The meter pays every event singly (no cache) with the rows of E3-b, wrong kinds included, and counts bodies per definition.
paths: S = the scratch folder with src/0278, ref/ref, w0278/"""
import sys, os, json, itertools, math, subprocess
S = os.environ.get('LOOM_REVIEW_S', '/tmp/claude-0/-home-user-LoomLang/85ea25ac-bc9e-5bb5-bb04-0f2fc8f4eb45/scratchpad')
W = S + '/w0278'; REF = S + '/ref/ref'; ARMS = 'canonical', 'burnside', 'certify'
def doc(arm): return json.load(open(f'{S}/src/0278/START-{arm}.json'))
NONE = ('none',)                      # the admitted none, as an input value
def pairs(n): return [(i, j) for i in range(n) for j in range(i + 1, n)]
def catalogue(n):
    P = tuple(itertools.permutations(range(n))); ix = {e: k for k, e in enumerate(pairs(n))}
    return P, tuple(tuple(ix[min(p[i], p[j]), max(p[i], p[j])] for i, j in pairs(n)) for p in P)
def reps(n):
    """least member of each orbit, found by growing orbits from generators (a transposition and a long cycle), not by comparing with all of P"""
    m = n * (n - 1) // 2; P, R = catalogue(n); g = []
    if n > 1: g = [R[P.index((1, 0) + tuple(range(2, n)))], R[P.index(tuple(range(1, n)) + (0,))]]
    seen = bytearray(1 << m); out = []
    for x in range(1 << m):
        if seen[x]: continue
        out.append(tuple(x >> (m - 1 - k) & 1 for k in range(m))); todo = [x]; seen[x] = 1
        while todo:
            y = todo.pop()
            for r in g:
                z = 0
                for k in range(m): z = z * 2 + (y >> (m - 1 - r[k]) & 1)
                if not seen[z]: seen[z] = 1; todo.append(z)
    return tuple(out)
def valid(arm, n):
    P, R = catalogue(n)
    if arm == 'burnside': return n, P, R
    return n, P, R, tuple(itertools.product((0, 1), repeat=n * (n - 1) // 2)) if arm == 'canonical' else reps(n)
def with_input(arm, x, grant=10**15):
    """the author's document with another offered value; the program is untouched, literals keep their labels"""
    d = doc(arm); lits = {s[1] for f in d['program']['definitions'].values() for s in f['sites'].values() if s[0] == 'literal'} | set(d['builtin_pool'])
    old = d['pool']; pool = {k: old[k] for k in old if k in lits}
    seen = {json.dumps(v): k for k, v in pool.items()}; none = d['builtin_pool'][1]; memo = {}
    def put(v):
        if v == NONE: return none
        if v in memo and type(memo[v][1]) == type(v): return memo[v][0]
        node = v if type(v) == int else ['tuple', [put(y) for y in v]]; key = json.dumps(node)
        if key not in seen: seen[key] = 'x%x' % len(seen); pool[seen[key]] = node
        memo[v] = seen[key], v; return seen[key]
    d['admissions'] = {'offer': put(x)}; d['pool'] = pool; d['grant'] = {'W': grant, 'C': grant}; return d
C_HEAD = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
typedef unsigned long long u; typedef struct V {int k; u x; struct V**e;} V; /* k 0 natural, 1 tuple (x=length), 2 case */
static u W,C,E,MX; static V SM[1<<16], NO={2,0,0}, OR[3]={{2,0,0},{2,1,0},{2,2,0}};
static inline int b(u x){return x?64-__builtin_clzll(x):1;}
static inline int h(V*v){return v->k?1:b(v->x);}
static char*pool; static size_t used,cap=(size_t)1500<<20;
static void*al(size_t n){n=(n+15)&~15ull; if(used+n>cap){fprintf(stderr,"CAPPED memory\n");exit(3);} void*p=pool+used; used+=n; return p;}
static V*nat(u x){if(x>MX)MX=x; if(x<(1<<16))return SM+x; V*v=al(sizeof*v); v->k=0;v->x=x;v->e=0;return v;}
#define PAY(w,c) (W+=(w),C+=(c),E++)
static inline V*rd(V*v){PAY(1,0);return v;}
static V*add(V*x,V*y){if(x->k||y->k){PAY(h(x)+h(y)+1,0);return &NO;} int a=b(x->x),c=b(y->x),m=a>c?a:c;V*r=nat(x->x+y->x);PAY(a+c+3*(m+1)+4*b(2*(a+c+2)),b(r->x));return r;}
static V*sub(V*x,V*y){if(x->k||y->k){PAY(h(x)+h(y)+1,0);return &NO;} int a=b(x->x),c=b(y->x),m=a>c?a:c;V*r=nat(x->x>y->x?x->x-y->x:0);PAY(a+c+a+2*(m+1)+4*b(2*(a+c+2)),b(r->x));return r;}
static V*cmpv(V*x,V*y){if(x->k||y->k){PAY(h(x)+h(y)+1,0);return &NO;} int a=b(x->x),c=b(y->x);PAY(a+c+4+4*b(2*(a+c+2))+(a==c?2*a:0),2);return OR+(x->x<y->x?0:x->x==y->x?1:2);}
static V*get(V*t,V*i){if(t->k==1&&!i->k&&i->x<t->x){PAY(2+b(i->x),0);return t->e[i->x];} PAY(h(t)+h(i)+1,0);return &NO;}
static V*len(V*t){if(t->k!=1){PAY(h(t)+1,0);return &NO;} PAY(1+b(t->x),b(t->x));return nat(t->x);}
'''
def to_c(d):
    defs = d['program']['definitions']; ids = {f: k for k, f in enumerate(defs)}; out = [C_HEAD, f'static u B[{len(defs)}];']
    pool = d['pool']; o = d['builtin_pool'][1]
    for f, y in defs.items(): out.append(f"static V*f_{f}({','.join('V*' for _ in y['parameters'])});")
    for f, y in defs.items():
        env0 = {f + '.' + p: 'p%d' % i for i, p in enumerate(y['parameters'])}; n = [0]
        def t(s, env, lines):
            """append statements computing site s; return the C name of its value"""
            q = y['sites'][s]; k = q[0]
            def new(e): n[0] += 1; lines.append(f'V*t{n[0]}={e};'); return f't{n[0]}'
            if k == 'local': return new(f'rd({env[q[1]]})')
            if k == 'literal':
                v = pool[q[1]]; assert type(v) == int; return new(f'rd(nat({v}))')
            if k == 'let':
                a = t(q[1], env, lines); return t(q[2], {**env, f + '.' + s: a}, lines)
            if k == 'call':
                a = [t(c, env, lines) for c in q[2]]; lines.append('PAY(1,0);'); return new(f"f_{q[1]}({','.join(a)})")
            if k == 'prim':
                a = [t(c, env, lines) for c in q[2]]; return new({'compare': 'cmpv'}.get(q[1], q[1]) + f'({a[0]},{a[1]})')
            if k == 'get': a = t(q[1], env, lines); i = t(q[2], env, lines); return new(f'get({a},{i})')
            if k == 'length': return new(f'len({t(q[1], env, lines)})')
            raise ValueError(k)
        def tail(s, env):
            q = y['sites'][s]; L = []
            if q[0] == 'let': a = t(q[1], env, L); return ''.join(L) + tail(q[2], {**env, f + '.' + s: a})
            if q[0] == 'case_of':
                assert q[2] == 'order' and q[4] is None and y['sites'][q[1]][:2] == ['prim', 'compare'], 'an analysis whose subject is not written as a compare'
                a = t(q[1], env, L); arms = dict(q[3]); assert set(arms) == {0, 1, 2}
                return ''.join(L) + f'if({a}==&NO)return &NO;switch({a}->x){{' + ''.join(f'case {i}:{{{tail(c, env)}}}' for i, c in arms.items()) + '}return &NO;'
            a = t(s, env, L)
            if q[0] == 'call' and L[-1].startswith(f'V*{a}='): L[-1] = 'return ' + L[-1].split('=', 1)[1]; return ''.join(L)
            return ''.join(L) + f'return {a};'
        out.append(f"static V*f_{f}({','.join('V*p%d' % i for i in range(len(y['parameters'])))}){{B[{ids[f]}]++;{tail(y['root'], env0)}}}")
    out.append(r'''
static int ch; static void sp(){while(ch==' ')ch=getchar();}
static V*parse(){sp(); if(ch=='#'){ch=getchar();return &NO;} if(ch=='('){static V*st[1<<21];static int top;int s=top;ch=getchar();sp();
 while(ch!=')'){V*q=parse();st[top++]=q;sp();} ch=getchar(); V*v=al(sizeof*v);v->k=1;v->x=top-s;v->e=al(sizeof(V*)*(v->x+1));memcpy(v->e,st+s,sizeof(V*)*v->x);top=s;return v;}
 u x=0;while(ch>='0'&&ch<='9'){x=x*10+ch-'0';ch=getchar();} return nat(x);}
int main(){pool=malloc(cap);for(int i=0;i<1<<16;i++)SM[i].x=i;
 while((ch=getchar())!=EOF){used=0;MX=0;V*x=parse();while(ch!='\n'&&ch!=EOF)ch=getchar();W=C=E=MX=0;memset(B,0,sizeof B);PAY(1,0);V*r=f_%s(x);
 if(r->k==0)printf("%%llu",r->x);else printf(r->k==1?"tuple":"none");printf(" %%llu %%llu %%llu %%llu",W,C,E,MX);for(int i=0;i<%d;i++)printf(" %%llu",B[i]);puts("");}
 return 0;}''' % (d['program']['entry'], len(defs)))
    return '\n'.join(out)
def build(arm, d=None, name=None):
    p = f'{W}/{name or arm}'; open(p + '.c', 'w').write(to_c(d or doc(arm))); subprocess.run(['gcc', '-O2', '-w', '-o', p, p + '.c'], check=True); return p
def text(v): return '#' if v == NONE else str(v) if type(v) == int else '(' + ' '.join(map(text, v)) + ')'
def meter(exe, xs, names):
    p = subprocess.run(['bash', '-c', f'ulimit -s 4000000 2>/dev/null || ulimit -s unlimited; ulimit -v 7000000; exec {exe}'], input='\n'.join(map(text, xs)) + '\n', capture_output=True, text=True)
    assert p.returncode == 0, (p.returncode, p.stderr)
    for l in p.stdout.splitlines():
        a = l.split(); yield dict(result=int(a[0]) if a[0].isdigit() else a[0], W=int(a[1]), C=int(a[2]), paid=int(a[3]), maxnat=int(a[4]), bodies=dict(zip(names, map(int, a[5:]))))
