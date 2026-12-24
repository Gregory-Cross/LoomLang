"""Frozen integer-only reproducible matrix/certificate panel, same content in all arms."""
import random,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARMS=('tuple-e3','tuple-e4','packed-e4')
SIZES=(4,8,16,32,64,128,256,512)
SEED=59220261224
def matrices():
 for n in SIZES:
  m=n
  r=random.Random(SEED+n)
  # Dense random row coefficients with both highest/lowest positions allowed; all cases from same seed.
  x=r.getrandbits(n)
  cs=[r.getrandbits(n) for _ in range(m)]
  sat=[c|(((c&x).bit_count()&1)<<n) for c in cs]
  yield n,m,'SAT',sat,x
  # dense selection over first m-1 rows, force last selected.
  y=r.getrandbits(m-1)|(1<<(m-1))
  acc=0
  for i in range(m-1):
   if (y>>i)&1:acc^=sat[i]
  unsat=sat[:-1]+[acc^(1<<n)]
  yield n,m,'UNSAT',unsat,y
def bitlist(x,n):return [(x>>i)&1 for i in range(n)]
def input_for(arm,n,m,mode,rows,w):
 if arm=='packed-e4': return (n,tuple(rows),0 if mode=='SAT' else 1,w)
 return (n,tuple(tuple(bitlist(row,n+1)) for row in rows),0 if mode=='SAT' else 1,tuple(bitlist(w,n if mode=='SAT' else m)))
def doc(arm,n,m,mode,rows,w,grant=(10**15,10**15),name=None,inp=None):
 p=json.loads((ROOT/(arm+'.json')).read_text())
 pool=p['pool']; idx={}; decoded={}
 def key(label):
  v=pool[label]
  if isinstance(v,int):return ('N',v)
  if v[0]=='tuple':return ('T',tuple(key(x) for x in v[1]))
  if v[0]=='case':return ('C',v[1],v[2],v[3],key(v[4]))
  raise ValueError(v)
 for l in pool:idx[key(l)]=l;decoded[l]=key(l)
 def intern(v):
  if isinstance(v,int):k=('N',v);raw=v
  elif v and isinstance(v,tuple) and v[0]=='case':
   child=intern(v[4]);k=('C',v[1],v[2],v[3],decoded[child]);raw=['case',v[1],v[2],v[3],child]
  else:
   labels=[intern(t) for t in v];k=('T',tuple(decoded[x] for x in labels));raw=['tuple',labels]
  if k in idx:return idx[k]
  label='input'+str(len(pool));pool[label]=raw;idx[k]=label;decoded[label]=k;return label
 label=intern(input_for(arm,n,m,mode,rows,w) if inp is None else inp)
 profile='a3b-pair' if arm=='tuple-e3' else 'a4-pair'
 start=name or f'{arm}-{mode}-{n}'
 root=p['program']['definitions']['main']['root']
 return {'batch':'dot592','start':start,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':label},'offered':['h'],'builtin_pool':p['builtin_pool'],'grant':dict(zip(('W','C'),grant)),'declarations':p['declarations'],'program':p['program'],'selection':['main',root,1]}
def enc(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
if __name__=='__main__':
 h=hashlib.sha256()
 for n,m,mode,rows,w in matrices():
  for arm in ARMS:
   b=enc(doc(arm,n,m,mode,rows,w));h.update(b+b'\n')
 print('planned-grid SHA256',h.hexdigest())
