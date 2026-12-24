"""Actual old/new native records on kept rule-bearing starts (both editions).
All text coverage is separate texts.py, not these selected runs."""
import panel,driver,types,collections,json,pathlib,importlib.util
from panel import q,tree,au,em,folder,shim,ref,live_ok,compare
import choices
old=q/'work/before/compiler/m2'
spec=importlib.util.spec_from_file_location('keptold',old/'machine/choices.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);waiting=choices.waiting
def old_bundle(raw,mode,plant,fill):
 files,meta=au.bundle(raw,mode,plant,fill)
 for fn,src in [('a1_rules.h','a1_rules.h'),('m1_runtime.c','a1_runtime.c'),('m1_records.c','a1_records.c')]:
  now=(tree/'compiler/m2/runtime'/src).read_bytes();past=(old/'runtime'/src).read_bytes();assert files[fn].count(now)==1
  files[fn]=files[fn].replace(now,past)
 files['a1.h']=(old/'runtime/a1.h').read_bytes().replace(('#if '+au.SELECTOR).encode(),b'#if 0')
 return files,meta
prev=types.SimpleNamespace(bundle=old_bundle)
def main():
 c=collections.Counter()
 for p in sorted((tree/'compiler/m2/editions/E3/tests/documents').glob('*.json')):
  try:d=json.loads(p.read_bytes());assert any('rules'in x for x in d['program']['definitions'].values())
  except Exception:continue
  for profile in ('a3b-pair','a4-pair'):
   if d['context']['descriptors']['profile']!='a3b-pair' and profile=='a3b-pair':continue
   d['context']['descriptors']['profile']=profile;raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
   try:
    choices.waiting=module.waiting
    oldtext=em.emit(raw,'production')[0]
   except Exception:continue
   finally:choices.waiting=waiting
   # runtime shape may be screened or preentry; not active, exclude.
   if b'a1_match(' not in oldtext:continue
   c[profile,'kept starts']+=1
   try:a,h=driver.build_bundle(au,raw,folder,shim,profile);b,h2=driver.build_bundle(prev,raw,folder,shim,profile);assert h==h2
   except Exception as e:c[profile,'build outside']+=1;continue
   for obs in ('ordinary','linked-exact'):
    try:
     _,offer,_=em.prepare(raw,obs);rc,x,e,rd,l=driver.native(a,offer);rr,y,er,rdy,ll=driver.native(b,offer)
     if rc==rr==0 and x==y and not e and not er and live_ok(l,x,rd,rc) and live_ok(ll,y,rdy,rr):c[profile,'same completed']+=1
     elif rc==rr and x==y:c[profile,'same noncomplete']+=1
     else:c[profile,'difference']+=1;print(profile,p.name,obs,rc,rr,compare(x,y),flush=True)
    except Exception:c[profile,'unknown']+=1
 print('kept counts',sorted(c.items()),flush=True)
if __name__=='__main__':main()
