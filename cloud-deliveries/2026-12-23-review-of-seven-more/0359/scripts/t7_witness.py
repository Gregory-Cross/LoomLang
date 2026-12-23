"""For every check the author's panel does not notice: exhaust holes in small inputs with the check removed and look for an accepted
input that is not a valid certificate (my own valid()). Prints the smallest found, and whether the CLAIM itself is false."""
from common import *;from indep import *;from t5_concrete import valid,fakes,edits,put,honest;from t6_mutants import gates
import re,random,time
Q='?'
class H(str): pass
def th(v): return v if isinstance(v,H) else tx(v) if isinstance(v,C) or not isinstance(v,tuple) else '( '+''.join(th(a)+' ' for a in v)+')'
def back(t,k):
    t=re.sub(r'\(len\[(\d+)\.\.\w+\]\)',lambda m:'( '+'0 '*(int(m[1])+k)+')',t)
    t=re.sub(r'\[(\d+)\.\.oo\]',lambda m:str(int(m[1])+(0,1,7)[k%3]),t);t=re.sub(r'\[(\d+)\.\.(\d+)\]',lambda m:m[1+(k&1)],t)
    t=re.sub(r'\?\d*',('0','( )','{ truth 1 ( ) }')[k%3],t).split();i=0
    def p():
        nonlocal i
        w=t[i];i+=1
        if w=='(':
            r=[]
            while t[i]!=')':r.append(p())
            i+=1;return tuple(r)
        if w=='{':
            a=t[i];b=int(t[i+1]);i+=2;q=p();i+=1;return C((a,b,q))
        return int(w)
    return p()
def false_claim(v):
    try: 
        if v[2]==0: return not minorplanar(simple(v[0],v[1]))
        return minorplanar(simple(v[0],v[1]))
    except Exception: return 'malformed'
h=H('?')
KUR={'ownerRow','ownerRows','branchLoop','incident','pathSteps','pathCheck','paths','ownerInverse','ownerInverses','nonplan'}
def problems():
    P=[]
    for n,m in ((0,0),(1,0),(2,0),(1,1),(2,1)):
        for G in multigraphs(n,m): P.append((n,tuple(G),0,h))
    P+=[(1,h,0,((),(),(),((0,0,0),))),h]                       # free graph, free everything for the empty graph
    for v in (honest(3,((0,1),(1,2),(2,0)))[0],honest(2,((0,1),(0,1)))[0],honest(1,((0,0),(0,0)))[0],honest(4,((0,1),(2,3)))[0],honest(3,((0,1),(1,2)))[0]):
        c=v[3]
        for i in range(4): P.append(v[:3]+(c[:i]+(h,)+c[i+1:],))
        P.append((v[0],h)+v[2:]);P.append((h,)+v[1:]);P.append(v[:2]+(h,)+v[3:])
        for a in range(len(c[1])):   # one dart row and one face/rotation row together
            for b in range(len(c[2])): P.append(v[:3]+((c[0],c[1][:a]+(h,)+c[1][a+1:],c[2][:b]+(h,)+c[2][b+1:],c[3]),))
    K=[kcert(5,list(P5),1,range(5),P5),kcert(6,list(P33),2,range(6),P33)]
    s=[(0,5),(5,6),(6,1)]+list(P5)[1:];K.append(kcert(7,s,1,range(5),((0,5,6,1),)+P5[1:]))
    K.append(kcert(6,list(P5),1,range(5),P5))   # a spare vertex, unused
    for v in K:
        c=v[3]
        P.append((h,)+v[1:]);P.append(v[:2]+(h,)+v[3:]);P.append(v[:3]+((c[0],c[1],h),))
        for i in (0,len(c[0])-1): P.append(v[:3]+((c[0][:i]+(h,)+c[0][i+1:],c[1],h),))
        for i in (0,1,len(c[1])-1):
            P.append(v[:3]+((c[0],c[1][:i]+(h,)+c[1][i+1:],c[2]),)); 
            if len(v[1])>12 or v[0]==5: P.append(v[:3]+((c[0],c[1][:i]+(h,)+c[1][i+1:],h if i==0 else c[2][:5]+(h,)*(v[0]-5)),))
        P.append((v[0],v[1][:3]+(h,)+v[1][4:])+v[2:])
        P.append((v[0],v[1]+(h,))+v[2:]); P.append(v[:3]+(c+(h,),)); P.append(v+(h,))
    return P
def pseudo():
    """planar graphs with near-subdivisions: a path through another branch vertex, two paths through one crossing vertex,
    a missing edge replaced by a wrong edge / a wrong end / a zero-length path / a doubled vertex; all owner choices for the shared vertex"""
    out=[]
    for mode,k,pp in ((1,5,P5),(2,6,P33)):
        full=[tuple(p) for p in pp];paths=[tuple(p) for p in pp]
        def emit(n,G,B,P,alts,ids=None):
            assert minorplanar(simple(n,G))
            O=[(0,0)]*n
            for i,b in enumerate(B):O[b]=(1,i)
            for p,vs in enumerate(P):
                for j in range(1,len(vs)-1):
                    if O[vs[j]]==(0,0):O[vs[j]]=(p+2,j)
            ix=lambda a,b:next((i for i,e in enumerate(G) if set(e)=={a,b}),0)
            Pt=tuple((tuple(vs),tuple(ix(a,b) for a,b in zip(vs,vs[1:]))) for vs in P)
            for al in alts: 
                O2=list(O)
                for u,r in al:O2[u]=r
                out.append((n,tuple(G),mode,(tuple(B),Pt,tuple(O2))))
        for q,(a,b) in enumerate(full):
            G=[e for e in full if e!=(a,b)]
            for w in range(k):
                if w in(a,b):continue
                nb=lambda x,y:tuple(sorted((x,y))) in G
                if nb(a,w) and nb(w,b): emit(k,G,range(k),paths[:q]+[(a,w,b)]+paths[q+1:],([],[(w,(q+2,1))],[(w,(q+2,w))],[(w,(1,1))]))
            for bad in ((a,b),(a,),(a,a),(b,b),(a,a,b),(a,b,b)):
                emit(k,G,range(k),paths[:q]+[bad]+paths[q+1:],([],))
            for e in full: # reuse another required path in its place, whatever its ends
                if e!=(a,b): emit(k,G,range(k),paths[:q]+[e]+paths[q+1:],([],))
            # contract: the two branches are one vertex
            m_={b:a};H_=[(m_.get(x,x),m_.get(y,y)) for x,y in G];B=[m_.get(x,x) for x in range(k)]
            if minorplanar(simple(k,H_)): emit(k,H_,B,[tuple(m_.get(x,x) for x in p) for p in paths],([],[(a,(1,b))]))
            x_=k;H2=H_+[(a,x_)]
            if minorplanar(simple(k+1,H2)): emit(k+1,H2,B,[(a,x_,a) if i==q else tuple(m_.get(x,x) for x in p) for i,p in enumerate(paths)],([(a,(1,a))],[(a,(1,b))]))
            for r in range(q+1,len(full)):   # crossing vertex shared by two paths
                (c_,d_)=full[r]
                if {a,b}&{c_,d_}: continue
                x=k;G2=[e for e in full if e not in((a,b),(c_,d_))]+[(a,x),(x,b),(c_,x),(x,d_)]
                if minorplanar(simple(k+1,G2)): emit(k+1,G2,range(k),paths[:q]+[(a,x,b)]+paths[q+1:r]+[(c_,x,d_)]+paths[r+1:],([],[(x,(r+2,1))],[(x,(0,0))]))
                # same with one more vertex on one of the paths, so that the two positions differ
                y=k+1;G3=[e for e in G2 if e!=(c_,x)]+[(c_,y),(y,x)]
                if minorplanar(simple(k+2,G3)): emit(k+2,G3,range(k),paths[:q]+[(a,x,b)]+paths[q+1:r]+[(c_,y,x,d_)]+paths[r+1:],([],[(x,(r+2,2))],[(x,(q+2,2))],[(x,(r+2,1))]))
    out.append((5,tuple(P5[1:]),1,(tuple(range(5)),tuple(((a,b),(i,)) for i,(a,b) in enumerate(P5[1:])),tuple((1,i) for i in range(5)))))
    return out
def small_kur():
    """planar graphs with a claim of K5/K33: degenerate evidence"""
    out=[]
    for n,G in ((1,((0,0),)),(2,((0,1),)),(5,()),(5,P5[1:]),(6,P33[1:])):
        for mode,k,pp in ((1,5,P5),(2,6,P33)):
            for B in {tuple(range(k)),(0,)*k,tuple(i%n for i in range(k)),tuple(i%2 for i in range(k)),(0,0,0,1,1,1)[:k]}:
                if max(B)>=n+1: continue
                for own in (tuple((1,B.index(v)) if v in B else (0,0) for v in range(n)),(h,)*n):
                    idx=lambda a,b: next((i for i,e in enumerate(G) if set(e)=={a,b}),0)
                    P=tuple(((B[a],B[b]),(idx(B[a],B[b]),)) for a,b in pp); out.append((n,G,mode,(B,P,own)))
                    out.append((n,G,mode,(B,(((B[0],B[pp[0][1]]),h),)+P[1:],own)));out.append((n,G,mode,(B,(h,)+P[1:],own)));out.append((n,G,mode,(B,P[1:],own)))
                    P0=tuple(((B[a],),()) for a,b in pp); out.append((n,G,mode,(B,P0,own)))
                    P1=(((B[0],)*2,(0,)),)*len(pp); out.append((n,G,mode,(B,P1,own)))
    return out
if __name__=='__main__':
    e=Eng();e.cmd('steps 30000');e.cmd('lcap 7');rng=random.Random(7);un=json.load(open(WORK+'/unnoticed.json'));t=time.time()
    P=problems()+small_kur();P.sort(key=lambda v:len(th(v)))
    FK=[]
    for n,E in ((5,list(P5)),(6,list(P33))):
        for i,R in enumerate(cyclic(n,E)):
            if i%(131 if n==5 else 5)==0: FK+=list(fakes(n,E,R,rng))
    base=[honest(n,E)[0] for n,m in ((1,1),(2,1),(1,2),(2,2),(3,2),(3,3)) for E in multigraphs(n,m)]+[kcert(5,list(P5),1,range(5),P5),kcert(7,[(0,5),(5,6),(6,1)]+list(P5)[1:],1,range(5),((0,5,6,1),)+P5[1:])]
    ED=[put(v,p,x) for v in base for p,x in edits(v,rng)];PS=pseudo();print('pseudo',len(PS));ED.sort(key=lambda v:len(tx(v)));ED=ED[:20000]+[v for v in ED[20000:] if rng.random()<.1]
    allv=ED+FK+PS;MS=[z for n_,E_ in ((1,[(0,0),(0,0)]),(2,[(0,1)]*3)) for R_ in cyclic(n_,E_) if not spherical(n_,E_,R_) for z in fakes(n_,E_,R_,rng)];allv+=MS;val=[valid(v) for v in allv];orig={}
    print('problems',len(P),'concrete',len(allv),round(time.time()-t),flush=True)
    capd=0;ref=[e.lazy(th(v),40,3000) for v in P];q=[i for i,r in enumerate(ref) if not r['limit']];print('dropped as too big',len(P)-len(q));P=[P[i] for i in q];ref=[ref[i] for i in q];print('reference leaves',sum(r['leaves'] for r in ref),'limit',sum(r['limit'] for r in ref),round(time.time()-t),flush=True)
    res=[]
    for n,s,x,k,arm in un:
        e.mut(n,s,arm);best=None;bestfalse=None;diff=0;lim=0;bad=0
        def cons(v):
            global best,bestfalse
        grp=0 if n in KUR else 2 if n in ('check','edgeValid','edgesValid','eq','nextIndex') else 1
        for v,rr in zip(P,ref):
            if bestfalse is not None: break
            mo=v[2] if isinstance(v,tuple) and not isinstance(v,H) else h
            if not isinstance(mo,H) and grp!=2 and (mo==0)!=(grp==1): continue
            r=e.lazy(th(v),40,5000);lim+=r['limit'];bad+=r['unhandled']
            a={q:c for q,c in r['out'].items() if q[:6]=='planar'};b={q:c for q,c in rr['out'].items() if q[:6]=='planar'}
            if a!=b or r['acc']!=rr['acc']:
                diff+=1
                for l in r['acc']:
                    for kk in range(3 if 'SLACK' in l else 1):
                        w=back(l.split(None,2)[2],kk)
                        if valid(w): continue
                        if best is not None and len(tx(w))>=len(tx(best)) and (bestfalse is not None or not false_claim(w)): continue
                        if ok(e.run(w)):
                            if best is None or len(tx(w))<len(tx(best)): best=w
                            if false_claim(w)==True and (bestfalse is None or len(tx(w))<len(tx(bestfalse))): bestfalse=w
        for w,g,r in zip(allv,val,e.many(allv)):
            if ok(r) and not g:
                if best is None or len(tx(w))<len(tx(best)): best=w
                if false_claim(w)==True and (bestfalse is None or len(tx(w))<len(tx(bestfalse))): bestfalse=w
        res.append(dict(d=n,s=s,test=x,kind=k,arm=arm,differs=diff,limit=lim,unhandled=bad,invalid=best and tx(best),false_claim=bestfalse and tx(bestfalse)))
        print(n,s,'|',x,'| differing boxes',diff,'unhandled',bad,'limit',lim,'| invalid:',best and tx(best)[:260],'| FALSE CLAIM:',bestfalse and tx(bestfalse)[:400],round(time.time()-t),flush=True)
        json.dump(res,open(WORK+'/witness.json','w'))
