import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def start(cert,name='own',grant=(10**15,10**15),program=None):
 p=json.loads(Path(program or ROOT/'program.json').read_text());pool=p['pool'];memo={};decoded={}
 def read(l):
  if l in decoded:return decoded[l]
  v=pool[l]
  if type(v)==int:k=('N',v)
  elif v[0]=='tuple':k=('T',tuple(read(x) for x in v[1]))
  elif v[0]=='case':k=('C',v[1],v[2],v[3],read(v[4]))
  else:raise ValueError(v)
  decoded[l]=k;return k
 for l in pool:memo[read(l)]=l
 def intern(v):
  if type(v)==int and v>=0:k=('N',v);raw=v
  elif isinstance(v,list):
   labels=[intern(x) for x in v];k=('T',tuple(decoded[x] for x in labels));raw=['tuple',labels]
  else:raise ValueError('natural or tuple expected')
  if k in memo:return memo[k]
  l='i'+str(len(pool));pool[l]=raw;memo[k]=l;decoded[l]=k;return l
 label=intern(cert);e=p['program']['entry'];site=p['program']['definitions'][e]['root']
 return dict(batch='ramsey',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=p['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=p['declarations'],program=p['program'],selection=[e,site,1])
def raw(d):return json.dumps(d,separators=(',',':')).encode()
if __name__=='__main__':
 print(raw(start(json.load(open(sys.argv[1])))).decode())
