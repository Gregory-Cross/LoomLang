"""Repair and common-reader fault controls; never change native evaluator."""
import argparse,json,copy,pathlib,types,resource,hashlib
import guard_io as G,proposer,checker_a,checker_b,kernel_a,kernel_b
from mutants import start
from new_panel import raw
from native_capture import capture,inside
from reader_bridge import check,project
def tag(fn,*a):
 try:return ['OK',str(fn(*a))[:200]]
 except Exception as e:return [('UNKNOWN' if type(e).__name__=='Cap' else 'REFUSED' if type(e).__name__=='Refused' else 'ERROR'),str(e)]
def controls(exe,oldfile):
 old=types.ModuleType('old_guard');exec(compile(oldfile.read_text(),str(oldfile),'exec'),old.__dict__)
 d=start('literal.read');d['declarations'].append(['unusedZero',0]);b=raw(d)
 print(json.dumps({'repair':'zero-choice','old':tag(old.choices,d),'new':tag(G.choices,d),'native':capture(exe,b,d),'a':checker_a.verify(b,proposer.build_a(b)),'b':checker_b.verify(b,proposer.build_b(b))},ensure_ascii=False))
 # Make a huge but unused natural from bytes (avoid Python's own integer conversion cap).
 d=start('literal.read');d['pool']['hugeUnused']=123456789;d['pool']['markerForHuge']=123456788
 b=raw(d).replace(b'123456789',b'9'*4501)
 # Clean native returns a small result despite unused natural, not a deliberate runtime fault.
 print(json.dumps({'repair':'natural-digits','old':tag(old.loads,b),'new':tag(G.loads,b),'native':capture(exe,b,d)},ensure_ascii=False))
 large=[['n',i,i] for i in range(129)]
 print(json.dumps({'repair':'domain-cardinality','old':tag(old.domain,large,{}),'new':tag(G.domain,large,{}),'scope':'grammar-level valid oversized collection, no full proof acceptance asserted'},ensure_ascii=False))
 for name,x in [('negative',{'declarations':[['bad',-1]]}),('duplicate',{'declarations':[['c',1],['c',2]]})]:
  print(json.dumps({'repair':'negative-control-'+name,'old':tag(old.choices,x),'new':tag(G.choices,x)}))
 print(json.dumps({'repair':'negative-control-duplicate-shape','old':tag(old.domain,[['n',0,0],['n',0,0]],{}),'new':tag(G.domain,[['n',0,0],['n',0,0]],{})}))
 print(json.dumps({'repair':'negative-control-malformed-json','old':tag(old.loads,b'{bad'),'new':tag(G.loads,b'{bad')}))
 for name in ('grant-W','grant-C','schedule','pool-value'):
  d=start('case.form' if name=='grant-C' else 'local.read',1)
  if name=='grant-W':d['grant']['W']=1
  if name=='grant-C':d['grant']['C']=1
  if name=='schedule':d['context']['schedule']={'selection':['main','entry',1],'after':'hold','cause':'reader-mutant-control'}
  b=raw(d);n=capture(exe,b,d)
  good=G.loads
  def bad(r):
   x=good(r)
   if 'program' not in x:return x
   if name=='grant-W':x['grant']['W']=10000000
   elif name=='grant-C':x['grant']['C']=10000000
   elif name=='schedule':x['context']['schedule']='no-external-interruption'
   else:x['pool'][x['admissions'][x['offered'][0]]]=8
   return x
  G.loads=bad;proposer.loads=bad
  try:
   ca=proposer.build_a(b);cb=proposer.build_b(b);a=checker_a.verify(b,ca);z=checker_b.verify(b,cb)
   independent=check(b,bad(b))
  finally:G.loads=good;proposer.loads=good
  print(json.dumps({'shared_fault':name,'a':a,'b':z,'a_false':inside(ca['bounds'],n) is False,'b_false':inside(cb['bounds'],n) is False,'native':n,'independent':independent},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('exe',type=pathlib.Path);p.add_argument('oldguard',type=pathlib.Path);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30)); assert hashlib.sha256(a.exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 controls(a.exe.resolve(),a.oldguard)
