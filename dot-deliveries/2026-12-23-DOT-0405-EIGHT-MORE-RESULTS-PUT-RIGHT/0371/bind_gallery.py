"""Local, fail-closed machine binding. Trusted locally built executable only."""
import argparse,fcntl,json,pathlib,os,sys
import gallery
P=pathlib.Path(__file__).resolve().parent
def fixtures():
 names=['gallery.py','bind_gallery.py','TEMPLATES.json','PANEL.json','SUPPLEMENT.json','PANEL-RUN.log','SUPPLEMENT.log']
 names+=sorted(str(p.relative_to(P)) for folder in ('templates','examples') for p in (P/folder).glob('*.json'))
 return {n:gallery.sha((P/n).read_bytes()) for n in names}
def expected():
 out=[]
 for table,log in [('PANEL.json','PANEL-RUN.log'),('SUPPLEMENT.json','SUPPLEMENT.log')]:
  panel=gallery.load((P/table).read_bytes())
  refs=[gallery.load(l) for l in (P/log).read_bytes().splitlines()]
  gallery.require(len(panel)==len(refs),'panel length')
  for a,b in zip(panel,refs):
   gallery.require(all(a[k]==b[k] for k in ('key','checker','expect')),'panel identity')
   out.append(b)
 gallery.require(len(out)==53 and len({r['key'] for r in out})==53,'panel not complete')
 return out
FIELDS=('status','price','paid_events','expected','input_sha256','record_sha256','bytes')
def digest_rows(rows):return gallery.sha(gallery.raw([{k:r[k] for k in ('key',*FIELDS)} for r in rows]))
def verify_receipt(path,evaluator):
 b=gallery.load(pathlib.Path(path).read_bytes())
 gallery.require(type(b)is dict and set(b)=={'schema','evaluator_sha256','fixtures','panel_digest','matched'} and b['schema']==1 and b['matched']==53,'receipt shape/coverage')
 gallery.require(b['fixtures']==fixtures() and b['panel_digest']==digest_rows(expected()),'receipt stale')
 h=gallery.sha(pathlib.Path(evaluator).read_bytes())
 gallery.require(h==b['evaluator_sha256'],'binary differs from bound build')
 return h
def bind(evaluator,lock,out):
 gallery.require(not out.exists(),'binding already exists; choose a new filename')
 f=fixtures();refs=expected()
 with open(lock,'a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  h=gallery.sha(pathlib.Path(evaluator).read_bytes())
 for r in refs:
  d=gallery.load((P/'examples'/f"{r['key']}.json").read_bytes())
  z=gallery.run(r['checker'],d,evaluator,lock,expected_sha=h)
  ok=all(z.get(k)==r[k] for k in FIELDS)
  print(json.dumps(dict(key=r['key'],match=ok,**z),ensure_ascii=False),flush=True)
  gallery.require(ok,'no binding: panel mismatch '+r['key'])
 gallery.require(f==fixtures(),'fixtures changed')
 with open(lock,'a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  gallery.require(h==gallery.sha(pathlib.Path(evaluator).read_bytes()),'binary changed')
  # O_EXCL: a failed/truncated write never verifies as a completed receipt.
  with out.open('x') as dst:json.dump(dict(schema=1,evaluator_sha256=h,fixtures=f,panel_digest=digest_rows(refs),matched=53),dst,sort_keys=True);dst.write('\n')
 print('BOUND: all 53 rows exact; use --binding '+str(out),flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--evaluator',required=True,type=pathlib.Path);a.add_argument('--lock',required=True,type=pathlib.Path);a.add_argument('--out',required=True,type=pathlib.Path);args=a.parse_args()
 try:bind(args.evaluator,args.lock,args.out)
 except (OSError,ValueError,TypeError,KeyError,MemoryError) as ex:print('NOT BOUND: '+str(ex),file=sys.stderr);sys.exit(1)
