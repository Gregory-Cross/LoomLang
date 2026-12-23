import random,json,sys; from e3 import *; from selfcheck import cmp
from collections import Counter
def gen(R):
    defs={}; names=['m','f','g']; ar={'m':1,'f':R.randint(1,3),'g':R.randint(1,2)}
    lits=['0','1','2','3','9','e','no','t2','cs']
    pool={'0':0,'1':1,'2':2,'3':3,'9':900,'e':['tuple',[]],'no':['case','option',2,0,'e'],'t2':['tuple',['3','e']],'cs':['case','order',3,2,'2']}
    for di,d in enumerate(names):
        S={}; cnt=[0]
        def site(e): cnt[0]+=1; k=f"s{cnt[0]}"; S[k]=e; return k
        def ex(env,dep,prim=False,tail=False):
            ops=['local','literal'] if dep<=0 else ['local','literal','prim','prim','tuple','get','length','case','call','let']+([] if prim else ['case_of','case_of'])
            o=R.choice(ops)
            if o=='call' and not names[di+1:] : o='prim'
            if o=='local': return site(['local',R.choice(env)])
            if o=='literal': return site(['literal',R.choice(lits)])
            if o=='prim': return site(['prim',R.choice(['add','sub','compare']),[ex(env,dep-1,True),ex(env,dep-1,True)]])
            if o=='tuple': return site(['tuple',[ex(env,dep-1) for _ in range(R.randint(0,3))]])
            if o=='length': return site(['length',ex(env,dep-1,True)])
            if o=='get': return site(['get',ex(env,dep-1,True),ex(env,dep-1,True)])
            if o=='case': c=R.choice([('option',2),('order',3),('col',4)]); return site(['case',c[0],R.randrange(c[1]),ex(env,dep-1)])
            if o=='call': f=R.choice(names[di+1:]); return site(['call',f,[ex(env,dep-1) for _ in range(ar[f])]])
            if o=='let': k=site(None); a=ex(env,dep-1); S[k]=['let',a,ex(env+[f"{d}.{k}"],dep-1,prim)]; return k
            if o=='case_of':
                k=site(None); c=R.choice([('option',2),('order',3),('truth',2)]); a=ex(env,dep-1)
                tags=R.sample(range(c[1]),R.randint(0,c[1])); br=[[t,ex(env+[f"{d}.{k}.b{i}"],dep-1)] for i,t in enumerate(tags)]
                S[k]=['case_of',a,c[0],br,ex(env,dep-1) if len(tags)<c[1] or R.random()<.3 else None]; return k
        ps=[f"p{i}" for i in range(ar[d])]
        if d=='g' or R.random()<.7 and d!='m':
            rules=[]
            for r in range(R.randint(1,3)):
                vs=[]
                def pat(z):
                    if R.random()<.5 or z==0: vs.append(f"v{len(vs)}"); return ['var',vs[-1]]
                    c=R.choice([('option',2),('order',3)]); return ['con',c[0],R.randrange(c[1]),[pat(z-1)] if R.random()<.6 else []]
                pats=[pat(2) for _ in ps]
                env=[f"{d}.r{r}.{v}" for v in vs]
                rules.append({'patterns':pats,'body':ex(env,2) if env else site(['literal',R.choice(lits)])})
            defs[d]={'parameters':ps,'rules':rules,'sites':S}
        else:
            root=ex([f"{d}.{p}" for p in ps],3); defs[d]={'parameters':ps,'root':root,'sites':S}
    return {'entry':'m','definitions':defs},pool,[['col',4]]
def val(R,z=2):
    x=R.random()
    if x<.5 or z==0: return R.choice([0,1,2,3,7,R.getrandbits(R.randint(1,90))])
    if x<.75: return tuple(val(R,z-1) for _ in range(R.randint(0,3)))
    return Case(*R.choice([('option',0),('option',1),('order',1),('order',2),('col',3)]),val(R,z-1))
if __name__=='__main__':
    R=random.Random(int(sys.argv[1])); c=Counter()
    for i in range(int(sys.argv[2])):
        p,pool,dec=gen(R); v=val(R); big=R.random()<.6
        d=start(p,pool,dec,v,10**6 if big else R.randint(0,120),10**6 if big else R.randint(0,12))
        a,b=cmp(d)
        if a[0] in('refused','pre-entry'): c[a[0],str(a[1])[:50]]+=1; continue
        c[a[0],a==b]+=1
        if a!=b and c['shown']<3: c['shown']+=1; print(json.dumps(d,ensure_ascii=False)[:1500],a,b)
    print(c)
