"""Observed path audit: only schema paths, no field values or dynamic name keys."""
import gzip,json,sys,collections,pathlib
from codec import D1,D2,D3
out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
seen=collections.Counter()
def walk(v,path=()):
 if isinstance(v,dict):
  for k,x in v.items():
   dynamic=bool(path and path[-1] in ('choices','head_coverage'))
   p=path+(('<key>' if dynamic else k),)
   yield p
   yield from walk(x,p)
 elif isinstance(v,list):
  for x in v:
   p=path+('*',);yield p;yield from walk(x,p)
with gzip.open(sys.argv[1],'rt') as f:
 for raw in f:
  _,_,text=json.loads(raw)
  for row in map(json.loads,text.rstrip('\n').split('\n')):
   key=(row.get('kind','unknown'),row.get('event',row.get('transition','-')))
   for p in walk(row):seen[(key,p)]+=1
by=collections.defaultdict(list)
for ((kind,event),p),count in sorted(seen.items()):
 k=p[0]; cls='RETAIN — no reconstruction proved for this path'
 if len(p)==1:
  if k in dict(D1):cls='PREVIOUS ROW — conditional equality D1'
  elif kind=='private-event' and k in dict(D3):cls='PREVIOUS EVENT + line — conditional D3'
  elif k=='site' or kind=='private-event' and k in dict(D2):cls='SAME LINE / specified constant — conditional D2'
 by[kind].append((event,'.'.join(p),count,cls))
for kind,items in by.items():
 for i in range(0,len(items),400):
  p=out/f'{kind}-{i//400+1}.tsv'
  p.write_text('row\tpath\toccurrences\tproved encoder class\n'+''.join('\t'.join(map(str,x))+'\n' for x in items[i:i+400]))
print(len(seen),'distinct contextual paths across',len(by),'kinds')
