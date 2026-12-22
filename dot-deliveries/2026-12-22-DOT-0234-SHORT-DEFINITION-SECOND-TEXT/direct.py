"""Author A: direct evaluator, local exception propagation and ordered recursion."""
from common import *
def bits(x): return max(1,x.bit_length())
def h(x): return bits(x) if type(x)==int else 1
class Jump:
    def __init__(self,args,oid,loc): self.args=args;self.oid=oid;self.loc=loc
class Direct:
    def __init__(self,s):
        self.s=s; self.K=s['grant']; self.trace=[]; self.names=seed_a(s); self.inv={n:v for v,n in self.names.items()}
        self.vis=Counter();self.ready=Counter();self.ordinal=0;self.fresh=1;self.act=0;self.used=set();self.sample=None
    def put(self,kind,**kw): self.trace.append({'kind':kind,**kw})
    def locus(self,d,o,a):
        self.vis[d,o]+=1;return d,o,self.vis[d,o],a
    def value(self,ref): return self.inv[ref[0]]
    def event(self,d,o,a,op,ops,q,effect,form=False,assign=False,interval=None,witness=None):
        loc=self.locus(d,o,a);W,C=self.K;w,c=q
        r={'kind':'event','loc':loc,'op':op,'operands':ops,'pre':self.K,'request':q,'debit':(0,0),'post':self.K,'phases':['Quote','WorkCheck' if c in (None,0) else 'PairCheck'],'holds':[],'releases':[]}
        if assign:
            ids=[origin(p[1]) for p in ops]
            assert len(ids)==len(set(ids)) and all(1<=i<=self.ordinal and i not in self.used for i in ids)
            self.used.update(ids);r['assignments']=ids
        def cut(axis):
            self.trace.append(r);raise End('cut',loc=loc,axis=axis,prefix=self.ordinal)
        dw=max(0,w-W)
        if c is None:
            if dw:
                lo,hi=interval;dl,dh=max(0,lo-C),max(0,hi-C)
                r['width']=(lo,hi);r['deficits']=(dw,dl if dl==dh else None)
                if lo==hi:r['request']=(w,lo)
                cut('work')
            r['phases']+=['WorkHold','Size'];r['holds'].append((w,0))
            v=effect();c=bits(v);r['request']=(w,c);r['measured_width']=c
            if c>C:
                r['phases']+=['ConstructionCheck','Release'];r['releases'].append((w,0));r['deficits']=(0,c-C);cut('construction')
        else:
            r['deficits']=(dw,max(0,c-C))
            if dw or c>C:cut('work' if dw else 'construction')
            v=effect()
        r['deficits']=(0,0);r['phases']+=['FullHold','Stage','Commit'];r['holds'].append((w,c))
        if witness is not None:r['witness']=witness()
        if form:
            hit=v in self.names
            if not hit:
                self.names[v]=('formed',self.fresh);self.inv[self.names[v]]=v;self.fresh+=1
            result=self.names[v];r['formed']=(result,v,hit)
        else:result=v;r['effect']=v
        self.K=(W-w,C-c);self.ordinal+=1;r.update(debit=(w,c),post=self.K,ordinal=self.ordinal)
        if loc[:3]==self.s['select']:self.sample=((w,c),self.K)
        self.trace.append(r);return result,self.ordinal,loc
    def match(self,p,v,path,read,env):
        if p[0]=='var':env[p[1]]=self.names[v];return True
        read.append((path,self.names[v],'tag'))
        if not iscase(v) or (v[1],v[2])!=(p[1],p[2]):return False
        read.append((path,self.names[v[3]],'payload'))
        if not p[3]: return v[3]==EMPTY
        return self.match(p[3][0],v[3],path+(0,),read,env)
    def launch(self,d,args,creator,incoming,top=False):
        self.act+=1;a=self.act
        self.put('transfer',definition=d,activation=a,incoming=incoming,creator=creator,args=args)
        first=None
        while True:
            df=self.s['defs'][d]
            if 'body'in df:
                root=df['body'];env={d+'.'+p:ref[0] for p,ref in zip(df['params'],args)}
            else:
                attempts=[];selected=None
                for i,(ps,body) in enumerate(df['rules']):
                    tentative={};reads=[];bad=None
                    for j,(p,ref) in enumerate(zip(ps,args),1):
                        if not self.match(p,self.value(ref),(j,),reads,tentative):bad=j;break
                    attempts.append((i,bad,reads,tentative.copy()))
                    if bad is None:selected=i;root=body;break
                env={} if selected is None else {f'{d}.r{selected}.{k}':v for k,v in tentative.items()}
                self.put('matcher',definition=d,activation=a,incoming=incoming,attempts=attempts,selected=selected,bindings=env)
                if selected is None:raise End('failure',loc=incoming,prefix=self.ordinal,definition=d,args=[self.value(ref) for ref in args],held=[])
            result=self.E(d,root,env,a,True)
            if not isinstance(result,Jump):
                return result[0],(first or result[1]) if top else creator
            if first is None:first=result.oid
            old=a;self.act+=1;a=self.act;args=result.args;incoming=result.loc
            self.put('replacement',definition=d,old=old,activation=a,incoming=incoming,creator=creator,args=args)
    def guards(self,d,o,a,ops,target,checks):
        if not checks:return
        self.ready[d,o]+=1;trigger=(d,o,self.ready[d,o],a)
        self.put('guard-ready',trigger=trigger,target=target,args=ops)
        for label,test,pos in checks:
            sub=tuple(ops[i] for i in pos);site=o+'@'+label
            self.put('guard-reached',trigger=trigger,check=label,test=test,reused=sub)
            paid=False
            try:
                binds=tuple((test+'.'+p,v[0]) for p,v in zip(self.s['defs'][test]['params'],sub))
                _,oid,l=self.event(d,site,a,'test-call',sub,(1,0),lambda:binds);paid=True
                ans=self.launch(test,sub,oid,l);v=self.value(ans)
            except End as e:
                kind=e.record['kind']
                status=('unpaid' if not paid else 'cut-in-test') if kind=='cut' else ('test-failed' if kind in ('failure','guard-failure') else 'outside')
                self.put('guard-state',trigger=trigger,check=label,test=test,status=status,original=e.record['loc'])
                raise
            if v not in (YES,NO):
                # Domain classification only; no invented evaluator outcome or projection.
                self.put('guard-state',trigger=trigger,check=label,test=test,status='outside',original=l)
                raise End('outside',loc=l,reason='nontruth test return',prefix=self.ordinal)
            self.put('guard-state',trigger=trigger,check=label,test=test,status='accept' if v==YES else 'reject',original=l)
            if v==NO:raise End('guard-failure',loc=l,prefix=self.ordinal,definition=target,guard=label,args=[self.value(ref) for ref in ops],held=[])
    def E(self,d,n,e,a,tail=False):
        o,k,*v=n
        if k=='literal':return self.event(d,o,a,k,(),(1,0),lambda:self.names[self.s['pool'][v[0]]])[:2]
        if k=='local':return self.event(d,o,a,k,(),(1,0),lambda:e[v[0]])[:2]
        if k=='let':
            r=self.E(d,v[0],e,a);b=d+'.'+o;self.put('let',loc=(d,o,a),binder=b,obtained=r)
            return self.E(d,v[1],{**e,b:r[0]},a,tail)
        if k=='analysis':
            l=self.locus(d,o,a);self.put('analysis-enter',loc=l,choice=v[1])
            try:q=self.E(d,v[0],e,a)
            except End as ex:
                if ex.record['kind']=='cut':self.put('analysis-cut',loc=l,original=ex.record['loc'])
                raise
            x=self.value(q)
            if not iscase(x) or x[1]!=v[1]:
                self.put('analysis-select',loc=l,subject=q,branch='outside',binder=None)
                return self.names[NONE],('bare',l,origin(q[1]))
            for j,(ordinal,body) in enumerate(v[2]):
                if x[2]==ordinal:
                    b=d+'.'+o+'.b'+str(j);ref=self.names[x[3]]
                    self.put('analysis-select',loc=l,subject=q,branch=j,binder=(b,ref))
                    return self.E(d,body,{**e,b:ref},a,tail)
            self.put('analysis-select',loc=l,subject=q,branch='else',binder=None)
            return self.E(d,v[3],e,a,tail)
        if k=='call':
            target,children,checks=v
            args=tuple(self.E(d,child,e,a) for child in children)
            self.guards(d,o,a,args,target,checks)
            binds=tuple((target+'.'+p,r[0]) for p,r in zip(self.s['defs'][target]['params'],args))
            try:_,oid,l=self.event(d,o,a,k,args,(1,0),lambda:binds,assign=True)
            except End as ex:
                if 'rules'in self.s['defs'][target]:self.put('matcher-unreached',target=target,loc=ex.record['loc'])
                raise
            return Jump(args,oid,l) if target==d and tail else self.launch(target,args,oid,l)
        children=v[0] if k=='tuple' else (v[2],) if k=='case' else v
        ops=tuple(self.E(d,x,e,a) for x in children);val=tuple(self.value(x) for x in ops)
        if k=='tuple':return self.event(d,o,a,k,ops,(sum(map(h,val))+len(val)+1,len(val)+1),lambda:tup(*val),form=True)[:2]
        if k=='case':return self.event(d,o,a,k,ops,(h(val[0])+2,2),lambda:tag(v[0],v[1],val[0]),form=True)[:2]
        if k=='length':
            x=val[0]
            if istuple(x):
                j=len(x[1]);return self.event(d,o,a,k,ops,(1+bits(j),bits(j)),lambda:j,form=True)[:2]
            return self.event(d,o,a,k+'.wrong-kind',ops,(h(x)+1,0),lambda:self.names[NONE])[:2]
        x,y=val;w=h(x)+h(y)+1
        if k=='get':
            if istuple(x) and type(y)==int:
                j=len(x[1]);return self.event(d,o,a,k,ops,(w,0),lambda:self.names[x[1][y] if y<j else NONE],witness=lambda:(y,j,y<j,j==0 or bits(y)>bits(j)))[:2]
            return self.event(d,o,a,k,ops,(w,0),lambda:self.names[NONE])[:2]
        if type(x)!=int or type(y)!=int:return self.event(d,o,a,k+'.wrong-kind',ops,(w,0),lambda:self.names[NONE])[:2]
        u,b=bits(x),bits(y);m=max(u,b);p=bits(2*(u+b+2))
        if k=='compare':
            def witness():
                reads=[]
                if u==b:
                    for i in range(m-1,-1,-1):
                        z=((x>>i)&1,(y>>i)&1);reads.append((i,*z))
                        if z[0]!=z[1]:break
                return ('digits' if u==b else 'width',(u,b),reads)
            return self.event(d,o,a,k,ops,(u+b+4+4*p+(2*m if u==b else 0),2),lambda:tag('order',int(x>=y)+int(x>y)),form=True,witness=witness)[:2]
        if k=='add':
            return self.event(d,o,a,k,ops,(u+b+3*(m+1)+4*p,None),lambda:x+y,form=True,interval=(m+1,m+1) if u==b and u>=2 else (m,m+1))[:2]
        assert k=='sub'
        lo,hi=(1,1) if u<b else (1,max(1,u-1)) if u==b else (1,u) if u==b+1 else (u-1,u)
        return self.event(d,o,a,k,ops,(u+b+u+4*p+2*(m+1),None),lambda:max(0,x-y),form=True,interval=(lo,hi))[:2]
    def run(self):
        d='d';arg=((self.names[self.s['input']],None),)
        try:
            _,oid,l=self.event(d,'entry',None,'entry',arg,(1,0),lambda:((d+'.'+self.s['defs'][d]['params'][0],arg[0][0]),))
            r=self.launch(d,arg,oid,l,True);end={'kind':'return','name':r[0],'origin':r[1],'value':self.value(r)}
        except End as e:end=e.record
        o,l=observation(end,self.K,self.sample)
        return to_json({'record_status':'outside' if end['kind']=='outside' else 'record','trace':self.trace,'end':end,'paid':tuple(x-y for x,y in zip(self.s['grant'],self.K)),'remaining':self.K,'ordinary':o,'linked':l})
