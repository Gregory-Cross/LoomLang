import hashlib,json,copy,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
P=HERE.parent
for item in json.loads((P/'public-inputs.json').read_text())['files']:
    assert hashlib.sha256((P/'inputs'/item['path']).read_bytes()).hexdigest()==item['sha256']
EMPTY=('t',); NONE=('c','option',0,EMPTY)
def t(*a):return ('t',)+a
def c(ch,j,v):return ('c',ch,j,v)
def tag(v):return 'natural' if type(v)==int else 'tuple' if v[0]=='t' else 'case'
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if type(v)==int else 1
def enc(v):
    if type(v)==int:return v
    if v[0]=='t':return {'tuple':[enc(a) for a in v[1:]]}
    return {'case':[v[1],v[2],enc(v[3])]}
def kj(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def header(v,ref):return {'reference':ref,'kind':tag(v),**({'width':bits(v)} if type(v)==int else {'arity':len(v)-1} if v[0]=='t' else {})}
def pair(a,b):return [a,b]
def plus(a,b):return [a[0]+b[0],a[1]+b[1]]
def minus(a,b):return [a[0]-b[0],a[1]-b[1]]
def eqwhere(a,b):return [a[0],a[1],a[2]]==list(b)
class Halt(Exception):
    def __init__(self,kind,value):self.kind=kind;self.value=value
class B:
    def __init__(self):self.n=0;self.defs={}
    def N(self,op,*args):self.n+=1;return [str(self.n),op,*args]
    def lit(self,v):return self.N('lit',v)
    def loc(self,v):return self.N('local',v)
    def pr(self,op,x,y):return self.N(op,x,y)
    def tup(self,*x):return self.N('tuple',list(x))
    def cas(self,ch,j,x):return self.N('case',ch,j,x)
    def ana(self,x,ch,arms,els):return self.N('analysis',x,ch,arms,els)
    def cal(self,f,*args):return self.N('call',f,list(args))
    def let(self,name,x,y):return self.N('let',name,x,y)
    def define(self,name,params,root):self.defs[name]={'parameters':params,'root':root}
    def rules(self,name,params,heads):self.defs[name]={'parameters':params,'rules':heads}
    def program(self,f,v,root,sel=None,sched=None,profile='a3b-pair'):
        self.define('main',['x'],root);return {'family':f,'defs':self.defs,'offered':v,'selection':sel or ['main','entry',1],'schedule':sched,'profile':profile}
def population():
    out=[]
    for n in range(15):
        a=n%5; b=(2*n+1)%7
        for fam in range(24):
            z=B(); L=z.lit; R=z.loc; O=z.pr; T=z.tup; C=z.cas; A=z.ana; F=z.cal; G=z.let; N=z.N
            p=a
            sched=None; sel=None; profile='a3a-pair'
            if fam==0:root=L(n)
            elif fam==1:root=G('v',L(n),R('v'));sel=['main',root[4][0],1]
            elif fam==2:root=O('add',L(a),L(b))
            elif fam==3:root=O('sub',L(a),L(b))
            elif fam==4:root=O('compare',L(2+n%2),L(4+(n%3)))
            elif fam==5:root=O('compare',L(4+n%4),L(4+(n//2)%4))
            elif fam==6:root=N('get',L(t(a,b)),L(n%2))
            elif fam==7:root=N('get',L(t(a,b)),L(2+n%3))
            elif fam==8:root=N('get',L(c('option',1,a)),L(b))
            elif fam==9:root=N('length',L(t(*([a]*(n%4)))))
            elif fam==10:root=N('length',L(c('option',1,n)))
            elif fam==11:root=O('add',L(c('option',1,a)),L(n))
            elif fam==12:root=O('sub',L(n),L(t(b)))
            elif fam==13:root=O('compare',L(c('option',1,n)),L(t(b)))
            elif fam==14:root=T() if n==0 else T(L(n),L(n))
            elif fam==15:root=C('option',1,L(n))
            elif fam==16:
                profile='a3b-pair';root=A(L(c('option',n%2,n)),'option',[[1,'arm',R('arm')]],L(n+1))
            elif fam==17:
                profile='a3b-pair';root=G('v',A(L(n),'option',[[1,'arm',R('arm')]],L(n+1)),R('v'))
            elif fam==18:
                profile='a3b-pair';sub=A(L(c('option',1,n)),'option',[[0,'u',L(a)],[1,'v',C('option',1,R('v'))]],None)
                root=A(sub,'option',[[1,'q',R('q')]],L(b))
            elif fam==19:
                z.define('f',['u','v'],T(R('u'),R('v')));root=F('f',L(n),L(n));sel=['main',root[0],1]
            elif fam==20:
                profile='a3b-pair';z.rules('f',['u'],[[[['con','option',0,None]],L(99)],[[['con','option',1,['var','v']]],R('v')],[ [['var','q']],L(42)]])
                root=F('f',L(c('option',1,n)));sel=['main',root[0],1]
            elif fam==21:
                profile='a3b-pair';z.rules('f',['u'],[[[['con','option',1,None]],L(99)]])
                ff=F('f',L(n))
                root=[T(L(a),ff),C('option',1,ff),O('add',L(a),ff),G('v',ff,R('v')),A(ff,'option',[[0,'z',R('z')],[1,'q',R('q')]],None)][n%5]
                # Discard other unchosen builder nodes; each root only includes ff once.
                sel=['main',ff[0],1]
            elif fam==22:
                profile='a3b-pair';z.define('f',['u'],R('u'))
                root=F('f',A(L(n),'option',[[0,'k',L(a)],[1,'q',L(b)]],None));sel=['main',root[0],1]
            else:
                root=G('v',O('add',L(a),L(b)),R('v'))
                target=root[3][0];sched={'selection':['main',target,1],'after':['before-quote','hold','commit'][n%3],'cause':'planned-test-boundary'}
                sel=['main',target,1]
            prog=z.program(fam,p,root,sel,sched,profile)
            # Include a real unused natural catalogue entry to vary independently.
            prog['extra_catalogue']=[n+100]
            prog['id']=f'F{fam:02d}V{n:02d}';out.append(prog)
    return out
def freeze_value(v):
    if isinstance(v,list):return tuple(freeze_value(x) for x in v)
    return v
def walk_nodes(node):
    yield node
    op=node[1]
    kids=([node[2],node[3]] if op in ('add','sub','compare','get') else [node[2]] if op=='length' else node[2] if op=='tuple' else [node[4]] if op=='case' else [node[3],node[4]] if op=='let' else node[3] if op=='call' else [node[2]]+[a[2] for a in node[4]]+([node[5]] if node[5] is not None else []) if op=='analysis' else [])
    for k in kids:yield from walk_nodes(k)
class Engine:
    def __init__(self,prog,grant):
        self.p=prog; self.gr=list(grant);self.rem=list(grant);self.spent=[0,0];self.npaid=0;self.vis=Counter();self.act=1;self.frames=[];self.subject=[];self.used=set();self.misses=0;self.names={};self.values={}
        def seed(v):
            if v in self.names:return
            if type(v)!=int:
                for a in (v[1:] if v[0]=='t' else [v[3]]):seed(a)
            ref=['canonical','natural-zero'] if v==0 else 'p'+str(len(self.names))
            self.names[v]=ref;self.values[kj(ref)]=v
        seed(prog['offered'])
        for v in prog['extra_catalogue']:seed(v)
        for d in prog['defs'].values():
            for body in [d['root']] if 'root' in d else [rr[1] for rr in d['rules']]:
                for n in walk_nodes(body):
                    if n[1]=='lit':seed(n[2])
        if EMPTY not in self.names:
            self.names[EMPTY]=['builtin','empty-tuple'];self.values[kj(self.names[EMPTY])]=EMPTY
        if NONE not in self.names:
            self.names[NONE]=['builtin','none'];self.values[kj(self.names[NONE])]=NONE
        self.lines=[{'kind':'start','program':prog['id'],'profile':prog['profile'],'grant':self.gr[:],'selection':prog['selection'],'schedule':prog['schedule']}]
        self.sample=None
    def fresh(self,d,o,a):
        self.vis[(d,o)]+=1;return [d,o,self.vis[(d,o)],a]
    def origin(self,v,w,paid=None,ref=None,kind='paid'):
        return {'value':v,'reference':self.names[v] if ref is None else ref,'origin':[kind,w],'paid':paid}
    def show(self,o):
        return {'reference':o['reference'],'origin':o['origin'],'paid':o['paid']}
    def sched(self,w,phase):return self.p['schedule'] is not None and eqwhere(w,self.p['schedule']['selection']) and self.p['schedule']['after']==phase
    def event(self,loc,kind,ops,form,w,cost,resultfn,action=None):
        # Caller has obtained operands, but no natural result computed yet.
        before=self.rem[:]; e={'kind':'event','at':loc,'form':form,'pre':before,'remaining':before[:],'debit':[0,0],'prefix':self.npaid,'cumulative':self.spent[:],
             'pending':copy.deepcopy(self.frames),'subjects':copy.deepcopy(self.subject),'fragments':[],'outstanding':[0,0],'terminal':None}
        def finish(term):
            e['terminal']=term;self.lines.append(e)
        def interrupt(phase,pair):
            return {'kind':'HostStop','after':phase,'cause':self.p['schedule']['cause'],'committed_prefix':self.npaid,'committed_pair':self.spent[:],'outstanding_at_stop':pair[:]}
        if self.sched(loc,'before-quote'):
            finish({'stop':interrupt('before-quote',[0,0])});raise Halt('host',{'cause':self.p['schedule']['cause']})
        hh=[header(o['value'],o['reference']) for o in ops]
        e['quote']={'w':w,'c':cost,'headers':hh,'origins':[self.show(o) for o in ops]}
        if action is not None:e['quote']['action']=action
        e['fragments']=['Quote']
        if form=='call.ordinary':
            origins=[o['paid'] for o in ops]
            assert None not in origins and len(set(origins))==len(origins) and not set(origins)&self.used
            assert all(1<=x<=self.npaid for x in origins)
            self.used.update(origins);e['quote']['positions']=origins
        natural=cost is None
        dw=max(0,w-before[0])
        if natural:
            e['fragments'].append('WorkCheck')
            e['work_affordable']=dw==0
            if dw:
                aa,bb=[q['width'] for q in hh]
                if kind=='add':S={aa+1} if aa==bb and aa>=2 else {max(aa,bb),max(aa,bb)+1}
                else:
                    if aa<bb:S={1}
                    elif aa==bb:S=set(range(1,max(1,aa-1)+1))
                    elif aa==bb+1:S=set(range(1,aa+1))
                    else:S={aa-1,aa}
                D=sorted({max(0,s-before[1]) for s in S})
                e['width_cut']={'S':sorted(S),'D':D,'min':D[0],'status':'sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined',
                   'bound':{'descriptor':self.p['profile'],'row':form,'at':loc,'operands':[r['reference'] for r in hh],'effective_C':before[1],'expression':'max(0,bits(result)-C)'},
                   'exact_c':next(iter(S)) if len(S)==1 else None,'exact_deficit':D[0] if len(D)==1 else None}
                finish({'cut':'work','work_deficit':dw});raise Halt('cut',{'axis':'work'})
            e['fragments']+=['WorkHold','SizePass'];v,route=resultfn();cost=bits(v)
            e['size']={'measured':cost,'ordered':hh}
            e['fragments'].append('ConstructionCheck')
        else:
            e['fragments'].append('PairCheck')
        dc=max(0,cost-before[1]);e['check']={'requested':[w,cost],'deficits':[dw,dc],'work_affordable':dw==0,'construction_affordable':dc==0}
        if dw or dc:
            if natural:e['fragments'].append('ReleaseWorkHold')
            if form=='call.ordinary' and action.get('ruled'):e['matcher_unreached']=True
            axis='work' if dw else 'construction';finish({'cut':axis});raise Halt('cut',{'axis':axis})
        q=[w,cost];e['fragments'].append('FullHold')
        if self.sched(loc,'hold'):
            e['fragments']+=['HostStop','ReleaseFullHold'];finish({'stop':interrupt('hold',q)});raise Halt('host',{'cause':self.p['schedule']['cause']})
        if not natural:v,route=resultfn()
        e['fragments']+=['Stage','Commit'];e['stage']={'route':route}
        if v is not None:
            hit=v in self.names
            if not hit:
                self.misses+=1;self.names[v]=['formed',self.misses];self.values[kj(self.names[v])]=v
            e['stage'].update({'value':enc(v),'reference':self.names[v]})
            if form in ('tuple.form','case.form','add.natural','sub.natural','compare.same-width','compare.different-width','length.tuple'):
                e['stage']['interned']=hit
            if form=='compare.same-width':
                left,right=(o['value'] for o in ops)
                scan=[]
                for i in range(bits(left)-1,-1,-1):
                    u=(left>>i)&1;vv=(right>>i)&1;scan.append([i,u,vv])
                    if u!=vv:break
                e['stage']['comparison_scan']=scan
            if form=='compare.different-width':e['stage']['comparison_scan']=[]
            if form=='get.position-pending':
                tup,index=(o['value'] for o in ops);j=len(tup)-1
                e['stage']['position_check']={'header_bypass':j==0 or bits(index)>bits(j),'slot':index if route=='inside' else None}
        self.rem=minus(before,q);self.spent=plus(self.spent,q);self.npaid+=1
        e['debit']=q;e['remaining']=self.rem[:];e['cumulative_after']=self.spent[:];e['commit_number']=self.npaid
        if eqwhere(loc,self.p['selection']):self.sample=[q,self.rem[:]]
        term={'commit':self.npaid}
        if self.sched(loc,'commit'):term['stop']=interrupt('commit',[0,0])
        finish(term)
        if 'stop' in term:raise Halt('host',{'cause':self.p['schedule']['cause']})
        return self.origin(v,loc,self.npaid) if v is not None else self.npaid
    def structural(self,k,**kw):self.lines.append({'kind':k,**kw})
    def operands(self,d,a,nodes,env,where):
        frame={'at':where,'done':[],'next':1}; self.frames.append(frame);out=[]
        for node in nodes:
            o=self.eval(d,a,node,env);out.append(o);frame['done'].append(self.show(o));frame['next']+=1
        self.frames.pop();return out
    def match(self,pat,o,env):
        if pat[0]=='var':env[pat[1]]=o;return True
        v=o['value']
        if type(v)==int or v[0]!='c' or v[1]!=pat[1] or v[2]!=pat[2]:return False
        if pat[3] is None:return v[3]==EMPTY
        return self.match(pat[3],self.origin(v[3],o['origin'][1],o['paid'],kind='payload'),env)
    def eval(self,d,a,node,env):
        site,op,*xs=node;at=self.fresh(d,site,a)
        if op=='lit':return self.event(at,op,[],'literal.read',1,0,lambda:(xs[0],'literal'),{'literal':self.names[xs[0]]})
        if op=='local':return self.event(at,op,[],'local.read',1,0,lambda:(env[xs[0]]['value'],'local'),{'binder':xs[0],'source':self.show(env[xs[0]])})
        if op=='let':
            nm,init,body=xs
            v=self.eval(d,a,init,env);self.structural('let.extend',at=at,binder=nm,source=self.show(v))
            return self.eval(d,a,body,{**env,nm:v})
        if op=='analysis':
            sub,ch,arms,els=xs;self.subject.append(at);self.structural('subject.enter',at=at)
            s=self.eval(d,a,sub,env);self.subject.pop();v=s['value']
            if type(v)!=int and v[0]=='c' and v[1]==ch:
                for i,(j,nm,b) in enumerate(arms):
                    if j==v[2]:
                        payload=self.origin(v[3],s['origin'][1],s['paid'],kind='payload')
                        self.structural('subject.select',at=at,subject=self.show(s),route='arm',position=i,payload=self.show(payload))
                        return self.eval(d,a,b,{**env,nm:payload})
                assert els is not None
                self.structural('subject.select',at=at,subject=self.show(s),route='else')
                return self.eval(d,a,els,env)
            self.structural('subject.select',at=at,subject=self.show(s),route='none')
            return self.origin(NONE,at,s['paid'],kind='Q-CaseNone')
        if op=='call':
            f,args=xs;vs=self.operands(d,a,args,env,at);target=self.p['defs'][f]
            commit=self.event(at,op,vs,'call.ordinary',1,0,lambda:(None,'transfer'),{'definition':f,'ruled':'rules' in target})
            self.act+=1;aa=self.act
            self.structural('transfer',at=at,definition=f,activation=aa,arguments=[self.show(o) for o in vs])
            if 'root' in target:result=self.eval(f,aa,target['root'],dict(zip(target['parameters'],vs)))
            else:
                inspected=[];res=None
                for i,(pats,body) in enumerate(target['rules']):
                    binds={}
                    first=None
                    for j,(pat,o) in enumerate(zip(pats,vs),1):
                        if not self.match(pat,o,binds):first=j;break
                    if first is not None:inspected.append({'rule':i,'first_failed':first,'discarded':{k:self.show(v) for k,v in binds.items()}});continue
                    self.structural('matcher',at=at,activation=aa,inspected=inspected,selected=i,bindings={k:self.show(v) for k,v in binds.items()})
                    res=self.eval(f,aa,body,binds);break
                if res is None:
                    self.structural('matcher',at=at,activation=aa,inspected=inspected,selected=None)
                    raise Halt('failure',{'definition':f,'arguments':[enc(o['value']) for o in vs],'held':[]})
                result=res
            self.structural('return.transfer',at=at,source=self.show(result),creator=commit)
            return self.origin(result['value'],at,commit)
        if op=='tuple':
            vs=self.operands(d,a,xs[0],env,at);j=len(vs)
            return self.event(at,op,vs,'tuple.form',sum(h(o['value']) for o in vs)+j+1,j+1,lambda:(t(*(o['value'] for o in vs)),'formation'))
        if op=='case':
            ch,j,node=xs;vs=self.operands(d,a,[node],env,at)
            return self.event(at,op,vs,'case.form',h(vs[0]['value'])+2,2,lambda:(c(ch,j,vs[0]['value']),'formation'),{'choice':ch,'ordinal':j})
        vs=self.operands(d,a,xs,env,at);v=[o['value'] for o in vs]
        if op=='length':
            if tag(v[0])=='tuple':
                j=len(v[0])-1;return self.event(at,op,vs,'length.tuple',1+bits(j),bits(j),lambda:(j,'tuple'))
            return self.event(at,op,vs,'length.wrong-kind',h(v[0])+1,0,lambda:(NONE,'wrong-kind'))
        x,y=v
        if op=='get':
            if tag(x)=='tuple' and type(y)==int:
                return self.event(at,op,vs,'get.position-pending',2+bits(y),0,lambda:(x[y+1],'inside') if y<len(x)-1 else (NONE,'outside'))
            return self.event(at,op,vs,'get.wrong-kind',h(x)+h(y)+1,0,lambda:(NONE,'wrong-kind'))
        if type(x)!=int or type(y)!=int:return self.event(at,op,vs,op+'.wrong-kind',h(x)+h(y)+1,0,lambda:(NONE,'wrong-kind'))
        aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2))
        if op in ('add','sub'):
            w=aa+bb+(m+1 if op=='add' else aa)+4*p+2*(m+1)
            return self.event(at,op,vs,op+'.natural',w,None,lambda:((x+y if op=='add' else max(x-y,0)),'natural'))
        assert op=='compare';w=aa+bb+3+4*p+1+(2*m if aa==bb else 0);route='same-width' if aa==bb else 'different-width'
        return self.event(at,op,vs,'compare.'+route,w,2,lambda:(c('order',0 if x<y else 2 if x>y else 1,EMPTY),route))
    def run(self):
        start=self.p['offered'];loc=self.fresh('main','entry',1)
        try:
            en=self.event(loc,'entry',[],'top.entry',1,0,lambda:(start,'binding'),{'input':self.names[start],'binder':'x'})
            r=self.eval('main',1,self.p['defs']['main']['root'],{'x':en});end={'result':enc(r['value'])}
        except Halt as z:
            if z.kind in ('cut','host'):
                for s in reversed(self.subject):self.structural('subject.cut',at=s,stop=z.value)
                end={'stop':z.value}
            else:end={'failure':z.value}
        assert self.npaid<=256
        self.structural('projection',**end,public_actions=[],later_readable_state={},selected=self.sample or [[0,0],self.rem[:]],settled=self.rem[:],committed=self.spent[:])
        return self.lines

def transform(transcript,grant):
    """Uses only normalized private transcript, not program, AST or value evaluator."""
    first=transcript[0];assert first['kind']=='start'
    assert all(0<=a<=b for a,b in zip(grant,first['grant']))
    lines=[{**first,'grant':list(grant)}]; avail=list(grant); paid=0; spent=[0,0];sample=None
    selection=first['selection']
    def make_cut(event,w,cost,arith):
        # Independently construct only reached fragments and fields; do not copy staged data.
        E={k:event[k] for k in ['kind','at','form','prefix','cumulative','pending','subjects']}
        E.update(pre=avail[:],remaining=avail[:],debit=[0,0],outstanding=[0,0],quote=event['quote'])
        dw=max(0,w-avail[0]);dc=None if cost is None else max(0,cost-avail[1])
        if arith and dw:
            aa,bb=[r['width'] for r in E['quote']['headers']]
            if event['form']=='add.natural':
                sizes=[aa+1] if aa==bb and aa>1 else [max(aa,bb),max(aa,bb)+1]
            else:
                # independently express cases by extrema and cardinality
                lo,hi=(1,1) if aa<bb else (1,max(1,aa-1)) if aa==bb else (1,aa) if aa-bb==1 else (aa-1,aa)
                sizes=list(range(lo,hi+1))
            image=sorted(set(0 if v<=avail[1] else v-avail[1] for v in sizes))
            E.update(fragments=['Quote','WorkCheck'],work_affordable=False,
              width_cut={'S':sizes,'D':image,'min':min(image),'status':('short' if min(image)>0 else 'undetermined' if max(image)>0 else 'sufficient'),
              'bound':{'descriptor':first['profile'],'row':event['form'],'at':event['at'],'operands':[r['reference'] for r in E['quote']['headers']],
               'effective_C':avail[1],'expression':'max(0,bits(result)-C)'},
              'exact_c':sizes[0] if len(sizes)==1 else None,'exact_deficit':image[0] if len(image)==1 else None},
              terminal={'cut':'work','work_deficit':dw})
            return E
        assert cost is not None
        E['check']={'requested':[w,cost],'deficits':[dw,dc],'work_affordable':dw==0,'construction_affordable':dc==0}
        if arith:
            assert dw==0; E['work_affordable']=True; E['size']=event['size']
            E['fragments']=['Quote','WorkCheck','WorkHold','SizePass','ConstructionCheck','ReleaseWorkHold']
        else:E['fragments']=['Quote','PairCheck']
        if event['form']=='call.ordinary' and event['quote']['action']['ruled']:E['matcher_unreached']=True
        E['terminal']={'cut':'work' if dw else 'construction'}
        return E
    def projection(end):
        return {'kind':'projection',**end,'public_actions':[],'later_readable_state':{},'selected':sample or [[0,0],avail[:]],'settled':avail[:],'committed':spent[:]}
    for r in transcript[1:]:
        if r['kind']=='projection':
            end={k:r[k] for k in ['result','failure','stop'] if k in r};lines.append(projection(end));return lines
        if r['kind']!='event':lines.append(r);continue
        assert r['prefix']==paid and r['cumulative']==spent
        if 'quote' in r:
            q=r['quote'];arith=q['c'] is None;w=q['w']; cost=r.get('size',{}).get('measured') if arith else q['c']
            if w>avail[0] or (cost is not None and cost>avail[1]):
                cut=make_cut(r,w,cost,arith);lines.append(cut);stop={'axis':cut['terminal']['cut']}
                # Open subject stack is reached evidence at the original check, not final long-run stack.
                for ss in reversed(r['subjects']):lines.append({'kind':'subject.cut','at':ss,'stop':stop})
                lines.append(projection({'stop':stop}));return lines
            # If long stopped by work, any shorter grant would have been caught above.
            assert 'cut' not in r['terminal']
        # For reached scheduled before-quote/hold/commit, identical boundary if all prior checks passed.
        rr={**r,'pre':avail[:]};debit=r['debit'];avail=[avail[0]-debit[0],avail[1]-debit[1]]
        rr['remaining']=avail[:];paid+=int('commit' in rr['terminal']);spent=[spent[0]+debit[0],spent[1]+debit[1]]
        if 'commit' in rr['terminal'] and eqwhere(rr['at'],selection):sample=[debit,avail[:]]
        lines.append(rr)
    raise AssertionError('missing terminal projection')
def render(trace,observer):
    # Canonical *normalized model* lines. The final private account is a distinct model line;
    # ordinary public projection never buys balances, linked buys only sample.
    lines=[{**trace[0],'observer':observer}]
    for r in trace[1:]:
        if r['kind']!='projection':lines.append(r);continue
        lines.append({'kind':'end-account','settled':r['settled'],'committed':r['committed']})
        public={k:v for k,v in r.items() if k not in ('settled','committed','selected')}
        if observer=='linked-exact':public['selected_debit'],public['available']=r['selected']
        lines.append(public)
    return tuple(kj(x).encode()+b'\n' for x in lines)
def lastrow(trace,full):
    e=next((r for r in reversed(trace) if r['kind']=='event'),None)
    p=trace[-1]
    if 'result' in p:return 'returned'
    if 'failure' in p:return 'failed'
    if 'cause' in p.get('stop',{}):return 'host:'+e['terminal']['stop']['after']
    assert 'stop' in p
    f=e['form']
    # get's paid route is not reached on short cut; long-run route is scoring-only.
    if f=='get.position-pending':
        ll=next(r for r in full if r.get('kind')=='event' and r['at']==e['at'])
        f='get.'+ll['stage']['route']+' (long-route score only)'
    return f+':'+p['stop']['axis']

def sample_run():
    programs=population()
    assert len(programs)==360
    # Distinct normalized written programs, not just same text with changed grant.
    for i,p in enumerate(programs):p['defs']['unused']={'parameters':['u'],'root':['dead','lit',i+1000]}
    assert len({kj(p['defs']) for p in programs})==360
    (HERE/'PROGRAMS.json').write_text(json.dumps(programs,ensure_ascii=False,indent=1)+'\n')
    stats=Counter(); rows=Counter(); family=Counter(); fullforms=Counter(); widths=Counter(); maxw=0;maxc=0;examples={}
    tot_digest=hashlib.sha256()
    for p in programs:
        initial=Engine(p,[512,32]).run()
        spent=initial[-1]['committed']
        outstanding=[0,0]
        last=next(r for r in reversed(initial) if r['kind']=='event')
        if last['terminal'].get('stop',{}).get('after')=='hold':outstanding=last['terminal']['stop']['outstanding_at_stop']
        long_grant=plus(spent,outstanding)
        W,C=long_grant;assert W<=512 and C<=32
        maxw=max(maxw,W);maxc=max(maxc,C)
        full=Engine(p,long_grant).run()
        # Independent normalizer from generous to exact must agree too.
        assert transform(initial,long_grant)==full,(p['id'],'long')
        for r in full:
            if r['kind']=='event':
                f=r['form']
                if f=='get.position-pending' and 'stage' in r:f='get.'+r['stage']['route']
                fullforms[f]+=1
            elif r['kind']!='start' and r['kind']!='projection':fullforms[r['kind']]+=1
        for w in range(W+1):
            for c0 in range(C+1):
                short=[w,c0];actual=Engine(p,short).run();derived=transform(full,short)
                row=lastrow(actual,full);rows[row]+=1;family[p['family']]+=1
                if short!=long_grant:stats['strict_smaller']+=1
                else:stats['exact_controls']+=1
                stats['grant_pairs']+=1
                for observer in ['ordinary','linked-exact']:
                    a=render(actual,observer);b=render(derived,observer)
                    if a!=b:
                        (HERE/'FAILURE.json').write_text(json.dumps({'id':p['id'],'grant':short,'direct':actual,'derived':derived},indent=2)+'\n')
                        raise AssertionError((p['id'],short,observer))
                    stats['observer_comparisons']+=1;stats['lines']+=len(a);stats['bytes']+=sum(map(len,a))
                    tot_digest.update(hashlib.sha256(b''.join(a)).digest())
                if row not in examples:
                    examples[row]={'program':p['id'],'grant':short,'full_grant':long_grant,'short_trace':actual}
                if row.endswith(':work'):
                    e=next(r for r in reversed(actual) if r['kind']=='event')
                    if 'width_cut' in e:widths[(e['form'],e['width_cut']['status'])]+=1
                    if e.get('check',{}).get('deficits',[0,0])[1]>0:stats['joint_known_cuts']+=1
                if row.endswith(':construction'):
                    e=next(r for r in reversed(actual) if r['kind']=='event')
                    if 'size' in e:stats['funded_size_cuts']+=1
    summary={'program_instances':len(programs),'family_count':24,'max_grants':[maxw,maxc],'comparisons':dict(stats),'cut_by_form_or_end':dict(sorted(rows.items())),
        'full_trace_forms':dict(sorted(fullforms.items())),'grant_pairs_by_family':dict(family),'natural_work_refusal_status':{k[0]+' '+k[1]:v for k,v in sorted(widths.items())},'trace_digest':tot_digest.hexdigest()}
    (HERE/'MODEL.json').write_text(json.dumps(summary,indent=2)+'\n')
    (HERE/'EXAMPLES.json').write_text(json.dumps(examples,indent=1)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    print(sys.version);sample_run()
