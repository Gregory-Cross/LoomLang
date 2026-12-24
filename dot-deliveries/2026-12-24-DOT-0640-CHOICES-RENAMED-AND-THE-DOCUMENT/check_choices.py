"""Bounded document comparison, plain-body four-member program-document fragment incl. user choices.
No rewriting or execution. Require exact graph shape, definition/order and global
occurrence spelling bijection; do not admit malformed unused sites or rule bodies.
"""
import json,sys
class Different(ValueError): pass
def need(ok,why):
    if not ok: raise Different(why)
def bind(m,a,b):
    need(a not in m or m[a]==b,'inconsistent spelling')
    need(a in m or b not in m.values(),'merged spelling')
    m[a]=b
def compare(A,B):
    dm={'':''}; sm={'entry':'entry'}; bm={}
    need(set(A)==set(B)=={'program','pool','declarations','builtin_pool'},'outside program-document fragment')
    cm={x:x for x in ("option","order","truth")}
    counts={"option":2,"order":3,"truth":2}
    da,db=A["declarations"],B["declarations"]
    need(type(da)==type(db)==list and len(da)==len(db),"choice declaration shape")
    for (a,j),(b,k) in zip(da,db):
        need(type(a)==type(b)==str and a and b and not any(ch in ".(),⟨⟩" for ch in a+b),"choice name")
        need(type(j)==type(k)==int and j==k and j>0,"choice count")
        need(a not in counts and b not in cm.values(),"builtin collision or duplicate choice")
        bind(cm,a,b);counts[a]=j
    def need_choice(a,b,j,k):
        need(a in counts and cm.get(a)==b and j==k and type(j)==int and 0<=j<counts[a],"choice/tag mismatch")
    need(A["pool"].keys()==B["pool"].keys() and A["builtin_pool"]==B["builtin_pool"],"pool label mismatch")
    for name,x in A["pool"].items():
        y=B["pool"][name]
        if type(x)==type(y)==list and len(x)==len(y)==5 and x[0]==y[0]=="case":
            need_choice(x[1],y[1],x[3],y[3])
            need(x[2]==y[2]==counts[x[1]] and x[4]==y[4],"pool count/payload")
        else: need(x==y,"literal pool mismatch")
    # Only plain pair comparison; not reader authentication or complete admission.
    P,Q=A['program'],B['program']; D,E=P['definitions'],Q['definitions']
    need(P.keys()==Q.keys() and len(D)==len(E),'definition structure')
    for a,b in zip(D,E):bind(dm,a,b)
    need(dm[P['entry']]==Q['entry'],'entry mismatch')
    for a,b in zip(D,E):
        d,e=D[a],E[b]
        need(set(d)==set(e)=={'parameters','root','sites'},'outside plain fragment')
        need(len(d['parameters'])==len(e['parameters']) and len(d['sites'])==len(e['sites']),'arity/site count')
        env=list(zip((a+'.'+x for x in d['parameters']),(b+'.'+x for x in e['parameters'])))
        need(len({x for x,y in env})==len(env) and len({y for x,y in env})==len(env),'duplicate parameter')
        for x,y in env:bind(bm,x,y)
        visitedA=set();visitedB=set()
        def walk(s,t,ctx,active):
            need(s not in active,'cyclic site expression')
            bind(sm,s,t);visitedA.add(s);visitedB.add(t)
            x,y=d['sites'][s],e['sites'][t]
            need(x[0]==y[0],'operator mismatch')
            tag=x[0];active=active|{s}
            def child(u,v,c=ctx):walk(u,v,c,active)
            def vec(us,vs):
                need(len(us)==len(vs),'child arity')
                for u,v in zip(us,vs):child(u,v)
            if tag=='local':
                ix=[i for i,(u,v) in enumerate(ctx) if u==x[1]]
                iy=[i for i,(u,v) in enumerate(ctx) if v==y[1]]
                need(len(ix)==len(iy)==1 and ix==iy,'binder position mismatch')
            elif tag=='literal':need(x[1:]==y[1:],'literal label')
            elif tag=='let':
                child(x[1],y[1]);p,q=a+'.'+s,b+'.'+t
                bind(bm,p,q);child(x[2],y[2],[(p,q)]+ctx)
            elif tag=='call':
                need(dm.get(x[1])==y[1],'call target');vec(x[2],y[2])
            elif tag=='prim':need(x[1]==y[1],'primitive');vec(x[2],y[2])
            elif tag=='tuple':vec(x[1],y[1])
            elif tag=='case':
                need_choice(x[1],y[1],x[2],y[2]);child(x[3],y[3])
            elif tag=='case_of':
                need(x[2] in counts and cm.get(x[2])==y[2] and len(x[3])==len(y[3]),'analysis choice/arm count')
                child(x[1],y[1])
                for i,((j,u),(k,v)) in enumerate(zip(x[3],y[3])):
                    need_choice(x[2],y[2],j,k)
                    p,q=f'{a}.{s}.b{i}',f'{b}.{t}.b{i}';bind(bm,p,q);child(u,v,[(p,q)]+ctx)
                need((x[4] is None)==(y[4] is None),'else presence')
                if x[4] is not None:child(x[4],y[4])
            elif tag=='length':child(x[1],y[1])
            elif tag=='get':child(x[1],y[1]);child(x[2],y[2])
            else:raise Different('outside fragment')
        walk(d['root'],e['root'],env,set())
        need(visitedA==set(d['sites']) and visitedB==set(e['sites']),'unused site definition')
    return {'definition':dm,'occurrence':sm,'binder':bm,'choice':cm}
if __name__=='__main__':
    def once(pairs):
        out={}
        for key,value in pairs:
            need(key not in out,'duplicate JSON member');out[key]=value
        return out
    try: print(json.dumps({'same':True,'map':compare(*[json.load(open(p),object_pairs_hook=once) for p in sys.argv[1:]])}))
    except (Different,KeyError,IndexError,TypeError,ValueError) as e: print(json.dumps({'same':False,'reason':str(e)}))
