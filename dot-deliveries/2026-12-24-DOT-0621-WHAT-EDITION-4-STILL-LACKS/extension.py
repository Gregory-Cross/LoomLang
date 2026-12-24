import pathlib,json,hashlib,importlib.util,collections,sys
from census_metrics import metrics
p=pathlib.Path(sys.argv[1]);base=p/'inputs'; old=json.loads((p/'delivery/CENSUS.json').read_text()); seen={r['graph_sha'] for r in old['programs']}
def get(source):
    spec=importlib.util.spec_from_file_location('bound_'+source.stem,source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
job=get(next((base/'dot-deliveries').glob('*0599*/jobs.py')));drawer=get(next((base/'dot-deliveries').glob('*0613*/drawer.py')))
rows=[];tot=collections.defaultdict(collections.Counter)
def add(group,name,obj):
    g=obj['program'];h=hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest();dup=h in seen
    m,_=metrics(obj,g);rows.append(dict(group=group,name=name,graph_sha=h,already_counted=dup,**m))
    if not dup:tot[group].update(m);tot[group]['programs']+=1;seen.add(h)
for k in job.JOBS:
    for a in ('A4','B4'):add('0599-generated',f'{k}-{a}',job.build(k,32,a,'base')[0])
for k in drawer.NAMES:
    d,n=drawer.install({'program':{'entry':'','definitions':{}},'pool':{},'declarations':[],'builtin_pool':[]},k);d['program']['entry']=n;add('0613-drawer',k,d)
signed=[]
for r in old['programs']:
    o=json.loads((base/r['path']).read_text());g=o.get('program',o) if isinstance(o,dict) else {};ds=g.get('definitions',{})
    if not isinstance(ds,dict):continue
    z=0; defs=0
    for d in ds.values():
        if not isinstance(d,dict):continue
        n=sum(1 for a in d.get('sites',{}).values() if a and ((a[0]=='case' and a[1]=='zrow') or (a[0]=='case_of' and a[2]=='zrow')));z+=n;defs+=bool(n)
    if z:signed.append({'path':r['path'],'zrow_sites':z,'zrow_definitions':defs})
r={'rows':rows,'additional_groups':{k:dict(v) for k,v in tot.items()},'zrow_sources':signed,'expanded_unique_total':len(seen)}
(p/'delivery/EXTENSION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
