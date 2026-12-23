"""Independent small semantic oracle, summary/selected-piece replay checker."""
from copy import deepcopy
from wire import decode,canon,digest,piece_hash,start_hash,state_hash
# No imports from producer.
def b(n):
    k=1
    while n>=2:n//=2;k+=1
    return k
def init(s):
    return {'counts':{},'end':None,'line':0,'paid':0,'pc':0,'phase':'begin','regs':[s['input']],'sample':None,'spent':[0,0],'start':start_hash(s)}
def pr(s,t):
    w,c=s['grant'];x,y=t['spent']
    out={'end':t['end'],'spent':[x,y],'available':[w-x,c-y],'paid':t['paid'],'counts':t['counts']}
    if s['observer']=='linked-exact':
        sm=t['sample']
        out['sample']=sm if sm is not None else {'debit':[0,0],'available':[w-x,c-y]}
    return out
def transition(s,t):
    x=deepcopy(t);i=x['line'];x['line']=i+1
    if t['phase']=='begin':
        x['phase']='event';return {'index':i,'kind':'start','start':t['start']},x
    if t['phase']=='end':
        x['phase']='done';return {'index':i,'kind':'projection',**pr(s,x)},x
    assert t['phase']=='event'
    pc=t['pc'];ins=s['ops'][pc];op=ins[0];args=ins[1:];r=t['regs']
    W,C=[s['grant'][j]-t['spent'][j] for j in (0,1)]
    note={'kind':'event','index':i,'pc':pc,'op':op,'available_before':[W,C],'requested':None,'debit':[0,0],'status':'before-quote'}
    phase=s['stop'][1] if s['stop'] and s['stop'][0]==pc else ''
    terminal=None; debit=[0,0];out=None
    if phase=='before-quote':terminal={'kind':'stop','phase':phase,'pc':pc}
    else:
        c=0;w=1
        if op=='entry':out=s['input']
        elif op=='literal':out=args[0]
        elif op=='local':out=r[args[0]]
        elif op=='unmatched':pass
        elif op=='tuple':
            out=[r[n] for n in args];c=1+len(out);w=c+sum(b(v) if isinstance(v,int) else 1 for v in out)
        elif op=='length':
            out=len(r[args[0]]);c=b(out);w=c+1
        elif op=='get':
            j=r[args[1]];out=r[args[0]][j];w=b(j)+2
        elif op=='add' or op=='sub':
            left,right=[r[n] for n in args];a,z=b(left),b(right)
            p=b(2*a+2*z+4);m=max(a,z)
            w=(a+z+4*p+2*m+2)+(m+1 if op=='add' else a)
            c=None
            if W>=w:
                out=left+right if op=='add' else (left-right if left>=right else 0)
                c=b(out)
        else:raise ValueError(op)
        note['requested']=[w,c]
        if W<w:
            note['status']='work';terminal={'kind':'cut','axis':'work','pc':pc}
        elif C<c:
            note['status']='construction';terminal={'kind':'cut','axis':'construction','pc':pc}
        elif phase=='hold':
            note['status']='hold';note['released']=[w,c];terminal={'kind':'stop','phase':phase,'pc':pc}
        else:
            debit=[w,c];note['status']='commit';note['debit']=debit;note['out']=out
            x['spent']=[t['spent'][0]+w,t['spent'][1]+c];x['paid']=t['paid']+1;x['counts'][op]=x['counts'].get(op,0)+1
            if s['select']==pc:x['sample']={'debit':debit,'available':[W-w,C-c]}
            if phase=='commit':terminal={'kind':'stop','phase':phase,'pc':pc}
            elif op=='unmatched':terminal={'kind':'failure','arguments':[r[n] for n in args],'pc':pc}
            else:
                x['regs']=[*r,out];x['pc']=pc+1
                if x['pc']==len(s['ops']):terminal={'kind':'return','value':out}
    if terminal is not None:x['end']=terminal;x['phase']='end'
    note['available_after']=[W-debit[0],C-debit[1]]
    return note,x
def metadata(start,summary):
    # Canonical bytes verified before semantic use.
    lines=[decode(x) for x in summary]
    h=lines[0];sh=start_hash(start);stride=h['stride']
    assert type(stride) is int and 0<stride<=3
    assert h=={'kind':'begin','version':'loom-short-v1','start':sh,'stride':stride,'view':'checkpoint'}
    assert len(lines)>=5 and len(lines)%2==1
    cp=lines[1]
    assert cp=={'kind':'checkpoint','i':0,'state':init(start),'hash':state_hash(init(start))}
    chain=digest('chain-start',summary[0]+summary[1]);segments=[]
    for j,k in enumerate(range(2,len(lines)-1,2)):
        seg,nxt=lines[k:k+2];t=nxt['state'];lo,hi=cp['i'],nxt['i']
        assert type(hi) is int and lo<hi<=20 and hi-lo<=stride and t['line']==hi and t['start']==sh
        assert nxt=={'kind':'checkpoint','i':hi,'state':t,'hash':state_hash(t)}
        assert t['paid']==sum(t['counts'].values()) and all(a<=v for a,v in zip(t['spent'],start['grant']))
        meta={'start':sh,'j':j,'lo':lo,'hi':hi,'pre':cp['hash'],'post':nxt['hash'],'prev':chain}
        assert seg=={'kind':'segment','meta':meta,'hash':seg['hash']}
        assert len(seg['hash'])==64 and all(c in '0123456789abcdef' for c in seg['hash'])
        if k<len(lines)-3:assert hi-lo==stride and t['phase']!='done'
        segments.append((seg,cp,nxt));chain=digest('chain-link',summary[k]+summary[k+1]);cp=nxt
    end=lines[-1]
    assert cp['state']['phase']=='done'
    assert end=={'kind':'end','lines':cp['i'],'pieces':len(segments),'last_chain':chain,'full_sha':end['full_sha'],'projection':pr(start,cp['state'])}
    assert len(end['full_sha'])==64 and all(c in '0123456789abcdef' for c in end['full_sha'])
    return segments,end
def verify_piece(start,summary,j,raw):
    seg,pre,post=metadata(start,summary)[0][j];meta=seg['meta'];t=pre['state']
    assert len(raw)==meta['hi']-meta['lo']
    assert piece_hash(meta,raw)==seg['hash']
    for bts in raw:
        row,t=transition(start,t)
        assert bts==canon(row);decode(bts)
    assert t==post['state']
    return meta['lo'],meta['hi']
def check_full(start,summary,records):
    segs,end=metadata(start,summary)
    assert len(records)==end['lines'] and digest('full',b''.join(records))==end['full_sha']
    for j,(seg,_,_) in enumerate(segs):
        m=seg['meta'];verify_piece(start,summary,j,records[m['lo']:m['hi']])
    return len(records)
