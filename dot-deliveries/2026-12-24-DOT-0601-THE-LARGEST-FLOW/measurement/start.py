#!/usr/bin/env python3
import json,sys
from pathlib import Path
def start(program,cert,grant=(10**15,10**15),name='own'):
 p=json.loads(Path(program).read_text());pool=p['pool'];decoded={};memo={}
 def intern(v):
  if type(v)==int and v>=0:k=('N',v);raw=v
  elif isinstance(v,list):
   labels=[intern(x) for x in v];raw=['tuple',labels];k=('T',tuple(decoded[l] for l in labels))
  else:raise ValueError('expected natural or tuple')
  if k in memo:return memo[k]
  l='input'+str(len(pool));pool[l]=raw;memo[k]=l;decoded[l]=k;return l
 for l,v in pool.items():assert type(v)==int;memo[('N',v)]=l;decoded[l]=('N',v)
 label=intern(cert);e=p['program']['entry'];site=p['program']['definitions'][e]['root']
 return dict(batch='flow16',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=p['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=p['declarations'],program=p['program'],selection=[e,site,1])
if __name__=='__main__':
 d=json.load(open(sys.argv[1]));g=tuple(map(int,sys.argv[2:4])) if len(sys.argv)==4 else (10**15,10**15)
 print(json.dumps(start(Path(__file__).with_name('program.json'),d,g),separators=(',',':')))
