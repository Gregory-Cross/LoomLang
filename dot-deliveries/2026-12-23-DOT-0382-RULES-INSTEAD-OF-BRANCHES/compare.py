from rewrite import *
from model import *
import base64,gzip,hashlib,time,tarfile,io
def sha(b):return hashlib.sha256(b).hexdigest()
a=load(folder('0361')/'LIBRARY.json');b=lib_new(a)
D=folder('0361')
archives=load(D/'COMPARISONS-ARCHIVES.json')
def rows(x):
 z=b''.join(base64.b64decode((D/p).read_bytes()) for p in x['parts']);assert sha(z)==x['compressed_sha256'];raw=gzip.decompress(z);assert sha(raw)==x['raw_sha256'] and len(raw)==x['raw_bytes'];return map(json.loads,raw.splitlines())
def cmp(key,op,args,expected,old_price=None,wrapper=True,docs=(a,b)):
 ms=[Meter(x) for x in docs];vs=[];errs=[]
 for m in ms:
  try:vs.append(show(m.result(op,args,wrapper)));errs.append(None)
  except (Cap,RecursionError,Unmatched) as e:vs.append(None);errs.append(type(e).__name__)
 m,n=ms
 return {'key':key,'op':op,'values':vs,'price':[m.price(),n.price()],'rules':n.rules,'fallbacks':n.fallback,'errors':errs,'equal':vs[0]==vs[1] and errs==[None,None],'expected':expected,'old_exact':(vs[0]==expected and (old_price is None or m.price()==old_price)) if expected is not None else None,'delta_exact':n.w==m.w-n.rules and n.c==m.c if wrapper else n.w==m.w+len(args)+1+n.fallback and n.c==m.c}
if __name__=='__main__':
 with open(P/'LIBRARY-COMPARE.jsonl','w') as out:
  for x in archives:
   if x['name'] not in ('new.jsonl','distinct.jsonl'):continue
   for r in rows(x):
    t=cmp(r['key'],r['op'],unpack(r['args']),show(unpack(r['expected'])),[r['W'],r['C'],r['E']] if 'W' in r else None)
    print(json.dumps(t,ensure_ascii=False,separators=(',',':')),file=out,flush=True)
 print('done',flush=True)
