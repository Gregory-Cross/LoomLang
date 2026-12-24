import json,sys,hashlib,subprocess,pathlib,time, tempfile, resource
from panel import doc,D
def run(row,exe,lock,observer='ordinary'):
 name,fmt=row['name'],row['format'];p=doc(row['data'],fmt,name,(10**9,10**9));b=json.dumps(p,separators=(',',':')).encode();t=time.monotonic();h=hashlib.sha256();size=lines=0;paid=[0,0];last=None;reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(b);inp.seek(0)
  cmd=['flock','-w','180',lock,'bash','-c','ulimit -v 4194304; exec timeout 60 "$@"','_',exe,p['batch']+'/'+p['start'],observer,'program-stdin',str(len(b))]
  child=subprocess.Popen(cmd,stdin=inp,stdout=subprocess.PIPE,stderr=err)
  while True:
   line=child.stdout.readline((8<<20)+1)
   if not line:break
   size+=len(line);h.update(line);lines+=1
   if size>512<<20 or len(line)>8<<20:reason='stream cap';child.stdout.close();break
   r=json.loads(line)
   if r.get('kind')=='private-event':
    paid=[x+y for x,y in zip(paid,r['event_debit'])]
    if paid!=r.get('committed_pair'):reason='aggregate mismatch'
   last=r
  rc=child.wait();err.seek(0);stderr=err.read(8192)
 end=last.get('projection',{}) if last else {};result=end.get('result');stop='stop' in end
 return dict(name=name,format=fmt,observer=observer,expected=row['expected'],predicted_price=row['price'],actual_price=paid,result=result,stop=stop,lines=lines,bytes=size,sha256=h.hexdigest(),start_sha256=hashlib.sha256(b).hexdigest(),seconds=round(time.monotonic()-t,4),exit=rc,reason=reason,stderr_sha256=hashlib.sha256(stderr).hexdigest(),match=rc==0 and not reason and str(result)==str(row['expected']) and paid==row['price'])
if __name__=='__main__':
 for row in json.loads((D/'READER-PANEL.json').read_text())['records']:
  print(json.dumps(run(row,sys.argv[1],sys.argv[2])),flush=True)
