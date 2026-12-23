"""Author exact normalized C432, not a native evaluator."""
def bits(n):return max(1,n.bit_length())
def nat(n):return type(n) is int and n>=0
def value(n):return nat(n) or n is None or type(n) is list and all(value(x) for x in n)
def h(n):return bits(n) if nat(n) else 1
def make(v,ref,producer,origin=None):return dict(v=v,ref=ref,producer=producer,origin=origin)
def valid(d):
    sites={'@entry'};seen={'@entry'}
    def visit(e,scope):
        if type(e) is not list or len(e)<2:return False
        o,s=e[:2]
        if type(s)is not str or '#' in s or s in seen:return False
        seen.add(s)
        if o not in ('let','for'):sites.add(s)
        if o=='lit':return len(e)==3 and value(e[2])
        if o=='local':return len(e)==3 and e[2] in scope
        if o=='tuple':return len(e)==3 and type(e[2]) is list and all(visit(x,scope) for x in e[2])
        if o=='let':return len(e)==5 and type(e[2]) is str and e[2] not in scope and visit(e[3],scope) and visit(e[4],scope|{e[2]})
        if o=='add':return len(e)==4 and visit(e[2],scope) and visit(e[3],scope)
        if o=='fail':return len(e)==3 and visit(e[2],scope)
        if o=='for':
            if len(e)!=6:return False
            _,s,c,seed,b,mode=e
            if mode not in ('last','row') or mode=='last' and seed is None:return False
            if s+'.x' in scope or s+'.y' in scope:return False
            sites.add(s+'#turn')
            if mode=='row':sites.update((s+'#header',s+'#append'))
            return visit(c,scope) and (seed is None or visit(seed,scope)) and visit(b,scope|{s+'.x'}|({s+'.y'} if seed is not None else set()))
        return False
    try:
        if not value(d['arg']) or len(d['grant'])!=2 or not all(nat(n) for n in d['grant']) or not visit(d['root'],{'x'}):return False
        for k,l in [('stop',3),('select',2)]:
            if k in d:
                m=d[k]
                if type(m) is not list or len(m)!=l or m[0] not in sites or not nat(m[1]) or m[1]==0:return False
                if l==3 and m[2] not in ('before','hold','commit'):return False
        return True
    except (KeyError,TypeError,IndexError):return False
class Halt(Exception):pass
class Run:
    def __init__(self,d):
        self.d=d
        self.bal=list(d['grant']);self.events=[];self.structures=[];self.next=1;self.paid=0;self.visits={};self.struct_visits={};self.sample=None
    def visit(self,s,struct=False):
        a=self.struct_visits if struct else self.visits
        a[s]=a.get(s,0)+1;return a[s]
    def pay(self,site,row,w,c,ref=None,fresh=False,data=None,sized=False,effect=None):
        v=self.visit(site);before=self.bal[:];st=self.d.get('stop');form=None;phase='commit';debit=[0,0];ordinal=None;result=None
        request=[w,c];deficit=[max(0,w-before[0]),max(0,c-before[1])]
        if st==[site,v,'before']:phase='before';request=None;deficit=None;end='host-stop'
        elif before[0]<w:
            phase='WorkCheck';end='work'
            if sized:request=[w,None];deficit=[w-before[0],None]
        elif before[1]<c:phase='ConstructionCheck';end='construction'
        elif st==[site,v,'hold']:phase='hold';end='host-stop';deficit=[0,0]
        else:
            end='host-stop' if st==[site,v,'commit'] else None
            self.paid+=1;ordinal=self.paid
            if fresh:form='F:'+str(self.next);self.next+=1
            result=form if fresh else ref
            self.bal[0]-=w;self.bal[1]-=c;debit=[w,c]
            if effect:effect()
        ev=dict(site=site,visit=v,row=row,request=request,before=before,after=self.bal[:],deficit=deficit,phase=phase,debit=debit,ordinal=ordinal,formed=form,ref=result,data=data)
        self.events.append(ev)
        if self.d.get('select')==[site,v]:self.sample=ev
        if end:raise Halt(end)
        return result,ordinal
    def ev(self,e,env):
        o,s,*a=e
        if o=='lit':
            ref,k=self.pay(s,'literal.read',1,0,ref='L:'+s);return make(a[0],ref,k)
        if o=='local':
            q=env[a[0]];ref,k=self.pay(s,'local.read',1,0,ref=q['ref']);return make(q['v'],ref,k)
        if o=='tuple':
            vs=[self.ev(x,env) for x in a[0]]
            ref,k=self.pay(s,'tuple.form',sum(h(x['v']) for x in vs)+len(vs)+1,len(vs)+1,fresh=True);return make([x['v']for x in vs],ref,k)
        if o=='let':return self.ev(a[2],dict(env,**{a[0]:self.ev(a[1],env)}))
        if o=='add':
            x,y=[self.ev(z,env)['v'] for z in a]
            if nat(x) and nat(y):
                u,v=bits(x),bits(y);r=max(u,v)+1;w=u+v+3*r+4*bits(2*(u+v+2))
                ref,k=self.pay(s,'add.natural',w,bits(x+y),fresh=True,sized=True);return make(x+y,ref,k)
            ref,k=self.pay(s,'add.wrong-kind',h(x)+h(y)+1,0,ref='none');return make(None,ref,k)
        if o=='fail':
            self.ev(a[0],env);self.pay(s,'call.ordinary',1,0);raise Halt('failure')
        if o=='for':
            c,seed,b,mode=a
            n=self.ev(c,env);carry=self.ev(seed,env) if seed is not None else None
            j=self.visit(s,True);self.structures.append(dict(kind='enter',site=s,visit=j,mode=mode,bound=n['v']))
            if not nat(n['v']):
                self.structures.append(dict(kind='wrong',site=s,visit=j,producer=n['producer']))
                return make(None,'none',n['producer'],dict(site=s,visit=j,count_producer=n['producer'],prior=n['origin']))
            entries=[]
            try:
                if mode=='row':rowref,rowprod=self.pay(s+'#header','row.header',1,1,fresh=True,data={'loop':s})
                for i in range(n['v']):
                    r,k=self.pay(s+'#turn','for.turn',1+bits(i),bits(i),fresh=True,data={'loop':s,'i':i})
                    scope=dict(env);scope[s+'.x']=make(i,r,k)
                    if seed is not None:scope[s+'.y']=carry
                    v=self.ev(b,scope)
                    if mode=='row':
                        data=dict(loop=s,i=i,entry=v['ref'],producer=v['producer'],row_ref=rowref)
                        _,rowprod=self.pay(s+'#append','row.append',1+h(v['v']),1,ref=rowref,data=data,effect=lambda:entries.append(v))
                    if seed is not None:carry=v
                q=make([x['v'] for x in entries],rowref,rowprod) if mode=='row' else carry
                self.structures.append(dict(kind='final',site=s,visit=j,filled=len(entries),ref=q['ref'],producer=q['producer']))
                return q
            except Halt:
                self.structures.append(dict(kind='abandon',site=s,visit=j,filled=len(entries)));raise
        raise AssertionError(o)
    def execute(self):
        q=None
        if not valid(self.d):e='document-error'
        else:
            try:
                r,k=self.pay('@entry','top.entry',1,0,ref='arg')
                q=self.ev(self.d['root'],{'x':make(self.d['arg'],r,k)});e='return'
            except Halt as ex:e=ex.args[0]
        return dict(end=e,events=self.events,structures=self.structures,remaining=self.bal,next=self.next,result=q,sample=self.sample)
def run(doc):return Run(doc).execute()
