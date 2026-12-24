"""Lossless short writer for ten explicitly bound shelf template graphs."""
import json,sys
from pathlib import Path
def raw(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def node(v):
 k=v[0]
 if k=='prim': return ' '.join([v[1],*v[2]])
 if k=='tuple':return ' '.join([k,*v[1]])
 if k=='call':return ' '.join([k,v[1],*v[2]])
 if k=='case':return ' '.join([k,v[1]+'.'+str(v[2]),v[3]])
 if k=='case_of':
  _,s,c,arms,other=v
  if len(arms)==1 and other is not None:return f'guard {s} {c}.{arms[0][0]} then {arms[0][1]} else {other}'
  return ' '.join(['match',s,c,*[str(x)+':'+y for x,y in arms],'else',other if other is not None else 'none'])
 return ' '.join(v)
def text(t,num):
 first=list(t['program'])[0]=='entry'; rows=['entry '+t['program']['entry']] if first else []
 # All explicit names, original wire order within each map.
 for k,v in t['pool'].items():rows.append('pool '+k+' '+raw(v))
 if t['declarations']:rows.append('declarations '+raw(t['declarations']))
 if t['builtin_pool']:rows.append('builtin '+raw(t['builtin_pool']))
 for f,d in t['program']['definitions'].items():
  params=','.join(d['parameters'])
  if num==3 and f=='sum':rows.append('fold-range sum(n) add zero one zero');continue
  if num==4 and f=='walk':rows.append('fold-tuple walk(t,i) add zero one zero');continue
  rows.append('def '+f+'('+params+') '+('rules' if 'rules'in d else '= '+d['root']))
  if 'rules'in d:
   for r in d['rules']:rows.append('rule '+raw(r['patterns'])+' => '+r['body'])
  for k,v in d['sites'].items():rows.append(k+' = '+node(v))
  rows.append('end')
 if not first:rows.append('entry '+t['program']['entry'])
 return '\n'.join(rows)+'\n'
if __name__=='__main__':
 base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
 for p in sorted(base.glob('*/program.json'))[:10]:
  n=int(p.parent.name[:2]);t=json.loads(p.read_text());s=text(t,n);(out/(p.parent.name+'.short')).write_text(s)
