"""Usage: python runner.py INDEX.tsv requests.jsonl -- checker executable args ...
Each request is one UTF-8 JSON line on stdin, not a label; stdout one verdict+LF.
Exit1 any disagreement/incomplete response, exit2 inventory/transport error.
"""
import sys,csv,json,hashlib,subprocess,tempfile,resource,collections,fcntl,os
from pathlib import Path
def canonical(x):
 return (json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def require(cond,why):
 if not cond:raise ValueError(why)
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(1<<20,1<<20))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def main():
 require(len(sys.argv)>4 and sys.argv[3]=='--','usage')
 rows=list(csv.DictReader(Path(sys.argv[1]).open(),delimiter='\t'))
 require(len(rows)==884,'fixed corpus inventory count')
 require(collections.Counter(r['expected'] for r in rows)=={'right':386,'wrong':480,'unknown':18},'fixed verdict counts')
 idx={r['id']:r for r in rows};require(len(idx)==len(rows),'duplicate index ID')
 bank=[json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines()]
 require(len(bank)==len(rows) and set(x['id'] for x in bank)==set(idx),'missing/duplicate/extra request')
 require(len({x['id'] for x in bank})==len(bank),'duplicate request ID')
 for x in bank:
  require(set(x)=={'id','request'},'request framing')
  require(hashlib.sha256(canonical(x['request'])).hexdigest()==idx[x['id']]['request_sha256'],'request hash')
 lock=os.getenv('CHECK_LOCK');require(lock,'CHECK_LOCK must name serial native slot')
 result=collections.Counter();bad=0
 with open(lock,'a') as l:
  for x in bank:
   fcntl.flock(l,fcntl.LOCK_EX)
   try:
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
     try:
      p=subprocess.run(sys.argv[4:],input=canonical(x['request']),stdout=out,stderr=err,preexec_fn=limit,timeout=4)
      out.seek(0);got=out.read();err.seek(0);diagnostic=err.read(2000).decode(errors='replace').strip()
      observed=got.decode(errors='replace').strip() if p.returncode==0 and got in (b'right\n',b'wrong\n',b'unknown\n') else 'INCOMPLETE'
     except (subprocess.TimeoutExpired,OSError) as e:
      observed='INCOMPLETE';diagnostic=str(e)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
   expected=idx[x['id']]['expected'];result[(expected,observed)]+=1
   if observed!=expected:
    bad+=1;print(json.dumps({'id':x['id'],'expected':expected,'observed':observed,'diagnostic':diagnostic},ensure_ascii=False))
 print(json.dumps({'total':len(bank),'bad':bad,'matrix':{'/'.join(k):v for k,v in result.items()}},sort_keys=True))
 return int(bool(bad))
if __name__=='__main__':
 try:sys.exit(main())
 except (OSError,ValueError,KeyError,TypeError) as e:print('inventory error:',str(e),file=sys.stderr);sys.exit(2)
