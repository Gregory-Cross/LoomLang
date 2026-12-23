from pathlib import Path
from collections import defaultdict,Counter
import json,sys
q=Path(sys.argv[1]);counts=defaultdict(Counter);mx={};failed=[]
def see(k,v,p):
 counts[k][v]+=1
 if k not in mx or mx[k][0]<v:mx[k]=[v,p]
def pd(p):
 if isinstance(p,list) and len(p)>=4 and p[0]=='con' and isinstance(p[3],list):return 1+max([pd(x) for x in p[3]]+[0])
 return 0
def tree(x,p):
 if isinstance(x,list):
  if x and x[0]=='tuple' and len(x)==2 and isinstance(x[1],list):see('tuple_slots',len(x[1]),p)
  if x and x[0]=='case_of' and len(x)==5:see('choice_arms',len(x[3]),p)
  for y in x:tree(y,p)
 elif isinstance(x,dict):
  for k,v in x.items():
   if k=='parameters' and isinstance(v,list):see('parameter_names',len(v),p)
   if k=='sites' and isinstance(v,dict):see('definition_sites',len(v),p);see('site_name_bytes',max([len(s.encode()) for s in v]+[0]),p)
   if k=='rules' and isinstance(v,list):see('rules_per_definition',len(v),p)
   if k=='patterns' and isinstance(v,list):see('pattern_depth',max([pd(a) for a in v]+[0]),p)
   if k=='declarations' and isinstance(v,list):see('declarations',len(v),p)
   if k=='selection' and isinstance(v,list) and len(v)==3 and type(v[2])==int:see('selected_visit',v[2],p)
   if k=='definitions' and isinstance(v,dict):see('definitions',len(v),p);see('definition_name_bytes',max([len(s.encode()) for s in v]+[0]),p)
   tree(v,p)
 elif type(x)==int and x>=0:see('json_integer_width',max(1,x.bit_length()),p)
for p in sorted((q/'inputs/compiler/m2/editions/E3/tests/documents').glob('*.json'))+sorted((q/'inputs/examples').glob('*/program.json')):
 name=str(p.relative_to(q/'inputs'))
 try:tree(json.loads(p.read_text()),name)
 except ValueError:failed.append(name)
out={'edges':{k:{'max':mx[k][0],'witness':mx[k][1],'histogram':dict(counts[k])} for k in mx},'unparsed':failed,'example_programs':[str(p.relative_to(q/'inputs')) for p in sorted((q/'inputs/examples').glob('*/program.json'))]}
(q/'delivery/EDGES.json').write_text(json.dumps(out,indent=2)+'\n')
