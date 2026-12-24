import collections,hashlib,importlib.util,json,pathlib,resource,subprocess,sys,time
root=pathlib.Path(sys.argv[1]); image=sys.argv[2]; name=sys.argv[3]
base=root/'examples'; spec=importlib.util.spec_from_file_location('bound_shelf_constructor',base/'run.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if name.startswith('sieve') or name.startswith('trial'):
    n=int(name.split('-')[-1]); p=next((root/'dot-deliveries').glob('*0604*/measurement'))
    graph=json.loads((p/('trial.json' if name.startswith('trial') else 'program.json')).read_text()); x={'data':n,'grant':{'W':10000000,'C':10000000}}; kind='value'; wanted=25 if n==100 else 168
elif name=='ramsey5':
    p=next((root/'dot-deliveries').glob('*0612*/program')); graph=json.loads((p/'program.json').read_text()); x={'data':json.loads((p/'GRAPHS.json').read_text())[0]['input'],'grant':{'W':10000000,'C':10000000}};kind='value';wanted='ramsey.0(⟨⟩)'
else:
    row=next(x for x in json.loads((base/'catalogue.json').read_text()) if x['name']==name); folder=base/name
    graph=json.loads((folder/'program.json').read_text());x=json.loads((folder/'input-2.json').read_text());kind=row['kind'];wanted=json.loads((folder/'answers.json').read_text())[1]['ending'].get('result')
doc,_,claim=m.make_start(graph,kind,x);doc['context']['descriptors']['profile']='a4-pair';data=m.raw(doc)
# Classification is event-based, not semantic proof or record decoding.
def bucket(r):
    k=r.get('kind'); e=r.get('event','')
    if k=='private-structure': return 'structural'
    if k=='public-projection':return 'terminal'
    if k!='private-event':return 'other'
    if e in ('local','literal'):return 'reads'
    if e=='compare':return 'compare'
    if e=='call':return 'call'
    if e in ('tuple','get','length'):return 'tuple/get/length'
    if e=='case':return 'case-form'
    if e in ('and','or','xor','shl','shr','band','bor','bxor'):return 'bit/shift'
    if e in ('add','sub','mul','divmod'):return 'other-arithmetic'
    if e=='entry':return 'entry'
    return 'other'
ds=doc['program']['definitions']; adj={k:{a[1] for a in d['sites'].values() if a[0]=='call'} for k,d in ds.items()}
def rec(k):
    done=set();todo=list(adj[k]);
    while todo:
        a=todo.pop()
        if a==k:return True
        if a not in done:done.add(a);todo.extend(adj.get(a,()))
    return False
idx={k for k,d in ds.items() if rec(k) and any(a[0] in ('get','length') or (a[0]=='prim' and a[1] in ('add','sub')) for a in d['sites'].values())}
chain={k for k,d in ds.items() if sum(a[0]=='case_of' for a in d['sites'].values())>=2}
p=subprocess.Popen([image,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
p.stdin.write(data);p.stdin.close();b=0;linecount=0;h=hashlib.sha256();t=time.monotonic();counts=collections.defaultdict(lambda:[0,0,0]);over=collections.defaultdict(lambda:[0,0,0]);finish=None;cap=None; perdef=collections.defaultdict(lambda:[0,0,0])
try:
    while True:
        line=p.stdout.readline(8388609)
        if not line:break
        b+=len(line);linecount+=1;h.update(line)
        if len(line)>8388608 or b>67108864:cap='stream/line cap';break
        if not line.endswith(b'\n'):cap='partial line';break
        r=json.loads(line,parse_int=lambda z:int(z) if len(z)<100 else z)
        k=bucket(r); paid=r.get('event_debit',[0,0]);w,c=paid
        counts[k][0]+=1;counts[k][1]+=w;counts[k][2]+=c
        d=r.get('definition','<none>');perdef[d][0]+=1;perdef[d][1]+=w;perdef[d][2]+=c
        for proxy,defs in [('index-recursive-definition',idx),('multi-choice-definition',chain)]:
            if r.get('definition') in defs:over[proxy][0]+=1;over[proxy][1]+=w;over[proxy][2]+=c
        if r.get('kind')=='public-projection':finish=r['projection'].get('result')
finally:
    if cap:p.kill()
    rc=p.wait()
status='COMPLETE MATCH' if rc==0 and cap is None and finish is not None and wanted is not None and finish==wanted else 'INCOMPLETE OR OTHER RESULT'
print(json.dumps({'name':name,'status':status,'bytes':b,'lines':linecount,'sha256':h.hexdigest(),'start_sha256':hashlib.sha256(data).hexdigest(),'exit':rc,'cap':cap,'seconds':round(time.monotonic()-t,6),'buckets':dict(counts),'per_definition':dict(perdef),'overlap':dict(over),'expected_result_checked':wanted is not None,'checker_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},sort_keys=True),flush=True)
