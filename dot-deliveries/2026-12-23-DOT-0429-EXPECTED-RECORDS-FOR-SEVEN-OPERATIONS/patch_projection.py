"""Post-freeze: transcribe visible hunks, not executable peer implementation.
Check member-level quote values and read ranges. Unshown base branches left unknown."""
import json,collections,pathlib,sys
p=pathlib.Path(sys.argv[1]);rows=collections.Counter();diffs=[];small={}
def B(v):return max(1,v.bit_length())
def quote(op,x,y,ref,available):
 nat=lambda v:type(v)==int
 a=B(x) if nat(x) else 1;b=B(y) if nat(y) else 1;m=max(a,b)
 if not nat(x) or not nat(y):return dict(route=op+'.wrong-kind',alpha=a+b,R=0,T=0,gamma=1,contributions=[a,b])
 p=B(2*(a+b+2));row=op+'.natural';extra={}
 if op in ('and','or','xor'):R=min(a,b) if op=='and' else m;T=4*p;g=2*(m+1)
 elif op=='mul':R=a+b;T=8*p;g=2*(a*b+R)
 elif op=='shl':
  if b>=B(available)+2:return dict(a=a,b=b,route=row,alpha=a+b)
  R=a+(1<<b)-1;p=B(2*(R+2));T=4*p;g=b+1+R
 elif op=='shr':
  far=b>B(a);R=1 if far else max(1,a-(0 if b==1 else 1<<(b-1)));p=B(2*(a+2));T=4*p;g=1 if far else b+R
 else:
  R=3 if y==0 else a+4;K=max(1,a-b+1);L=min(a,b)
  row='divmod.'+('zero' if y==0 else 'short' if a<b else 'funded')
  g=1 if y==0 else 2*R if a<b else 2*(b+1)+2*K*(3*(b+1)+1)+2*b+3
  T=0 if y==0 else 8*p+(0 if a<b else b+1)
  extra={'divisor_classification':dict(classification='zero' if y==0 else 'positive',method='validated-width' if b>=2 else 'zero-mark',reference=ref)}
  if y:extra.update(K=K,L=L)
 return dict(a=a,b=b,route=row,alpha=a+b,R=R,T=T,gamma=g,p=p,**extra)
def ranges(op,x,y,refs,stage):
 a,b=B(x),B(y); out=[]
 # directly transcribe loops and Ranges.note, including repeated read aggregation
 def read(s,j,i):
  r=next((r for r in out if r['position']==j and r['sweep']==s),None)
  if r is None:out.append(dict(position=j,sweep=s,first=i,last=i,reference=refs[j-1]));return
  if min(r['first'],r['last'])<=i<=max(r['first'],r['last']):return
  assert abs(i-r['last'])==1
  r['last']=i
 if op=='mul':
  count=B(x*y) if stage else a+b
  for col in range(count):
   for i in range(max(0,col-b+1),min(col,a-1)+1):
    read('column',1,i);read('column',2,col-i)
 elif op in ('and','or','xor'):
  cap=min(a,b) if op=='and' else max(a,b)
  val={'and':x&y,'or':x|y,'xor':x^y}[op]
  for i in range(B(val)) if stage else range(cap-1,B(val)-2,-1):
   if i<a:read('column',1,i)
   if i<b:read('column',2,i)
 elif op=='shl':
  if stage:
   if x:
    for i in range(a):read('copy',1,i)
  else:
   for i in range(b-1,-1,-1):read('amount',2,i)
   if a==1:read('zero-test',1,0)
 elif op=='shr':
  if b>B(a):return []
  if stage:
   for i in range(y,a):read('copy',1,i)
  else:
   for i in range(b-1,-1,-1):read('amount',2,i)
 elif op=='divmod' and y>0 and a>=b:
  K=a-b+1;s=x>>K
  for i in range(b-2,-1,-1):read('dividend',1,i+K)
  for k in range(K-1,-1,-1):
   read('dividend',1,k);s=2*s+((x>>k)&1)
   for i in range(b-1,-1,-1):read('compare',2,i)
   if s>=y:
    for i in range(b):read('subtract',2,i)
    s-=y
 else:return None # short old division body not fully shown in patch
 sweeps=list(dict.fromkeys(r['sweep'] for r in out))
 return [r for s in sweeps for r in sorted((r for r in out if r['sweep']==s),key=lambda r:r['position'])]
prices={(r['start'],r['policy']):{q['site']:q for q in r['quotes']} for r in map(json.loads,(p/'prices.jsonl').open())}
for stream in map(json.loads,(p/'records.jsonl').open()):
 if stream['observer']!='ordinary':continue
 for r in stream['records']:
  if r.get('event') not in ('mul','divmod','shl','shr','and','or','xor'):continue
  q=prices[stream['start'],stream['policy']][r['occurrence']];op,x,y=q['op'],q['x'],q['y']
  refs=[e['reference'] for e in r['source']['operands']]
  for fr in r['fragments']:
   if 'e4_price' in fr:
    guessed=quote(op,x,y,refs[1],r['balances_before'][0]);actual=fr['e4_price'];rows['quote_total',stream['policy']]+=1
    if guessed!=actual:
     fields=sorted(k for k in guessed.keys()|actual.keys() if guessed.get(k)!=actual.get(k))
     key=('quote',stream['policy'],op,','.join(fields));rows[key]+=1
     small.setdefault(key,dict(start=stream['start'],site=r['occurrence'],expected=actual,patch_visible=guessed))
    else:rows['quote_equal',stream['policy']]+=1
   if 'digit_ranges' in fr and type(x)==type(y)==int:
    rr=ranges(op,x,y,refs,fr['phase']=='Stage')
    if rr is None:rows['range_unknown',stream['policy']]+=1;continue
    rows['range_total',stream['policy']]+=1
    if rr!=fr['digit_ranges']:
     key=('range',stream['policy'],op,fr['phase']);rows[key]+=1
     small.setdefault(key,dict(start=stream['start'],site=r['occurrence'],expected=fr['digit_ranges'],patch_visible=rr))
    else:rows['range_equal',stream['policy']]+=1
   if fr['phase']=='Stage' and 'reference' in fr and type(fr['reference'])==list and fr['reference'][0]=='formed':
    rows['formation_without_interned',stream['policy']]+=1
print(json.dumps({'counts':[{'kind':list(k),'count':v} for k,v in sorted(rows.items())],'first_differences':[{'kind':list(k),**v} for k,v in small.items()]},indent=2))
