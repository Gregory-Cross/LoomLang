"""Each guard of each delivered graph replaced once by its accepting continuation. Which losses do the author's inputs see?
Decision by exact linear algebra on the guards that stay; every unsound one is shown by a run on a false input."""
from truth import *
from graphs import rank
import collections,copy
def cut(g,ss):
    h=copy.deepcopy(g); m=h['definitions']['main']; S=m['sites']
    def res(s):
        while s in ss: s=S[s][3][0][1]
        return s
    m['root']=res(m['root'])
    for k,e in S.items():
        if e[0]=='let': e[2]=res(e[2])
        if e[0]=='case_of': e[3][0][1]=res(e[3][0][1])
    keep=set()                                  # written sites must stay reachable
    def walk(s):
        while 1:
            keep.add(s); e=S[s]
            for x in {'get':e[1:3],'length':e[1:2],'let':e[1:2],'case_of':[e[1],e[4]] if e[0]=='case_of' else [],'prim':e[2] if e[0]=='prim' else []}.get(e[0],[]): walk(x)
            if e[0]=='let': s=e[2]
            elif e[0]=='case_of': s=e[3][0][1]
            else: return
    walk(m['root']); m['sites']={k:v for k,v in S.items() if k in keep}; return h
def author(f):
    """the author's inputs for this graph: PANEL.json, and the zero denominators of the supplement"""
    out=[]
    for x in load('PANEL.json'):
        if (x['family'],x['degree'],x['claimdegree'])==f: out.append((x['start'],x['expected'],tuple(() if v=='tuple' else NONE if v=='case' else v for v in x['values'])))
    if f in FAM: T=len(expected(f)[0]); v=valid(f); v[3:3+2*T]=[0]*(2*T); out.append(('zeroD-'+f[0],False,tuple(v)))
    return out
def names(f):
    den,basis,rows,base,norm=expected(f); L=len(valid(f)); 
    return ['length']+['kind %d'%i for i in range(L)]+['tag','base0','base1']+['D %d'%i for i in range(len(den))]+['row %d'%i for i in range(len(rows))]+(['Q %d'%i for i in range(f[2]+1)] if norm else [])
if __name__=='__main__':
    tot=collections.Counter(); show_=[]
    for f in FAM+PRICE:
        g=graph(f); G=guards(g); nm=names(f); assert len(G)==len(nm); T=Truth(f); v=valid(f); auth=author(f); base=runner(g)
        for nme,yes,a in auth: r=base.run(a); assert (r[1]==1 and type(r[1]) is int)==yes
        den,basis,rows,_,norm=expected(f); ps=3+2*len(den); qs=ps+2*len(basis); c=collections.Counter(); un=[]
        for (s,a_,b_),n in zip(G,nm):
            h=cut(g,{s}); p=runner(h); k=n.split()[0]; i=int(n.split()[1]) if ' ' in n else 0
            seen=any((lambda r:type(r[1]) is int and r[1]==1)(p.run(a))!=yes for _,yes,a in auth)
            w=list(v)
            if k=='length': w+=[0]
            elif k in('tag','base0','base1'): w[('tag','base0','base1').index(k)]+=1
            elif k=='D': w[3+2*i]+=1
            elif k=='Q': w[qs+2*i]+=1
            elif k=='row':
                rest=[r for j,(r,_) in enumerate(rows) if j!=i]
                assert rank(rest)==len(basis)   # the other rows already force the only solution
                w=None
            else:                              # the lane is read in another guard that adds or compares it with something else
                assert any(('fix' if 0 else 1) and i in set(x[0])|set(y[0]) and not(x==y) for t,x,y in G if t!=s); w=None
            if w is None:
                c['redundant',k,'seen' if seen else 'unseen']+=1
                if k=='kind':
                    for x in (NONE,(),Case('order',1,())):
                        u=list(v); u[i]=x; assert p.run(tuple(u))[1]==NONE
                continue
            r=p.run(tuple(w)); assert r[1]==1 and type(r[1]) is int and T.why(tuple(w))!='true' and base.run(tuple(w))[1]==0
            c['unsound',k,'seen' if seen else 'unseen']+=1
            if not seen: un.append(n); show_.append((f,s,n,w))
        kinds={G[i+1][0] for i in range(len(v))}; h=runner(cut(g,kinds))
        for i in range(len(v)):
            for x in (NONE,(),Case('order',1,()),Case('truth',1,())):
                u=list(v); u[i]=x; assert h.run(tuple(u))[1]==NONE
                j=3+((i-3)^1) if i>2 else i; u[j]=x; assert h.run(tuple(u))[1]==NONE
        full_=base.run(tuple(v))[2:4]; less=h.run(tuple(v))[2:4]
        print(*f,'| guards',len(G),'| unsound seen',sum(x for k,x in c.items() if k[0]=='unsound' and k[2]=='seen'),'unseen',len(un),un,'| redundant',sum(x for k,x in c.items() if k[0]=='redundant'),'| all kind guards cut: price',full_,'->',less); tot+=c
    for k,n in sorted(tot.items()): print(n,*k,sep=' | ')
    print('guards cut once:',sum(tot.values()))
    if os.environ.get('INPUTS'):
        with open(os.environ['INPUTS'],'w') as o: o.write('[\n'+',\n'.join(json.dumps({'graph':'checker-%s-d%d-q%d.json'%f,'guard':k,'site':s,'expected':0,'values':w}) for f,s,k,w in show_)+'\n]\n')
    if os.environ.get('NATIVE'):
        ok=n=0
        for f,s,k,w in show_:
            r=native(doc(cut(graph(f),{s}),tuple(w))); r0=native(doc(graph(f),tuple(w))); n+=1; ok+=r[:2]==('result','1') and r0[:2]==('result','0')
        print('unseen unsound losses confirmed by the reference evaluator (1 with the loss, 0 without):',ok,'of',n)
