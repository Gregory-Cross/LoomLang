"""Independently reconstruct the limited P2-2 encoding from GRAMMAR.md."""
import hashlib
def enc(x):
    if isinstance(x,bytes):b=x
    elif type(x) is str:b=x.encode()
    elif type(x) is int and x>=0:b=str(x).encode()
    elif isinstance(x,list):return b'L'+str(len(x)).encode()+b':'+b''.join(enc(z) for z in x)
    else:raise ValueError('encoding domain')
    return b'A'+str(len(b)).encode()+b':'+b
def check(x,m):
    p=x['program'];defs=p['definitions']
    if len(defs)!=1:raise ValueError('one definition only')
    name=p['entry'];d=defs[name];params=d['parameters'];sites=d['sites'];keys=list(sites)
    if len(params)!=1:raise ValueError('one formal')
    idx={s:i for i,s in enumerate(keys)};tree=[];literals=[]
    for s,v in sites.items():
        k=v[0]
        if k=='local':
            if v[1]!=name+'.'+params[0]:raise ValueError('formal')
            rec=['local','param',0];ch=[];op='LOCAL'
        elif k=='literal':
            rec=v;ch=[];op='LITERAL';literals.append([0,idx[s],v[1]])
        elif k=='prim':
            op=v[1].upper();ch=v[2];rec=[v[1],*map(idx.__getitem__,ch)]
        elif k=='tuple':op='TUPLE';ch=v[1];rec=['tuple',list(map(idx.__getitem__,ch))]
        elif k=='case':op='CASE';ch=[v[3]];rec=['case',v[1],v[2],idx[v[3]]]
        elif k=='get':op='GET';ch=v[1:];rec=['get',*map(idx.__getitem__,ch)]
        elif k=='length':op='LENGTH';ch=v[1:];rec=['length',idx[v[1]]]
        else:raise ValueError('unknown source node '+str(k))
        tree.append([s,rec])
        rows=[r for r in m['rows'][1:] if r['occ']==s]
        if len(rows)!=1 or rows[0]['op']!=op:raise ValueError('row mapping')
        r=rows[0]
        if r['site']!=name+'.'+s or (k=='literal' and r['literal']!=v[1]):raise ValueError('site/literal')
        # physical child order recovered from parent/position.
        i=m['rows'].index(r)
        actual=[a['occ'] for a in sorted((a for a in m['rows'][1:] if a['parent']==i),key=lambda a:a['position'])]
        if actual!=ch:raise ValueError('child identity/order')
    if set(keys)!={r['occ'] for r in m['rows'][1:]} or m['rows'][-1]['occ']!=d['root']:raise ValueError('root coverage')
    c=x['context'];profile=c['descriptors']['profile']
    if profile!=m['profile'] or m['binder']!=name+'.'+params[0]:raise ValueError('profile/binder')
    pool=x['pool'];closure=set()
    def visit(k):
        if k in closure:return
        closure.add(k);v=pool[k]
        if isinstance(v,list):
            if v[0]=='tuple':
                for a in v[1]:visit(a)
            elif v[0]=='case':visit(v[4])
    for _,_,label in literals:visit(label)
    cl=[]
    for k,v in pool.items():
        if k not in closure:continue
        if type(v) is int:w=['natural',v]
        elif isinstance(v,list):w=v
        else:raise ValueError('pool encoding')
        cl.append([k,w])
    t=[c['program'],0,[[name,params,['root',idx[d['root']]],tree]]]
    # Grammar's explicit P2-2 record (written order).
    rec=['P2-2',enc(t),x['declarations'],literals,cl,profile,c['build'],[[k,v] for k,v in c['descriptors'].items()],[c['admission'],c['admission_map']],[[k,v] for k,v in x['admissions'].items()]]
    return hashlib.sha256(enc(rec)).hexdigest()==m['subject']
