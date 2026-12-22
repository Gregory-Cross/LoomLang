"""Model B: explicit continuation stack, independent tariff/settlement and matching."""
from support import EMPTY,NONE,Outside,js,show,origin

class Halt(Exception):pass
def width(x):return len(format(x,'b'))
def amount(v):return width(v) if isinstance(v,int) else 1

class Machine:
    def __init__(self,start):
        self.s=start;self.free=list(start['K']);self.stream=[];self.count={}
        self.map=dict((name,val) for val,name in start['seed'].items())
        self.next_name=1;self.activations=0;self.commits=0;self.assign=set()
        self.A=[];self.open_subjects=[];self.x=None;self.terminal=None;self.sample=None
    def getname(self,val):
        for key,v in self.map.items():
            if val==v:return key
        raise Outside('name absent')
    def value(self,x):return self.map[x[0]]
    def emit(self,kind,**v):self.stream.append(js(dict(kind=kind,**v)))
    def locus(self,d,o,a):
        key=d,o
        self.count[key]=1+self.count.get(key,0)
        return d,o,self.count[key],a
    def stop(self,l,kind,**details):
        self.terminal=dict(kind=kind,locus=l,prefix=self.commits,**details)
        raise Halt
    def event(self,d,site,act,op,operands,charge,produce,source=None,make=False,assign=False,interval=None,proof=None):
        l=self.locus(d,site,act); before=self.free[:];W,C=before
        row=dict(kind='event',operation=op,locus=l,operands=operands,source=source,
                 pre=before,post=before,request=None,deficits=None,phases=[],holds=[],releases=[],debit=[0,0])
        schedule=self.s['schedule'];hook=schedule['after'] if isinstance(schedule,dict) and tuple(schedule['selection'])==l[:3] else None
        def abandon(axis=None,at=None,credit=(0,0)):
            row['terminal']=dict(axis=axis) if at is None else dict(after=at,cause=schedule['cause'],outstanding_at_stop=credit)
            self.stream.append(js(row));self.stop(l,'cut' if at is None else 'host-stop',**row['terminal'])
        if hook=='before-quote':abandon(at=hook)
        if assign:
            ids=[origin(x[1]) for x in operands]
            for i,k in enumerate(ids):
                if not isinstance(k,int) or not 1<=k<=self.commits or k in ids[:i] or k in self.assign:raise Outside('assignment')
            row['assignments']=ids;self.assign|=set(ids)
        w,c=charge;row['request']=[w,c];row['phases']=['Quote', 'PairCheck' if c not in (None,0) else 'WorkCheck']
        if c is None:
            if W<w:
                low,high=interval
                ds=[max(low-C,0),max(high-C,0)]
                row['width_evidence']=dict(S=[low,high],D=ds,size_pass=False)
                row['deficits']=[w-W,ds[0] if ds[0]==ds[1] else None]
                if low==high:row['request']=[w,low]
                abandon('work')
            row['phases']+=['WorkHold','Size'];row['holds'].append([w,0])
            v=produce();c=width(v);row['measured_width']=c;row['request']=[w,c]
            if C<c:
                row['deficits']=[0,c-C];row['phases']+=['ConstructionCheck','Release'];row['releases'].append([w,0]);abandon('construction')
        else:
            row['deficits']=[max(w-W,0),max(c-C,0)]
            if W<w or C<c:abandon('work' if W<w else 'construction')
        q=[w,c];row['deficits']=[0,0];row['holds'].append(q);row['phases'].append('FullHold')
        if hook=='hold':
            row['phases']+=['HostStop','Release'];row['releases'].append(q);abandon(at=hook,credit=q)
        if proof is not None:row['witness']=proof()
        result=produce()
        if make:
            try:name=self.getname(result);hit=True
            except Outside:name=('formed',self.next_name);self.next_name+=1;self.map[name]=result;hit=False
            row.update(result_name=name,interned=hit,value=result)
        else:name=result;row['effect']=result
        self.free=[W-w,C-c];self.commits+=1
        row['phases']+=['Stage','Commit'];row.update(post=self.free[:],debit=q,ordinal=self.commits)
        if self.s['selection']==l[:3]:self.sample=(q,self.free[:])
        if hook=='commit':abandon(at=hook)
        self.stream.append(js(row));return name,self.commits,l
    def schedule(self,d,o,e,tail,ctx):
        self.A.append(('eval',d,o,dict(e),tail,ctx))
    def fork(self,ctx,d,ops,creator,incoming,replace=False):
        self.activations+=1;a=self.activations
        if replace:
            old=ctx['act'];ctx.update(act=a,incoming=incoming)
            self.emit('replacement',definition=d,old=old,activation=a,incoming=incoming,creator=ctx['creator'],arguments=ops)
        else:
            ctx.update(act=a,creator=creator,incoming=incoming)
            self.emit('transfer',definition=d,activation=a,incoming=incoming,creator=creator,arguments=ops)
        df=self.s['defs'][d]
        if 'root' in df:
            env={d+'.'+p:val[0] for p,val in zip(df['parameters'],ops)}
            self.schedule(d,df['root'],env,True,ctx);return
        attempts=[]
        for i,rule in enumerate(df['rules']):
            binds={};reads=[];bad=None
            for j in range(len(rule['patterns'])):
                tasks=[(rule['patterns'][j],ops[j][0],(j+1,))]
                while tasks:
                    p,key,path=tasks.pop()
                    if p[0]=='var':binds[p[1]]=key;continue
                    obj=self.map[key];reads.append((path,key,'tag'))
                    if isinstance(obj,int) or obj[0]!='c' or obj[1]!=p[1] or obj[2]!=p[2]:bad=j+1;break
                    child=self.getname(obj[-1]);reads.append((path,child,'payload'))
                    if len(p[3]):tasks.append((p[3][0],child,path+(0,)))
                    elif obj[-1]!=EMPTY:bad=j+1;break
                if bad is not None:break
            attempts.append({'head':i,'failed_parameter':bad,'reads':reads[:],'tentative':dict(binds)})
            if bad is None:
                env={d+'.r'+str(i)+'.'+key:x for key,x in binds.items()}
                self.emit('matcher',definition=d,activation=a,incoming=incoming,attempts=attempts,selected=i,bindings=env)
                self.schedule(d,rule['body'],env,True,ctx);return
        self.emit('matcher',definition=d,activation=a,incoming=incoming,attempts=attempts,selected=None,bindings={})
        self.stop(incoming,'failure',definition=d,arguments=[self.value(x) for x in ops],held=[])
    def launch(self,d,ops,oid,l,top=False):
        ctx={'top':top,'first':None}
        self.A.append(('finish',ctx));self.fork(ctx,d,ops,oid,l)
    def collect(self,d,o,n,env,tail,ctx,children,ops):
        if not children:self.A.append(('apply',d,o,n,tail,ctx,tuple(ops)));return
        self.A.append(('collect',d,o,n,env,tail,ctx,children[1:],ops))
        self.schedule(d,children[0],env,False,ctx)
    def step(self,item):
        tag,*v=item
        if tag=='eval':
            d,o,e,tail,ctx=v;a=ctx['act'];n=self.s['defs'][d]['sites'][o];kind=n[0]
            if kind in ('local','literal'):
                k=e[n[1]] if kind=='local' else self.getname(self.s['pool'][n[1]])
                self.x=self.event(d,o,a,kind,(),(1,0),lambda:k,source=n[1])[:2];return
            if kind=='let':
                self.A.append(('let',d,o,n,e,tail,ctx));self.schedule(d,n[1],e,False,ctx);return
            if kind=='case_of':
                l=self.locus(d,o,a);self.emit('analysis-enter',locus=l,source=n[2]);self.open_subjects.append(l)
                self.A.append(('select',d,o,n,e,tail,ctx,l));self.schedule(d,n[1],e,False,ctx);return
            ch= n[2] if kind in ('call','prim') else n[1] if kind=='tuple' else [n[3]] if kind=='case' else n[1:]
            self.collect(d,o,n,e,tail,ctx,ch,[]);return
        if tag=='collect':
            d,o,n,e,tail,ctx,children,ops=v
            self.collect(d,o,n,e,tail,ctx,children,ops+[self.x]);return
        if tag=='let':
            d,o,n,e,tail,ctx=v;k=d+'.'+o
            self.emit('let-extension',definition=d,occurrence=o,activation=ctx['act'],binder=k,obtained=self.x,available=self.free)
            self.schedule(d,n[2],{**e,k:self.x[0]},tail,ctx);return
        if tag=='select':
            d,o,n,e,tail,ctx,l=v
            self.open_subjects.pop();sub=self.value(self.x)
            if isinstance(sub,int) or sub[0]!='c' or sub[1]!=n[2]:
                self.emit('analysis-select',locus=l,subject=self.x,branch='outside',binder=None)
                self.x=self.getname(NONE),('bare',l,origin(self.x[1]));return
            pos=next((i for i,(k,b) in enumerate(n[3]) if k==sub[2]),None)
            if pos is None:
                self.emit('analysis-select',locus=l,subject=self.x,branch='else',binder=None)
                if n[4] is None:raise Outside('uncovered')
                self.schedule(d,n[4],e,tail,ctx)
            else:
                k=f'{d}.{o}.b{pos}';name=self.getname(sub[3])
                self.emit('analysis-select',locus=l,subject=self.x,branch=pos,binder=(k,name))
                self.schedule(d,n[3][pos][1],{**e,k:name},tail,ctx)
            return
        if tag=='finish':
            ctx=v[0]
            self.x=self.x[0],(ctx['first'] or self.x[1]) if ctx['top'] else ctx['creator'];return
        if tag=='apply':
            d,o,n,tail,ctx,ops=v
            if n[0]=='call':
                checks=[]
                if self.s['guard']:
                    if len(n)>3:
                        for j in range(len(ops)):
                            if str(j) in n[3]:checks.append((f'membership({j+1})',n[3][str(j)],[j]))
                    checks.extend((f'condition({j+1})',c['test'],c['on']) for j,c in enumerate(self.s['defs'][n[1]].get('conditions',[])))
                self.A.append(('test-next',d,o,n,tail,ctx,ops,checks))
            else:self.x=self.primitive(d,o,n,ctx['act'],ops)
            return
        if tag=='test-next':
            d,o,n,tail,ctx,ops,checks=v;a=ctx['act']
            if checks:
                label,test,pos=checks[0]
                if test is None or len(pos) not in (1,2) or len(pos)!=len(self.s['defs'][test]['parameters']):raise Outside('test settlement')
                vector=tuple(ops[i] for i in pos)
                binds=tuple(zip((test+'.'+p for p in self.s['defs'][test]['parameters']),(p[0] for p in vector)))
                _,oid,l=self.event(d,o+'@'+label,a,'test-call',vector,(1,0),lambda:binds,source=test)
                self.A.append(('test-result',d,o,n,tail,ctx,ops,checks,label,test,l))
                self.launch(test,vector,oid,l);return
            target=n[1]
            binds=tuple(zip((target+'.'+p for p in self.s['defs'][target]['parameters']),(p[0] for p in ops)))
            try:_,oid,l=self.event(d,o,a,'call',ops,(1,0),lambda:binds,source=target,assign=True)
            except Halt:
                if self.terminal['kind']=='cut' and 'rules' in self.s['defs'][target]:self.emit('matcher-unreached',target=target,call=self.terminal['locus'])
                raise
            if target==d and tail:
                if ctx['first'] is None:ctx['first']=oid
                self.fork(ctx,d,ops,oid,l,True)
            else:self.launch(target,ops,oid,l)
            return
        if tag=='test-result':
            d,o,n,tail,ctx,ops,checks,label,test,l=v;ans=self.value(self.x)
            if ans not in [('c','truth',0,EMPTY),('c','truth',1,EMPTY)]:raise Outside('truth')
            self.emit('guard-verdict',definition=d,occurrence=o,activation=ctx['act'],tag=label,test=test,accepted=ans[2]==1)
            if ans[2]==0:self.stop(l,'guard-failure',definition=n[1],guard=label,arguments=[self.value(p) for p in ops],held=[])
            self.A.append(('test-next',d,o,n,tail,ctx,ops,checks[1:]));return
        raise AssertionError(tag)
    def primitive(self,d,o,n,a,ops):
        k=n[0];vals=tuple(self.value(x) for x in ops)
        if k in ('tuple','case'):
            val=('t',vals) if k=='tuple' else ('c',n[1],n[2],vals[0])
            c=len(vals)+1 if k=='tuple' else 2
            w=c+sum(amount(x) for x in vals)
            return self.event(d,o,a,k,ops,(w,c),lambda:val,make=True,source=None if k=='tuple' else (n[1],n[2]))[:2]
        if k=='length':
            x=vals[0]
            if isinstance(x,int) or x[0]!='t':return self.event(d,o,a,k+'.wrong-kind',ops,(amount(x)+1,0),lambda:self.getname(NONE))[:2]
            j=len(x[1]);c=width(j)
            return self.event(d,o,a,k,ops,(c+1,c),lambda:j,make=True)[:2]
        if k=='get':
            x,y=vals;w=amount(x)+amount(y)+1
            if not isinstance(x,int) and x[0]=='t' and isinstance(y,int):
                size=len(x[1])
                def proof():return dict(position=y,arity=size,inside=y<size,header_only=size==0 or width(y)>width(size))
                return self.event(d,o,a,k,ops,(w,0),lambda:self.getname(x[1][y] if y<size else NONE),proof=proof)[:2]
            return self.event(d,o,a,k,ops,(w,0),lambda:self.getname(NONE))[:2]
        assert k=='prim'
        k=n[1];x,y=vals
        if not all(isinstance(z,int) for z in vals):return self.event(d,o,a,k+'.wrong-kind',ops,(sum(amount(z) for z in vals)+1,0),lambda:self.getname(NONE))[:2]
        aw,bw=map(width,vals);M=max(aw,bw);T=4*width(2*(aw+bw+2))
        if k=='compare':
            work=aw+bw+T+4
            if aw==bw:work+=2*M
            def proof():
                digits=[]
                if aw==bw:
                    sx,sy=format(x,'b'),format(y,'b')
                    for i,(xx,yy) in enumerate(zip(sx,sy)):
                        digits.append((M-i-1,int(xx),int(yy)))
                        if xx!=yy:break
                return dict(mode='digits' if aw==bw else 'width',widths=(aw,bw),positions=digits)
            def value():
                order={-1:0,0:1,1:2}[(x>y)-(x<y)]
                return ('c','order',order,EMPTY)
            return self.event(d,o,a,k,ops,(work,2),value,make=True,proof=proof)[:2]
        if k=='add':
            work=aw+bw+(M+1)+T+2*(M+1)
            interval=(M+1,M+1) if aw==bw and aw>1 else (M,M+1)
            fn=lambda:sum(vals)
        else:
            assert k=='sub';work=aw+bw+aw+T+2*(M+1)
            interval=(1,1) if aw<bw else (1,max(1,aw-1)) if aw==bw else (1,aw) if aw==bw+1 else (aw-1,aw)
            fn=lambda:x-y if x>=y else 0
        return self.event(d,o,a,k,ops,(work,None),fn,make=True,interval=interval)[:2]
    def run(self):
        top=self.s['top'];name=self.getname(self.s['input']);p=top+'.'+self.s['defs'][top]['parameters'][0]
        try:
            _,oid,l=self.event(top,'entry',None,'entry',((name,None),),(1,0),lambda:((p,name),))
            self.launch(top,((name,None),),oid,l,True)
            steps=0
            while self.A:
                steps+=1
                if steps>100000:raise Outside('machine step cap')
                self.step(self.A.pop())
            self.terminal=dict(kind='returned',name=self.x[0],value=self.value(self.x),origin=self.x[1])
        except Halt:
            if self.terminal['kind'] in ('cut','host-stop'):
                for l in reversed(self.open_subjects):self.emit('analysis-cut',locus=l,original=self.terminal['locus'])
        end=self.terminal;k=end['kind']
        if k=='returned':obs={'result':show(end['value'])}
        elif k in ('cut','host-stop'):obs={'stop':{'axis':end['axis']} if k=='cut' else {'cause':end['cause']}}
        else:
            obs={'failure':{'definition':end['definition'],'arguments':[show(x) for x in end['arguments']],'held':[]}}
            if k=='guard-failure':obs['failure']['guard']=end['guard']
        obs.update(public_actions=[],later_readable_state={})
        q,b=self.sample or [[0,0],self.free]
        return js(dict(trace=self.stream,end=end,paid=[self.s['K'][j]-self.free[j] for j in range(2)],remaining=self.free,ordinary=obs,**{'linked-exact':{**obs,'selected_debit':q,'available':b}}))
