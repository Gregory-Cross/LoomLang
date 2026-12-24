import json,pathlib,sys,copy,hashlib
from check_shape import check_line,wire
r=pathlib.Path(sys.argv[1]);schema=json.load(open(r/'delivery/E4-schema.json'))
d=json.load(open(r/'point-records.json'))
h=lambda b:hashlib.sha256(b).hexdigest()
base=next(json.loads(x) for x in d['normal'].splitlines() if json.loads(x).get('event')=='shl')
def fault(x,k):
 q=x['fragments'][0]
 if k=='L':q['e4_price']['L']=1
 if k=='wrong-quote':q['requested']=[q['requested'][0],None]
 if k=='wrong-width':q['e4_price']['a']=2
 if k=='wrong-route':q['e4_price']['route']='unknown'
 if k=='range':
  a=next(v for v in x['fragments'] if v['phase']=='Stage');a['digit_ranges']=[dict(first=0,last=0,position=1,reference=['canonical','natural-zero'],sweep='zero-test')]
 if k=='formed-not-zero':
  a=next(v for v in x['fragments'] if v['phase']=='Stage');a['natural']=1;a['binary_digits']='1'
 return x
assert check_line(schema,wire(base))[0]
out=[]
for k in ('L','wrong-quote','wrong-width','wrong-route','range','formed-not-zero'):
 x=wire(fault(copy.deepcopy(base),k));ok,msg=check_line(schema,x);out.append(dict(kind=k,accepted=ok,reason=msg,sha=h(x)))
# Build a point-interval variant from the frozen schema's positive shift refusal archive line.
import lzma
for l in lzma.open(r/'work/compiler/m2/editions/E4/tests/records.jsonl.xz','rt'):
 n,o,t=json.loads(l)
 for v in map(json.loads,t.splitlines()):
  if v.get('event')=='shl':
   w=next((z for z in v['fragments'] if 'width_evidence' in z),None)
   if w:
    assert check_line(schema,wire(v))[0]
    z=w['width_evidence']['possible_widths'];z['kind']='point-interval';z['point']=1
    b=wire(v);ok,msg=check_line(schema,b);out.append(dict(kind='point-interval',accepted=ok,reason=msg,sha=h(b)));break
 else:continue
 if out[-1]['kind']=='point-interval':break
print(json.dumps(out,indent=2))
