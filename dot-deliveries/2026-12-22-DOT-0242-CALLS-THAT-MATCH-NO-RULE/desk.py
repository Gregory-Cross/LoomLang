"""Ordinary paper E3 model, not a reader, runtime or wire decoder."""
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import json, copy, hashlib
Z=(0,0)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def deficit(a,b):return tuple(max(0,x-y) for x,y in zip(a,b))
def bits(n):return max(1,n.bit_length())
def nat(n):return ('n',n)
def tup(*v):return ('t',tuple(v))
def case(j,p):return ('c','option',2,j,p)
EMPTY=tup(); NONE=case(0,EMPTY)
POOL={'one':nat(1),'three':nat(3),'seven':nat(7),'empty':EMPTY,'none':NONE,'some':case(1,nat(7))}
def content(v):
    if v[0]=='n':return v[1]
    if v[0]=='t':return [content(x) for x in v[1]]
    return {'choice':v[1],'count':v[2],'alternative':v[3],'payload':content(v[4])}
def h(v):return bits(v[1]) if v[0]=='n' else 1
def lit(s,v='one'):return ('literal',s,v)
def local(s,v):return ('local',s,v)
def call(s,f,*a):return ('call',s,f,tuple(a))
def tupx(s,*a):return ('tuple',s,tuple(a))
def let(s,i,b):return ('let',s,i,b)
def ana(s,a,br,el):return ('case_of',s,a,tuple(br),el)
def prim(s,op,a,b):return ('prim',s,op,a,b)
def vpat(x):return ('var',x)
NONEPAT=('con','option',0,())
def definition(params,root=None,rules=None):
    return {'parameters':params,'root':root,'rules':rules}
def base():
    return {'bad1':definition(('p',),rules=(((NONEPAT,),lit('yes','seven')),)),
            'bad2':definition(('p','q'),rules=(((vpat('x'),NONEPAT),local('yes','bad2.r0.x')),)),
            'pair':definition(('p','q'),root=tupx('ret',local('pval','pair.p'),local('qval','pair.q')))}
def failure(k,site='fail'):
    return call(site,'bad1',lit(site+'a','three')) if k==1 else call(site,'bad2',lit(site+'a','some'),lit(site+'b','some'))
def fixture(context,k):
    ds=base(); f=failure(k);select=('main','fail',1)
    if context=='entry':body=f
    elif context=='argument':body=call('outer','pair',lit('prior','seven'),f)
    elif context=='tuple':body=tupx('out',lit('prior','seven'),f,lit('later','one'))
    elif context=='primitive':body=prim('outer','add',lit('prior','seven'),f)
    elif context=='subject':
        subject=f if k==1 else ana('inner',f,((0,lit('inner0')),),lit('innerelse'))
        body=ana('outer',subject,((0,lit('arm','one')),),lit('else','seven'))
    elif context=='let':body=let('x',tupx('init',lit('a','one')),f)
    elif context=='branch':body=ana('sel',lit('subject','some'),((1,f),),lit('else','seven'))
    elif context=='rule':
        ds['outer']=definition(('p',),rules=(((vpat('x'),),f),));body=call('runrule','outer',lit('arg','one'));select=('outer','fail',1)
    elif context=='tail':
        params=('p',) if k==1 else ('p','q')
        head=(NONEPAT,) if k==1 else (NONEPAT,vpat('x'))
        args=(lit('new','three'),) if k==1 else (lit('new','three'),local('preserve','loop.r0.x'))
        ds['loop']=definition(params,rules=((head,call('next','loop',*args)),))
        body=call('runloop','loop',lit('old','none'),*((lit('keep','seven'),) if k==2 else ()))
        select=('loop','next',1)
    else:raise AssertionError(context)
    ds['main']=definition(('p',),root=body)
    # Remove unused definitions only to make the scope of this paper graph small.
    return {'id':f'{context}-{k}','context':context,'k':k,'definitions':ds,'selection':select,'expected':'failure'}
def controls():
    a=[]
    for n,body in [('match1',call('ok','bad1',lit('arg','none'))),('match2',call('ok','bad2',lit('arg','seven'),lit('arg2','none'))),('empty',tupx('ok'))]:
        ds=base();ds['main']=definition(('p',),root=body);a.append({'id':'return-'+n,'context':'return','k':0,'definitions':ds,'selection':('main','ok',1),'expected':'result'})
    return a
CONTEXTS=('entry','argument','tuple','primitive','subject','let','branch','rule','tail')
PANEL=[fixture(c,k) for c in CONTEXTS for k in (1,2)]+controls()
@dataclass
class Token:
    value:tuple
    origin:object
    supplier:int
    owner:str
class End(Exception):
    def __init__(self,axis):self.axis=axis
class Jump(Exception):
    def __init__(self,ids,ord):self.ids=ids;self.ord=ord
class Run:
    def __init__(self,p,grant):
        self.p=p;self.grant=grant;self.rem=grant;self.spent=Z;self.paid=0;self.events=[]
        self.rows=[];self.owners={};self.next_id=1;self.peak=0;self.peak_classes={}
        self.audit=[];self.pending=[];self.subjects=[];self.live_names={v:('pool',k) for k,v in POOL.items()};self.formed=0
        self.visits=Counter();self.svis=Counter();self.assigned=set();self.activation=0
        self.sample=None;self.end=None;self.payload=[];self.terminal_snapshot=None;self.max_depth=0
    def add_row(self,kind,**fields):self.rows.append(dict(kind=kind,**fields))
    def count(self):
        if len(self.owners)>self.peak:
            self.peak=len(self.owners);self.peak_classes=dict(Counter(t.owner.split(':',1)[0] for t in self.owners.values()))
    def retain(self,v,origin,supplier,owner):
        tid=self.next_id;self.next_id+=1;assert owner
        self.owners[tid]=Token(v,origin,supplier,owner);self.audit.append(('obtain',tid,owner));self.count();return tid
    def move(self,tid,owner,origin=None,supplier=None):
        t=self.owners[tid];self.audit.append(('move',tid,t.owner,owner));t.owner=owner
        if origin is not None:t.origin=origin
        if supplier is not None:t.supplier=supplier
        self.count()
    def drop(self,tid):
        t=self.owners.pop(tid);self.audit.append(('discharge',tid,t.owner))
    def drop_many(self,ids):
        for tid in reversed(ids):self.drop(tid)
    def desc(self,tid):
        t=self.owners[tid];return {'id':tid,'reference':self.live_names[t.value],'value':content(t.value),'origin':t.origin,'supplier':t.supplier}
    def snap(self):
        return {'pending':copy.deepcopy(self.pending),'subjects':copy.deepcopy(self.subjects),'live':[{**self.desc(i),'owner':t.owner} for i,t in sorted(self.owners.items())]}
    def intern(self,v):
        hit=v in self.live_names
        if not hit:
            self.formed+=1;self.live_names[v]=('formed',self.formed)
        return self.live_names[v],hit
    def q(self,d,a,s,op,q,ids=(),assign=False,ruled=False,make=None):
        assert len(self.events)<2000
        v=self.visits[d,s]+1;self.visits[d,s]=v
        operands=[self.desc(i) for i in ids];pre=self.rem;short=deficit(q,pre)
        assigned=[]
        if assign:
            assigned=[self.owners[i].supplier for i in ids]
            assert len(set(assigned))==len(assigned) and all(1<=x<=self.paid and x not in self.assigned for x in assigned)
            self.assigned.update(assigned)
        known=op not in ('add.natural',)
        phase=['Quote','PairCheck' if known and q[1] else 'WorkCheck']
        row={'definition':d,'activation':a,'occurrence':s,'visit':v,'operation':op,'request':q,'pre':pre,'post':pre,'deficits':short,'debit':Z,'prefix_before':self.paid,'prefix_after':self.paid,'committed_pair':self.spent,'operands':operands,'assignments':assigned,'pending':copy.deepcopy(self.pending),'fragments':phase,'outstanding':Z,'ordinal':None}
        if not known:
            # The paper exact width comes from the mathematical arguments. No physical read claim.
            if short[0]:row['request']=(q[0],None);row['deficits']=(short[0],None);row['construction_evidence']='UNREPLAYED exact width-domain record'
            else:phase+=['WorkHold','Size','ConstructionCheck'];row['measured_width']=q[1]
        if short!=Z:
            axis='work' if short[0] else 'construction'
            if not known and not short[0]:phase+=['Release']
            row['stop']=axis;self.events.append(row);self.add_row('event',**row)
            if ruled:self.add_row('matcher',definition=d,occurrence=s,visit=v,activation=a,transition='unreached')
            self.terminal_snapshot=self.snap();self.end={'stop':{'axis':axis},'locus':[d,s,v,a]}
            raise End(axis)
        row['fragments']+=['FullHold','Stage','Commit']
        self.paid+=1;self.spent=add(self.spent,q);self.rem=minus(pre,q)
        if make is not None:
            n,hit=self.intern(make);row['formed_reference']=n;row['interned']=hit
        row.update(post=self.rem,debit=q,prefix_after=self.paid,committed_pair=self.spent,ordinal=self.paid)
        self.events.append(row);self.add_row('event',**row)
        if (d,s,v)==self.p['selection']:self.sample=(q,self.rem)
        return self.paid
    def new_activation(self,depth):
        self.activation+=1;self.max_depth=max(self.max_depth,depth);return self.activation
    def collect(self,d,a,s,kind,args,env,depth):
        ids=[]
        try:
            for j,ch in enumerate(args):
                frame={'kind':kind,'definition':d,'activation':a,'occurrence':s,'position':j+1,'obtained':[self.desc(i) for i in ids]}
                self.pending.append(frame)
                try:tid=self.ev(ch,d,a,env,depth)
                finally:self.pending.pop()
                self.move(tid,f'pending:{d}:{a}:{s}:{j+1}');ids.append(tid)
        except (End,Jump):
            self.drop_many(ids)
            raise
        return ids
    def match(self,pat,v,path,sub):
        if pat[0]=='var':sub.append((pat[1],v));return True
        _,name,j,kids=pat
        if v[0]!='c' or v[1]!='option' or v[2]!=2 or v[3]!=j:return False
        if not kids:return v[4]==EMPTY
        return self.match(kids[0],v[4],path+[0],sub)
    def invoke(self,d,args,creator,depth):
        defn=self.p['definitions'][d];incoming=creator
        while True:
            a=self.new_activation(depth);env={};binders=[];jump=None
            self.add_row('transfer',definition=d,activation=a,depth=depth,creator=creator,incoming=incoming,arguments=[self.desc(i) for i in args])
            for j,(p,i) in enumerate(zip(defn['parameters'],args)):
                env[d+'.'+p]=i;self.move(i,f'formal:{d}:{a}:{j+1}')
            try:
                root=defn['root']
                if defn['rules'] is not None:
                    tried=[];chosen=None
                    for j,(patterns,body) in enumerate(defn['rules']):
                        sub=[];reject=None
                        for pos,(pt,i) in enumerate(zip(patterns,args),1):
                            if not self.match(pt,self.owners[i].value,[pos],sub):reject=pos;break
                        tried.append({'head':j,'first_failing_position':reject,'tentative':[name for name,_ in sub]})
                        if reject is None:
                            chosen=j;root=body
                            for name,val in sub:
                                b=self.retain(val,{'kind':'pattern','definition':d,'rule':j,'activation':a},incoming,f'rule-binder:{d}:{a}:{name}')
                                env[f'{d}.r{j}.{name}']=b;binders.append(b)
                            break
                    self.add_row('matcher',definition=d,activation=a,incoming=incoming,arguments=[self.desc(i) for i in args],inspected=tried,chosen=chosen,transition='selected' if chosen is not None else 'unmatched')
                    if chosen is None:
                        # Whole ordered vector belongs to this incoming call; no physical claim.
                        self.terminal_snapshot=self.snap()
                        self.payload=[self.desc(i) for i in args]
                        self.end={'failure':{'payload':{'definition':d,'arguments':[content(self.owners[i].value) for i in args]},'held':[]},'nearest_activation':a,'incoming':incoming}
                        self.payload_ids=list(args)
                        for j,i in enumerate(args):self.move(i,f'outcome:failure:{j+1}')
                        args=[]
                        raise End('failure')
                value=self.ev(root,d,a,env,depth,whole=True)
                self.move(value,'value:return',{'kind':'paid-call','ordinal':creator},creator)
                return value
            except Jump as e:
                jump=e
            finally:
                self.drop_many(binders);self.drop_many(args)
            if jump is not None:
                args=jump.ids;incoming=jump.ord
                self.add_row('self-replacement',definition=d,old_activation=a,depth=depth,creator=creator,incoming=incoming,arguments=[self.desc(i) for i in args])
    def ev(self,e,d,a,env,depth,whole=False):
        op,s,*z=e
        if op in ('literal','local'):
            val=POOL[z[0]] if op=='literal' else self.owners[env[z[0]]].value
            o=self.q(d,a,s,op,(1,0))
            return self.retain(val,{'kind':'paid','ordinal':o},o,'value:read')
        if op=='let':
            tid=self.ev(z[0],d,a,env,depth);self.move(tid,f'let-binder:{d}:{a}:{s}')
            self.add_row('let-extend',definition=d,activation=a,occurrence=s,obtained=self.desc(tid),available=self.rem)
            try:return self.ev(z[1],d,a,{**env,d+'.'+s:tid},depth,whole=whole)
            finally:self.drop(tid)
        if op=='case_of':
            self.svis[d,s]+=1
            f={'definition':d,'activation':a,'occurrence':s,'visit':self.svis[d,s],'prefix_before':self.paid}
            self.subjects.append(f);self.add_row('analysis-enter',**f)
            try:t=self.ev(z[0],d,a,env,depth)
            finally:self.subjects.pop()
            val=self.owners[t].value
            if val[0]!='c' or val[1]!='option':
                v=self.retain(NONE,{'kind':'outside','subject':self.owners[t].origin},self.owners[t].supplier,'value:outside')
                self.add_row('analysis-select',**f,transition='outside',subject=self.desc(t));self.drop(t);return v
            br=next(((i,b) for i,(j,b) in enumerate(z[1]) if j==val[3]),None)
            if br is None:
                self.add_row('analysis-select',**f,transition='else',subject=self.desc(t));self.drop(t)
                return self.ev(z[2],d,a,env,depth,whole=whole)
            i,b=br;v=self.retain(val[4],{'kind':'payload','subject':self.owners[t].origin},self.owners[t].supplier,f'arm-binder:{d}:{a}:{s}')
            self.add_row('analysis-select',**f,transition='branch',branch=i,subject=self.desc(t),binder=self.desc(v));self.drop(t)
            try:return self.ev(b,d,a,{**env,f'{d}.{s}.b{i}':v},depth,whole=whole)
            finally:self.drop(v)
        children=z[1] if op=='call' else z[0] if op=='tuple' else z[1:]
        ids=self.collect(d,a,s,op,children,env,depth)
        try:
            vals=[self.owners[i].value for i in ids]
            if op=='call':
                target=z[0];o=self.q(d,a,s,'call.ordinary',(1,0),ids,True,self.p['definitions'][target]['rules'] is not None)
                moving=list(ids);ids.clear()
                if whole and target==d and d!='main':
                    for i in moving:self.move(i,f'tail-staged:{d}:{a}')
                    raise Jump(moving,o)
                return self.invoke(target,moving,o,depth+1)
            if op=='tuple':val=tup(*vals);q=(sum(map(h,vals))+len(vals)+1,len(vals)+1);o=self.q(d,a,s,'tuple.form',q,ids,make=val)
            elif op=='prim':
                assert z[0]=='add' and all(v[0]=='n' for v in vals)
                x,y=(v[1] for v in vals);aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2));val=nat(x+y);q=(aa+bb+3*(m+1)+4*p,bits(x+y))
                o=self.q(d,a,s,'add.natural',q,ids,make=val)
            else:raise AssertionError(op)
            # Own the produced result before disposing of operands.
            return self.retain(val,{'kind':'paid','ordinal':o},o,'value:formed')
        finally:self.drop_many(ids)
    def run(self):
        a=self.new_activation(1);entry=None;self.payload_ids=[]
        try:
            o=self.q('main',a,'entry','top.entry',(1,0));entry=self.retain(POOL['one'],{'kind':'input'},o,'formal:main:1:1')
            t=self.ev(self.p['definitions']['main']['root'],'main',a,{'main.p':entry},1,whole=True)
            self.move(t,'outcome:result');self.end={'result':content(self.owners[t].value)};self.payload_ids=[t];self.terminal_snapshot=self.snap()
        except End:pass
        finally:
            if entry is not None:self.drop(entry)
        assert set(self.owners)==set(self.payload_ids)
        if 'stop' in self.end:
            for s in reversed(self.terminal_snapshot['subjects']):self.add_row('analysis-subject-cut',**s,axis=self.end['stop']['axis'])
        public={k:v for k,v in self.end.items() if k in ('result','stop','failure')}
        public.update(public_actions=[],later_readable_state={})
        selected_debit,available=self.sample or (Z,self.rem)
        projection_access=[]
        def paths(v,j,p):
            projection_access.append({'argument':j,'path':p,'reference':self.live_names[v]})
            if v[0]=='t':
                for i,x in enumerate(v[1]):paths(x,j,p+[i])
            elif v[0]=='c':paths(v[4],j,p+[0])
        if 'failure' in self.end:
            for j,i in enumerate(self.payload_ids,1):paths(self.owners[i].value,j,[])
        linked={**public,'selected_debit':selected_debit,'available':available}
        captured=[self.desc(i) for i in self.payload_ids]
        self.drop_many(self.payload_ids);assert not self.owners
        assert add(self.spent,self.rem)==self.grant
        return {'grant':self.grant,'available':self.rem,'spent':self.spent,'paid':self.paid,'events':self.events,'rows':self.rows,'ordinary':public,'linked':linked,'private_projection_accesses_model':projection_access,'captured_outcome':captured,'terminal':self.end,'terminal_snapshot':self.terminal_snapshot,'owner_audit':self.audit,'final_live':0,'peak_logical_owners':self.peak,'peak_owner_classes':self.peak_classes,'max_logical_depth':self.max_depth}
def encode(e,sites):
    op,s,*z=e
    assert s not in sites
    if op in ('literal','local'):row=[op,z[0]]
    elif op=='call':row=['call',z[0],[encode(ch,sites) for ch in z[1]]]
    elif op=='tuple':row=['tuple',[encode(ch,sites) for ch in z[0]]]
    elif op=='prim':row=['prim',z[0],[encode(ch,sites) for ch in z[1:]]]
    elif op=='let':row=['let',encode(z[0],sites),encode(z[1],sites)]
    elif op=='case_of':row=['case_of',encode(z[0],sites),'option',[[j,encode(b,sites)] for j,b in z[1]],encode(z[2],sites)]
    else:raise AssertionError(op)
    sites[s]=row;return s
def program(p):
    defs={}
    for d,df in p['definitions'].items():
        sites={};r={'parameters':df['parameters'],'sites':sites}
        if df['rules'] is None:r['root']=encode(df['root'],sites)
        else:r['rules']=[{'patterns':pt,'body':encode(b,sites)} for pt,b in df['rules']]
        defs[d]=r
    return {'entry':'main','definitions':defs}
def audit(r):
    live={};peak=0
    for a in r['owner_audit']:
        op,i,first,*last=a
        if op=='obtain':assert i not in live;live[i]=first
        elif op=='move':assert live[i]==first;live[i]=last[0]
        else:assert op=='discharge' and live.pop(i)==first
        peak=max(peak,len(live))
    assert not live and peak==r['peak_logical_owners']
    accum=Z;paid=0
    for e in r['events']:
        if e['ordinal'] is not None:
            paid+=1;assert e['ordinal']==paid;accum=add(accum,e['debit'])
        else:assert e['debit']==Z
    assert paid==r['paid'] and accum==r['spent']
    assert sum(k in r['ordinary'] for k in ('failure','result','stop'))==1
    if 'failure' in r['ordinary']:
        assert r['ordinary']['failure']['held']==[] and r['events'][-1]['ordinal']==r['paid']==r['terminal']['incoming']
        vector=r['ordinary']['failure']['payload']['arguments'];assert vector==[x['value'] for x in r['captured_outcome']]
        assert all(x['kind']!='analysis-subject-cut' for x in r['rows'])
        assert r['rows'][-1]['kind']=='matcher' and r['rows'][-1]['transition']=='unmatched'
    if 'stop' in r['ordinary']:
        cuts=[x for x in r['rows'] if x['kind']=='analysis-subject-cut']
        assert [(x['definition'],x['occurrence'],x['activation']) for x in cuts]==[(x['definition'],x['occurrence'],x['activation']) for x in reversed(r['terminal_snapshot']['subjects'])]
        assert not r['captured_outcome'] and r['events'][-1]['ordinal'] is None
def main():
    counts=Counter();summ=[];shard=[];sz=0;num=0;starts=[]
    def flush():
        nonlocal shard,sz,num
        if shard:Path(f'RECORDS-{num:02d}.jsonl').write_text(''.join(shard));num+=1;shard=[];sz=0
    def emit(obj):
        nonlocal sz
        s=json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'
        if sz+len(s.encode())>180000:flush()
        assert len(s.encode())<180000
        shard.append(s);sz+=len(s.encode())
    for p in PANEL:
        generous=Run(p,(100,30)).run();audit(generous);base=Run(p,generous['spent']).run();audit(base)
        assert p['expected'] in base['ordinary'] and base['ordinary']==generous['ordinary']
        if p['expected']=='failure':
            assert len(base['captured_outcome'])==p['k']
            if p['k']==2 and p['context']!='tail':assert base['captured_outcome'][0]['reference']==base['captured_outcome'][1]['reference'] and base['captured_outcome'][0]['id']!=base['captured_outcome'][1]['id']
        if p['context']=='tail':
            rr=[x for x in base['rows'] if x['kind']=='self-replacement'];assert len(rr)==1 and rr[0]['creator']!=rr[0]['incoming'] and rr[0]['incoming']==base['terminal']['incoming'] and base['max_logical_depth']==2
        emit({'id':p['id']+'F','record':base});counts['base']+=1;counts[p['expected']]+=1;counts['events']+=len(base['events'])
        starts.append({'id':p['id'],'paper_program':program(p),'pool':{'one':1,'three':3,'seven':7,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'some':['case','option',2,1,'seven']},'profile':'a3b-pair','builtin_pool':['empty','none'],'offered_label':'one','selection':p['selection'],'exact_grant':base['grant'],'qualification':'unbound paper program; no offer/descriptor/image receipt'})
        pref=Z
        for j,e in enumerate(base['events']):
            req=e['request'];assert req is not None
            for axis in (0,1):
                if req[axis]==0:
                    if axis==1:counts['impossible_C_cut']+=1
                    continue
                g=list(base['grant']);g[axis]=pref[axis]+req[axis]-1
                r=Run(p,tuple(g)).run();audit(r)
                assert r['ordinary']['stop']['axis']==('work' if axis==0 else 'construction') and len(r['events'])==j+1 and r['paid']==j
                assert r['events'][-1]['definition']==e['definition'] and r['events'][-1]['occurrence']==e['occurrence'] and r['events'][-1]['visit']==e['visit']
                for x,y in zip(r['events'][:-1],base['events'][:j]):
                    assert (x['definition'],x['activation'],x['occurrence'],x['visit'],x['request'],x['debit'],x['ordinal'])==(y['definition'],y['activation'],y['occurrence'],y['visit'],y['request'],y['debit'],y['ordinal'])
                assert r['spent']==pref and r['available']==minus(g,pref)
                tag=('W' if axis==0 else 'C')+str(j+1)
                emit({'id':p['id']+tag,'record':r});counts['cuts_'+tag[0]]+=1;counts['events']+=len(r['events'])
            pref=add(pref,e['debit'])
        summ.append({'id':p['id'],'grant':base['grant'],'events':base['paid'],'outcome':base['ordinary'],'linked':base['linked'],'live_peak':base['peak_logical_owners'],'max_depth':base['max_logical_depth'],'snapshot':base['terminal_snapshot'],'captured':base['captured_outcome'],'last_event':base['events'][-1]})
    flush()
    Path('STARTS.json').write_text(json.dumps(starts,indent=2)+'\n');Path('SUMMARY.json').write_text(json.dumps(summ,indent=2)+'\n')
    out=dict(counts);out['total_records']=counts['base']+counts['cuts_W']+counts['cuts_C'];out['record_shards']=num
    Path('COUNTS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
