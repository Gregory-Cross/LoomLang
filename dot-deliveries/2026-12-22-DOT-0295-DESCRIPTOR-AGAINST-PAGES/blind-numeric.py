import pathlib,json,collections,hashlib,re
root=pathlib.Path('q0295/inputs/compiler/m2/editions/E3')
data=(root/'descriptor.json').read_bytes(); d=json.loads(data); b=json.loads((root/'byte-cases.json').read_text())
def pairs(seq):
 r={}
 for k,v in seq:
  if k in r:raise ValueError(k)
  r[k]=v
 return r
json.loads(data,object_pairs_hook=pairs)
assert data== (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
assert hashlib.sha256(data).hexdigest()==b['descriptor_sha256']
print('descriptor canonical bytes/pin pass',len(data))
bits=lambda x:max(1,int(x).bit_length())
seen={kind:collections.defaultdict(set) for kind in ('add','sub')}
for x in range(128):
 for y in range(128):
  a,bw=bits(x),bits(y)
  seen['add'][a,bw].add(bits(x+y))
  seen['sub'][a,bw].add(bits(max(0,x-y)))
for kind,ma in seen.items():
 for (a,bw),actual in ma.items():
  m=max(a,bw)
  if kind=='add': lo,hi=(a+1,a+1) if a==bw and a>=2 else (m,m+1)
  else: lo,hi=(1,1) if a<bw else (1,max(1,a-1)) if a==bw else (1,a) if a==bw+1 else (a-1,a)
  assert actual==set(range(lo,hi+1)),(kind,a,bw,actual,lo,hi)
 print(kind,'complete header groups',len(ma),'ordered operand pairs',128**2)
# Canonical output serialization with permitted strings in fixtures, exact LF.
for group,field in [('reports','expected_line'),('interruptions','expected_projection_line')]:
 for x in b[group]:
  raw=x[field]; obj=json.loads(raw,object_pairs_hook=pairs)
  assert raw==json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n'
 print(group,len(b[group]),'canonical line bytes check')
# Derive each stop from explicit tiny program structure by counting entry/read(s), without interpreting evaluator.
for x in b['interruptions']:
 offer=x['offer']; start=offer['start']; n=offer['program']['definitions']['d']['sites']['n0']; phase=offer['context']['schedule']['after']; grant=offer['grant']; pre=[2,0]
 if n[0]=='call':q=[1,0]
 elif n[0]=='tuple':
  assert len(n[1])==1
  src=offer['program']['definitions']['d']['sites'][n[1][0]]
  assert src[0]=='literal'
  val=offer['pool'][src[1]]; h=bits(val) if isinstance(val,int) else 1; q=[h+2,2]
 elif n[0]=='prim':
  assert n[1]=='add'; assert len(n[2])==2; pre=[3,0];vals=[]
  for arg in n[2]:
   src=offer['program']['definitions']['d']['sites'][arg]
   if src[0]=='literal':val=offer['pool'][src[1]]
   elif src[0]=='local':val=offer['pool'][offer['admissions'][offer['offered'][0]]]
   else:raise ValueError(src)
   assert isinstance(val,int);vals.append(val)
  a,bw=map(bits,vals);m=max(a,bw);p=bits(2*(a+bw+2));q=[a+bw+3*(m+1)+4*p,bits(sum(vals))]
 else:raise ValueError(n)
 paid=[pre[i]+(q[i] if phase=='commit' else 0) for i in range(2)]
 outstanding=q if phase=='hold' else [0,0]
 selected=q if phase=='commit' else [0,0]
 available=[grant[k]-paid[i] for i,k in enumerate(('W','C'))]
 s=x['terminal_stop']; pr=json.loads(x['expected_projection_line'])['projection']
 assert s['committed_prefix']==pre[0]+(phase=='commit'),start
 assert s['committed_pair']==paid and s['outstanding_at_stop']==outstanding,start
 assert pr['selected_debit']==selected and pr['available']==available,start
 assert x['full_hold_released']==([outstanding] if phase=='hold' else []),start
 print(start,'q',q,'paid',paid,'outstanding',outstanding,'available',available)
