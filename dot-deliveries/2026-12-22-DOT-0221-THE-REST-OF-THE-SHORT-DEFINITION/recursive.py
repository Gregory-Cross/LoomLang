"""Model A: direct recursive rules, with a trampoline for whole-result self calls."""
from support import EMPTY,NONE,Outside,js,show,origin

def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if type(v) is int else 1
def tup(v):return type(v) is tuple and v[0]=='t'
def case(v):return type(v) is tuple and v[0]=='c'
def pair(x,y):return tuple(a-b for a,b in zip(x,y))
class Terminal(Exception):pass
class Jump:
    def __init__(self,args,oid,loc):self.args=args;self.oid=oid;self.loc=loc

class Direct:
    def __init__(self,s):
        self.s=s;self.K=s['K'];self.initial=self.K;self.L=[];self.visits={}
        self.names=dict(s['seed']);self.values={n:v for v,n in self.names.items()}
        self.fresh=1;self.next_act=1;self.paid=0;self.used=set();self.sample=None
        self.end=None;self.pending=[];self.cut_context=[]
    def value(self,p):return self.values[p[0]]
    def loc(self,d,o,a):
        k=(d,o);self.visits[k]=self.visits.get(k,0)+1
        return (d,o,self.visits[k],a)
    def hook(self,l,phase):
        s=self.s['schedule']
        return isinstance(s,dict) and tuple(s['selection'])==l[:3] and s['after']==phase
    def terminate(self,kind,l,**kw):
        self.end={'kind':kind,'locus':l,'prefix':self.paid,**kw}
        self.cut_context=js(self.pending)
        raise Terminal()
    def Q(self,d,o,a,kind,operands,quote,effect,mode='read',source=None,assign=False,bound=None,witness=None):
        l=self.loc(d,o,a);pre=self.K
        r={'kind':'event','operation':kind,'locus':l,'operands':operands,'source':source,
           'pre':pre,'post':pre,'request':None,'deficits':None,'phases':[],
           'holds':[],'releases':[],'debit':(0,0)}
        def stop(axis=None,phase=None,reserve=(0,0)):
            r['terminal']={'axis':axis} if phase is None else {'after':phase,'cause':self.s['schedule']['cause'],'outstanding_at_stop':reserve}
            self.L.append(js(r))
            self.terminate('cut' if phase is None else 'host-stop',l,**r['terminal'])
        if self.hook(l,'before-quote'):stop(phase='before-quote')
        if assign:
            assigned=[origin(p[1]) for p in operands]
            if any(type(i) is not int or not 0<i<=self.paid for i in assigned) or len(set(assigned))!=len(assigned) or set(assigned)&self.used:
                raise Outside('argument witness not injective')
            self.used.update(assigned);r['assignments']=assigned
        w,c=quote;r['request']=(w,c);r['phases']+=['Quote','WorkCheck' if c is None or c==0 else 'PairCheck']
        dw=max(0,w-pre[0]);computed=None
        if c is None and dw:
            lo,hi=bound
            dl,dh=max(0,lo-pre[1]),max(0,hi-pre[1])
            r['width_evidence']={'S':(lo,hi),'D':(dl,dh),'size_pass':False}
            r['deficits']=(dw,dl if dl==dh else None)
            if lo==hi:r['request']=(w,lo)
            stop('work')
        if c is None:
            r['phases']+=['WorkHold','Size'];r['holds'].append((w,0));computed=effect()
            c=bits(computed);r['request']=(w,c);r['measured_width']=c
            if c>pre[1]:
                r['phases']+=['ConstructionCheck','Release'];r['releases'].append((w,0))
                r['deficits']=(0,c-pre[1]);stop('construction')
        else:
            r['deficits']=(dw,max(0,c-pre[1]))
            if dw or c>pre[1]:stop('work' if dw else 'construction')
        q=(w,c);r['deficits']=(0,0);r['phases'].append('FullHold');r['holds'].append(q)
        if self.hook(l,'hold'):
            r['phases']+=['HostStop','Release'];r['releases'].append(q);stop(phase='hold',reserve=q)
        if witness:r['witness']=witness()
        v=effect() if computed is None else computed
        if mode=='form':
            hit=v in self.names
            if not hit:
                self.names[v]=('formed',self.fresh);self.values[self.names[v]]=v;self.fresh+=1
            result=self.names[v];r.update(result_name=result,interned=hit,value=v)
        else:result=v;r['effect']=v
        self.K=pair(pre,q);self.paid+=1
        r['phases']+=['Stage','Commit'];r.update(post=self.K,debit=q,ordinal=self.paid)
        if l[:3]==self.s['selection']:self.sample=(q,self.K)
        if self.hook(l,'commit'):stop(phase='commit')
        self.L.append(js(r));return result,self.paid,l
    def S(self,kind,**kw):self.L.append(js({'kind':kind,**kw}))
    def activation(self):a=self.next_act;self.next_act+=1;return a
    def children(self,d,o,a,e,children,contrib=False):
        p={'definition':d,'occurrence':o,'activation':a,'completed':[]};self.pending.append(p);out=[]
        try:
            for i,x in enumerate(children):
                p['position']=i;value=self.E(d,x,a,e,False);out.append(value)
                p['completed'].append({'obtained':js(value),**({'contribution':h(self.value(value))} if contrib else {})})
        finally:self.pending.pop()
        return tuple(out)
    def pattern(self,p,n,env,reads,path):
        if p[0]=='var':env[p[1]]=n;return True
        v=self.values[n];reads.append((path,n,'tag'))
        if not case(v) or (v[1],v[2])!=(p[1],p[2]):return False
        reads.append((path,self.names[v[3]],'payload'))
        if not p[3]:return v[3]==EMPTY
        return self.pattern(p[3][0],self.names[v[3]],env,reads,path+(0,))
    def body(self,d,ops,a,incoming):
        df=self.s['defs'][d]
        if 'root' in df:
            e=dict(zip((d+'.'+p for p in df['parameters']),(p[0] for p in ops)))
            return df['root'],e
        attempts=[]
        for i,head in enumerate(df['rules']):
            match={};reads=[];failed=None
            for j,(p,(name,_)) in enumerate(zip(head['patterns'],ops),1):
                if not self.pattern(p,name,match,reads,(j,)):failed=j;break
            attempts.append({'head':i,'failed_parameter':failed,'reads':reads,'tentative':match.copy()})
            if failed is None:
                env={f'{d}.r{i}.{k}':v for k,v in match.items()}
                self.S('matcher',definition=d,activation=a,incoming=incoming,attempts=attempts,selected=i,bindings=env)
                return head['body'],env
        self.S('matcher',definition=d,activation=a,incoming=incoming,attempts=attempts,selected=None,bindings={})
        self.terminate('failure',incoming,definition=d,arguments=[self.value(x) for x in ops],held=[])
    def invoke(self,d,ops,creator,caller_locus,top=False):
        a=self.activation(); incoming=caller_locus;first_jump=None
        self.S('transfer',definition=d,activation=a,incoming=incoming,creator=creator,arguments=ops)
        while True:
            root,e=self.body(d,ops,a,incoming)
            out=self.E(d,root,a,e,True)
            if not isinstance(out,Jump):return (out[0],first_jump or out[1]) if top else (out[0],creator)
            if first_jump is None:first_jump=out.oid
            old=a;a=self.activation();ops=out.args;incoming=out.loc
            self.S('replacement',definition=d,old=old,activation=a,incoming=incoming,creator=creator,arguments=ops)
    def guards(self,d,o,a,ops,target,n):
        checks=[]
        if len(n)>3:
            checks.extend(('membership('+str(int(k)+1)+')',v,(int(k),)) for k,v in sorted(n[3].items(),key=lambda kv:int(kv[0])))
        checks += [('condition('+str(i+1)+')',r['test'],tuple(r['on'])) for i,r in enumerate(self.s['defs'][target].get('conditions',[]))]
        for tag,test,pos in checks:
            if test is None or len(pos) not in (1,2) or len(pos)!=len(self.s['defs'][test]['parameters']):raise Outside('test settlement')
            refs=tuple(ops[i] for i in pos);self.pending.append({'guard':tag,'arguments':ops})
            try:
                names=tuple(zip((test+'.'+x for x in self.s['defs'][test]['parameters']),(p[0] for p in refs)))
                _,oid,l=self.Q(d,o+'@'+tag,a,'test-call',refs,(1,0),lambda:names,source=test)
                ans=self.invoke(test,refs,oid,l);v=self.value(ans)
            finally:self.pending.pop()
            if v not in (('c','truth',0,EMPTY),('c','truth',1,EMPTY)):raise Outside('malformed truth')
            self.S('guard-verdict',definition=d,occurrence=o,activation=a,tag=tag,test=test,accepted=v[2]==1)
            if v[2]==0:self.terminate('guard-failure',l,definition=target,guard=tag,arguments=[self.value(p) for p in ops],held=[])
    def call(self,d,o,a,e,n,tail):
        ops=self.children(d,o,a,e,n[2]);target=n[1]
        if self.s['guard']:self.guards(d,o,a,ops,target,n)
        binding=tuple(zip((target+'.'+x for x in self.s['defs'][target]['parameters']),(p[0] for p in ops)))
        try:_,oid,l=self.Q(d,o,a,'call',ops,(1,0),lambda:binding,source=target,assign=True)
        except Terminal:
            if self.end['kind']=='cut' and 'rules' in self.s['defs'][target]:self.S('matcher-unreached',target=target,call=self.end['locus'])
            raise
        if target==d and tail:return Jump(ops,oid,l)
        return self.invoke(target,ops,oid,l)
    def analysis(self,d,o,a,e,n,tail):
        l=self.loc(d,o,a);self.S('analysis-enter',locus=l,source=n[2])
        self.pending.append({'subject':l})
        try:x=self.E(d,n[1],a,e,False)
        except Terminal:
            if self.end['kind'] in ('cut','host-stop'):self.S('analysis-cut',locus=l,original=self.end['locus'])
            raise
        finally:self.pending.pop()
        v=self.value(x)
        if not case(v) or v[1]!=n[2]:
            self.S('analysis-select',locus=l,subject=x,branch='outside',binder=None)
            return self.names[NONE],('bare',l,origin(x[1]))
        for i,(j,body) in enumerate(n[3]):
            if j==v[2]:
                b=f'{d}.{o}.b{i}';ref=self.names[v[3]]
                self.S('analysis-select',locus=l,subject=x,branch=i,binder=(b,ref))
                return self.E(d,body,a,{**e,b:ref},tail)
        if n[4] is None:raise Outside('uncovered analysis')
        self.S('analysis-select',locus=l,subject=x,branch='else',binder=None)
        return self.E(d,n[4],a,e,tail)
    def primitive(self,d,o,a,op,ops):
        x,y=map(self.value,ops)
        if type(x) is not int or type(y) is not int:
            return self.Q(d,o,a,op+'.wrong-kind',ops,(h(x)+h(y)+1,0),lambda:self.names[NONE])[:2]
        u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
        if op=='compare':
            w=u+v+3+4*p+1+(2*m if u==v else 0)
            def cwit():
                pos=[]
                if u==v:
                    for i in range(m-1,-1,-1):
                        a1=(x>>i)&1;b1=(y>>i)&1;pos.append((i,a1,b1))
                        if a1!=b1:break
                return {'mode':'digits' if u==v else 'width','widths':(u,v),'positions':pos}
            return self.Q(d,o,a,'compare',ops,(w,2),lambda:('c','order',int(x>=y)+int(x>y),EMPTY),mode='form',witness=cwit)[:2]
        if op=='add':
            w=u+v+3*(m+1)+4*p;lo,hi=(u+1,u+1) if u==v and u>=2 else (m,m+1);effect=lambda:x+y
        else:
            assert op=='sub';w=u+v+u+4*p+2*(m+1)
            lo,hi=(1,1) if u<v else (1,max(1,u-1)) if u==v else (1,u) if u==v+1 else (u-1,u)
            effect=lambda:max(0,x-y)
        return self.Q(d,o,a,op,ops,(w,None),effect,mode='form',bound=(lo,hi))[:2]
    def E(self,d,o,a,e,tail):
        n=self.s['defs'][d]['sites'][o];k=n[0]
        if k=='literal':return self.Q(d,o,a,k,(),(1,0),lambda:self.names[self.s['pool'][n[1]]],source=n[1])[:2]
        if k=='local':return self.Q(d,o,a,k,(),(1,0),lambda:e[n[1]],source=n[1])[:2]
        if k=='let':
            p=self.E(d,n[1],a,e,False);b=d+'.'+o
            self.S('let-extension',definition=d,occurrence=o,activation=a,binder=b,obtained=p,available=self.K)
            return self.E(d,n[2],a,{**e,b:p[0]},tail)
        if k=='call':return self.call(d,o,a,e,n,tail)
        if k=='case_of':return self.analysis(d,o,a,e,n,tail)
        if k=='prim':return self.primitive(d,o,a,n[1],self.children(d,o,a,e,n[2]))
        if k=='case':
            ops=self.children(d,o,a,e,[n[3]],True);v=self.value(ops[0])
            return self.Q(d,o,a,k,ops,(h(v)+2,2),lambda:('c',n[1],n[2],v),mode='form',source=(n[1],n[2]))[:2]
        if k=='tuple':
            ops=self.children(d,o,a,e,n[1],True);vs=tuple(map(self.value,ops));j=len(vs)
            return self.Q(d,o,a,k,ops,(sum(map(h,vs))+j+1,j+1),lambda:('t',vs),mode='form')[:2]
        if k=='length':
            ops=self.children(d,o,a,e,n[1:]);v=self.value(ops[0])
            if not tup(v):return self.Q(d,o,a,k+'.wrong-kind',ops,(h(v)+1,0),lambda:self.names[NONE])[:2]
            j=len(v[1]);return self.Q(d,o,a,k,ops,(1+bits(j),bits(j)),lambda:j,mode='form')[:2]
        if k=='get':
            ops=self.children(d,o,a,e,n[1:]);t,i=map(self.value,ops)
            if tup(t) and type(i) is int:
                j=len(t[1])
                def witness():return {'position':i,'arity':j,'inside':i<j,'header_only':j==0 or bits(i)>bits(j)}
                return self.Q(d,o,a,k,ops,(h(t)+h(i)+1,0),lambda:self.names[t[1][i] if i<j else NONE],witness=witness)[:2]
            return self.Q(d,o,a,k,ops,(h(t)+h(i)+1,0),lambda:self.names[NONE])[:2]
        raise Outside('form')
    def run(self):
        s=self.s;top=s['top'];name=self.names[s['input']];param=top+'.'+s['defs'][top]['parameters'][0]
        try:
            _,oid,l=self.Q(top,'entry',None,'entry',((name,None),),(1,0),lambda:((param,name),))
            p=self.invoke(top,((name,None),),oid,l,True)
            self.end={'kind':'returned','name':p[0],'value':self.value(p),'origin':p[1]}
        except Terminal:pass
        return self.record()
    def record(self):
        k=self.end['kind']
        if k=='returned':public={'result':show(self.end['value'])}
        elif k in ('failure','guard-failure'):public={'failure':{'definition':self.end['definition'],'arguments':[show(v) for v in self.end['arguments']],'held':[]}}
        elif k=='host-stop':public={'stop':{'cause':self.end['cause']}}
        else:public={'stop':{'axis':self.end['axis']}}
        if k=='guard-failure':public['failure']['guard']=self.end['guard']
        public.update(public_actions=[],later_readable_state={})
        sample=self.sample or ((0,0),self.K)
        return js({'trace':self.L,'end':self.end,'paid':pair(self.initial,self.K),'remaining':self.K,'ordinary':public,'linked-exact':{**public,'selected_debit':sample[0],'available':sample[1]}})
