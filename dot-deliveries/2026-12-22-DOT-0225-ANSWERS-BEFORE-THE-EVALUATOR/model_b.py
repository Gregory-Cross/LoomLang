"""Independent continuation machine B. No imports from A or generator."""
import json, sys
class Stop(RuntimeError):
    pass
def evaluate(doc):
    syntax=doc['program']; defs=syntax['definitions']; top=syntax['entry']
    def reason():
        g=doc['grant']
        if not set(('W','C'))<=set(g):return 'missing-required-grant'
        if not all(x in doc['admissions'] for x in doc['offered']):return 'unadmitted-handle'
        tags=dict(option=2,order=3,truth=2)
        for item in doc['declarations']:
            key,n=item
            if key in tags:return 'built-in-choice-redeclared'
            tags[key]=n
        for v in defs.values():
            for rule in v.get('rules',[None]):
                if rule is not None and len(rule['patterns'])!=len(v['parameters']):return 'rule-head-arity'
            if v.get('rules')==[]:return 'empty-rule-definition'
            for x in v['sites'].values():
                if x[0]=='case':
                    if x[1] not in tags:return 'undeclared-choice'
                    if not 0<=x[2]<tags[x[1]]:return 'case-number-out-of-range'
                if x[0]=='case_of':
                    seq=tuple(j for j,_ in x[3])
                    if any(seq.count(j)>1 for j in seq):return 'duplicate-branch-number'
                    if x[4] is None and any(j not in seq for j in range(tags[x[2]])):return 'incomplete-case-coverage'
    bad=reason()
    if bad is not None:return {'pre-entry':bad,'rows':[],'debit':[0,0]}
    # Values are canonical nested JSON encodings, hashed by Python strings.
    def code(x):return json.dumps(x,separators=(',',':'))
    def val(s):return json.loads(s)
    catalogue=doc['pool'];lookup={};refs={}
    pending=list(catalogue)
    while pending:
        remaining=[]
        for k in pending:
            x=catalogue[k]
            if type(x)==int:lookup[k]=code(x)
            elif x[0]=='natural':lookup[k]=code(int(x[2][::-1],2))
            elif x[0]=='tuple' and all(y in lookup for y in x[1]):lookup[k]=code(['tuple',[val(lookup[y]) for y in x[1]]])
            elif x[0]=='case' and x[4] in lookup:lookup[k]=code(['case',x[1],x[3],val(lookup[x[4]])])
            else:remaining.append(k)
        assert len(remaining)<len(pending);pending=remaining
    for k,z in lookup.items():
        x=val(z)
        if type(x)==int:refs[z]=['canonical','natural-zero'] if x==0 else ['pool',k]
    roots=list(doc['builtin_pool'])+[doc['admissions'][doc['offered'][0]]]
    for definition in defs.values():
        roots+= [x[1] for x in definition['sites'].values() if x[0]=='literal']
    while roots:
        k=roots.pop();z=lookup[k];x=catalogue[k]
        if type(val(z))!=int:
            refs[z]=['pool',k]
            roots.extend(x[1] if x[0]=='tuple' else [x[4]])
    emp=code(['tuple',[]]);no=code(['case','option',0,val(emp)])
    if emp not in refs:refs[emp]=['builtin','empty-tuple']
    if no not in refs:refs[no]=['builtin','none']
    log=[]; visits={};claimed=set();debit=[0,0]; original=(doc['grant']['W'],doc['grant']['C']); paid=0;nextref=1;act=1
    def left():return [original[0]-debit[0],original[1]-debit[1]]
    def bits(x):return len(bin(x)[2:]) if type(x)==int else 1
    def expose(r):return [refs[r[0]],r[1],r[2]]
    def count(f,s):
        k=(f,s);visits[k]=visits.get(k,0)+1;return visits[k]
    def settle(f,s,a,name,operands,w,c,result=None,new=False,detail=None,interval=None):
        nonlocal paid,nextref
        loc=[f,s,count(f,s),a]; before=left()
        record=dict(type='event',site=loc,row=name,args=[expose(x) for x in operands],before=before,request=[w,c])
        if detail is not None:record['detail']=detail
        if name=='call.ordinary':
            origins={x[1] for x in operands}
            assert len(origins)==len(operands) and all(0<p<=paid and p not in claimed for p in origins)
            claimed.update(origins)
        shortw=max(0,w-before[0]);shortc=max(0,c-before[1]);held=[0,0]
        if shortw and interval is not None:
            l,h=interval;record['width_interval']=[l,h]
            record['request'][1]=l if l==h else None
            low,high=max(0,l-before[1]),max(0,h-before[1])
            record['construction_deficit_interval']=[low,high];shortc=low if low==high else None
        if shortw or shortc:
            axis='W' if shortw else 'C'
            if interval is not None and axis=='C':held=[w,0]
            record.update(debit=[0,0],after=before,deficits=[shortw,shortc],stop=axis,held=held)
            log.append(record)
            raise Stop({'kind':'cut','axis':axis,'site':loc})
        debit[0]+=w;debit[1]+=c;paid+=1
        record.update(debit=[w,c],after=left(),prefix=paid,deficits=[0,0])
        if result is not None:
            if new:
                found=result in refs;record['interned']=found
                if not found:refs[result]=['formed',nextref];nextref+=1
            record['result']=refs[result]
        log.append(record)
        return result,paid,'paid'
    def process_pattern(pattern,value,index):
        agenda=[(pattern,value,[index])];bindings={};tests=[]
        while agenda:
            p,x,path=agenda.pop()
            if p[0]=='var':bindings[p[1]]=code(x);continue
            tests.append(['header',path])
            if type(x)!=list or x[0]!='case' or x[1]!=p[1] or x[2]!=p[2]:return None,tests
            tests.append(['payload',path])
            if len(p[3])==0:
                if code(x[3])!=emp:return None,tests
            else:agenda.append((p[3][0],x[3],path+[0]))
        return bindings,tests
    stack=[];values=[];pending_subjects=[];terminal=None
    try:
        x=lookup[doc['admissions'][doc['offered'][0]]]
        settle(top,'entry',None,'top.entry',[],1,0,x)
        stack.append(('eval',top,defs[top]['root'],{top+'.'+defs[top]['parameters'][0]:x},1,True,0))
        while stack:
            task=stack.pop();kind=task[0]
            if kind=='eval':
                _,f,s,env,a,tail,depth=task
                n=defs[f]['sites'][s];op=n[0]
                def schedule(child,t=False,bindings=env):
                    stack.append(('eval',f,child,bindings,a,t,depth))
                if op=='local':values.append(settle(f,s,a,'local.read',[],1,0,env[n[1]],detail=n[1]))
                elif op=='literal':values.append(settle(f,s,a,'literal.read',[],1,0,lookup[n[1]],detail=n[1]))
                elif op=='let':stack.append(('let',f,s,env,a,tail,depth,n[2]));schedule(n[1])
                elif op=='case_of':
                    loc=[f,s,count(f,s),a];log.append({'type':'analysis-enter','site':loc});pending_subjects.append(loc)
                    stack.append(('select',f,s,env,a,tail,depth,loc));schedule(n[1])
                else:
                    children=n[1] if op=='tuple' else n[2] if op in ('prim','call') else [n[3]] if op=='case' else n[1:]
                    stack.append(('ready',f,s,a,tail,depth,len(children)))
                    for c in reversed(children):schedule(c)
            elif kind=='let':
                _,f,s,env,a,tail,depth,body=task
                z=values.pop();b=f+'.'+s;log.append({'type':'let','site':[f,s,a],'binding':b,'source':expose(z)})
                stack.append(('eval',f,body,{**env,b:z[0]},a,tail,depth))
            elif kind=='select':
                _,f,s,env,a,tail,depth,loc=task;assert pending_subjects.pop()==loc
                z=values.pop();v=val(z[0]);n=defs[f]['sites'][s]
                base=dict(type='analysis-select',site=loc,subject=expose(z))
                if type(v)!=list or v[0]!='case' or v[1]!=n[2]:
                    base['choice']='outside';log.append(base);values.append((no,z[1],'structural-none'))
                else:
                    found=False
                    for i,(j,body) in enumerate(n[3]):
                        if j==v[2]:
                            bind=f'{f}.{s}.b{i}'; payload=code(v[3]);base.update(choice=i,binder=bind,payload=refs[payload]);log.append(base)
                            stack.append(('eval',f,body,{**env,bind:payload},a,tail,depth));found=True;break
                    if not found:
                        base['choice']='else';log.append(base);stack.append(('eval',f,n[4],env,a,tail,depth))
            elif kind=='return-call':
                _,origin=task;z=values.pop();values.append((z[0],origin,'paid'))
            else:
                _,f,s,a,tail,depth,k=task;args=values[-k:] if k else []
                if k:del values[-k:]
                vs=[val(x[0]) for x in args];n=defs[f]['sites'][s];op=n[0]
                if op=='call':
                    target=n[1];data=defs[target]
                    try:r=settle(f,s,a,'call.ordinary',args,1,0,detail=target)
                    except Stop:
                        if 'rules' in data:log.append({'type':'match','definition':target,'status':'unreached'})
                        raise
                    act+=1;rep=tail and target==f;nd=depth if rep else depth+1
                    log.append(dict(type='transfer',site=[f,s,a],target=target,activation=act,depth=nd,replacement=rep))
                    if 'root' in data:
                        env={target+'.'+p:x[0] for p,x in zip(data['parameters'],args)};body=data['root']
                    else:
                        attempts=[];selected=False
                        for i,rule in enumerate(data['rules']):
                            bindings={};checks=[];failed=None
                            for j,p in enumerate(rule['patterns'],1):
                                new,tests=process_pattern(p,vs[j-1],j);checks.extend(tests)
                                if new is None:failed=j;break
                                bindings.update(new)
                            attempts.append({'rule':i,'tests':checks,'failed_position':failed})
                            if failed is None:
                                selected=True;env={f'{target}.r{i}.{k}':v for k,v in bindings.items()};body=rule['body']
                                log.append(dict(type='match',definition=target,activation=act,attempts=attempts,status='matched',rule=i,bindings={k:refs[v] for k,v in env.items()}))
                                break
                        if not selected:
                            log.append(dict(type='match',definition=target,activation=act,attempts=attempts,status='unmatched'))
                            raise Stop(dict(kind='failure',definition=target,arguments=vs,held=[],incoming=r[1]))
                    stack.append(('return-call',r[1]));stack.append(('eval',target,body,env,act,True,nd));continue
                widths=[bits(x) for x in vs]; w=c=0;result=None;new=False;detail=None;interval=None
                if op=='tuple':
                    row='tuple.form';c=1+k;w=c+sum(widths);result=code(['tuple',vs]);new=True
                elif op=='case':
                    row='case.form';w=widths[0]+2;c=2;result=code(['case',n[1],n[2],vs[0]]);new=True;detail=n[1:3]
                elif op=='get':
                    w=sum(widths)+1;c=0;result=no;row='get.wrong-kind'
                    if type(vs[0])==list and vs[0][0]=='tuple' and type(vs[1])==int:
                        if vs[1]<len(vs[0][1]):row='get.inside';result=code(vs[0][1][vs[1]])
                        else:row='get.outside'
                elif op=='length':
                    if type(vs[0])==list and vs[0][0]=='tuple':
                        j=len(vs[0][1]);c=bits(j);w=c+1;result=code(j);row='length.tuple';new=True
                    else:row='length.wrong-kind';w=1+widths[0];result=no
                else:
                    p=n[1];a0,b0=widths;x,y=vs
                    if any(type(z)!=int for z in vs):row=p+'.wrong-kind';w=1+a0+b0;result=no
                    else:
                        m=max(widths);tariff=4*bits(2*(a0+b0+2));new=True
                        if p=='compare':
                            row='compare.same-width' if a0==b0 else 'compare.different-width';w=a0+b0+4+tariff+ (a0+b0 if a0==b0 else 0);c=2
                            result=code(['case','order',int(x>=y)+int(x>y),val(emp)])
                        elif p=='add':
                            row='add.natural';w=a0+b0+3+3*m+tariff;c=bits(x+y);result=code(x+y)
                            interval=[m+1,m+1] if a0==b0 and m>1 else [m,m+1]
                        else:
                            row='sub.natural';w=2*a0+b0+tariff+2*m+2;result=code(max(0,x-y));c=bits(val(result))
                            interval=[1,1] if a0<b0 else [1,max(1,a0-1)] if a0==b0 else [1,a0] if a0==b0+1 else [a0-1,a0]
                values.append(settle(f,s,a,row,args,w,c,result,new,detail,interval))
        assert len(values)==1
        z=values[0];terminal=dict(kind='return',content=val(z[0]),reference=refs[z[0]],origin=z[1],origin_kind=z[2])
    except Stop as err:
        terminal=err.args[0]
        if terminal['kind']=='cut':
            for loc in reversed(pending_subjects):log.append({'type':'analysis-subject-cut','site':loc})
    return {'rows':log,'terminal':terminal,'debit':debit,'available':left(),'prefix':paid}
if __name__=='__main__':
    for line in sys.stdin:print(json.dumps(evaluate(json.loads(line)),separators=(',',':')))
