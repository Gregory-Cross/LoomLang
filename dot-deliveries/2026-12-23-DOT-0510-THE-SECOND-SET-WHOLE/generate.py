from pathlib import Path
import sys,json,hashlib,importlib.util
p=Path(__file__).resolve().parent; dst=p/'second-set/documents';dst.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('base',p/'base-candidates.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def doc(n,i,stop=None,nested=False):
 name=f'get-{n}-{i}'+('-nested' if nested else '')+('-'+stop if stop else '')
 pool={'a':['tuple',[f'v{k}' for k in range(n)]],'i':i};pool.update({f'v{k}':100+k for k in range(n)})
 # avoid duplicate natural catalogue at large indices.
 if i>=100 and i<100+n:pool.pop('i');idx=f'v{i-100}'
 else:idx='i'
 sites={'a':['local','d.p'],'i':['literal',idx],'r':['get','a','i']}
 if nested:
  pool['outer']=['tuple',['a','v0']];sites['a']=['local','d.p'];pool['zero']=0
  if i==0:pool.pop('zero');zero=idx
  else:zero='zero'
  sites['zero']=['literal',zero];sites['t']=['get','a','zero'];sites['r']=['get','t','i']
 d=m.start(name,pool,sites,'r');d['batch']='DOT0510';d['admissions']['h']='outer' if nested else 'a';d['selection']=['d','r',1];d['grant']={'W':1000000,'C':1000000}
 if stop:d['context']['schedule']={'selection':['d','r',1],'after':stop,'cause':'synthetic-test'}
 return d
why={}
def write(d,reason):
 name=d['start'];b=(json.dumps(d,separators=(',',':'))+'\n').encode();(dst/(name+'.json')).write_bytes(b);why[name]=reason
for n in (7,8,9,15,16,17,31,32,33,64):
 for i in (0,n//2,n-1,n):write(doc(n,i),f'Length {n}, ordered field {i}, boundary contrast; slots have distinct contents.')
 write(doc(n,n-1,'hold'),f'Length {n}, late field obtained, hold interruption precedes Stage and payment.')
write(doc(7,6,nested=True),'Two ordered tuple reads; second reaches last slot in nested tuple.')
write(doc(33,16,nested=True),'Two ordered tuple reads, middle nested slot.')
write(doc(64,63,'commit',True),'Nested late field with interruption after paid commit.')
# Index counter thresholds can be tested without enormous tuples.
for i in (255,256,257,65535,65536,65537):write(doc(7,i),f'Out-of-range index {i}; no field access even across integer counter boundaries.')
# A value near comparison bit edge, preserving duplicate content rule.
for n in (8,16,32,80,129):
 x=(1<<(n-1))+1;y=(1<<(n-1));d=m.start(f'compare-{n}',{'a':x,'b':y},{'a':['local','d.p'],'b':['literal','b'],'r':['prim','compare',['a','b']]},'r');d['selection']=['d','r',1];write(d,f'Equal width {n}, only lowest differing digit decides.')
for n in (10,11,12):
 sites={'result':['local','d.p']};body='result'
 for i in range(n):sites[f'v{i}']=['local','d.p'];sites[f'l{i}']=['let',f'v{i}',body];body=f'l{i}'
 d=m.start(f'let-{n}',{'a':2},sites,body);d['selection']=['d','result',1];write(d,f'{n} nested let continuations, preserve original binding and separate reads.')
(p/'second-set/reasons.json').write_text(json.dumps(why,indent=2)+'\n')
(p/'second-set/selection.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(dst.glob('*.json'))},indent=2)+'\n')
