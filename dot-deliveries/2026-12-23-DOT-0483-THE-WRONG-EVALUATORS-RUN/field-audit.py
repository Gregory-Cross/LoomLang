"""Bound corpus field reachability, not evaluator execution."""
import pathlib,sys,json,collections,gzip
from mutations import FIELDS
q=pathlib.Path(sys.argv[1]);p=q/'inputs/compiler/m2/editions/E3/tests/records.jsonl.gz'
with gzip.open(p,'rt') as f:
 records=[json.loads(line) for line in f.read().split('\n') if line]
assert all(len(x)==3 for x in records)
def walk(x):
 if isinstance(x,dict):
  yield x
  for v in x.values():yield from walk(v)
 elif isinstance(x,list):
  for v in x:yield from walk(v)
def changed(v,op):
 if op=='remove':return True
 if op in ('inc',):return isinstance(v,int) and type(v)==int
 if op=='zero':return v!=0
 if op=='one':return v!=1
 if op=='zero_pair':return v!=[0,0]
 if op=='reverse':return isinstance(v,list) and v!=list(reversed(v))
 if op=='null':return v is not None
 if op=='false':return v is not False
 if op=='true':return v is not True
 if op=='empty':return v!=[]
 if op.startswith('str:'):return v!=op[4:]
 return False
sums={n:[set(),set(),0] for n in FIELDS}
for name,obs,text in records:
 for line in text.split('\n'):
  if not line:continue
  obj=json.loads(line)
  for x in walk(obj):
   for n,(k,v,f,op,desc) in FIELDS.items():
    if (k is None or x.get(k)==v) and f in x:
     sums[n][0].add(name)
     if changed(x[f],op):sums[n][1].add(name);sums[n][2]+=1
print('selector,target_seen_in_documents,python_value_change_documents,field_changes')
for n,(a,b,c) in sorted(sums.items()):print(n,len(a),len(b),c,sep=',')
