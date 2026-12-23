"""Recover exact archived argument cases, construct bounded model comparisons.
Usage panel.py CARD_DIR library|checkers|break-even
"""
import pathlib,sys,json,base64,gzip,hashlib,collections,itertools
from model import *
from rewrites_r1 import rewrite
Q=pathlib.Path(sys.argv[1])
def folder(n):return next((Q/'inputs/dot-deliveries').glob('*DOT-'+n+'-*'))
def read(d,p):return json.loads((d/p).read_text())
def lines(d,p):return list(map(json.loads,(d/p).read_text().splitlines()))
def data_archive(d,m):
 if 'parts' in m:
  z=base64.b64decode(b''.join((d/p).read_bytes() for p in m['parts']))
  assert hashlib.sha256(z).hexdigest()==m['compressed_sha256'];b=gzip.decompress(z)
  assert hashlib.sha256(b).hexdigest()==m['raw_sha256'] and len(b)==m['raw_bytes']
 else:
  z=base64.b64decode(b''.join((d/p['path']).read_bytes() for p in m['chunks']))
  assert hashlib.sha256(z).hexdigest()==m['compressed_sha256'];b=gzip.decompress(z)
  assert hashlib.sha256(b).hexdigest()==m['sha256'] and len(b)==m['bytes']
 return list(map(json.loads,b.splitlines()))
def load_lib():
 d=folder('0361');doc=read(d,'LIBRARY.json');new,ch=rewrite(doc,'library');return doc,new,ch
def lib_cases():
 d=folder('0361');a=read(d,'COMPARISONS-ARCHIVES.json')
 for m in a:
  if m['name'] in ('new.jsonl','distinct.jsonl'):
   for r in data_archive(d,m):yield r['key'],r['op'],decode(r['args'],'lib'),r['shown'],[r['W'],r['C'],r['E']]
def mat(a):return tuple(tuple(map(z,t)) for t in a)
def matrix(c,ob=False):
 if ob:return c['m'],c['n'],mat(c['A']),tuple(map(z,c['b'])),tuple(map(z,c['y'])),z(c['g']),tuple(map(z,c['q'])),z(c['t']),z(c['r'])
 return c['m'],c['n'],*(mat(c[k]) for k in ('A','D','U','Ui','V','Vi','B')),tuple(map(z,c['q']))
def linked(xs):
 r=()
 for x in reversed(list(xs)):r=(x,r)
 return r
def poly(xs):return linked(map(z,xs))
def polyin(c):
 if c['kind']=='factor':a=Case('claim',0,(poly(c['a']),poly(c['b'])))
 elif c['kind']=='eisenstein':a=Case('claim',1,(c['p'],c['shift']))
 else:a=Case('claim',2,linked((r['p'],linked(linked(f) for f in r['factors'])) for r in c['rows']))
 return poly(c['f']),a
def load_checkers():
 a=folder('0353');b=folder('0354');c=folder('0360');d=folder('0339')
 prime={k:v for k,v in read(d,'p2.json').items() if k in ('program','pool','declarations','builtin_pool')}
 # Remove input-specific roots; canonical literals all retained.
 prime['pool']={k:v for k,v in prime['pool'].items() if k not in ('v12','v13','v14')}
 prime['program']=read(d,'PROGRAM-E3.json')
 prime=close(prime,'check')
 return {'pell':read(a,'PROGRAM.json'),'snf':read(b,'PROGRAM-snf.json'),'ob':read(b,'PROGRAM-ob.json'),'poly':read(c,'PROGRAM.json'),'prime':prime}
def checker_cases():
 d=folder('0353');m=next(x for x in read(d,'ARCHIVES.json')['archives'] if x['path']=='PREDICTIONS.jsonl');pred={r['key']:r for r in data_archive(d,m)}
 for row in read(d,'PANEL.json'):
  r=pred[row['key']];yield 'pell',row['key'],decode(row['input'],'pell'),str(r.get('out','')), [r.get(k) for k in ('W','C','E')]
 d=folder('0354');pred={r['id']:r for r in lines(d,'MODEL-R1.jsonl')}
 for row in read(d,'MATRICES.json')+lines(d,'WRONG.jsonl')+read(d,'OBSTRUCTION.json'):
  key=row['id'];ob=key.startswith('OB');r=pred.get(key,{})
  yield 'ob' if ob else 'snf',key,matrix(row['certificate'],ob),str(int(r['expected'])) if 'expected'in r else '',[r.get(k) for k in ('W','C','E')]
 d=folder('0360');pred={r['id']:r for r in lines(d,'MODEL.jsonl')}
 for r in read(d,'POLYNOMIALS.json')+lines(d,'WRONG.jsonl'):
  p=pred[r['id']];yield 'poly',r['id'],polyin(r['cert']),p['shown'],[p[k] for k in ('W','C','E')]
 d=folder('0339');pred={r['id']:r for r in lines(d,'MODEL.jsonl') if r['edition']==3}
 for r in lines(d,'TESTS.jsonl'):
  p=pred.get(r['id'],{})
  yield 'prime',r['id'],decode(r['input'],'prime'),p.get('result',''),[p.get(k) for k in ('work','construction','events')]
def result(doc,arg,cap=10_000_000):
 m=Model(doc,cap)
 try:
  ans=m.run(arg);return dict(status='return',value=show(ans),cost=[m.W,m.C,m.E],rows=dict(m.rows),work_by_row=dict(m.costs))
 except (Cut,RecursionError,ValueError,KeyError,AssertionError) as e:return dict(status='cut' if isinstance(e,Cut) else type(e).__name__,reason=str(e)[:100],cost=[m.W,m.C,m.E],rows=dict(m.rows),work_by_row=dict(m.costs))
def compare(domain,tag,key,arg,expected,prior,old,new):
 a=result(old,arg);b=result(new,arg)
 return dict(domain=domain,kind=tag,id=key,expected=expected,prior=prior,old=a,new=b,old_agrees=(a['status']=='return' and (not expected or a['value']==expected) and (None in prior or a['cost']==prior)),same_answer=(a['status']==b['status']=='return' and a['value']==b['value']))
def main():
 cmd=sys.argv[2];limit=int(sys.argv[3]) if len(sys.argv)>3 else None
 if cmd=='library':
  old,new,ch=load_lib();cache={}
  for i,(key,op,arg,expected,prior) in enumerate(lib_cases()):
   if limit is not None and i>=limit:break
   if op not in cache:cache[op]=wrap(old,op),wrap(new,op)
   a,b=cache[op];print(json.dumps(compare(cmd,op,key,arg,expected,prior,a,b),ensure_ascii=False),flush=True)
 else:
  old=load_checkers();new={k:rewrite(v,k)[0] for k,v in old.items()}
  for i,(kind,key,arg,expected,prior) in enumerate(checker_cases()):
   if limit is not None and i>=limit:break
   print(json.dumps(compare(cmd,kind,key,arg,expected,prior,old[kind],new[kind]),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
