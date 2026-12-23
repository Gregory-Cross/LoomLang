import gzip,json,pathlib,collections,sys
q=pathlib.Path(sys.argv[1]);m={};counts=collections.defaultdict(collections.Counter)
def ob(k,x,n):
 counts[k][x]+=1
 if k not in m or m[k][0]<x:m[k]=(x,n)
for l in gzip.open(q/'inputs/compiler/m2/editions/E3/tests/records.jsonl.gz','rt'):
 n,o,raw=json.loads(l)
 if o!='ordinary':continue
 depth=0
 for x in raw.split('\n'):
  if not x:continue
  r=json.loads(x)
  if r.get('kind')=='private-structure':
   t=r.get('transition')
   if t=='analysis-enter':depth+=1;ob('simultaneous open analysis (enter minus select/cut)',depth,n)
   elif t in ('analysis-select','analysis-subject-cut'):depth-=1
  if r.get('kind')=='private-event':
   for f in r.get('fragments',[]):
    if f.get('phase')=='Stage' and isinstance(f.get('slots'),list):
     slots=f['slots']
     if slots:ob('one reference repeated among formed slots',max(collections.Counter(json.dumps(a,sort_keys=True) for a in slots).values()),n)
   s=r.get('deficits')
   if isinstance(s,list) and len(s)==2 and all(type(v)==int for v in s):ob('both deficits exactly one',int(s==[1,1]),n)
out={k:dict(maximum=v[0],example=v[1],histogram=dict(sorted(counts[k].items()))) for k,v in m.items()}
(q/'delivery/STRUCTURE-EDGES.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
