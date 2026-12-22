"""New desk-only E3 model: resolved, admitted bounded starts; no real runtime, bytes or probes."""
from collections import defaultdict
class Stop(Exception):
    def __init__(self,t): self.t=t
def bits(x): return max(1,x.bit_length())
def h(v): return bits(v) if type(v) is int else 1
def T(*vs): return ('tuple',*vs)
def C(c,j,v): return ('case',c,j,v)
EMPTY=T(); NONE=C('option',0,EMPTY)
def expand(v):
    if type(v) is int:return v
    if v[0]=='tuple':return ['tuple',*[expand(x) for x in v[1:]]]
    return ['case',v[1],v[2],expand(v[3])]
class Eval:
    def __init__(self,d,observer='linked-exact',mut=0):
        self.d=d; self.obs=observer; self.m=mut; self.pr=d['program']; self.ds=self.pr['definitions']; self.g=(d['grant']['W'],d['grant']['C'])
        self.paid=[0,0]; self.events=[]; self.struct=[]; self.timeline=[]; self.vis=defaultdict(int); self.act=1;self.names={};self.pool={};self.ordinal=0;self.sample=None;self.steps=0
        def decode(k):
            if k in self.pool:return self.pool[k]
            raw=d['pool'][k]
            v=raw if type(raw) is int else sum(int(b)<<i for i,b in enumerate(raw[2])) if raw[0]=='natural' else T(*(decode(x) for x in raw[1])) if raw[0]=='tuple' else C(raw[1],raw[3],decode(raw[4]))
            self.pool[k]=v;return v
        for k in d['pool']:decode(k)
        roots=[d['admissions'][d['offered'][0]],*d['builtin_pool']]
        roots+= [node[1] for f in self.ds.values() for node in f['sites'].values() if node[0]=='literal']
        rooted=set()
        def root(k):
            if k in rooted:return
            rooted.add(k);r=d['pool'][k]
            if isinstance(r,list):
                if r[0]=='tuple':
                    for x in r[1]:root(x)
                elif r[0]=='case':root(r[4])
        for k in roots:root(k)
        for k in d['pool']:
            v=self.pool[k]
            if type(v) is int or k in rooted:
                self.names[v]=['canonical','natural-zero'] if type(v) is int and v==0 and mut!=15 else ['pool',k]
        self.names.setdefault(EMPTY,['builtin','empty-tuple']);self.names.setdefault(NONE,['builtin','none'])
    def spend_step(self):
        self.steps+=1
        if self.steps>500:raise Stop({'kind':'CAPPED'})
    def avail(self):return [self.g[i]-self.paid[i] for i in range(2)]
    def site(self,d,s):return [d,s]
    def touch(self,d,s):
        self.spend_step(); key=(d,s);self.vis[key]+=1
        if self.m==18 and self.vis[key]>1:return 1
        return self.vis[key]
    def structural(self,tag,d,s,a,info):
        self.timeline.append(['structure',tag,[d,s],a,info]);self.struct.append(self.timeline[-1])
    def hook(self,where,key):
        sch=self.d['context']['schedule']
        if sch=='no-external-interruption':return False
        phase=sch['after']
        if self.m==19 and phase=='hold':phase='commit'
        return phase==where and sch['selection']==key
    def realize(self,v,formation):
        hit=v in self.names
        if formation:
            if not hit or self.m==16:self.ordinal+=1
            if not hit:self.names[v]=['formed',self.ordinal]
        return self.names.get(v),hit
    def event(self,d,s,vst,a,row,vals,price,result=None,formation=False):
        self.spend_step();k=[d,s,vst];q=list(price)
        if self.m==1 and row=='entry':q[0]+=1
        if self.m==2 and row=='literal':q[0]+=1
        if self.m==3 and row=='local':q[0]+=1
        if self.m==4 and row=='call':q[0]+=1
        if self.m==5 and row=='tuple':q[0]=sum(h(v) for v in dict.fromkeys(vals))+len(set(vals))+1;q[1]=len(set(vals))+1
        if self.m==14 and formation and result in self.names:q[1]=0
        def stop(phase,kind,axis=None,outstanding=None):
            t={'kind':kind,'site':k,'activation':a,'phase':phase,'prefix':len(self.events),'paid':list(self.paid)}
            if kind=='host':t['cause']=self.d['context']['schedule']['cause']
            else:
                t['axis']=axis
                av=self.avail()
                t['pre_attempt']=av
                t['event_debit']=[0,0]
                t['requested_work']=q[0]
                t['work_deficit']=max(0,q[0]-av[0])
                # E3 53, ADD 9, SUB 24/37. This is a mathematical bound
                # expression with model references, not an actual private-wire
                # field or a verified external descriptor identity.
                if axis=='W' and row in ('add.natural','sub.natural'):
                    x,y=vals;aa,bb=bits(x),bits(y);mm=max(aa,bb)
                    if row.startswith('add'): S=[aa+1] if aa==bb and aa>=2 else [mm,mm+1]
                    elif aa<bb:S=[1]
                    elif aa==bb:S=list(range(1,max(1,aa-1)+1))
                    elif aa==bb+1:S=list(range(1,aa+1))
                    else:S=[aa-1,aa]
                    D=sorted(set(max(0,z-av[1]) for z in S))
                    t['requested_construction']=S[0] if len(S)==1 else None
                    t['possible_C_widths']=S
                    t['possible_C_deficits']=D
                    t['construction_deficit']=D[0] if len(D)==1 else None
                    t['construction_status']='sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined'
                    t['construction_lower_deficit']=D[0]
                    t['symbolic_deficit']={'operation':row.split('.')[0],'profile_label':self.d['context']['descriptors']['profile'],'row':row,'site':k,'arguments':[self.names.get(z) for z in vals],'effective_C':av[1]}
                else:
                    t['requested_construction']=q[1]
                    t['construction_deficit']=max(0,q[1]-av[1])
            if outstanding is not None:t['outstanding']=outstanding
            raise Stop(t)
        if self.hook('before-quote',k):stop('before-quote','host',outstanding=[0,0])
        av=self.avail()
        if av[0]<q[0]:stop('quote','cut','W')
        if av[1]<q[1]:stop('sized' if row in ('add.natural','sub.natural') else 'quote','cut','C')
        if self.hook('hold',k):stop('hold','host',outstanding=q)
        for i in range(2):self.paid[i]+=q[i]
        rn,hit=(self.realize(result,formation) if result is not None else (None,False))
        record={'site':k,'activation':a,'row':row,'debit':q,'arguments':[self.names.get(x) for x in vals],'result':rn,'interned':hit if formation else None,'prefix':list(self.paid)}
        self.events.append(record);self.timeline.append(['event',record])
        if self.d['selection']==k:self.sample=[q,self.avail()]
        if self.hook('commit',k):stop('commit','host',outstanding=[0,0])
        return result
    def pattern(self,p,v,env,d,i):
        if p[0]=='var':
            env[d+'.r'+str(i)+'.'+p[1]]=v;return True
        if type(v) is int or v[0]!='case' or (v[1],v[2])!=(p[1],p[2]):return False
        if not p[3]:return v[3]==EMPTY
        return self.pattern(p[3][0],v[3],env,d,i)
    def evaluate(self,d,s,a,env):
        node=self.ds[d]['sites'][s];op=node[0];vst=self.touch(d,s)
        def go(t):return self.evaluate(d,t,a,env)
        def emit(row,vals,price,result=None,form=False):return self.event(d,s,vst,a,row,vals,price,result,form)
        def obtain(ids):
            out=[None]*len(ids);order=range(len(ids)-1,-1,-1) if self.m==12 else range(len(ids))
            for i in order:out[i]=go(ids[i])
            return out
        if op=='literal':return emit(op,[],(1,0),self.pool[node[1]])
        if op=='local':return emit(op,[],(1,0),env[node[1]])
        if op=='let':
            v=go(node[1]);e=dict(env);e[d+'.'+s]=v
            self.structural('let',d,s,a,[self.names[v],len(self.events)])
            return self.evaluate(d,node[2],a,e)
        if op=='tuple':
            vals=obtain(node[1])
            return emit('tuple',vals,(sum(h(v) if self.m!=6 or type(v) is int or v[0]!='case' else h(v[3]) for v in vals)+len(vals)+1,len(vals)+1),T(*vals),True)
        if op=='case':
            v=go(node[3]);return emit('case',[v],((h(v) if self.m!=6 or type(v) is int or v[0]!='case' else h(v[3]))+2,2),C(node[1],node[2],v),True)
        if op=='call':
            vals=obtain(node[2]);emit('call',vals,(1,0));self.act+=1;ac=self.act;f=self.ds[node[1]];fd=node[1]
            if 'root' in f:return self.evaluate(fd,f['root'],ac,{fd+'.'+p:v for p,v in zip(f['parameters'],vals)})
            candidates=list(enumerate(f['rules']))
            if self.m==20:candidates.reverse()
            for i,r in candidates:
                en={}
                if all(self.pattern(p,v,en,fd,i) for p,v in zip(r['patterns'],vals)):
                    self.structural('rule',fd,r['body'],ac,[i]);return self.evaluate(fd,r['body'],ac,en)
            self.structural('unmatched',fd,s,ac,[])
            raise Stop({'kind':'failure','definition':fd,'arguments':[expand(v) for v in vals],'held':[]})
        if op=='case_of':
            self.structural('enter',d,s,a,[vst]);v=go(node[1]);same=type(v) is not int and v[0]=='case' and v[1]==node[2]
            if same:
                for i,(j,b) in enumerate(node[3]):
                    if v[2]==j:
                        self.structural('select',d,s,a,[vst,i]);en=dict(env);en[d+'.'+s+'.b'+str(i)]=v[3];return self.evaluate(d,b,a,en)
                if node[4] is None:raise Stop({'kind':'MODEL-OUTSIDE'})
                self.structural('select',d,s,a,[vst,'else']);return go(node[4])
            self.structural('select',d,s,a,[vst,'outside']);return NONE
        if op=='length':
            v=go(node[1]);ok=type(v) is not int and v[0]=='tuple'
            if not ok:return emit('length.wrong-kind',[v],(h(v)+1,0),NONE)
            j=len(set(v[1:])) if self.m==11 else len(v)-1
            return emit('length.tuple',[v],(1+bits(j),bits(j)),j,True)
        ids=node[2] if op=='prim' else node[1:]
        if op=='prim' and self.m==13 and ids[0]==ids[1]:x=go(ids[0]);y=x
        else:x,y=obtain(ids)
        if op=='get':
            inside=type(x) is not int and x[0]=='tuple' and type(y) is int and y<len(x)-1
            row='get.inside' if inside else ('get.outside' if type(x) is not int and x[0]=='tuple' and type(y) is int else 'get.wrong-kind')
            if inside:
                v=x[1+y] if self.m!=10 else x[1+(y+1)%(len(x)-1)]
            else:v=NONE
            return emit(row,[x,y],(h(x)+h(y)+1,0),v)
        op=node[1]
        if type(x) is not int or type(y) is not int:return emit(op+'.wrong-kind',[x,y],(h(x)+h(y)+1,0),NONE)
        aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2))
        if op=='add':
            v=x+y+(1 if self.m==7 else 0);q=(aa+bb+3*(m+1)+4*p,bits(v));row='add.natural'
        elif op=='sub':
            v=max(0,y-x) if self.m==8 else max(0,x-y);q=(aa+bb+aa+4*p+2*(m+1),bits(v));row='sub.natural'
        else:
            j=0 if x<y else 2 if x>y else 1
            if self.m==9 and j==1:j=2
            v=C('order',j,EMPTY);q=(aa+bb+4+4*p+(2*m if aa==bb else 0),2);row='compare.same-width' if aa==bb else 'compare.different-width'
        return emit(row,[x,y],q,v,True)
    def run(self):
        profile=self.d['context']['descriptors']['profile'];missing=sum('rules' in f for f in self.ds.values())+sum(v[0]=='case_of' for f in self.ds.values() for v in f['sites'].values())
        if profile=='a3a-pair' and missing:return {'terminal':{'kind':'pre-entry','grounds':missing},'events':[],'timeline':[],'paid':[0,0],'sample':None}
        d=self.pr['entry'];f=self.ds[d];x=self.pool[self.d['admissions'][self.d['offered'][0]]]
        try:
            self.event(d,'entry',self.touch(d,'entry'),1,'entry',[],(1,0),x)
            v=self.evaluate(d,f['root'],1,{d+'.'+f['parameters'][0]:x})
            t={'kind':'return','value':expand(v),'name':self.names[v]}
        except Stop as e:t=e.t
        sample=(self.sample or [[0,0],self.avail()]) if self.obs=='linked-exact' else None
        if self.m==17 and sample is not None:sample=[sample[0],self.avail()]
        return {'terminal':t,'events':self.events,'timeline':self.timeline,'paid':self.paid,'sample':sample}
def run(d,observer='linked-exact',mut=0):return Eval(d,observer,mut).run()
