"""Static exact JSON graph census, no execution of source programs."""
import pathlib,json,hashlib,collections,sys,re


def graphs(obj):
    if isinstance(obj,dict):
        g=obj.get('program',obj); ds=g.get('definitions') if isinstance(g,dict) else None
        if isinstance(ds,dict) and ds and all(isinstance(d,dict) and isinstance(d.get('sites'),dict) for d in ds.values()):
            yield obj,g; return
        for v in obj.values():
            if isinstance(v,(dict,list)):yield from graphs(v)
    elif isinstance(obj,list):
        for v in obj:yield from graphs(v)

def metrics(obj,g):
    ds=g['definitions']; calls={k:{a[1] for a in v['sites'].values() if isinstance(a,list) and len(a)>1 and a[0]=='call' and isinstance(a[1],str)} for k,v in ds.items()}
    def rec(k):
        seen=set(); todo=list(calls[k])
        while todo:
            a=todo.pop()
            if a==k:return True
            if a not in seen:seen.add(a);todo.extend(calls.get(a,()))
        return False
    m=collections.Counter(definitions=len(ds)); drows=[]
    for k,d in ds.items():
        sites=d['sites']; ops=collections.Counter();prim=collections.Counter();option_open=option_make=0; signed=False
        for a in sites.values():
            if not isinstance(a,list) or not a:continue
            op=a[0]; ops[op]+=1
            if op=='prim' and len(a)>1:prim[a[1]]+=1
            if op=='case' and len(a)>1 and a[1]=='option':option_make+=1
            if op=='case_of' and len(a)>2 and a[2]=='option':option_open+=1
            if (op=='case' and len(a)>1 and a[1] in ('signed','sign','integer')) or (op=='case_of' and len(a)>2 and a[2] in ('signed','sign','integer')):signed=True
        idx=rec(k) and (prim['add']+prim['sub']+ops['get']+ops['length']>0)
        bit=sum(prim[x] for x in ('and','or','xor','shl','shr','band','bor','bxor'))
        z=dict(definitions=0,sites=len(sites),recursive_defs=int(rec(k)),index_proxy_defs=int(idx),recursive_call_sites=sum(1 for a in sites.values() if isinstance(a,list) and a and a[0]=='call' and a[1]==k),choice_chain_defs=int(ops['case_of']>=2),case_of_sites=ops['case_of'],compare_sites=prim['compare'],pack_get_length_sites=ops['tuple']+ops['get']+ops['length'],option_make_sites=option_make,option_open_sites=option_open,option_both_defs=int(option_open>0 and option_make>0),bit_sites=bit,bit_defs=int(bit>0),signed_choice_defs=int(signed),call_sites=ops['call'],read_sites=ops['local']+ops['literal'],priced_site_proxy=sum(ops[x] for x in ('local','literal','prim','call','get','length','tuple','case')))
        m.update(z);drows.append({'definition':k,**z})
    return dict(m),drows

