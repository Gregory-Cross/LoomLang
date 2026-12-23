"""Take away each guard of the 0342 graph in turn. usage: guards.py part parts
Do the author's 264 inputs notice? does my search find a wrong answer? first (small) one found of each kind.
F: claim false (the polynomial read loosely, so a last coefficient 0 is allowed).  M: polynomial, ends or count not in the agreed form, yet answered.  N: claim true, refused by the delivered graph"""
from corpora import *
def lit(d,s,i,l):
    def f(T,D): T['x']=['literal',l];T[s][3][i][1]='x'
    return edited(PROG,d,f)
def many(*ed):
    P=PROG
    for d,s,i,j in ed: P=arm(P,d,s,i,j)
    return P
S=lambda d,s:passing(PROG,d,s,1)
G=[('input is a 5-tuple',S('main','s0')),('p has the agreed form',S('main','s29')),('p is not zero',S('main','s36')),('ends are in order',S('main','s52')),('k is a natural',S('main','s60')),
('polynomial cell is a pair',S('s_valid','s7')),('coefficient is an integer',S('s_valid','s15')),('tail has the agreed form',S('s_valid','s23')),('last coefficient not 0',lit('s_valid','s41',1,'one')),
('left end well formed',S('s_interval','s0')),('right end well formed',S('s_interval','s6')),
('end: triple',S('s_endpoint','s0')),('end: tag is a natural',S('s_endpoint','s8')),('end: numerator is an integer',S('s_endpoint','s16')),('end: denominator positive natural',S('s_endpoint','s24')),
('end: denominator natural',S('s_endpoint','s27')),('end: denominator > 0',lit('s_endpoint','s35',1,'one')),('end: tag < 3',many(('s_endpoint','s47',1,0),('s_endpoint','s47',2,0))),
('finite x = y refused',lit('s_interval','s42',1,'one')),('finite x > y refused',lit('s_interval','s42',2,'one')),('x finite, y infinite refused',lit('s_interval','s35',2,'one')),
('x = +infinity refused',S('s_interval','s64')),('x = -infinity, y not +infinity refused',S('s_interval','s71')),
('there is a further row',S('s_verify','s0')),('chain may stop before remainder 0',lit('s_verify','s0',0,'one')),('row is a 4-tuple',S('s_verify','s12')),
('a > 0 natural',S('s_verify','s36')),('a natural',S('s_verify','s39')),('a > 0',lit('s_verify','s45',1,'one')),
('b > 0 natural',S('s_verify','s55')),('b natural',S('s_verify','s58')),('b > 0',lit('s_verify','s64',1,'one')),
('q has the agreed form',S('s_verify','s74')),('r has the agreed form',S('s_verify','s80')),
('degree of r falls: equal allowed',lit('s_verify','s89',1,'one')),('degree of r falls: any allowed',S('s_verify','s86')),
('identity of a row',S('s_verify','s100')),('identity: coefficient test',S('s_eq','s14')),('identity: right side longer allowed',lit('s_eq','s0',1,'one')),('identity: left side longer allowed',lit('s_eq','s7',1,'one')),
('no row after remainder 0',lit('s_verify','s118',1,'one')),
('verify must pass',S('s_checked','s10')),('V(x) < V(y) refused',arm(PROG,'s_checked','s31',2,1)),('count = k, V(y) < V(x)',S('s_checked','s39')),('count = k, V(x) = V(y)',S('s_checked','s53')),
('constant p: no rows',S('s_checked','s67')),('constant p: k = 0',S('s_checked','s76'))]
def load(d):
    p,x,y,rs,k=d;e=lambda e:(e[0],z(e[1]),e[2]);return offer(p,e(x),e(y),rs,k)
GAP=[json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'GAP-INPUTS.jsonl'))]
DATA=[json.loads(l) for l in open(R+'/DATA.jsonl')];AUTHOR=[load(r['data']) for r in DATA]
def outcome(run,x):
    try: v=run.main(x)
    except Exception as e: return e.__class__.__name__
    return v.v if type(v) is K and v.ch=='sturm' and v.t==0 else None
def author_changes(run): return [r['id'] for r,x in zip(DATA,AUTHOR) if outcome(run,x)!=r['expected']]
if __name__=='__main__':
    part,parts=map(int,sys.argv[1:3]);base=compiled()
    if part==0: print('as delivered: author inputs with another answer:',len(author_changes(base)),'of',len(AUTHOR))
    small=[[0,1],[-1,1],[1,0,1],[0,0,1],[-1,0,1],[1,1,1]]
    for gi,(name,P) in enumerate([('nothing taken away',PROG)]+G):
        if gi%parts!=part: continue
        run=compiled(P);a=author_changes(run);first={};n=0;gap=sum(outcome(run,load(g['data'])) is not None for g in GAP)
        for src in ([load(g['data']) for g in GAP],counts(1,1,ks=3),rows(run,small,ab=3,depth=2),odd(),counts(2,2)):
            if 'F' in first: break
            stop=0
            for x in src:
                n+=1;stop+=1
                if stop>400000: first['capped']=(0,'a family was cut at 400000 inputs');break
                try: v=run.main(x)
                except (RecursionError,ValueError,Unmatched) as e: first.setdefault('E',(e.__class__.__name__,show(x)));continue
                if not(type(v) is K and v.ch=='sturm' and v.t==0) or accepted(base,x): continue
                k=truth(x);k='N' if k=='T' else k
                if k not in first or len(show(x))<len(first[k][1]) and k!='F': first[k]=(show(v),show(x))
                if k=='F': break
        print(f'{gi:2d} {name} | author notices: {len(a)}'+(f' ({a[0]})' if a else '')+f' | gap inputs answered: {gap} | my inputs run: {n}');[print(f'     {k}: {v[0]}  {v[1]}') for k,v in sorted(first.items())]
        sys.stdout.flush()
