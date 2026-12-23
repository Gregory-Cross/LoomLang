import json,hashlib,random,resource,base64
from codec import Codec,dump
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
R=random.Random(46020261223)
def fixture(k):
 raw=[dump({'run':k,'i':i,'pending':[0]*i+[k,i]}) for i in range(1,21)]
 enc=Codec();short=[enc.line(b) for b in raw]
 return raw,short
def check(lines,raw):
 dec=Codec();h=hashlib.sha256();n=0
 try:
  for l in lines:
   if not l.endswith(b'\n'):return 'FRAME',n+1
   h.update(dec.read(l));n+=1
 except (ValueError,KeyError,IndexError,TypeError):return 'PARSE_OR_SEQUENCE',n+1
 if n!=len(raw):return 'COUNT',n
 if h.digest()!=hashlib.sha256(b''.join(raw)).digest():return 'DIGEST',n
 return 'ACCEPT',n
rows=[]
for k in range(500):
 raw,s=fixture(k)
 assert check(s,raw)==('ACCEPT',20)
 j=R.randrange(20);kind=k%4
 if kind==0:
  if k%8==0:s=s[:j]
  else:s=s[:j]+[s[j][:R.randrange(1,len(s[j]))]]
 elif kind==1:
  l=json.loads(s[j]);p=l[-1]
  # syntactically valid replacement with different content at same index.
  l[-1]=['v',{'foreign':k}];s[j]=dump(l)
 elif kind==2:
  j=min(j,18);s[j],s[j+1]=s[j+1],s[j]
 else:
  _,other=fixture(k+1000);s[j]=other[j]
 result,line=check(s,raw);rows.append(dict(k=k,kind=['cut','changed','swap','foreign'][kind],index=j+1,detection=result,line=line))
assert all(x['detection']!='ACCEPT' for x in rows)
with open('delivery/DAMAGE.jsonl','w') as f:
 for x in rows:f.write(json.dumps(x)+'\n')
# mid checkpoint authenticated separately, exact previous bytes and next index
raw,s=fixture(460);j=10
cp=dump(['CP1',j+1,base64.b64encode(raw[j-1]).decode(),hashlib.sha256(raw[j-1]).hexdigest(),hashlib.sha256(raw[j]).hexdigest()])
_,n,v,h,w=json.loads(cp);prev=base64.b64decode(v,validate=True)
assert hashlib.sha256(prev).hexdigest()==h
d=Codec();d.i=n-1;d.old=json.loads(prev)
out=d.read(s[j]);assert out==raw[j] and hashlib.sha256(out).hexdigest()==w
with open('delivery/CHECKPOINT.json','w') as f:json.dump(dict(checkpoint=cp.decode(),bytes=len(cp),raw_previous_bytes=len(prev),target_short_bytes=len(s[j]),target_raw_bytes=len(out),trusted_checkpoint_sha256=hashlib.sha256(cp).hexdigest()),f,indent=2)
print('500 detected; checkpoint local byte recovery')
