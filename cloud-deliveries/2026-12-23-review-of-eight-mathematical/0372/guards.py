"""Take each guard away, one at a time. usage: guards.py SRC part/parts [native]
A guard = one refusing branch: a case_of branch that is the literal false (or, in the two inner negations, true).
 'branch' = that branch gets a copy of the accepting one; 'whole' = the test is still computed and thrown away.
For each: which of the author's 250 panel inputs and 6 reader starts change verdict; then the smallest input of a
fixed list of ours that is refused by the program and accepted by the changed one."""
from common import *
import copy,itertools,random
from small import wellformed,rows,game,mutate
def tup(x): return tuple(map(tup,x)) if type(x) is list else x
def variants():
    for d,x in PROGRAM['definitions'].items():
        S=x['sites']
        isf=lambda k,v='false': S[k]==['literal',v]
        for s,e in S.items():
            if e[0]!='case_of': continue
            br=dict(map(tuple,e[3])); bad=[c for c,k in br.items() if isf(k)]
            if not bad: continue
            neg=e[2]=='truth' and bad==[1] and isf(br[0],'true')          # inner negation in allDraw
            if d in('eq','lt','le'): pairs=[(c,None) for c in bad]
            elif e[2]=='order': pairs=[(c,None) for c in bad]
            else: pairs=[(c,br[1-c]) for c in bad]
            for c,acc in pairs:
                yield f'{d}.{s}/{c}',d,s,c,acc,'branch'
                if e[2]=='truth': yield f'{d}.{s} whole',d,s,c,acc,'whole'
def build(d,s,c,acc,mode):
    A=copy.deepcopy(PROGRAM); S=A['definitions'][d]['sites']; e=S[s]
    if mode=='whole': S[s]=['let',e[1],acc]; return prune(A,d)
    if acc is None: S[dict(map(tuple,e[3]))[c]]=['literal','true']; return A
    ren={}
    def cp(k):
        q='g'+k; ren[k]=q; x=copy.deepcopy(S[k]); 
        def sub(k): return cp(k)
        t=x[0]
        if t in('call','prim'): x[2]=[sub(j) for j in x[2]]
        elif t in('get','let'): x[1]=sub(x[1]); x[2]=sub(x[2])
        elif t=='length': x[1]=sub(x[1])
        elif t=='case': x[3]=sub(x[3])
        elif t=='case_of': x[1]=sub(x[1]); x[3]=[[i,sub(j)] for i,j in x[3]]; x[4]=x[4] and sub(x[4])
        elif t=='local' and x[1].startswith(d+'.') and x[1][len(d)+1:] in ren: x[1]=d+'.'+ren[x[1][len(d)+1:]]
        S[q]=x; return q
    old=[k for i,k in e[3] if i==c][0]; new=cp(acc); S[s][3]=[[i,new if i==c else k] for i,k in e[3]]; del S[old]
    return A
def prune(A,d):
    S=A['definitions'][d]['sites']; keep=[]
    def go(k):
        keep.append(k); x=S[k]; t=x[0]
        for j in (x[2] if t in('call','prim') else x[1:3] if t in('get','let') else [x[1]] if t=='length' else [x[3]] if t=='case' else [x[1]]+[j for i,j in x[3]]+([x[4]] if x[4] else []) if t=='case_of' else []): go(j)
    go(A['definitions'][d]['root'])
    A['definitions'][d]['sites']={k:v for k,v in S.items() if k in keep}; return A
def corpus():
    out={}; big=10**6
    def put(x,rank): out.setdefault(x,rank)
    # lies on well-formed games, n=1,2 whole certificate box, wrong claims
    for n in (1,2):
        for R in itertools.product(rows(n),repeat=n):
            V=values(R); C=cert(R,V)
            for s in range(n+1):
                for w in (0,1,2,3,4): put((R,C,s,w),n)
            for i in range(n):
                for q in itertools.product(range(5),range(n+2),range(n+2)):
                    D=C[:i]+(q,)+C[i+1:]
                    for w in {q[0],V[0]}: put((R,D,0,w),n)
                for q in ((),C[i][:2],C[i]+(0,),((),0,n),(V[i],(),n),(V[i],0,()),7): put((R,C[:i]+(q,)+C[i+1:],0,V[0]),n)
                for q in ((),R[i][:2],R[i]+(0,),((),)+R[i][1:],(R[i][0],(),R[i][2]),R[i][:2]+(0,),R[i][:2]+(NONE,)):
                    X=R[:i]+(q,)+R[i+1:]; put((X,C,0,V[0]),n)
            for x in ((R,C[:-1],0,V[0]),(R,C+C[:1],0,V[0]),(R,C,0),(R,C,0,V[0],0),(R,C,(),V[0]),(R,C,0,()),(R,3,0,V[0]),(3,C,0,V[0])): put(x,n)
            for a,b in itertools.product((1,2,3),repeat=2): # full label lies, good ranks
                if n==2:
                    for r in ((1,0,1,0),(1,1,1,1),(1,2,1,2),(2,0,1,0),(1,0,2,0),(1,0,0,2),(0,0,0,0),(0,1,0,1),(2,0,1,2),(1,2,2,0),(2,1,1,1)): put((R,((a,r[0],r[1]),(b,r[2],r[3])),0,a),n)
    put(((),(),0,1),0)
    # malformed rows, n=1..2, with every certificate row
    for n in (1,2):
        for r in itertools.product((0,1,2,3),range(5),[(),(0,),(1,),(0,0),(1,0),(1,1),(0,1),(2,),(0,2),((),)]):
            for tail in ([()] if n==1 else [((1,1,()),),((2,2,()),),((2,3,()),)]):
                R=(r,)+tail; T=tuple((x[1],0,n) for x in tail)
                for q in itertools.product((1,2,3),range(n+1),range(n+1)): put((R,(q,)+T,0,q[0]),n)
    rnd=random.Random(3)
    for z in range(8000):
        n=rnd.randrange(3,6); R=game(rnd,n); V=values(R); s=rnd.randrange(n); x=(R,cert(R,V),s,V[s])
        for _ in range(rnd.randrange(1,3)): x=mutate(x,rnd)
        put(x,n)
    return out
size=lambda x:(len(json.dumps(x,default=str)))
def kind(x):
    try: R,C,s,w=x
    except Exception: return 'malformed input'
    if type(R) is not tuple or not wellformed(R): return 'malformed graph'
    if type(s) is int and s<len(R) and w in (1,2,3): return 'true claim, faulty evidence' if values(R)[s]==w else 'FALSE CLAIM'
    return 'malformed start or claim'
if __name__=='__main__':
    P=prog(); X=corpus(); refused=[x for x in X if not verdict(P.run(x))]; bad=[x for x in X if verdict(P.run(x)) and kind(x)!='true claim, faulty evidence']; assert not bad
    refused.sort(key=lambda x:(X[x],size(x)))
    print('our list',len(X),'refused by the program',len(refused),flush=True)
    pan=[(r['key'],tup(r['input'])) for r in json.load(open(os.path.join(SRC,'restored','PANEL.json')))]
    for f in ('falseP1','falseP2','wrongclaim','draw','P1win','P2win'): D=json.load(open(os.path.join(SRC,'reader',f+'.json'))); pan.append(('reader/'+f,decode(D['pool'],D['admissions'][D['offered'][0]])))
    pan=[(k,v,P.run(v)[:2]) for k,v in pan if k!='tic-tac-toe-full']
    n=miss=0; tot={}
    part,parts=map(int,sys.argv[2].split('/'))
    for name,d,s,c,acc,mode in list(variants())[part::parts]:
        A=build(d,s,c,acc,mode); Q=prog(A); n+=1
        no=[k for k,v,r in pan if Q.run(v,10**7)[:2]!=r]
        first={}
        for x in refused:
            if verdict(Q.run(x,10**6)):
                k=kind(x)
                if k not in first: first[k]=x
                if k=='FALSE CLAIM': break
        worst='FALSE CLAIM' if 'FALSE CLAIM' in first else next(iter(first),'nothing found')
        w=first.get(worst); tot[(worst,'author sees' if no else 'author misses')]=tot.get((worst,'author sees' if no else 'author misses'),0)+1
        line=f'{name:26} author: {len(no)} {no[:1]}  | {worst}: {w}'
        if 'native' in sys.argv and not no and w is not None:
            a=e3.native(doc(w,program=A)); b=e3.native(doc(w)); line+=f'  native changed {a[0]} {a[1]}, unchanged {b[1]}'
        print(line,flush=True)
    print(n,tot)
