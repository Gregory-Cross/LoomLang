"""Convert frozen math cases to four exact program schemas. Conversion not metered."""
import json,copy,importlib.util,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
P={a:json.loads((HERE/f'{a}.json').read_text()) for a in ('packed','plain','old0591')}
rdir=HERE/'reader-rival'
rb=(rdir/'program.json').read_bytes()
spec=importlib.util.spec_from_file_location('rival0605',rdir/'generate.py');rival=importlib.util.module_from_spec(spec);spec.loader.exec_module(rival)
assert (rdir/'program.json').read_bytes()==rb
assert hashlib.sha256(rb).hexdigest()=='25f9deedf717617f3d15b85ebb85fc850127258556e11fd2e3a76c267bdabfd9'
def raw(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def packed(c):
 return [c['l'],c['r'],[sum(1<<j for j in row) for row in c['rows']],c['M'],sum(1<<i for i in c['A']),sum(1<<j for j in c['B'])]
def plain(c):
 l,r=c['l'],c['r'];R=[l]*r
 for i,j in enumerate(c['M']):
  if 0<=j<r:R[j]=i
 return [l,r,c['rows'],c['M'],R,[int(i in c['A']) for i in range(l)],[int(j in c['B']) for j in range(r)]]
def edge_list(c):
 l,r=c['l'],c['r']
 return [l,r,[[i,j] for i,row in enumerate(c['rows']) for j in row],[[i,j] for i,j in enumerate(c['M']) if j!=r],c['A'],c['B']]
def make(arm,c,ident,grant=(10**15,10**15),override=None,program=None):
 if arm=='reader':
  r=c['r'];d=rival.start(c['rows'],r,{i:j for i,j in enumerate(c['M']) if j!=r},set(c['A']),set(c['B']),grant[0]);d['start']=ident;d['grant']={'W':grant[0],'C':grant[1]};return d
 p=copy.deepcopy(P[arm] if program is None else program);pool=p['pool'];memo={json.dumps(v,separators=(',',':')):k for k,v in pool.items()}
 def intern(v):
  if type(v)is list:v=['tuple',[intern(x) for x in v]]
  elif type(v)is not int or v<0:raise ValueError('not natural/list')
  k=json.dumps(v,separators=(',',':'))
  if k not in memo:label='in'+str(len(pool));memo[k]=label;pool[label]=v
  return memo[k]
 value=override if override is not None else {'packed':packed,'plain':plain,'old0591':edge_list}[arm](c)
 root=intern(value)
 # Preserve old0591 exact source's own start selection, profile and context spelling.
 selection=['main','s0',1] if arm=='old0591' else ['main','entry',1]
 return {**p,'batch':'matching','start':ident,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair' if arm=='plain' else 'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'input':root},'offered':['input'],'grant':{'W':grant[0],'C':grant[1]},'selection':selection}
