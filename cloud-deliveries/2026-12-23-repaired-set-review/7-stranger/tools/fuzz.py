# compares my evaluator with the built reference on mutated documents of the set. fuzz.py SECONDS SEED
import json,random,subprocess,sys,time,glob,os,re,collections,copy
W=sys.argv[1];REF=sys.argv[2];T=float(sys.argv[3]);rnd=random.Random(int(sys.argv[4]))
docs=[]
for f in sorted(glob.glob(W+'/E3/tests/documents/*.json')):
    b=open(f,'rb').read()[:-1]
    if len(b)<9000:
        try:
            x=json.loads(b);json.dumps(x,ensure_ascii=False).encode();docs.append((os.path.basename(f)[:-5],x))
        except Exception: pass
def places(x,p=()):
    out=[p]
    if isinstance(x,dict):
        for k in x: out+=places(x[k],p+(k,))
    elif isinstance(x,list):
        for i in range(len(x)): out+=places(x[i],p+(i,))
    return out
def at(x,p):
    for k in p: x=x[k]
    return x
def node(d,sites,vars):
    s=lambda:rnd.choice(sites)
    return rnd.choice([lambda:["local",rnd.choice(vars)],lambda:["literal",rnd.choice(list(d['pool'])or['n'])],lambda:["let",s(),s()],lambda:["tuple",[s()for _ in range(rnd.randrange(3))]],
      lambda:["case",rnd.choice(["option","order","truth","a"]),rnd.randrange(3),s()],lambda:["prim",rnd.choice(["add","sub","compare"]),[s(),s()]],lambda:["length",s()],lambda:["get",s(),s()],
      lambda:["case_of",s(),rnd.choice(["option","truth","a"]),[[i,s()]for i in range(rnd.randrange(3))],rnd.choice([None,s()])]])()
def fresh(d,depth,scope,sites,df,defs,k=[0]):
    k[0]+=1;n='q%d'%k[0]
    go=lambda sc=scope:fresh(d,depth-1,sc,sites,df,defs)
    c=rnd.random()
    if depth<=0 or c<.15:
        v=["local",rnd.choice(scope)] if scope and rnd.random()<.5 else ["literal",rnd.choice(list(d['pool']))]
    elif c<.25: v=["let",go(),go(scope+[df+'.'+n])]
    elif c<.37: v=["tuple",[go()for _ in range(rnd.randrange(4))]]
    elif c<.5: v=["case",*rnd.choice([("option",0),("option",1),("order",2),("truth",0),("truth",1)]),go()]
    elif c<.68: v=["prim",rnd.choice(["add","sub","compare"]),(lambda x:[x,x])(go()) if rnd.random()<.2 else [go(),go()]]
    elif c<.74: v=["length",go()]
    elif c<.8: v=["get",go(),go()]
    elif c<.9 and defs:
        t,a=rnd.choice(defs); v=["call",t,[go()for _ in range(a)]]
    else:
        ch,cn=rnd.choice([("option",2),("truth",2),("order",3)])
        nums=rnd.sample(range(cn),rnd.randrange(cn+1))
        v=["case_of",go(),ch,[[j,go(scope+['%s.%s.b%d'%(df,n,i)])]for i,j in enumerate(nums)],go() if len(nums)<cn or rnd.random()<.2 else None]
    sites[n]=v
    return n
def grown(d):
    d=copy.deepcopy(d)
    if not isinstance(d.get('pool'),dict): return d
    d['pool']={"n":rnd.randrange(9),"m":9+rnd.randrange(999),"t":["tuple",["n","m"]],"c":["case","option",2,1,"n"]}
    if rnd.random()<.4: d['pool']["e"]=["tuple",[]]
    if rnd.random()<.2: d['pool']["o"]=["case","option",2,0,"e"];d['pool']["e"]=["tuple",[]]
    d['admissions']={"h":rnd.choice(list(d['pool']))};d['offered']=["h"];d['declarations']=[]
    d['builtin_pool']=rnd.sample(list(d['pool']),rnd.randrange(2))
    fs=[('f',1),('g',2),('r',2)]
    D={}
    for i,(f,a) in enumerate(fs):
        ps=['u','w'][:a];s={}
        lower=fs[i+1:]+([(f,a)] if rnd.random()<.2 else [])
        if f=='r' and rnd.random()<.8:
            rules=[]
            for j in range(rnd.randrange(1,4)):
                vs=[]
                def pat(z):
                    if rnd.random()<.5 or z==0: vs.append('v%d'%len(vs));return ["var",vs[-1]]
                    ch,cn=rnd.choice([("option",2),("truth",2)])
                    return ["con",ch,rnd.randrange(cn),[pat(z-1)] if rnd.random()<.7 else []]
                P=[pat(2)for _ in range(a)]
                rules.append({"patterns":P,"body":fresh(d,2,['r.r%d.%s'%(j,v)for v in vs],s,f,lower)})
            D[f]={"parameters":ps,"sites":s,"rules":rules}
        else: 
            root=fresh(d,3,[f+'.'+p for p in ps],s,f,lower); D[f]={"parameters":ps,"sites":s,"root":root}
    s={};root=fresh(d,4,['d.p'],s,'d',fs)
    D['d']={"parameters":["p"],"sites":s,"root":root}
    d['program']={"entry":"d","definitions":D}
    q=rnd.choice(list(D));o=rnd.choice(list(D[q]['sites']))
    d['selection']=[q,o,1] if rnd.random()<.7 else ['d','entry',1]
    d['grant']={"W":rnd.choice([rnd.randrange(150),500]),"C":rnd.choice([rnd.randrange(12),99])}
    if not isinstance(d.get('context'),dict): return d
    d['context']['schedule']='no-external-interruption'
    if rnd.random()<.3:
        q=rnd.choice(list(D));o=rnd.choice(list(D[q]['sites']))
        d['context']['schedule']={"selection":[q,o,1+rnd.randrange(2)],"after":rnd.choice(["before-quote","hold","commit"]),"cause":"x"}
    return d
def mutate(d):
    d=copy.deepcopy(d)
    for _ in range(rnd.randrange(1,3)):
        ps=[p for p in places(d) if p]
        p=rnd.choice(ps);par=at(d,p[:-1]);k=p[-1];x=par[k];c=rnd.random()
        if c<.15:
            if isinstance(par,list): par.pop(k)
            else: del par[k]
        elif c<.3:
            par[k]=copy.deepcopy(at(d,rnd.choice(ps)))
        elif c<.4 and isinstance(par,list): par.insert(k,copy.deepcopy(x))
        elif isinstance(x,int) and not isinstance(x,bool): par[k]=max(0,rnd.choice([x+1,x-1,0,1,2,x*2+1,30]))
        elif isinstance(x,str): par[k]=rnd.choice([x+'q',x[:-1],x,'entry','option','order','d','h','n','a3a-pair','a3b-pair','a.b','⟨',''])
        elif isinstance(x,list): rnd.choice([lambda:x.reverse(),lambda:x.append(rnd.choice([0,'n',[],None])),lambda:x.clear()])()
        elif isinstance(x,dict) and x:
            a=rnd.choice(list(x)); y=rnd.choice([a+'z','entry','a.b']) ; x[y]=x.pop(a) if rnd.random()<.5 else copy.deepcopy(x[a])
        elif x is None: par[k]=rnd.choice(['x',0])
    return d
def bytemut(b):
    b=bytearray(b)
    i=rnd.randrange(len(b))
    c=rnd.random()
    v=rnd.choice(b'"\\{}[]:,0123456789n \n\x00\x1f\x80\xc0\xc2\xe0\xed\xa0\xf4\x90\xff')
    if c<.4: b[i]=v
    elif c<.7: b.insert(i,v)
    elif c<.9: del b[i]
    else: del b[i:]
    return bytes(b)
def key(b):
    try:
        d=json.loads(b);return d['batch']+'/'+d['start']
    except Exception: return 'x/x'
def ask(p,b,o):
    try: r=subprocess.run([p,key(b),o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=20,env={})
    except subprocess.TimeoutExpired: return 'timeout',b'',''
    return r.returncode,r.stdout,r.stderr.decode('utf-8','replace')
cnt=collections.Counter();bad=collections.OrderedDict();end=time.time()+T;n=0
while time.time()<end:
    name,d=rnd.choice(docs);kind=rnd.choice(['grown','grown','mut','mut','byte'])
    if kind=='byte': b=bytemut(json.dumps(d,ensure_ascii=False,separators=(',',':')).encode())
    else: b=json.dumps((grown if kind=='grown' else mutate)(d),ensure_ascii=False,separators=(',',':')).encode()
    if not b or b'\0' in key(b).encode('utf-8','replace'): continue
    o=rnd.choice(['ordinary','linked-exact']);n+=1
    x=ask(REF,b,o);y=ask(W+'/e3',b,o)
    if x[0]==0: e='report' if b'"pre-entry"' in x[1][:400] and x[1].count(b'\n')==1 else 'record'
    else: e='refusal'
    cnt[kind,e]+=1;why=None
    if x[0]!=y[0]: why='exit %s, mine %s: %s | %s'%(x[0],y[0],x[2].strip()[:140],y[2].strip()[:140])
    elif x[0]==0 and x[1]!=y[1]:
        l=[(p,q)for p,q in zip(x[1].split(b'\n'),y[1].split(b'\n'))if p!=q]
        p,q=l[0]if l else(b'',b'');i=next((i for i in range(min(len(p),len(q)))if p[i]!=q[i]),0)
        why='record: %s | %s'%(p[max(0,i-60):i+60],q[max(0,i-60):i+60])
    elif x[0]==2:
        for r in(r'at byte (\d+)',r'has (\d+) pre-entry'):
            m=re.search(r,x[2])
            if m and m.group(1) not in re.findall(r'\d+',y[2]): why='number: '+x[2].strip()[:150]+' | '+y[2].strip()[:120]
        if ('live primitive' in x[2])!=("can't stand there" in y[2]): why='stage: '+x[2].strip()[:150]+' | '+y[2].strip()[:120]
    if why:
        cnt['DIFFER']+=1
        k=re.sub(r'\d+|"[^"]*"|\b\w+\.\w+\b','#',why)[:110]
        if k not in bad:
            bad[k]=why;open(W+'/fuzz/%s-%d.json'%(sys.argv[4],len(bad)),'wb').write(b);print(len(bad),name,kind,o,why,flush=True)
print(n,dict(cnt))
