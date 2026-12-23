"""Producer: small pedagogical transition machine and short transcript."""
from copy import deepcopy
from wire import canon,digest,start_hash,state_hash,piece_hash
def width(x): return max(1,x.bit_length())
def h(x):return width(x) if type(x) is int else 1
def initial(s):
    return dict(start=start_hash(s),phase='begin',pc=0,line=0,regs=[s['input']],spent=[0,0],counts={},paid=0,end=None,sample=None)
def calc(s,st,ins):
    """Returns work, known construction (None for natural Add/Sub), result thunk."""
    op,seq=ins[0],ins[1:]
    r=st['regs'];get=lambda i:r[i]
    if op=='entry':return (1,0,lambda:s['input'])
    if op=='literal':return (1,0,lambda:seq[0])
    if op=='local':return (1,0,lambda:get(seq[0]))
    if op in ('add','sub'):
        x,y=map(get,seq);a,b=width(x),width(y);m=max(a,b);p=width(2*(a+b+2))
        w=a+b+4*p+(3*(m+1) if op=='add' else a+2*(m+1))
        return w,None,lambda:x+y if op=='add' else max(0,x-y)
    if op=='tuple':
        vals=list(map(get,seq));j=len(vals)
        return sum(map(h,vals))+j+1,j+1,lambda:vals
    if op=='length':
        n=len(get(seq[0]))
        return 1+width(n),width(n),lambda:n
    if op=='get':
        v,i=get(seq[0]),get(seq[1]);assert i<len(v)
        return 2+width(i),0,lambda:v[i]
    if op=='unmatched':return 1,0,lambda:None
    raise ValueError(op)
def projection(s,t):
    d={'end':t['end'],'spent':t['spent'],'available':[a-b for a,b in zip(s['grant'],t['spent'])],'paid':t['paid'],'counts':t['counts']}
    if s['observer']=='linked-exact':d['sample']=t['sample'] or {'debit':[0,0],'available':d['available']}
    return d
def step(s,t):
    st=deepcopy(t); assert st['phase']!='done'
    n=st['line'];st['line']+=1
    if st['phase']=='begin':
        st['phase']='event'
        return {'kind':'start','index':n,'start':st['start']},st
    if st['phase']=='end':
        st['phase']='done'
        return {'kind':'projection','index':n,**projection(s,st)},st
    pc=st['pc'];ins=s['ops'][pc];op=ins[0];a=[x-y for x,y in zip(s['grant'],st['spent'])]
    rec={'kind':'event','index':n,'pc':pc,'op':op,'available_before':a,'requested':None,'debit':[0,0],'status':'before-quote'}
    stop=s['stop'];stage=stop[1] if stop and stop[0]==pc else None
    if stage=='before-quote':st['end']={'kind':'stop','phase':stage,'pc':pc}
    else:
        w,c,force=calc(s,st,ins);rec['requested']=[w,c]
        if a[0]<w:
            st['end']={'kind':'cut','axis':'work','pc':pc};rec['status']='work'
        else:
            result=force()
            if c is None:c=width(result);rec['requested']=[w,c]
            if a[1]<c:
                st['end']={'kind':'cut','axis':'construction','pc':pc};rec['status']='construction'
            elif stage=='hold':
                rec['status']='hold';rec['released']=[w,c];st['end']={'kind':'stop','phase':stage,'pc':pc}
            else:
                st['spent'][0]+=w;st['spent'][1]+=c;st['paid']+=1
                st['counts'][op]=st['counts'].get(op,0)+1
                rec['status']='commit';rec['debit']=[w,c];rec['out']=result
                if s['select']==pc:st['sample']={'debit':[w,c],'available':[a[0]-w,a[1]-c]}
                if stage=='commit':st['end']={'kind':'stop','phase':stage,'pc':pc}
                elif op=='unmatched':
                    st['end']={'kind':'failure','arguments':[st['regs'][i] for i in ins[1:]],'pc':pc}
                else:
                    st['regs'].append(result);st['pc']+=1
                    if st['pc']==len(s['ops']):st['end']={'kind':'return','value':result}
    if st['end'] is not None:st['phase']='end'
    rec['available_after']=[x-y for x,y in zip(s['grant'],st['spent'])]
    return rec,st
def full(s):
    states=[initial(s)];records=[]
    while states[-1]['phase']!='done':
        assert len(records)<20
        r,t=step(s,states[-1]);records.append(canon(r));states.append(t)
    return records,states
def make_short(s,records,states,stride=3):
    # Model all record edges safe. Actual E3 waits for next safe settled edge.
    sh=start_hash(s);summary=[{'kind':'begin','version':'loom-short-v1','start':sh,'stride':stride,'view':'checkpoint'}]
    def cp(i):return {'kind':'checkpoint','i':i,'state':states[i],'hash':state_hash(states[i])}
    summary.append(cp(0));prev=digest('chain-start',canon(summary[0])+canon(summary[1]))
    for j,lo in enumerate(range(0,len(records),stride)):
        hi=min(len(records),lo+stride);post=cp(hi)
        meta={'start':sh,'j':j,'lo':lo,'hi':hi,'pre':summary[-1]['hash'],'post':post['hash'],'prev':prev}
        seg={'kind':'segment','meta':meta,'hash':piece_hash(meta,records[lo:hi])}
        summary.extend([seg,post]);prev=digest('chain-link',canon(seg)+canon(post))
    summary.append({'kind':'end','lines':len(records),'pieces':(len(summary)-2)//2,'last_chain':prev,'full_sha':digest('full',b''.join(records)),'projection':projection(s,states[-1])})
    return summary
