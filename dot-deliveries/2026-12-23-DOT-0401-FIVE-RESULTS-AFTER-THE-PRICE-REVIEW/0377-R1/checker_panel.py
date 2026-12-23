import argparse,base64,gzip,tarfile,hashlib,json,io,resource,fcntl,pathlib
from mark import Marks
import notation
from marked_model import Marked
from replay import native
def main():
 a=argparse.ArgumentParser();a.add_argument('packet',type=pathlib.Path);a.add_argument('--scope',type=pathlib.Path);a.add_argument('--last',type=pathlib.Path);a.add_argument('--lock',type=pathlib.Path);a.add_argument('--out',type=pathlib.Path);a.add_argument('--maxevents',type=int,default=2000);o=a.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 ix=json.loads((o.packet/'CORPUS-ARCHIVE.json').read_text())
 z=base64.b64decode(b''.join((o.packet/q['path']).read_bytes() for q in ix['parts']),validate=False);raw=gzip.decompress(z);assert hashlib.sha256(raw).hexdigest()==ix['tar_sha256']
 t=tarfile.open(fileobj=io.BytesIO(raw));o.out.mkdir(exist_ok=True)
 for r in ix['members']:
  p=r['path']
  if not(p.startswith('starts/') and p.endswith('true.start.json')):continue
  b=t.extractfile(p).read();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
  d=json.loads(b);d['grant']['L']=10**7;d['context']['descriptors']['profile']='a4-live'
  g=d['program'];text=notation.inverse(g);gg,mp,_=notation.parse(text,external_pool=True);assert gg==g
  m=Marks(g).run();stem=p.split('/')[-1].split('-')[0]
  (o.out/(stem+'.loom')).write_text(m.annotated(text,mp))
  (o.out/(stem+'.json')).write_text(json.dumps(m.data(),separators=(',',':'))+'\n')
  stats={'name':stem,'source_sha256':r['sha256'],'names':len(m.names),'points':len(m.points),'possible_last_ends':sum(len(q) for (d,p,phase),q in m.points.items() if phase!='entry-live')}
  for arm in ('scope','last'):
   model=Marked(d,arm=='last');model.maxevents=o.maxevents;z=model.run();stats[arm]={'peak':z['peak'],'events':len(z['events']),'paid':z['paid'],'outcome':z['outcome'],'value':z['value'],'peak_detail':model.peaks[-1] if model.peaks else None,'early_deaths':sum(isinstance(e['reason'],tuple) for e in model.deaths)}
   if z['outcome']=='return' and o.scope:
    with o.lock.open('rb') as lock:
     fcntl.flock(lock,fcntl.LOCK_EX);stats[arm]['native']=native(getattr(o,arm).resolve(),d,z)
   # Preserve only final peak's reachable identities instead of every historical formation.
   detail=stats[arm]['peak_detail']
   if detail:
    keep={v['ref'] for v in detail['holders_after'].values()}
    todo=list(keep)
    while todo:
     v=todo.pop();_,data=model.v[v]
     cs=data[1] if data[0]=='tuple' else [data[3]] if data[0]=='case' else []
     for x in cs:
      if x not in keep:keep.add(x);todo.append(x)
    detail['formed_costs']={k:v for k,v in detail['formed_costs'].items() if k in keep}
   print('',end='',flush=True)
  print(json.dumps(stats,ensure_ascii=False,separators=(',',':')),flush=True)
if __name__=='__main__':main()
