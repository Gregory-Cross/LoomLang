import gzip,json,pathlib,collections,sys
q=pathlib.Path(sys.argv[1]); f=q/'inputs/compiler/m2/editions/E3/tests/records.jsonl.gz'
maxima={}; frequencies=collections.defaultdict(collections.Counter)
def obs(k,v,n):
 if type(v)!=int:return
 frequencies[k][v]+=1
 if k not in maxima or v>maxima[k][0]:maxima[k]=(v,n)
count=0
with gzip.open(f,'rt') as fd:
 for line in fd:
  n,o,raw=json.loads(line)
  if o!='ordinary':continue
  for l in raw.split('\n'):
   if not l:continue
   r=json.loads(l)
   if r.get('kind')!='private-event':continue
   count+=1; e=r.get('event')
   obs('visit',r.get('visit'),n)
   for g in ('pending_arguments','pending_construction'):
    obs(g+' depth',len(r.get(g,[])),n)
   for x in r.get('fragments',[]):
    if x.get('phase')!='Quote':continue
    if e in ('tuple','length','get'):obs(e+' quoted arity',x.get('arity'),n)
    for y in x.get('operand_headers',[]):
     obs('natural operand width at quote',y.get('width'),n)
     if e in ('add','sub'):obs(e+' input operand width',y.get('width'),n)
   for x in r.get('fragments',[]):
    if x.get('phase')=='Stage' and e=='tuple':
     obs('tuple formed slots',len(x.get('slots',[])),n)
out={k:dict(maximum=v[0],example=v[1],histogram=dict(sorted(frequencies[k].items()))) for k,v in maxima.items()};out['ordinary_event_rows']=count
(q/'delivery/MEASURED-EDGES.json').write_text(json.dumps(out,indent=2)+'\n')
