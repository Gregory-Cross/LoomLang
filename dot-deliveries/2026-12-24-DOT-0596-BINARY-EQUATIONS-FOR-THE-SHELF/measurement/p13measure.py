"""Matched plain-kind distance certificates, exact P13 E4 baseline vs packed."""
import json,random,hashlib
from pathlib import Path
from measure import run
from grid import enc,bitlist
ROOT=Path(__file__).resolve().parent
SEED=592132026
ARMS=('p13tuple-e4','p13packed-e4')
def cases():
 for n in (4,8,16,32,64,128,256,512):
  m=3;r=random.Random(SEED+n);G=[r.getrandbits(n) for _ in range(m)];G[0]|=1
  W=[]
  for i in range(1<<m):
   z=0
   for k,v in enumerate(G):
    if (i>>k)&1:z^=v
   W.append(z)
  d,i=min((v.bit_count(),i) for i,v in enumerate(W) if v)
  yield n,m,G,d,i,W
def doc13(arm,n,m,G,d,i,W):
 p=json.loads((ROOT/(arm+'.json')).read_text());pool=p['pool'];memo={}
 def key(label):
  v=pool[label]
  if isinstance(v,int):return ('N',v)
  if v[0]=='tuple':return ('T',tuple(key(x) for x in v[1]))
  if v[0]=='case':return ('C',v[1],v[2],v[3],key(v[4]))
  raise ValueError(v)
 decoded={l:key(l) for l in pool};memo={v:l for l,v in decoded.items()}
 def val(v):
  if isinstance(v,int):k=('N',v);raw=v
  else:
   labels=[val(x) for x in v];raw=['tuple',labels];k=('T',tuple(decoded[l] for l in labels))
  if k in memo:return memo[k]
  l='input'+str(len(pool));pool[l]=raw;decoded[l]=k;memo[k]=l;return l
 if arm in ('p13packed-e4','p13fold-e4'):v=[n,G,d,0,[i,W[i]],W]
 else:v=[n,[bitlist(z,n) for z in G],d,0,[bitlist(i,m),bitlist(W[i],n)],[bitlist(z,n) for z in W]]
 label=val(v);entry=p['program']['entry'];root=p['program']['definitions'][entry]['root']
 return {'batch':'dot592p13','start':f'{arm}-{n}','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':label},'offered':['h'],'builtin_pool':p.get('builtin_pool',[]),'grant':{'W':10**15,'C':10**15},'declarations':p['declarations'],'program':p['program'],'selection':[entry,root,1]}
if __name__=='__main__':
 import sys
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for case in cases():
   for arm in ARMS:h.update(enc(doc13(arm,*case))+b'\n')
  print('corpus SHA256',h.hexdigest());sys.exit()
 stop=set()
 with (ROOT/'P13-RESULTS.jsonl').open('w') as f:
  for case in cases():
   n,m,G,d,i,W=case
   for arm in ARMS:
    if arm in stop:z=dict(arm=arm,observer='ordinary',attempted=False,complete=False,reason='larger-after-first-incomplete')
    else:
     z=run(arm,doc13(arm,*case),'code.0(⟨⟩)');z['attempted']=True
     if not z['complete']:stop.add(arm)
    z.update(n=n,m=m,mode='plain-code0',d=d);f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    print({k:z.get(k) for k in ('n','arm','complete','matches_expected','reason','elapsed')},flush=True)
    if z.get('complete') and not z.get('matches_expected'):raise SystemExit('STOP wrong complete answer')
