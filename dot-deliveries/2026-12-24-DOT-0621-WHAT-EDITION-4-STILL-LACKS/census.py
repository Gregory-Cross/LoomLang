"""Static exact JSON graph census, no execution of source programs."""
import pathlib,json,hashlib,collections,sys,re
p=pathlib.Path(sys.argv[1]); j=json.loads((p/'public-inputs.json').read_text()); root=p/'inputs'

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

seen={}; duplicates=[]; groups=collections.defaultdict(collections.Counter); data=[]; filenames=0
entries=sorted(j['files'],key=lambda v:(not v['path'].startswith('examples/'),v['path']))
for e in entries:
    s=e['path']
    if not s.endswith('.json') or not (s.startswith('examples/') or s.startswith('dot-deliveries/2026-12-24-')):continue
    raw=(root/s).read_bytes(); assert hashlib.sha256(raw).hexdigest()==e['sha256']; filenames+=1
    try:v=json.loads(raw)
    except ValueError:continue
    for obj,g in graphs(v):
        # Exact graph structure identity (program graph only, not pool/values/scope).
        h=hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if h in seen:duplicates.append({'path':s,'same_as':seen[h],'graph_sha':h});continue
        seen[h]=s; group='shelf' if s.startswith('examples/') else re.search(r'DOT-(\d+)',s).group(1)
        m,defs=metrics(obj,g); m['programs']=1
        groups[group].update(m);data.append(dict(path=s,group=group,graph_sha=h,**m))
result={'json_examined':filenames,'unique_graphs':len(data),'duplicates':len(duplicates),'groups':{k:dict(v) for k,v in groups.items()},'programs':data,'duplicate_occurrences':duplicates}
(pathlib.Path(sys.argv[2])).write_text(json.dumps(result,indent=2)+'\n')
print('JSON files',filenames,'distinct graphs',len(data),'duplicates',len(duplicates))
for k,v in groups.items():print(k,dict(v))
