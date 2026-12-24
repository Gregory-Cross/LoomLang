"""Supplementary native schedule controls; compare only public stop/total paid,
not full record or unproved physical interruption behavior."""
import pathlib,runpy,json,subprocess,resource,fcntl,hashlib,sys
root=pathlib.Path(sys.argv[1]);exe=pathlib.Path(sys.argv[2]);lock=sys.argv[3]
r=runpy.run_path(str(root/'examples/run.py'))
base=json.loads((root/'examples/06-check-a-double/program.json').read_text())
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
for site,after,price in [('test','before-quote',[38,2]),('test','hold',[38,2]),('test','commit',[66,4]),('yes','commit',[67,4])]:
 doc,_,_=r['make_start'](base,'value',{'data':[2,1],'grant':{'W':67,'C':4}})
 doc['context']['schedule']={'selection':['main',site,1],'after':after,'cause':'reader-control'}
 b=r['raw'](doc)
 with open(lock,'w') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  out=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30,preexec_fn=cap)
  fcntl.flock(l,fcntl.LOCK_UN)
 assert out.returncode==0 and not out.stderr
 rows=[json.loads(l) for l in out.stdout.splitlines()]
 assert rows[-1]['kind']=='public-projection'
 final=rows[-1]['projection']
 assert 'stop' in final and 'result' not in final,(site,after,final)
 paid=[sum(z['event_debit'][i] for z in rows if z.get('kind')=='private-event') for i in (0,1)]
 assert paid==price,(site,after,paid,price)
 print(json.dumps({'site':site,'after':after,'status':'interrupted','paid':paid,'bytes':len(out.stdout),'sha256':hashlib.sha256(out.stdout).hexdigest()}))
