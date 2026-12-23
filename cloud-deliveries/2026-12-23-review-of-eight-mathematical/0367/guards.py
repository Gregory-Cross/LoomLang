"""(c) every refusing arm of every case_of and rule, one at a time and per site, replaced by the accepting continuation.
python3 guards.py FOLDER TOOLS SHARD SHARDS   A changed program can differ from the original only on inputs that reach the arm,
so the arms reached by each input are recorded once and each change is run on those inputs only."""
from cheats import *
import copy, time, gzip
T0=time.time()
defs=PROGRAM['definitions']
DATA={'mixed','add','cmp','ladder','nmul','mulmix','mul','dot','bridge','entryExpected','negz','changed','skip','minn','rootcount'}   # these give numbers, not verdicts
def un(x): return x if type(x) is int else Case(x['case'][0],x['case'][1],un(x['case'][2])) if type(x) is dict else tuple(map(un,x))
def sites():
    for d,D in defs.items():
        if d in DATA: continue
        S=D['sites']; zero=lambda s:S[s]==['literal','zero']
        for s,e in S.items():
            if e[0]!='case_of': continue
            no=[t for t,b in e[3] if zero(b)]; yes=[(t,b) for t,b in e[3] if not zero(b)]
            if not no: continue
            # accepting continuation: prefer the arm that is a plain 1, else the first other arm
            one=[b for t,b in yes if S[b]==['literal','one']] or [b for t,b in yes]
            yield d,s,no,one[0]
        for i,R in enumerate(D.get('rules') or []):
            if zero(R['body']): yield d,f'rule{i}',['rule'],None
def change(d,s,tags,to):
    defs2=dict(defs); D=defs2[d]=copy.deepcopy(defs[d]); S=D['sites']
    if to is None: i=int(s[4:]); S['ONE']=['literal','one']; D['rules'][i]['body']='ONE'
    else:
        S[s][3]=[[t,to if t in tags else b] for t,b in S[s][3]]
        # case content of the accepting arm belongs to its own arm: diagclaim's sign case
        if d=='diagclaim' and S[to][0]=='case_of' and S[s][2]=='zrow':
            def cp(q):
                e=S[q]
                if e[0]=='local': n=f'{q}_c'; S[n]=['local',e[1].replace(f'{d}.{s}.b0',f'{d}.{s}.b1')]; return n
                n=f'{q}_c'; f=lambda y:cp(y)
                if e[0]=='literal': S[n]=e
                elif e[0]=='case_of': S[n]=['case_of',f(e[1]),e[2],[[t,f(b)] for t,b in e[3]],None]
                elif e[0]=='call': S[n]=['call',e[1],[f(y) for y in e[2]]]
                elif e[0]=='prim': S[n]=['prim',e[1],[f(y) for y in e[2]]]
                elif e[0]=='get': S[n]=['get',f(e[1]),f(e[2])]
                elif e[0]=='length': S[n]=['length',f(e[1])]
                else: raise ValueError(e)
                for t,b in list(e[3]) if e[0]=='case_of' else []:
                    pass
                return n
            new=cp(to)
            # inner case_of sites were renamed, their contents are never used by name inside this copy
            S[s][3]=[[t,new if t in tags else b] for t,b in S[s][3]]
    return defs2
def bank():
    panel=json.load(open(os.path.join(FOLDER,'PANEL.json')))
    A=[('author:'+r['key'],un(r['input'])) for r in panel if r['expected'] is None]
    r1=os.path.join(FOLDER,'restored','reader','R1')
    for root,_,fs in os.walk(r1):
        for f in sorted(fs):
            if f.endswith('.json'):
                try: q=json.load(open(os.path.join(root,f))); x=e3.from_doc(q)[1]
                except Exception: continue
                if verdict(x)=='FALSE': A.append(('author:reader/'+f,x))
    rng=random.Random(5); B=[]
    for n in range(4):
        for c in all_complexes(n):
            for k,x in cheats(*c,rng,limit=9): B.append((k,x))
    for c in (cplx(4,(),[(0,1),(2,3)]),cplx(4,(),[(0,1),(0,2),(1,2),(2,3)]),cplx(4,(),[(0,1),(1,2),(2,3)]),cplx(4,(),[(0,1),(0,2),(1,3),(2,3)]),cplx(4,[(0,1,2)],[(2,3)]),cplx(4,[(0,1,2),(1,2,3)]),cplx(4,[(0,1,2),(1,2,3)],[(0,3)]),cplx(4,combinations(range(4),3)),cplx(4,(),combinations(range(4),2)),cplx(4,[(0,1,2)],[(0,3),(1,3)]),cplx(4,[(1,2,3)],[(0,1),(0,2)]),cplx(5,combinations(range(4),3),[(0,4),(1,4)]),cplx(5,[(0,3,4),(1,2,3)]),cplx(5,[(0,1,4),(0,2,3)])):
        for k,x in cheats(*c,rng,limit=5): B.append((k,x))
    for c in (cplx(3,(),[(0,1),(0,2),(1,2)]),cplx(3,[(0,1,2)]),cplx(4,[(0,1,2),(1,2,3)]),cplx(4,(),combinations(range(4),2)),cplx(4,combinations(range(4),3))):
        for _ in range(8):                               # other spanning forests, so that every order of edge and parent edge occurs
            for k,x in cheats(*c,rng,limit=4,F0=forest(c[0],c[1],rng)):
                if k.startswith(('forest','nontree','face','matrix')): B.append((k,x))
    N=named()
    for k in ('segment','ring','filled-triangle'):
        for ms in (0,9):
            x=build(*N[k],maxsteps=ms); B+=[('blind '+k,deep(x,p,y)) for p,y in singles(x)]
    for c in (cplx(6,RP2),):
        x=build(*c); B+=[(k+' RP2',put(x,8,cl)) for k,cl in claims(x[8])]+[(k+' RP2',y) for k,y in residual(x)]
        y=build(*c,maxsteps=7); B+=[(k+' RP2',w) for k,w in residual(y)]; B+=[(k+' RP2',w) for k,w in cheats(*c,rng,limit=1) if k.startswith(('step','matrix','forest-split'))]
    c=union((RP2,6),(RP2,6)); x=build(*c); L=[(k+' 2RP2',put(x,8,cl)) for k,cl in claims(x[8]) if 'torsion' in k]; B+=L[::3]+[(k+' 2RP2',y) for k,y in residual(x) if 'D-' in k][:6]
    c=union((RP2,6),moore(3)); x=build(*c); B+=[(k+' Z6',y) for k,y in residual(x) if 'D-is' in k or 'D-order' in k][:4]
    seen=set(); B=[b for b in B if not (b[1] in seen or seen.add(b[1]))]
    return A,B
if __name__=='__main__':
    import pickle; shard,shards=int(sys.argv[3]),int(sys.argv[4])
    cache=os.environ.get('BANK','')
    if cache and os.path.exists(cache): A,B=pickle.load(open(cache,'rb'))
    else:
        A,B=bank(); C=prog(cls=Cov)
        for D_ in (A,B):
            for i,(k,x) in enumerate(D_):
                C.hit.clear(); r=C.run(x,3*10**7); D_[i]=(k,x,frozenset((d,s,t) for d,s,t in C.hit if t!='none'),accepted(r),r[2])
        if cache: pickle.dump((A,B),open(cache,'wb'))
    if any(verdict(b[1])!='TRUE' for b in B if b[3]) or any(a[3] for a in A): print('THE PROGRAM ITSELF ACCEPTED A FALSE CLAIM')
    # rules: reached whenever the rule's definition gives 0; found by running, so all inputs
    print('author refusals',len(A),'own inputs',len(B),'accepted by the original among own',sum(b[3] for b in B),f'{time.time()-T0:.0f}s',flush=True)
    out=[]
    ALL=[g for g in sites()]
    jobs=[]
    for g in ALL:
        d,s,no,to=g
        if to is None: jobs.append((d,s,no,to))
        else: jobs.append((d,s,no,to))
    for j,(d,s,tags,to) in enumerate(jobs):
        if j%shards!=shard: continue
        reach=lambda b: to is None or any((d,s,t) in b[2] for t in tags)
        a=[b for b in A if reach(b)]; o=[b for b in B if reach(b)]
        if not a and not o: out.append((d,s,tags,0,0,0,0,{},None)); continue
        P=prog(change(d,s,tags,to)); n=0; who=None
        for k,x,_,_,_ in a:
            if accepted(P.run(x,3*10**6)): n+=1; who=who or k
        res={}; best=None
        for k,x,_,acc,_ in sorted(o,key=lambda b:b[4]):
            r=P.run(x,2*10**7)
            if accepted(r):
                v=verdict(x); res[v]=res.get(v,0)+1
                if v!='TRUE' and (best is None or ('FALSE'==v and best[1]!='FALSE')): best=(k,v,x)
        out.append((d,s,tags,len(a),n,len(o),0,res,best))
        if time.time()-T0>540: print('CAPPED at job',j,'of',len(jobs)); break
    for d,s,tags,na,n,no_,_,res,best in out:
        print(json.dumps(dict(d=d,s=s,arms=tags,author_reach=na,author_notice=n,own_reach=no_,own=res,best=[best[0],best[1],e3.show(best[2])] if best else None),ensure_ascii=False))
    print('jobs',len(out),f'{time.time()-T0:.0f}s')
