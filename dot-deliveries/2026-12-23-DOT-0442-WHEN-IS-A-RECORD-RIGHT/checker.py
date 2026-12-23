"""Local E3 logical consistency checker. PASS_LOCAL is NOT E3 conformance."""
import json
class Fault(Exception):
    pass
def need(cond,rule):
    if not cond: raise Fault(rule)
def natural(x):return type(x) is int and x>=0
def pair(x):return type(x) is list and len(x)==2 and all(map(natural,x))
def key(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def canon(x):return (key(x)+'\n').encode()
def unique(items):
    out={}
    for k,v in items:
        need(k not in out,'R1 duplicate key')
        out[k]=v
    return out
def strict(raw):
    try:
        d=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(Fault('R1 scalar')))
        need(canon(d)==raw,'R1 bytes')
    except (ValueError,UnicodeError,TypeError,RecursionError): raise Fault('R1 parse') from None
    return d
def add(a,b):return [a[i]+b[i] for i in range(2)]
def sub(a,b):return [a[i]-b[i] for i in range(2)]
def width(n):return max(1,n.bit_length())
def paid(ev):
    return dict(definition=ev['definition'],occurrence=ev['occurrence'],site=ev['site'],activation=1 if ev['event']=='entry' else ev['activation'],visit=ev['visit'],commit_ordinal=ev['committed_prefix_after'])
def check(start,observer,raw):
    """Returns line count, raises Fault on violation; accepts only a stream, never EOF shorthand."""
    bal=None;initial=None;prefix=0;latest=[0,0];end=False;ctx=None;sample=None
    seen={};counter=0;activation=0;stop=None;stack=[];visits={};call_tickets=set();nlines=0
    vals={};none=None;empty=None
    for k,v in start.get('pool',{}).items():
        if natural(v):
            vals[key(k)]=('natural',v)
            if v==0:vals[key(['canonical','natural-zero'])]=('natural',0)
        elif isinstance(v,list) and v and v[0]=='natural':
            vals[key(k)]=('natural',int(v[2][::-1],2))
        elif isinstance(v,list) and v and v[0]=='tuple':
            vals[key(k)]=('tuple',v[1])
            if not v[1]:empty=k
        elif isinstance(v,list) and v and v[0]=='case':
            vals[key(k)]=('case',v[1],v[2],v[3],v[4])
    if empty is None:empty=['builtin','empty-tuple']
    vals[key(empty)]=('tuple',[])
    for k,v in vals.items():
        if v==('case','option',2,0,empty):none=json.loads(k)
    if none is None:none=['builtin','none']
    vals[key(none)]=('case','option',2,0,empty)
    def val(r):return vals.get(key(r))
    def h(v):return width(v[1]) if v[0]=='natural' else 1
    for rawline in raw.splitlines(keepends=True):
        nlines+=1
        try:
            d=strict(rawline)
            kind=d['kind'];need(not end,'R2 trailing')
            need(d['batch']==start['batch'] and d['start']==start['start'] and d['observer']==observer,'R2 identity')
            if kind=='pre-entry':
                need(nlines==1 and set(d)=={'batch','start','observer','kind','report'},'R2 pre-entry')
                need(d['report']['category'] and d['report']['phase']=='pre-entry' and d['report']['detail']==d['report']['cause'] and d['report']['subject']=={'kind':'program','program':start['context']['program']},'R2 report')
                end=True;continue
            if kind=='public-projection':
                need(prefix>=0 and ctx is not None,'R3 no execution')
                need(set(d)=={'batch','start','observer','kind','projection','private_projection_accesses'},'R3 shape')
                p=d['projection'];need(p['public_actions']==[] and p['later_readable_state']=={},'R3 projection')
                forms=set(p)&{'result','stop','failure'}
                need(len(forms)==1,'R3 projection alternatives')
                want={'public_actions','later_readable_state'}|forms
                if observer=='linked-exact':
                    want|={'available','selected_debit'}
                    s=sample or ([0,0],bal)
                    need((p['selected_debit'],p['available'])==s,'R9 sample')
                need(set(p)==want,'R3 projection members')
                if stop:
                    need(p.get('stop')==({k:stop[k] for k in ('axis','cause') if k in stop}) and d['private_projection_accesses']==[],'R3 projected stop')
                need(not stack,'R3 open subjects')
                end=True;continue
            need(kind in ('private-event','private-structure'),'R2 kind')
            if ctx is None:
                ctx=d['start_context'];initial=[start['grant']['W'],start['grant']['C']];bal=initial
                for k,v in start['context'].items():need(ctx[k]==v,'R2 context')
                for k in ('grant','offered','selection'):need(ctx[k]==start[k],'R2 context')
                need(ctx['entry']==start['program']['entry'],'R2 context')
            need(d['start_context']==ctx,'R2 context drift')
            need(d['site']==d['definition']+'.'+d['occurrence'],'R4 site')
            if kind=='private-structure':
                need(d['available']==bal and d['committed_prefix']==prefix,'R5 structural balances')
                tr=d['transition'];need(tr in ('let-extension','analysis-enter','analysis-select','analysis-subject-cut','rule-selection'),'R4 transition')
                if tr=='analysis-enter':stack.append((d['definition'],d['occurrence'],d['visit'],d['activation']))
                if tr in ('analysis-select','analysis-subject-cut'):
                    need(bool(stack) and stack.pop()==(d['definition'],d['occurrence'],d['visit'],d['activation']),'R8 subject nesting')
                    if tr=='analysis-subject-cut':need(d['stop']==stop,'R8 subject stop')
                continue
            need(stop is None,'R3 private event after stop')
            need(d['initial']==initial and d['balances_before']==bal and d['committed_prefix_before']==prefix,'R5 before')
            need(d['outstanding']==[0,0] and all(d[k]==[] for k in ('held_account','request_prefix','trail_prefix')),'R6 final hold/legacy')
            t=d['terminal'];need(set(t) in ({'commit'},{'stop'},{'commit','stop'}),'R6 terminal')
            commit='commit' in t;debit=d['event_debit'];need(pair(debit),'R5 debit type')
            if commit:
                need(debit==d['requested']==d['attempted_debit'] and d['debit_attempted'] is True and debit[0]>0 and d['deficits']==[0,0],'R5 paid')
            else:need(debit==[0,0] and d['attempted_debit'] is None and d['debit_attempted'] is False,'R5 unpaid')
            after=sub(bal,debit);need(min(after)>=0 and d['settled']==after,'R5 balance subtraction')
            prefix+=commit
            need(d['committed_prefix_after']==prefix and d['committed_pair']==sub(initial,after),'R5 prefix')
            if commit:latest=debit
            need(d['latest_debit']==latest,'R5 latest')
            f=d['fragments'];names=[x['phase'] for x in f]
            if commit:
                need(names and names[0]=='Quote' and names[-2:]==['Stage','Commit'] and names.count('FullHold')==1 and d['phase']=='Commit','R6 paid order')
                need(f[-1]['debit']==debit and f[-1]['paid_event']==t['commit']==paid(d),'R6 commit witness')
                need({k:v for k,v in f[-2].items() if k!='phase'}==f[-1]['publication'],'R6 publication')
                need(d['holds_consumed']==[debit] and not d['holds_released'],'R6 consumed')
                seen[prefix]=t['commit']
            else:need('Commit' not in names and 'Stage' not in names and d['holds_consumed']==[],'R6 unpaid publication')
            holds=[x['pair'] for x in f if x['phase'] in ('WorkHold','FullHold')]
            releases=[x['pair'] for x in f if x['phase']=='Release']
            need(d['holds_reached']==holds and d['holds_released']==releases,'R6 holds')
            for frag in f:
                if frag['phase'] in ('WorkHold','FullHold'):
                    need(frag['unreserved']==sub(bal,frag['pair']) and min(frag['unreserved'])>=0,'R6 reserve')
            event=d['event'];definition=d['definition'];occ=d['occurrence'];src=d['source']
            if event=='entry':need(nlines==1 and definition==start['program']['entry'] and occ=='entry' and d['activation'] is None,'R4 entry')
            else:
                node=start['program']['definitions'][definition]['sites'][occ]
                expected=node[1] if node[0]=='prim' else node[0]
                need(event==expected,'R4 written event')
                if event=='literal':need(src['literal']==node[1],'R4 literal site')
            if event=='entry' or event=='call' or event=='literal' or event=='local':cost=[1,0]
            else:cost=None
            if event=='call' and f:
                args=f[0].get('prepayment',[])
                for a in args:
                    p=a['paid_event'];i=p['commit_ordinal']
                    need(i<prefix+int(not commit) and i in seen and seen[i]==p and i not in call_tickets,'R7 argument ticket')
                    call_tickets.add(i)
            ops=src.get('operands',[])
            for a in ops:
                if 'paid_event' in a:
                    p=a['paid_event'];i=p['commit_ordinal']
                    need(i<=d['committed_prefix_before'] and seen.get(i)==p,'R7 operand ticket')
            values=[val(a['reference']) for a in ops]
            if values and all(v is not None for v in values):
                hs=list(map(h,values))
                if event=='tuple':cost=[sum(hs)+len(hs)+1,len(hs)+1]
                elif event=='case':cost=[hs[0]+2,2]
                elif event=='length':cost=[1+width(len(values[0][1])),width(len(values[0][1]))] if values[0][0]=='tuple' else [hs[0]+1,0]
                elif event in ('add','sub','compare'):
                    if all(v[0]=='natural' for v in values):
                        x,y=[v[1] for v in values];a,b=hs;m=max(a,b);p=width(2*(a+b+2))
                        if event=='add':cost=[a+b+3*(m+1)+4*p,width(x+y)]
                        if event=='sub':cost=[a+b+a+4*p+2*(m+1),width(max(x-y,0))]
                        if event=='compare':cost=[a+b+3+4*p+1+(2*m if a==b else 0),2]
                    else:cost=[sum(hs)+1,0]
                elif event=='get':
                    v,i=values
                    cost=[2+hs[1],0] if v[0]=='tuple' and i[0]=='natural' and i[1]<len(v[1]) else [sum(hs)+1,0]
            if event=='tuple' and not ops:cost=[1,1]
            if cost and f:
                need(d['requested'][0]==cost[0],'R10 work price')
                # Arithmetic work-refusal can expose a width set, not actual width.
                if commit or 'FullHold' in names or 'ConstructionCheck' in names or event not in ('add','sub'):
                    need(d['requested']==cost,'R10 price')
            if commit:
                stage=f[-2];ref=stage.get('reference')
                if isinstance(ref,list) and ref[:1]==['formed'] and event in ('tuple','case','add','sub','compare','length') and debit[1]>0:
                    counter+=1;need(ref==['formed',counter],'R11 formation sequence')
                    if 'natural' in stage:
                        n=stage['natural'];need(natural(n) and stage['width']==width(n) and stage['binary_digits']==bin(n)[2:],'R11 natural representation')
                        if values and all(v is not None and v[0]=='natural' for v in values) and event in ('add','sub'):
                            x,y=[v[1] for v in values];need(n==(x+y if event=='add' else max(x-y,0)),'R11 arithmetic')
                        vals[key(ref)]=('natural',n)
                    elif event=='length' and values and values[0] is not None and values[0][0]=='tuple':
                        vals[key(ref)]=('natural',len(values[0][1]))
                    elif 'slots' in stage:
                        header=stage['header'];slots=stage['slots']
                        if header['kind']=='tuple':
                            need(header['arity']==len(slots) and slots==[o['reference'] for o in ops],'R11 tuple')
                            vals[key(ref)]=('tuple',slots)
                        elif header['kind']=='case':
                            need(len(slots)==1,'R11 case')
                            vals[key(ref)]=('case',header['choice'],header['count'],header['alternative'],slots[0])
                if start['selection']==[definition,occ,d['visit']]: sample=(debit,after)
            if 'stop' in t:
                stop=t['stop']
                need(all(stop[k]==d[k] for k in ('definition','occurrence','site','visit')),'R6 stop site')
            bal=after
        except Fault:raise
        except (KeyError,TypeError,ValueError,IndexError,AttributeError) as e:raise Fault('R12 malformed required member') from e
    need(end,'R3 missing terminal')
    return nlines
