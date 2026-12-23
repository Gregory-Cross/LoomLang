"""Usage: climb.py PRICE_DIR EV_DIR FIRST LAST OUT.json [CORPUS.pkl]
For every seed: certificate by the author's proposer (A and B), judged by both author checkers; actual cost from the reference
evaluator (every start) and from the reviewer's model (every point tried in the certified domain). Bounds of the climb: see TRY."""
import sys,json,pickle,random,collections,resource
resource.setrlimit(resource.RLIMIT_AS,(2_500_000_000,)*2)
sys.path[:0]=[sys.argv[1],sys.argv[2]]
import gen,model,loomrun,proposer,checker_a,checker_b,kernel_a as A,kernel_b as B
from guard_io import Refused,Cap
TRY=240
def raw(d): return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
# --- domains in kernel A's notation
def size(D): return sum(s[2]-s[1]+1 if s[0]=='n' else size(s[3]) if s[0]=='c' else __import__('math').prod(size(x) for x in s[1]) for s in D)
def pick(D,r):
    s=r.choice(D)
    if s[0]=='n': return r.choice([s[1],s[2],r.randint(s[1],s[2]),min(s[2],max(s[1],(1<<r.randrange(1,s[2].bit_length()+1))-r.randrange(2)))])
    return ('T',*[pick(x,r) for x in s[1]]) if s[0]=='t' else ('K',s[1],s[2],pick(s[3],r))
def every(D):
    for s in D:
        if s[0]=='n': yield from range(s[1],s[2]+1)
        elif s[0]=='c':
            for v in every(s[3]): yield ('K',s[1],s[2],v)
        else:
            def f(xs):
                if not xs: yield (); return
                for v in every(xs[0]):
                    for t in f(xs[1:]): yield (v,)+t
            for t in f(s[1]): yield ('T',)+t
def inside(v,D):
    return any((s[0]=='n' and isinstance(v,int) and s[1]<=v<=s[2]) or (not isinstance(v,int) and ((s[0]=='t' and v[0]=='T' and len(v)-1==len(s[1]) and all(inside(x,E) for x,E in zip(v[1:],s[1]))) or (s[0]=='c' and v[0]=='K' and v[1:3]==s[1:3] and inside(v[3],s[3])))) for s in D)
def near(v,D,r):   # one small move inside D
    if isinstance(v,int):
        s=[x for x in D if x[0]=='n' and x[1]<=v<=x[2]][0]; w=r.choice([v-1,v+1,v+2,v-2,v^(1<<r.randrange(0,s[2].bit_length()+1)),s[1],s[2],r.randint(s[1],s[2])]); return min(s[2],max(s[1],w))
    s=[x for x in D if inside(v,(x,))][0]
    if v[0]=='K': return ('K',v[1],v[2],near(v[3],s[3],r))
    if len(v)==1: return v
    i=r.randrange(1,len(v)); return v[:i]+(near(v[i],s[1][i-1],r),)+v[i+1:]
def widen(D,r):
    out=[]
    for s in D:
        if s[0]=='n': out.append(('n',max(0,s[1]-r.choice([0,1,2,s[1],s[1]//2])),s[2]+r.choice([0,1,2,s[2]+1,3*s[2]+5])))
        elif s[0]=='t': out.append(('t',tuple(widen(x,r) for x in s[1])))
        else: out.append(('c',s[1],s[2],widen(s[3],r)))
    if r.random()<.3: out.append(r.choice([('n',0,r.randrange(1,40)),('t',((('n',0,r.randrange(1,9)),),)),('c','option',0,(('t',()),)),('c','c',1,(('n',0,9),))]))
    if r.random()<.2: out.append(('t',((('n',1,20),),(('n',0,3),('t',())))))
    return tuple(sorted(set(out),key=repr))
def toB(D): return frozenset(('n',s[1],s[2]) if s[0]=='n' else ('t',tuple(map(toB,s[1]))) if s[0]=='t' else ('c',s[1],s[2],toB(s[3])) for s in D)
SA,SB=A.start_args,B.start_domain
def fix(dom):
    if dom is None: A.start_args,B.start_domain=SA,SB
    else: A.start_args=lambda doc:(dom,); B.start_domain=lambda doc:(toB(dom),)
def box(p,q): return all(l<=x<=u for l,x,u in zip(q[0],p,q[1]))
def certify(b,C=None,cross=True):
    out={}
    for n,make,own,peer in (('A',proposer.build_a,checker_a,checker_b),('B',proposer.build_b,checker_b,checker_a)):
        try: c=make(b)
        except (A.Unknown,B.Unknown,Cap) as e:
            if C is not None: C['proposer '+n+' UNKNOWN: '+str(e)[:40]]+=1
            continue
        s=own.verify(b,c)[0]
        if C is not None: C['own checker '+n+' '+s]+=1
        if cross:
            t=peer.verify(b,c)[0]
            if C is not None: C['certificate of '+n+' at the other checker '+t]+=1
        if s=='CONDITIONAL' or (cross and t=='CONDITIONAL'): out[n]=c
    return out
def rootrow(c): return [t for t in c['table'] if t['definition']==c['definition'] and t['args']==c['args']][0]['summary']
def main():
    lo,hi=int(sys.argv[3]),int(sys.argv[4]); C=collections.Counter(); F=collections.Counter(); bad=[]; ratio=collections.defaultdict(collections.Counter); eq=collections.Counter(); seen=collections.Counter(); corpus=[]
    byform=collections.defaultdict(lambda:[0,0,0])
    def compare(tag,st,p,w,c,seed,note,res=None,ideal=False):
        """p: actual (W,C,E); every accepted certificate must contain it."""
        for n,x in c.items():
            q=x['bounds']['prefix']; ok=box(p,q) and (w is None or (x['bounds']['result_width'] is not None and x['bounds']['result_width'][0]<=w<=x['bounds']['result_width'][1]))
            if ideal:
                R,S_,F_=rootrow(x); t=S_ if st=='return' else F_; ok=ok and t is not None and box((p[0]-1,p[1],p[2]-1),t) and (res is None or inside(res,R))
            C[f'{tag} {n} '+('contained' if ok else 'OUTSIDE')]+=1
            if not ok: bad.append([seed,tag,n,st,p,w,q,x['bounds']['result_width'],str(note)[:300]])
    def real(d,C2='evaluator'):
        r=loomrun.run(raw(d)); m=model.M(d); st,p,w,v=m.go(); q=tuple(r['paid'])+(r['commits'],)
        if r['status'] not in('return','failure','stop'): C['evaluator refused: '+r['status']+' '+r['stderr'][:60]]+=1; return None
        same=(r['status'],q)==(st,p); C['model = evaluator' if same else 'MODEL DIFFERS']+=1
        if not same: bad.append([d['start'],'model',st,p,r['status'],q])
        return r['status'],q,w,v,m
    for seed in range(lo,hi):
        d,fam,g=gen.program(seed); r=random.Random(seed*7+1)
        if len(raw(d))>60000: C['skipped: large']+=1; continue
        try: z=model.M(d,True).go()
        except model.Big: C['skipped: over 4000 events']+=1; continue
        C['program '+fam]+=1; fix(None); c=c0=certify(raw(d),C)
        if not c: C['programs without certificate']+=1; continue
        C['programs with certificate']+=1
        doms=[None]
        if r.random()<.6: doms.append(widen(SA(d)[0],r))
        for dom in doms:
            fix(dom); tag='wide' if dom else 'offered'
            if dom:
                c=certify(raw(d),None); C['wide domain '+('certified' if c else 'UNKNOWN')]+=1
                if not c: continue
            DD=dom or SA(d)[0]; best={}; n=size(DD); forms=set()
            def shot(v):
                m=model.M(d,True,20000)
                try: st,p,w,res=m.go(v)
                except model.Big: return None
                C['points tried']+=1; compare(tag+' point',st,p,w,c,seed,v,res,True); seen.update(m.seen); forms.update(m.seen)
                k=(p[0],p[1],p[2],w or 0)
                for i in range(4):
                    if i not in best or k[i]>best[i][0]: best[i]=(k[i],v)
                    if 4+i not in best or k[i]<best[4+i][0]: best[4+i]=(k[i],v)
                return k
            if n<=TRY:
                C[tag+' domain tried whole']+=1
                for v in every(DD): shot(v)
            else:
                C[tag+' domain climbed (capped)']+=1
                for _ in range(TRY//4): shot(pick(DD,r))
                for _ in range(TRY*3//4):
                    if best: shot(near(best[r.randrange(8)][1],DD,r))
            if not best: continue
            for n_,x in c.items():
                u=x['bounds']['prefix'][1]+((x['bounds']['result_width'] or (0,0))[1],)
                for i,a in enumerate('WCE'+'h'):
                    if u[i]: 
                        t=best[i][0]/u[i]; ratio[f'{tag} {n_} {a}']['=1' if best[i][0]==u[i] else '>=.99' if t>=.99 else '>=.95' if t>=.95 else '>=.9' if t>=.9 else '>=.75' if t>=.75 else '<.75']+=1
                if n_=='A':
                    for f in forms: byform[f][0]+=1; byform[f][1]+=best[0][0]==u[0]; byform[f][2]+=best[1][0]==u[1]
            # the winners again, on the evaluator, each start with its own certificate
            for v in {repr(best[i][1]):best[i][1] for i in (0,1,3,4)}.values():
                e=gen.with_input(g,d,v)
                c2=certify(raw(e),None,False)
                x=real(e)
                if x: compare(tag+' start',x[0],x[1],x[2],c2,seed,v,x[3],True); C[tag+' starts on evaluator: '+x[0]]+=1; corpus.append((raw(e),dom,x[0],x[1],x[2]))
        # limits and interruptions
        fix(None); hiW,hiC,_=list(c0.values())[-1]['bounds']['prefix'][1]
        m=model.M(d); m.go(); W,K,_=(m.w,m.c,m.e)
        gr=[('cut W',{'W':r.randrange(W+1),'C':10**7}),('cut C',{'W':10**7,'C':r.randrange(K+1)}),('grant = upper',{'W':hiW,'C':hiC}),('grant = upper-1',{'W':hiW-1,'C':hiC} if r.random()<.5 or not hiC else {'W':hiW,'C':hiC-1}),('grant = actual',{'W':W,'C':K})]
        for tag,G in [gr[0],gr[1],gr[2+seed%3]]:
            e={**d,'grant':G}; x=real(e)
            if x: compare(tag,x[0],x[1],x[2],certify(raw(e),None,False),seed,G); C[tag+': '+x[0]]+=1; seen.update({k:v for k,v in x[4].seen.items() if k[:3] in('cut',)}); corpus.append((raw(e),None,x[0],x[1],x[2]))
        o=r.choice(m.log); ph=['before-quote','hold','commit'][seed%3]; e={**d,'context':{**d['context'],'schedule':{'selection':list(o),'after':ph,'cause':'t'}}}; x=real(e)
        if x: compare('interrupted '+ph,x[0],x[1],x[2],certify(raw(e),None,False),seed,o); C['interrupted '+ph+': '+x[0]]+=1; seen.update({k:v for k,v in x[4].seen.items() if k[:4]=='stop'}); corpus.append((raw(e),None,x[0],x[1],x[2]))
    json.dump({'seeds':[lo,hi],'counts':dict(sorted(C.items())),'ratio':{k:dict(v) for k,v in ratio.items()},'forms: programs-domains reaching it, W upper met, C upper met (A)':dict(sorted(byform.items())),'steps seen':dict(sorted(seen.items())),'bad':bad[:40],'bad count':len(bad)},open(sys.argv[5],'w'),indent=None,separators=(",",":"))
    if len(sys.argv)>6: pickle.dump(corpus,open(sys.argv[6],'wb'))
if __name__=='__main__': main()
