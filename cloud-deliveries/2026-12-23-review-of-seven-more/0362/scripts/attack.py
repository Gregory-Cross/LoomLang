"""Usage: attack.py PRICE_DIR EV_DIR. Hand-made false certificates against both author checkers, through JSON bytes and safe_cli's loader.
Part 1 edits every leaf and row of certificates of programs whose true cost range over the certified domain is known by trying the whole domain.
Accepted is allowed only if the claimed box still contains the true range (kernel B permits looser claims)."""
import sys,json,copy,collections,random
sys.path[:0]=[sys.argv[1],sys.argv[2]]
import gen,model,climb as K,proposer,checker_a,checker_b,kernel_a as A
from guard_io import loads,sha,Refused,Cap
raw=K.raw; CH={'A':checker_a,'B':checker_b}; T=collections.Counter(); acc=[]
def ask(ck,b,ctext):
    try: c=loads(ctext if isinstance(ctext,bytes) else json.dumps(ctext).encode())
    except Refused as e: return 'REFUSED','reader: '+str(e)
    except Cap as e: return 'UNKNOWN','reader: '+str(e)
    return CH[ck].verify(b,c)
def paths(x,p=()):
    yield p
    if isinstance(x,list):
        for i,y in enumerate(x): yield from paths(y,p+(i,))
    elif isinstance(x,dict):
        for k,y in x.items(): yield from paths(y,p+(k,))
def at(x,p):
    for k in p: x=x[k]
    return x
def edit(c,p,f):
    c=copy.deepcopy(c); q=at(c,p[:-1]); f(q,p[-1]); return c
def truth(d,cap=3000):
    A.reset(); D=A.start_args(d)[0]
    if K.size(D)>cap: return None
    P=[];H=[]
    for v in K.every(D):
        st,p,w,_=model.M(d,True).go(v); P.append(p); 
        if w: H.append(w)
    return [min(x) for x in zip(*P)],[max(x) for x in zip(*P)],(min(H),max(H)) if H else None
def fine(c,t):
    lo,hi=c['bounds']['prefix']; w=c['bounds']['result_width']
    return all(a<=b for a,b in zip(lo,t[0])) and all(a>=b for a,b in zip(hi,t[1])) and (t[2] is None or w and w[0]<=t[2][0] and w[1]>=t[2][1])
def leafedits(n0=9000):
    done=0
    for seed in range(n0,n0+400):
        if done>=60: break
        d,fam,g=gen.program(seed)
        if fam not in('rules','loop','calls','plain') or len(raw(d))>9000: continue
        try: t=truth(d); c=json.loads(json.dumps(proposer.build_b(raw(d))))
        except (model.Big,K.A.Unknown,K.B.Unknown,Cap): continue
        if t is None or len(json.dumps(c))>14000: continue
        done+=1; T['programs']+=1; b=raw(d)
        for arm in 'AB': assert arm=='A' or ask(arm,b,c)[0]=='CONDITIONAL'
        for p in list(paths(c)):
            if not p: continue
            x=at(c,p); E=[]
            if type(x) is int:
                E+=[('int-1',lambda q,k:q.__setitem__(k,q[k]-1)),('int+1',lambda q,k:q.__setitem__(k,q[k]+1)),('int->0',lambda q,k:q.__setitem__(k,0)),('int->bool',lambda q,k:q.__setitem__(k,bool(q[k]))),('int->float',lambda q,k:q.__setitem__(k,float(q[k])))]
            E+=[('->null',lambda q,k:q.__setitem__(k,None)),('delete',lambda q,k:q.__delitem__(k))]
            if isinstance(x,list) and x: E+=[('empty list',lambda q,k:q.__setitem__(k,[])),('double first',lambda q,k:q[k].append(copy.deepcopy(q[k][0])))]
            for name,f in E:
                m=edit(c,p,f)
                if m==c and name not in('int->bool','int->float'): continue
                for arm in 'AB':
                    s,_=ask(arm,b,m); 
                    if s!='CONDITIONAL': T[name,arm,s]+=1; continue
                    ok=fine(m,t) and name not in('int->bool','int->float'); T[name,arm,'accepted, still true' if ok else 'ACCEPTED FALSE']+=1
                    if name in('int-1','int+1','int->0') and (p[0]=='bounds' or 'summary' in p and p[p.index('summary')+1] in(1,2)):
                        low=(p[2] if p[0]=='bounds' and p[1]=='prefix' else p[-1] if p[0]=='bounds' else p[-2])==0; T['accepted price edit',arm,'looser' if low==(name!='int+1') else 'TIGHTER']+=1
                    if not ok: acc.append((seed,arm,name,p,m['bounds'],t))
leafedits()
# part 2: single stories
def story(name,b,c,ev=None):
    r={a:ask(a,b,c) for a in 'AB'}; print(f'{name:58}| A {r["A"][0]}: {r["A"][1][:38]} | B {r["B"][0]}: {r["B"][1][:44]}'+(f' | evaluator {ev}' if ev else '')); return r
def doc(defs,inp,extra=None,**kw):
    g=gen.G(0); g.defs=defs; d,_,_=gen.program(1); L=lambda v:g.ref(v)
    lits=extra or {}; pool={}
    for k,v in lits.items(): pool[k]=v
    d['pool']={'e':['tuple',[]],'n':['case','option',2,0,'e'],**pool}; d['builtin_pool']=['e','n']; d['admissions']={'h':inp}; d['program']={'entry':'main','definitions':defs}; d.update(kw); return d
main={'parameters':['p'],'root':'a','sites':{'a':['call','f',['b']],'b':['local','main.p']}}
ev=lambda d:(lambda r:(r['status'],r['paid'],r['commits'],r['stderr'][:60]))(K.loomrun.run(d))
L=lambda x:json.loads(json.dumps(x))
def pack(d,table,bounds,args=None): return {**L(proposer.pack(raw(d),'main',table[0]['args'],table,bounds))}
# f(x)=f(x)
spin=doc({'main':main,'f':{'parameters':['x'],'root':'a','sites':{'a':['call','f',['b']],'b':['local','f.x']}}},'i',{'i':5},grant={'W':50,'C':9})
R=[['n',4,7]]; row=lambda f,r,S,F=None,a=R,res=R:{'definition':f,'args':[a],'rank':r,'summary':[res,S,F]}
for rk in ((1,0),(0,0),(1,1),(255,254)):
    story('endless f(x)=f(x), ranks %s, claims W 5'%(rk,),raw(spin),pack(spin,[row('main',rk[0],[[4,0,4],[4,0,4]]),row('f',rk[1],[[2,0,2],[2,0,2]])],{'prefix':[[0,0,0],[5,0,5]],'result_width':[3,3]}),ev(spin)[:3])
story('endless, f row claims no outcome at all',raw(spin),pack(spin,[row('main',1,None,None,res=[]),row('f',0,None,None,res=[])],{'prefix':[[0,0,0],[1,0,1]],'result_width':None}))
try: proposer.build_a(raw(spin)); print('proposer A made one')
except A.Unknown as e: print('proposer on the endless program: UNKNOWN',e)
# a double-cost branch, claimed unreachable
br={'main':{'parameters':['p'],'root':'c','sites':{'c':['case_of','s','order',[[0,'x'],[1,'y']],'z'],'s':['prim','compare',['l','k']],'l':['local','main.p'],'k':['literal','five'],'x':['literal','e'],'y':['literal','e'],'z':['prim','add',['l2','l3']],'l2':['local','main.p'],'l3':['local','main.p']}}}
bd=doc(br,'i',{'i':4,'five':5}); good=L(proposer.build_b(raw(bd))); story('branch program, true certificate',raw(bd),good,ev(bd)[:3])
cheap=copy.deepcopy(good); s=cheap['table'][0]['summary']; s[0]=[['t',[]]]; s[1][1]=list(s[1][0]); cheap['bounds']['prefix'][1]=[s[1][0][0]+1,s[1][0][1],s[1][0][2]+1]; cheap['bounds']['prefix'][0]=cheap['bounds']['prefix'][1]; story('claims the dear branch is never reached',raw(bd),cheap)
# domain that lacks the offered input / foreign program / start / grant
two=doc({'main':main,'f':{'parameters':['x'],'root':'a','sites':{'a':['prim','add',['b','b']],'b':['local','f.x']}}},'i',{'i':5}); big=copy.deepcopy(two); big['pool']['i']=2000
c5=L(proposer.build_b(raw(two))); story('true certificate',raw(two),c5,ev(two)[:3]); story('same program, larger input, old certificate',raw(big),c5,ev(big)[:3])
x=copy.deepcopy(c5); x['document_sha256']=sha(raw(big)); story('  digest patched as well',raw(big),x)
y=copy.deepcopy(x); y['args']=L(A.start_args(big)); story('  digest and root arguments patched, rows old',raw(big),y)
o=copy.deepcopy(two); o['program']['definitions']['f']['sites']['a'][1]='sub'; x=copy.deepcopy(c5); x['document_sha256']=sha(raw(o)); story('  other program, digest patched',raw(o),x)
o=copy.deepcopy(two); o['start']='other'; story('  other start name',raw(o),c5)
o=copy.deepcopy(two); o['context']['descriptors']['hash']='0'*64; x=copy.deepcopy(c5); x['document_sha256']=sha(raw(o)); story('  other descriptor digest',raw(o),x)
o=copy.deepcopy(two); o['context']['descriptors']['profile']='a3a-pair'; x=copy.deepcopy(c5); x['document_sha256']=sha(raw(o)); story('  a3a-pair (22 rows, admitted by the evaluator)',raw(o),x,ev(o)[:3])
o=copy.deepcopy(two); o['grant']['W']=3; x=copy.deepcopy(c5); x['document_sha256']=sha(raw(o)); story('  small grant, full-run box claimed',raw(o),x,ev(o)[:3])
o=copy.deepcopy(two); o['grant']['W']=c5['bounds']['prefix'][1][0]-1; x=copy.deepcopy(c5); x['document_sha256']=sha(raw(o)); story('  grant one below the upper W, full box claimed',raw(o),x,ev(o)[:3])
x=copy.deepcopy(c5); x['table']=[t for t in x['table'] if t['definition']!='f']; story('reachable row left out',raw(two),x)
x=copy.deepcopy(c5); x['table']=[t for t in x['table'] if t['definition']!='main']; story('root row left out',raw(two),x)
x=copy.deepcopy(c5); [t.__setitem__('rank',0) for t in x['table']]; story('equal ranks',raw(two),x)
x=copy.deepcopy(c5); [t.__setitem__('rank',10**400) for t in x['table']]; story('rank 10^400',raw(two),x)
x=copy.deepcopy(c5); x['observer']='linked-exact'; story('observer linked-exact',raw(two),x)
x=copy.deepcopy(c5); x['condition']='unconditional'; story('condition text removed',raw(two),x)
t=json.dumps(c5)
story('duplicate key "bounds" (low one last)',raw(two),(t[:-1]+',"bounds":{"prefix":[[0,0,0],[1,0,1]],"result_width":[1,9]}}').encode())
story('true for 1',raw(two),t.replace('"rank": 1','"rank": true').encode()); story('1.0 for 1',raw(two),t.replace('"rank": 1','"rank": 1.0').encode()); story('1e0 for 1',raw(two),t.replace('"rank": 1','"rank": 1e0').encode())
story('NaN',raw(two),t.replace('"rank": 1','"rank": NaN').encode()); story('5,000-digit number',raw(two),t.replace('"rank": 1','"rank": 1'+'0'*5000).encode()); story('-0 as rank 0',raw(two),t.replace('"rank": 0','"rank": -0').encode())
story('trailing second document',raw(two),(t+t).encode())
# documents the checkers accept although no start exists (outside the theorem, INFERENCE: the user's premise)
def adm(name,d,b=None):
    b=b or raw(d)
    try: c=L(proposer.build_b(b))
    except Exception as e: print(name,'proposer:',type(e).__name__,e); return
    r=K.loomrun.run(b,key=d['batch']+'/'+d['start']); story(name,b,c,(r['status'],r['paid'],r['stderr'][:70]))
o=copy.deepcopy(two); o['program']['definitions']['main']['sites']['zz']=['literal','e']; adm('NOT A START: site off the tree',o)
o=copy.deepcopy(two); o['pool']['j']=5; adm('NOT A START: two labels, one value',o)
o=copy.deepcopy(two); o['admission_mode']='program-choice-roots'; adm('NOT A START: refused member',o)
o=copy.deepcopy(two); o['context']['schedule']={'selection':['f','nosite',1],'after':'hold','cause':'x'}; adm('NOT A START: schedule on unknown site',o)
o=copy.deepcopy(two); o['pool']['w']=['natural',3,'10']; adm('NOT A START: width and digits disagree',o)
adm('NOT A START: escape in a string',two,raw(two).replace(b'"R0362"',b'"R\\u00300362"'))
print(); [print(*(k if isinstance(k,tuple) else (k,)),v,sep=' | ') for k,v in sorted(T.items(),key=str)]
print('ACCEPTED FALSE',len(acc),acc[:4])
