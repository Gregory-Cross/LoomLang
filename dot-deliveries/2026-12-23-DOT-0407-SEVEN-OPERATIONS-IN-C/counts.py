# Exact source-derived sweep counts, not instrumentation/host instruction counts.
import random,json,collections,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
bits=lambda x:max(1,x.bit_length())
s=collections.Counter();maxes=collections.Counter()
def pair(x,y):
 a,b=bits(x),bits(y);k=y%257;kb=bits(k)
 d={'mul':2*(a*b+a+b),'and':min(a,b)+1,'or':max(a,b)+1,'xor':max(a,b)+1,
    'shl':kb+bits(x<<k)+int(a==1),'shr':1 if kb>bits(a)else kb+bits(x>>k)}
 if not y:d['divmod']=1 # tuple/admin logical zero special; pure helper copies
 elif a<b:d['divmod']=a+4
 else:
  B=b+1;K=a-b+1;q=x//y;N=2*B+2*K*(3*B+1)+2*b+3
  d['divmod']=N-2*B*(K-q.bit_count())-3 # pure helper excludes tuple formation
 for i,v in d.items():s[i]+=v;maxes[i]=max(maxes[i],v)
for x in range(64):
 for y in range(64):pair(x,y)
rng=random.Random(407);seen=set()
while len(seen)<100000:
 i=len(seen);a,b=(rng.randint(1,24),rng.randint(1,24))if i<99000 else (rng.randint(1,256),rng.randint(1,256))if i<99900 else(rng.randint(257,2048),rng.randint(1,2048))
 x,y=rng.getrandbits(a),rng.getrandbits(b)
 if(x,y)in seen:continue
 seen.add((x,y));pair(x,y)
for w in(1,2,31,32,33,63,64,65,127,128,129,256,512,1024,2048):
 for x in(0,1,(1<<w)-1,1<<w,(1<<w)+1):
  for y in(0,1,(1<<w)-1,1<<w,(1<<w)+1):pair(x,y)
print(json.dumps(dict(total_source_sweep_actions=s,max_per_pair=maxes,short_and_zero_rows_logical_only=True),indent=2))
