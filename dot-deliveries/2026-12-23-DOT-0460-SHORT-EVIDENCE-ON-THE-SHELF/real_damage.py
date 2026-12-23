import pathlib,json,hashlib,random,resource
from codec import Codec,dump
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
D=pathlib.Path(__file__).resolve().parent
paths=[D/f'sample-{i}-{n}.json' for i,n in [(8,11),(9,6),(10,5),(11,7),(12,6),(13,7)]]
fixtures=[[(a.encode(),b.encode()) for a,b in json.loads(p.read_text())] for p in paths]
R=random.Random(46020261224)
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
with (D/'REAL-DAMAGE.jsonl').open('w')as f:
 for k in range(500):
  ix=k%6;raw=[a for a,b in fixtures[ix]];s=[b for a,b in fixtures[ix]];assert check(s,raw)==('ACCEPT',5)
  orig=s.copy();j=R.randrange(5);kind=k%4
  if kind==0:
   if k%8==0:s=s[:j]
   else:s=s[:j]+[s[j][:R.randrange(1,len(s[j]))]]
  elif kind==1:
   l=json.loads(s[j]);l[-1]=['v',{'foreign':k}];s[j]=dump(l)
  elif kind==2:
   j=min(j,3);s[j],s[j+1]=s[j+1],s[j]
  else:s[j]=fixtures[(ix+1)%6][j][1]
  result,line=check(s,raw)
  if s==orig:result='NO_CHANGE'
  f.write(json.dumps(dict(k=k,family=ix+8,kind=['cut','changed','swap','foreign'][kind],index=j+1,detection=result,line=line))+'\n')
