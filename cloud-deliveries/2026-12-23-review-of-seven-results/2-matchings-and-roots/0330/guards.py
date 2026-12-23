"""Take away each guard of the 0330 graph in turn. usage: guards.py part parts
For each: do the author's 316 inputs notice? does my search find a wrong answer? smallest one found.
F: well formed graph, claim false.  M: input that is no graph description, still answered.  N: claim true, but the certificate proves nothing"""
from common import *
S=lambda d,s,j=1:passing(PROG,d,s,j)
def lit_true(d,s,i):
    def f(T,D): T['x']=['literal','true'];T[s][3][i][1]='x'
    return edited(PROG,d,f)
G=[('input is a 4-tuple',S('check','s000')),('m is a natural',S('check','s022')),('n is a natural',S('check','s026')),
('number of rows = m',S('graph','s000')),('dense row has n entries',S('denseRow','s000')),
('dense entry > 1 refused (then taken as edge)',arm(PROG,'dense','s008',2,1)),('dense entry > 1 refused (then taken as no edge)',arm(PROG,'dense','s008',2,0)),
('dense: edge test',S('dense','s023')),('sparse: edge test',S('sparse','s018')),
('edge test, kind largest',lit_true('edge','s008',1)),('edge test, kind Hall',lit_true('edge','s008',0)),
('sparse: entries increase',S('sparse','s008')),('sparse: entry <= n',S('sparse','s013')),('sparse: row is a tuple',S('sparseRow','s003')),
('end of row: mate is an edge',lit_true('rowend','s000',0)),('rows must pass',S('certificate','s058')),('a row must pass',S('rows','s020')),
('certificate is a pair',S('certificate','s000')),('length of A = m',S('certificate','s014')),('length of B = n',S('certificate','s020')),
('walk of A gave a pair',S('certificate','s046')),('walk of B gave a pair',S('certificate','s052')),
('entry is a pair',S('side','s008')),('mate <= size of other side',S('side','s022')),('mark <= 1',S('side','s027')),
('Hall: mate must be 0',S('side','s036')),('mates reciprocal',S('side','s041')),
('mates of A = mates of B',S('certificate','s083')),('|M| = |C|',S('certificate','s092')),('|T| < |S|',S('certificate','s073')),
('side: i > n arm',arm(PROG,'side','s000',2,1)),('rows: i > m arm',arm(PROG,'rows','s000',2,1)),('dense: j > n arm',arm(PROG,'dense','s000',2,1)),('sparse: j > k arm',arm(PROG,'sparse','s000',2,1))]
AUTHOR=[val(json.loads(l)['obj']) for l in open(R+'/GRAPHS.jsonl')]
EXP={}
for i in range(5):
    for l in open(f'{R}/MODEL-PREDICTIONS-0{i}.jsonl'): r=json.loads(l);EXP[r['name']]=r['expected']
NAMES=[json.loads(l)['name'] for l in open(R+'/GRAPHS.jsonl')]
def answer(run,x):
    v=run.main(x);return 'largest matching' if v==LARGEST else 'no complete matching' if v==NOCOMP else 'refused'
def truth(x):
    """is the claim true, the certificate read as loosely as possible: 'F' false, 'T' true, 'M' no graph"""
    m,n,g,c=x[:4]
    t=meaning((m,n,g,K('certificate',1,((),()))))
    if t is None: return 'M'
    size=next(k for k in itertools.count() if k==nu(tuple(tuple(sorted((j-1 for j,e in enumerate(r,1) if e) if g.t==0 else (j-1 for j in r))) for r in g.v)))
    if c.t==1: return 'T' if size<m else 'F'
    try: M={(i,p[0]) for i,p in enumerate(c.v[0],1) if p[0]}
    except Exception: return 'F'
    E={(i,j) for i,r in enumerate(g.v,1) for j in ([j for j,e in enumerate(r,1) if e] if g.t==0 else r)}
    return 'T' if M<=E and len({j for _,j in M})==len(M)==size else 'F'
def tight():                                  # right shapes, all graphs with m,n<=2, mate and mark one step out of range
    for m,n in sorted(itertools.product(range(3),repeat=2),key=lambda p:(sum(p),p)):
        top=3 if m+n<4 else 2
        for E in graphs_of(m,n):
            for kind in(0,1):
                for sp in(0,1):
                    for A in itertools.product(list(itertools.product(range(min(n+2,top+1)),range(3))),repeat=m):
                        for B in itertools.product(list(itertools.product(range(min(m+2,top+1)),range(3))),repeat=n): yield obj(m,n,E,sp,kind,A,B)
def loose():                                  # wrong lengths
    ent=list(itertools.product(range(3),range(3)));rows=[r for k in range(3) for r in itertools.product(range(3),repeat=k)]
    seq=lambda k:[s for l in range(k+1) for s in itertools.product(ent,repeat=l)]
    for g in [()]+[(r,) for r in rows]+[(r,s) for r in rows for s in rows]:
        for A,B in ([(a,b) for a in seq(2) for b in seq(1)]+[(a,b) for a in seq(1) for b in seq(2) if len(b)==2] if len(g)<2 else itertools.product(seq(1),repeat=2)):
            for m in(0,1,2):
                for n in(0,1,2):
                    if (m,n)==(2,2): continue
                    for sp in(0,1):
                        for kind in(0,1): yield (m,n,K('representation',sp,g),K('certificate',kind,(A,B)))
ODD=[0,1,2,3,(),(0,),(0,0),(0,1),(1,0),(1,1),(0,0,0),(0,1,0),NONE,K('truth',1,()),K('order',1,())]
def odd():                                    # in good small inputs, one place at any depth replaced by an odd value; and one entry added to a tuple
    run=Fast(PROG,CONST);base=[]
    for m,n in itertools.product(range(3),repeat=2):
        for E in graphs_of(m,n):
            for sp in(0,1):
                for kind in(0,1):
                    for A in itertools.product(itertools.product(range(n+1) if kind==0 else (0,),range(2)),repeat=m):
                        for B in itertools.product(itertools.product(range(m+1) if kind==0 else (0,),range(2)),repeat=n):
                            x=obj(m,n,E,sp,kind,A,B)
                            if m+n<4 or random.Random(repr(x)).random()<.12: base.append(x)
    def places(x):
        yield from ODD
        if type(x) is K:
            for y in places(x.v): yield K(x.ch,x.t,y)
            yield K('truth',1,x.v)
        elif type(x) is tuple:
            yield x+(0,)
            for i,a in enumerate(x):
                for y in places(a): yield x[:i]+(y,)+x[i+1:]
    for x in base: yield from places(x)
def author_changes(run): return [n for n,x in zip(NAMES,AUTHOR) if answer(run,x)!=EXP[n]]
if __name__=='__main__':
    part,parts=map(int,sys.argv[1:3])
    if part==0: print('as delivered: author inputs with another answer:',len(author_changes(Fast(PROG,CONST))),'of',len(AUTHOR))
    base=Fast(PROG,CONST,memo=('side',))
    for gi,(name,P) in enumerate([('nothing taken away',PROG)]+G):
        if gi%parts!=part: continue
        run=Fast(P,CONST,memo=('side',));a=author_changes(run);first={};n=0
        for src in (tight,loose,odd):
            if 'F' in first: break
            for x in src():
                n+=1
                try: v=run.main(x)
                except (RecursionError,ValueError,Unmatched) as e: first.setdefault('E',(e.__class__.__name__,show(x)));continue
                if v!=LARGEST and v!=NOCOMP: continue
                if base.main(x) in(LARGEST,NOCOMP): continue
                k=truth(x) if type(x) is tuple and len(x)>=4 and type(x[2]) is K and type(x[3]) is K and type(x[0]) is int and type(x[1]) is int else 'M'
                if k=='T': k='N'
                if k not in first: first[k]=(v.ch,show(x))
                if k=='F': break
        print(f'{gi:2d} {name} | author notices: {len(a)}'+(f' ({a[0]})' if a else '')+f' | my inputs run: {n}');[print(f'     {k}: {v[0]}  {v[1]}') for k,v in sorted(first.items())]
        sys.stdout.flush()
