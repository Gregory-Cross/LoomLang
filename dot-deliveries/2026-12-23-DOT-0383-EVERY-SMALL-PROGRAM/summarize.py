import json,glob,lzma,base64,hashlib,sys
from collections import Counter,defaultdict
from compare import readplan,norm
P=readplan();folder=sys.argv[1];target=sys.argv[2]
R={}
for f in glob.glob(folder+'/counts-*.jsonl'):
 for l in open(f):a=json.loads(l);assert a['i'] not in R;R[a['i']]=a
counts=defaultdict(Counter);forms={};reached={};sumdoc=Counter();bad=[];seen=set();outcomes=defaultdict(Counter)
def walk(t):
 for x in t[1:]:
  if type(x)is tuple:yield from walk(x)
 yield t[0]
for f in sorted(glob.glob(folder+'/raw-*.xz')):
 for l in lzma.open(f):
  i,b,e,rc,err=json.loads(l);assert i not in seen;seen.add(i)
  n,k,ast,d,obs=P[i];rr=R[i];raw=base64.b64decode(b);diag=base64.b64decode(e)
  assert hashlib.sha256(raw).hexdigest()==rr['sha256'];a=norm(raw,diag,rc)
  counts[n]['purchases']+=1;counts[n]['matched']+=rr['match'];counts[n]['incomplete']+=err is not None
  p=a.get('projection') or {};kind=a['class'];kind=p.get('stop',{}).get('axis') or ('host:'+d['context']['schedule']['after'] if 'cause'in p.get('stop',{}) else None) or ('unmatched' if 'failure'in p else 'return' if 'result'in p else kind)
  outcomes[n][kind]+=1
  if k==f'n{n}-'+k.split('-')[1] and 'n'+str(n)+'-'==k[:len(str(n))+2] and ast[0] not in ('unknown','case2') and obs=='ordinary':
   sumdoc[n]+=1
   for x in walk(ast):forms[x]=min(forms.get(x,n),n)
   for x in a.get('records',[]):
    z=x[3] if x[0]=='e' else x[2];reached[z]=min(reached.get(z,n),n)
  if not rr['match']:bad.append(rr)
assert seen==set(R)
D=dict(planned=len(P),finished=len(R),counts=dict(counts),outcomes=dict(outcomes),core=dict(sumdoc),written_min=forms,reached_min=reached,differences=sorted(bad,key=lambda x:(x['n'],x['i'])))
open(target,'w').write(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in D.items() if k!='differences'},indent=2));print('differences',len(bad))
