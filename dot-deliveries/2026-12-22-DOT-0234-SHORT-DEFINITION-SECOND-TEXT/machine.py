"""Author B: explicit continuations, no import of Direct."""
from common import EMPTY,NONE,YES,NO,to_json,observation,End
from collections import defaultdict
def width(v):return len(format(v,'b'))
def contribution(v):return width(v) if isinstance(v,int) else 1
def is_t(v):return isinstance(v,tuple) and v[0]=='tuple'
def is_c(v):return isinstance(v,tuple) and v[0]=='case'
class Machine:
    def __init__(self,s):
        self.s=s;self.free=list(s['grant']);self.rows=[];self.count=defaultdict(int);self.calls=defaultdict(int)
        self.map={};todo=[s['input'],*s['roots']];reachable=set()
        while todo:
            v=todo.pop()
            if v in reachable:continue
            reachable.add(v)
            if is_t(v):todo.extend(v[1])
            elif is_c(v):todo.append(v[3])
        for key,v in s['pool'].items():
            if isinstance(v,int) or v in reachable:self.map[('canonical','natural-zero') if v==0 else ('pool',key)]=v
        for v,key in [(EMPTY,('builtin','empty-tuple')),(NONE,('builtin','none'))]:
            if v not in self.map.values():self.map[key]=v
        self.next=1;self.commits=0;self.acts=0;self.assigned=[];self.sample=None;self.stack=[];self.unwind=[]
    def key(self,v):return next(k for k,x in self.map.items() if x==v)
    def val(self,x):return self.map[x[0]]
    def emit(self,k,**fields):self.rows.append(dict(kind=k,**fields))
    def locate(self,d,o,a):
        self.count[d,o]+=1
        return (d,o,self.count[d,o],a)
    def settle(self,d,o,a,op,operands,work,construction,producer,mode='use',assign=False,interval=None,proof=None):
        loc=self.locate(d,o,a);before=self.free[:];W,C=before
        r=dict(kind='event',loc=loc,op=op,operands=operands,pre=before,post=before,request=[work,construction],debit=[0,0],phases=['Quote','PairCheck' if construction not in (None,0) else 'WorkCheck'],holds=[],releases=[])
        if assign:
            ids=[q[1] if isinstance(q[1],int) else q[1][-1] for q in operands]
            for i,num in enumerate(ids):assert num in range(1,self.commits+1) and num not in ids[:i]+self.assigned
            self.assigned+=ids;r['assignments']=ids
        def stop(axis):
            self.rows.append(r);raise End('cut',loc=loc,axis=axis,prefix=self.commits)
        if construction is None:
            if W<work:
                L,H=interval;r['width']=[L,H];dL=max(0,L-C);dH=max(0,H-C)
                r['deficits']=[work-W,dL if dL==dH else None]
                if L==H:r['request']=[work,L]
                stop('work')
            r['holds']+=[[work,0]];r['phases']+=['WorkHold','Size']
            value=producer();construction=width(value);r['measured_width']=construction;r['request']=[work,construction]
            if C<construction:
                r['deficits']=[0,construction-C];r['phases']+=['ConstructionCheck','Release'];r['releases']+=[[work,0]];stop('construction')
        else:
            r['deficits']=[max(0,work-W),max(0,construction-C)]
            if W<work:stop('work')
            if C<construction:stop('construction')
            value=producer()
        r['deficits']=[0,0];r['holds'].append([work,construction]);r['phases']+=['FullHold','Stage','Commit']
        if proof is not None:r['witness']=proof()
        if mode=='make':
            matches=[key for key,x in self.map.items() if x==value];hit=bool(matches)
            if hit:name=matches[0]
            else:name=('formed',self.next);self.next+=1;self.map[name]=value
            r['formed']=[name,value,hit]
        else:name=value;r['effect']=value
        self.free=[W-work,C-construction];self.commits+=1
        r.update(debit=[work,construction],post=self.free[:],ordinal=self.commits)
        if loc[:3]==self.s['select']:self.sample=([work,construction],self.free[:])
        self.rows.append(r);return name,self.commits,loc
    def launch(self,d,args,creator,loc,top=False,replace=None):
        self.acts+=1;a=self.acts
        if replace is None:
            self.emit('transfer',definition=d,activation=a,incoming=loc,creator=creator,args=args)
            ctx={'d':d,'a':a,'creator':creator,'top':top,'first':None}
            self.stack.append(('return',ctx))
        else:
            ctx=replace;old=ctx['a'];ctx['a']=a
            self.emit('replacement',definition=d,old=old,activation=a,incoming=loc,creator=ctx['creator'],args=args)
        f=self.s['defs'][d]
        if 'body'in f:
            env={d+'.'+p:ref[0] for p,ref in zip(f['params'],args)}
            self.stack.append(('eval',ctx,env,f['body'],True));return
        attempts=[];selected=None
        for i,(patterns,body) in enumerate(f['rules']):
            bindings={};reads=[];bad=None
            for j,(pat,ref) in enumerate(zip(patterns,args),1):
                todo=[(pat,ref[0],(j,))]
                while todo:
                    p,key,path=todo.pop();x=self.map[key]
                    if p[0]=='var':bindings[p[1]]=key;continue
                    reads.append((path,key,'tag'))
                    if not is_c(x) or x[1]!=p[1] or x[2]!=p[2]:
                        bad=j;break
                    child=self.key(x[3]);reads.append((path,child,'payload'))
                    if p[3]:todo.append((p[3][0],child,path+(0,)))
                    elif self.map[child]!=EMPTY:bad=j;break
                if bad is not None:break
            attempts.append([i,bad,reads,bindings.copy()])
            if bad is None:selected=i;break
        env={} if selected is None else {d+'.r'+str(selected)+'.'+k:val for k,val in bindings.items()}
        self.emit('matcher',definition=d,activation=a,incoming=loc,attempts=attempts,selected=selected,bindings=env)
        if selected is None:raise End('failure',loc=loc,prefix=self.commits,definition=d,args=[self.val(r) for r in args],held=[])
        self.stack.append(('eval',ctx,env,body,True))
    def collect(self,ctx,env,n,tail,rest,ops):
        if rest:
            self.stack.append(('collected',ctx,env,n,tail,rest[1:],ops));self.stack.append(('eval',ctx,env,rest[0],False))
        else:self.stack.append(('apply',ctx,n,tail,ops))
    def primitive(self,d,o,a,k,v,ops):
        values=[self.val(ref) for ref in ops];C=0;W=0;mode='use';proof=None;interval=None
        if k=='tuple':
            C=1+len(values);W=C+sum(contribution(v) for v in values);effect=lambda:('tuple',tuple(values));mode='make'
        elif k=='case':
            C=2;W=contribution(values[0])+2;effect=lambda:('case',v[0],v[1],values[0]);mode='make'
        elif k=='length':
            x=values[0]
            if is_t(x):j=len(x[1]);C=width(j);W=1+C;effect=lambda:j;mode='make'
            else:k='length.wrong-kind';W=contribution(x)+1;effect=lambda:self.key(NONE)
        elif k=='get':
            x,y=values;W=contribution(x)+contribution(y)+1
            if is_t(x) and isinstance(y,int):
                j=len(x[1]);effect=lambda:self.key(x[1][y] if y<j else NONE)
                proof=lambda:[y,j,y<j,j==0 or width(y)>width(j)]
            else:effect=lambda:self.key(NONE)
        else:
            x,y=values
            if not all(isinstance(i,int) for i in values):
                W=1+sum(contribution(i) for i in values);effect=lambda:self.key(NONE);k=k+'.wrong-kind'
            else:
                u,b=[width(i) for i in values];m=max(u,b);T=4*width(2*(u+b+2));mode='make'
                if k=='compare':
                    W=u+b+3+1+T+2*m*(u==b);C=2
                    effect=lambda:('case','order',{-1:0,0:1,1:2}[(x>y)-(x<y)],EMPTY)
                    def proof():
                        reads=[]
                        if u==b:
                            for i,(p,q) in enumerate(zip(format(x,'b'),format(y,'b'))):
                                reads.append((m-i-1,int(p),int(q)))
                                if p!=q:break
                        return ('digits' if u==b else 'width',(u,b),reads)
                elif k=='add':
                    W=u+b+(m+1)+T+2*(m+1);C=None;effect=lambda:sum(values)
                    interval=(m+1,m+1) if u==b and u>1 else (m,m+1)
                elif k=='sub':
                    W=u+b+u+T+2*(m+1);C=None;effect=lambda:x-y if x>=y else 0
                    if u<b:interval=(1,1)
                    elif u==b:interval=(1,max(1,u-1))
                    elif u==b+1:interval=(1,u)
                    else:interval=(u-1,u)
                else:raise ValueError(k)
        return self.settle(d,o,a,k,ops,W,C,effect,mode,interval=interval,proof=proof)[:2]
    def step(self,action):
        action,*args=action
        if action=='eval':
            ctx,e,n,tail=args;d,a=ctx['d'],ctx['a'];o,k,*v=n
            if k in ('local','literal'):
                name=e[v[0]] if k=='local' else self.key(self.s['pool'][v[0]])
                self.x=self.settle(d,o,a,k,[],1,0,lambda:name)[:2];return
            if k=='let':
                self.stack.append(('let',ctx,e,n,tail));self.stack.append(('eval',ctx,e,v[0],False));return
            if k=='analysis':
                l=self.locate(d,o,a);self.emit('analysis-enter',loc=l,choice=v[1])
                self.unwind.append(('analysis',l));self.stack.append(('select',ctx,e,n,tail,l));self.stack.append(('eval',ctx,e,v[0],False));return
            children=v[1] if k=='call' else v[0] if k=='tuple' else [v[2]] if k=='case' else v
            self.collect(ctx,e,n,tail,children,[]);return
        if action=='collected':
            ctx,e,n,tail,rest,ops=args;self.collect(ctx,e,n,tail,rest,ops+[self.x]);return
        if action=='let':
            ctx,e,n,tail=args;b=ctx['d']+'.'+n[0]
            self.emit('let',loc=(ctx['d'],n[0],ctx['a']),binder=b,obtained=self.x)
            self.stack.append(('eval',ctx,{**e,b:self.x[0]},n[3],tail));return
        if action=='select':
            ctx,e,n,tail,l=args;self.unwind.pop();x=self.val(self.x)
            if not is_c(x) or x[1]!=n[3]:
                self.emit('analysis-select',loc=l,subject=self.x,branch='outside',binder=None);p=self.x[1];self.x=(self.key(NONE),('bare',l,p if isinstance(p,int) else p[-1]));return
            pos=next((i for i,(j,body) in enumerate(n[4]) if j==x[2]),None)
            if pos is None:self.emit('analysis-select',loc=l,subject=self.x,branch='else',binder=None);self.stack.append(('eval',ctx,e,n[5],tail));return
            b=ctx['d']+'.'+n[0]+'.b'+str(pos);key=self.key(x[3])
            self.emit('analysis-select',loc=l,subject=self.x,branch=pos,binder=(b,key));self.stack.append(('eval',ctx,{**e,b:key},n[4][pos][1],tail));return
        if action=='return':
            ctx=args[0];self.x=(self.x[0],(ctx['first'] or self.x[1]) if ctx['top'] else ctx['creator']);return
        if action=='apply':
            ctx,n,tail,ops=args;o,k,*v=n;d,a=ctx['d'],ctx['a']
            if k!='call':self.x=self.primitive(d,o,a,k,v,ops);return
            checks=v[2];trigger=None
            if checks:
                self.calls[d,o]+=1;trigger=(d,o,self.calls[d,o],a)
                self.emit('guard-ready',trigger=trigger,target=v[0],args=ops)
            self.stack.append(('guard-next',ctx,n,tail,ops,checks,trigger));return
        if action=='guard-next':
            ctx,n,tail,ops,checks,trigger=args;d,a=ctx['d'],ctx['a'];site=n[0];target=n[2]
            if checks:
                label,test,pos=checks[0];sub=[ops[i] for i in pos];self.emit('guard-reached',trigger=trigger,check=label,test=test,reused=sub)
                frame=['guard',trigger,label,test,False];self.unwind.append(frame)
                binds=tuple((test+'.'+p,ref[0]) for p,ref in zip(self.s['defs'][test]['params'],sub))
                _,oid,loc=self.settle(d,site+'@'+label,a,'test-call',sub,1,0,lambda:binds);frame[-1]=True
                self.stack.append(('guard-result',ctx,n,tail,ops,checks,trigger,loc));self.launch(test,sub,oid,loc);return
            binds=tuple((target+'.'+p,ref[0]) for p,ref in zip(self.s['defs'][target]['params'],ops))
            try:_,oid,loc=self.settle(d,site,a,'call',ops,1,0,lambda:binds,assign=True)
            except End as ex:
                if 'rules'in self.s['defs'][target]:self.emit('matcher-unreached',target=target,loc=ex.record['loc'])
                raise
            if target==d and tail:
                if ctx['first'] is None:ctx['first']=oid
                self.launch(d,ops,oid,loc,replace=ctx)
            else:self.launch(target,ops,oid,loc)
            return
        if action=='guard-result':
            ctx,n,tail,ops,checks,trigger,loc=args;self.unwind.pop();label,test,_=checks[0];v=self.val(self.x)
            if v!=YES and v!=NO:
                self.emit('guard-state',trigger=trigger,check=label,test=test,status='outside',original=loc)
                raise End('outside',loc=loc,reason='nontruth test return',prefix=self.commits)
            self.emit('guard-state',trigger=trigger,check=label,test=test,status='accept' if v==YES else 'reject',original=loc)
            if v==NO:raise End('guard-failure',loc=loc,prefix=self.commits,definition=n[2],guard=label,args=[self.val(x) for x in ops],held=[])
            self.stack.append(('guard-next',ctx,n,tail,ops,checks[1:],trigger));return
        raise ValueError(action)
    def run(self):
        arg=[(self.key(self.s['input']),None)]
        try:
            _,oid,l=self.settle('d','entry',None,'entry',arg,1,0,lambda:(('d.'+self.s['defs']['d']['params'][0],arg[0][0]),))
            self.launch('d',arg,oid,l,True)
            steps=0
            while self.stack:
                steps+=1;assert steps<=100000
                self.step(self.stack.pop())
            end=dict(kind='return',name=self.x[0],origin=self.x[1],value=self.val(self.x))
        except End as ex:
            end=ex.record
            for frame in reversed(self.unwind):
                if frame[0]=='analysis':
                    if end['kind']=='cut':self.emit('analysis-cut',loc=frame[1],original=end['loc'])
                else:
                    _,trigger,label,test,paid=frame
                    status=('cut-in-test' if paid else 'unpaid') if end['kind']=='cut' else ('test-failed' if end['kind'] in ('failure','guard-failure') else 'outside')
                    self.emit('guard-state',trigger=trigger,check=label,test=test,status=status,original=end['loc'])
        o,l=observation(end,self.free,self.sample)
        return to_json(dict(record_status='outside' if end['kind']=='outside' else 'record',trace=self.rows,end=end,paid=[a-b for a,b in zip(self.s['grant'],self.free)],remaining=self.free,ordinary=o,linked=l))
