"""Remove each guard once from PROGRAM.json; who notices: the author's 295 inputs, or mine?
usage: mutants.py AUTHOR_DIR. A guard is a written `compare(q,one)` that a case analysis reads; the graph writes its
continuation twice, so copies with the same text in one definition are changed together. Removing = q becomes one ("true").
Second group: every other comparison gets its boundary moved (equal goes where less goes / where greater goes),
and each literal is moved by one where it stands in such a comparison or in the prime list."""
import sys,json,copy,collections,signal
from graphrun import *;from oracle import *;import attack
def conv(c):
    f=c["f"]
    return cert(f,"fac",c["a"],c["b"]) if c["kind"]=="factor" else cert(f,"eis",c["p"],c["shift"]) if c["kind"]=="eisenstein" else cert(f,"mod",[(r["p"],r["factors"]) for r in c["rows"]])
A=sys.argv[1];doc=json.load(open(A+'/PROGRAM.json'));DD=doc['program']['definitions']
def text(d,k):
    e=DD[d]['sites'][k];t=e[0];X=lambda x:text(d,x)
    if t=='local':
        b=e[1].split('.')
        return b[1] if b[1] in DD[d].get('parameters',[]) else 'let:'+text(d,DD[d]['sites'][b[1]][1]) if DD[d]['sites'].get(b[1],[''])[0]=='let' else 'payload'+b[-1]
    if t=='literal': return str(e[1])
    if t=='call': return e[1]+'('+','.join(map(X,e[2]))+')'
    if t=='prim': return e[1]+'('+','.join(map(X,e[2]))+')'
    if t in('length','get'): return t+'('+','.join(map(X,e[1:]))+')'
    if t=='case_of': return '['+X(e[1])+'?'+'|'.join(X(b) for _,b in e[3])+']'
    if t=='let': return 'let '+X(e[1])+' in '+X(e[2])
    if t=='tuple': return '<'+','.join(map(X,e[1]))+'>'
    if t=='case': return f'{e[1]}.{e[2]}'+X(e[3])
G=collections.OrderedDict();B=collections.OrderedDict()
for d,v in DD.items():
    for k,e in v['sites'].items():
        if e[0]=='case_of' and v['sites'][e[1]][:2]==['prim','compare']:
            q,o=v['sites'][e[1]][2]
            if v['sites'][o]==['literal','one'] and not(v['sites'][q][0]=='local'): G.setdefault((d,text(d,q)),[]).append(k)
            else: B.setdefault((d,text(d,e[1])),[]).append(k)
def mutate(kind,d,ks):
    m=copy.deepcopy(doc);S=m['program']['definitions'][d]['sites']
    for k in ks:
        e=S[k]
        if kind in('true','false'):
            S[k+'_g']=['literal','one' if kind=='true' else 'zero'];S[k+'_h']=['literal','one'];S[k+'_c']=['prim','compare',[k+'_g',k+'_h']];e[1]=k+'_c'
        elif kind=='eq as less': e[3][1][1]=clone(S,e[3][0][1],d)
        elif kind=='eq as greater': e[3][1][1]=clone(S,e[3][2][1],d)
    live=set();todo=[DDm['root']] if 'root' in (DDm:=m['program']['definitions'][d]) else [r['body'] for r in DDm['rules']]
    while todo:
        k=todo.pop()
        if k not in live: live.add(k);todo+=kids(S[k])
    for k in list(S):
        if k not in live: del S[k]        # a site on no path from the root is a document error
    return m
def kids(e):
    t=e[0]
    return e[2] if t in('call','prim') else e[1] if t=='tuple' else [e[3]] if t=='case' else [e[1]]+[b for _,b in e[3]]+([e[4]] if e[4] else []) if t=='case_of' else e[1:] if t in('let','length','get') else []
nn=[0]
def clone(S,k,d):
    # copy a subtree under fresh names, binders included
    ren={}
    def names(k):
        nn[0]+=1;ren[k]=f'c{nn[0]}';e=S[k];t=e[0]
        for c in kids(e): 
            if c not in ren: names(c)
    names(k)
    for a,b in list(ren.items()):
        e=copy.deepcopy(S[a]);t=e[0];r=ren.get
        if t=='local':
            q=e[1].split('.')
            if q[1] in ren: q[1]=ren[q[1]];e[1]='.'.join(q)
        elif t in('call','prim'): e[2]=[ren[x] for x in e[2]]
        elif t=='tuple': e[1]=[ren[x] for x in e[1]]
        elif t=='case': e[3]=ren[e[3]]
        elif t=='case_of': e[1]=ren[e[1]];e[3]=[[j,ren[x]] for j,x in e[3]];e[4]=ren[e[4]] if e[4] else None
        elif t in('let','length','get'): e[1:]=[ren[x] for x in e[1:]]
        S[b]=e
    return ren[k]
class TO(Exception): pass
def alarm(*a): raise TO
signal.signal(signal.SIGALRM,alarm)
# the author's inputs
AU=[(x['id'],conv(x['cert']),x['id'][0]=='P') for x in json.load(open(A+'/POLYNOMIALS.json'))+[json.loads(l) for n in('WRONG','REDUCIBLE-WRONG') for l in open(f'{A}/{n}.jsonl')]]
AU+=[('reader-'+c['name'],conv(c['cert']),c['expect'] is not None) for c in json.load(open(A+'/reader/cases.json'))]
# mine: proposed additions first (small), then the wrong-kind table, then a mixed set
import random,itertools
Rn=random.Random(7);MY=[]
base=[((-1,0,1),'fac',(-1,1),(1,1)),((2,0,1),'eis',2,0),((1,0,0,0,1),'eis',2,1),((1,1,1),'mod',[(2,[(1,1,1)])]),((1,0,5,3,1),'mod',[(2,[(1,1),(1,1,0,1)]),(3,[(1,0,1),(1,0,1)])]),((0,1),'mod',[(2,[(0,1)])]),((-1,0,1),'mod',[(3,[(1,1),(2,1)])])]
EXTRA=json.load(open('added-inputs.json')) if __import__('os').path.exists('added-inputs.json') else []
def val(x): return eval(x,dict(Case=Case,cert=cert,zr=zr,poly=poly,linked=linked,NONE=NONE))
EX=[(x['id'],val(x['value']),x['tag']) for x in EXTRA]
junk=[0,1,2,(),(0,),(0,()),(1,()),(0,0,0),NONE,zr(0),zr(1),Case('zrow',0,()),Case('claim',1,(2,0))]
for b in base:
    v=cert(*b);MY.append(v)
    for p in attack.paths(v): MY+=[attack.put(v,p,x) for x in junk]
MY+=[cert(f,'fac',f,(1,)) for f in attack.box(2,1)]+[cert(f,'mod',[(2,[(1,),(tuple(c%2 for c in f))])]) for f in attack.box(2,1)]
for f in attack.box(3,2):
    for p in(0,1,2,3,4,5,7):
        for s in(0,1,2): MY.append(cert(f,'eis',p,s))
        if p>1: MY.append(cert(f,'mod',[(p,[tuple(c%p for c in f)])]))
    MY+=[cert(f,'mod',[]),cert(f,'mod',[(3,[])]),cert(f,'mod',[(2,factor_mod(2,tuple(c%2 for c in f)))]),cert(f,'mod',[(3,factor_mod(3,tuple(c%3 for c in f))),(2,factor_mod(2,tuple(c%2 for c in f)))])]
    q=factor2(f)
    if q: MY+=[cert(f,'fac',*q),cert(f,'fac',f,(1,)),cert(f,'fac',tuple(-c for c in q[0]),tuple(-c for c in q[1]))]
for n in(4,5,6,7):
    for _ in range(60):
        a=tuple(Rn.randint(-2,2) for _ in range(Rn.randint(1,n-1)));a+=(1,);b=tuple(Rn.randint(-2,2) for _ in range(n-len(a)+1))+(1,);f=mul(a,b);MY.append(cert(f,'fac',a,b))
        for f in(f,tuple(Rn.randint(-3,3) for _ in range(n))+(1,)):
            for p in(2,3): MY+=[cert(f,'mod',[(p,factor_mod(p,tuple(c%p for c in f)))]),cert(f,'mod',[(p,[tuple(c%p for c in f)])])]
            MY.append(cert(f,'mod',[(p,factor_mod(p,tuple(c%p for c in f))) for p in(2,3)]))
MW=[attack.expect(v) for v in MY]
def run(go,v):
    signal.alarm(20)
    try: return go(v,1_500_000)
    except (TO,MemoryError): return 'NOEND'
    finally: signal.alarm(0)
def judge(m):
    go=compile_fast(m);a=[];x=[];mine=None;falsepos=None;noend=0
    for i,v,w in AU:
        r=run(go,v)
        if (attack.tagof(r) is not None)!=w: a.append(i)
        if r=='NOEND': noend+=1
        if len(a)>=3: break
    for i,v,w in EX:
        r=run(go,v)
        if attack.tagof(r)!=w or r=='NOEND': x.append(i)
    for v,w in zip(MY,MW):
        r=run(go,v);t=attack.tagof(r)
        if r=='NOEND' and w is None:
            noend+=1
            if mine is None: mine=(show(v),'does not end')
            if noend>=12: break
            continue
        if t!=w:
            if mine is None or mine[1]=='does not end': mine=(show(v),'accepts' if w is None and t is not None else 'loses' if r!='NOEND' else 'does not end')
            if w is None and t is not None: falsepos=show(v);break
    return a,x,mine,falsepos
if __name__=='__main__':
    b=judge(doc);assert not b[0] and not b[1] and b[2] is None,b
    print('unchanged program: author inputs',len(AU),'added',len(EX),'mine',len(MY),'all as expected',flush=True)
    C=collections.Counter()
    for kind,src in(('true',G),('eq as less',B),('eq as greater',B)):
        for (d,t),ks in src.items():
            a,x,mine,fp=judge(mutate(kind,d,ks))
            st='author' if a else 'ADDED' if x else 'mine only' if mine else 'nobody'
            C[kind,st]+=1
            print(f'{st:9} | {kind} | {d}: {t[:110]} | author {a[:2]} | added {x[:4]} | mine {mine and (mine[1],mine[0][:230])} | false accept {fp and fp[:230]}',flush=True)
    print(dict(C))
