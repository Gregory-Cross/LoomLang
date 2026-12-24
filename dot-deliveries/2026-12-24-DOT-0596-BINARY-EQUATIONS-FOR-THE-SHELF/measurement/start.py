#!/usr/bin/env python3
"""Build ordinary E4 stdin document from raw packed certificate JSON, without modifying it."""
import json,sys
from pathlib import Path
def start(program,packed,grant=(10**15,10**15)):
 p=json.loads(Path(program).read_text())
 pool=p['pool'];decoded={};memo={}
 def read(l):
  if l in decoded:return decoded[l]
  v=pool[l]
  if type(v)==int:k=('N',v)
  elif v[0]=='tuple':k=('T',tuple(read(x) for x in v[1]))
  elif v[0]=='case':k=('C',v[1],v[2],v[3],read(v[4]))
  else:raise ValueError('unexpected program pool')
  decoded[l]=k;return k
 for l in pool:memo[read(l)]=l
 def intern(v):
  if type(v)==int and v>=0:k=('N',v);raw=v
  elif isinstance(v,list):
   labels=[intern(x) for x in v];k=('T',tuple(decoded[x] for x in labels));raw=['tuple',labels]
  else:raise ValueError('only natural or tuple input supported')
  if k in memo:return memo[k]
  l='input'+str(len(pool));pool[l]=raw;memo[k]=l;decoded[l]=k;return l
 label=intern(packed);entry=p['program']['entry'];site=p['program']['definitions'][entry]['root']
 return dict(batch='binary',start='own',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=p['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=p['declarations'],program=p['program'],selection=[entry,site,1])
if __name__=='__main__':
 with open(sys.argv[1],encoding='utf8') as f:v=json.load(f)
 g=tuple(map(int,sys.argv[2:4])) if len(sys.argv)==4 else (10**15,10**15)
 print(json.dumps(start(Path(__file__).with_name('fold-e4.json'),v,g),separators=(',',':')))
