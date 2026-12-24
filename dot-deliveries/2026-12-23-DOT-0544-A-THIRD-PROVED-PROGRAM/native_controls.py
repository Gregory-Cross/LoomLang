"""Native author evaluator on exact shelf program and isolated one-site variants.
Use bound shelf input adapter and projection/account observer; no raw records published."""
import json,subprocess,sys,runpy,pathlib,resource,fcntl,hashlib
from mutations import faults,mutate_json
root=pathlib.Path(sys.argv[1]); exe=pathlib.Path(sys.argv[2]); lock=sys.argv[3]
r=runpy.run_path(str(root/'examples/run.py'))
base=json.loads((root/'examples/06-check-a-double/program.json').read_text())
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def run(t,x,name,expected=None,paid_want=None):
 doc,b,_=r['make_start'](t,'value',x)
 with open(lock,'w') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  out=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30,preexec_fn=cap)
  fcntl.flock(l,fcntl.LOCK_UN)
 assert out.returncode==0 and not out.stderr,(name,out.returncode,out.stderr.decode(errors='replace'))
 end,paid,prefix=r['observe'](out.stdout,doc)
 code=end['result'] if 'result' in end else 'stop:'+end['stop']['axis'] if 'stop' in end else 'failure'
 if expected is not None:assert code==expected,(name,code,expected)
 if paid_want is not None:assert paid==paid_want,(name,paid,paid_want)
 print(json.dumps({'case':name,'input':x['data'],'grant':x['grant'],'result_or_cut':code,'paid':paid,'events':prefix,'bytes':len(out.stdout),'sha256':hashlib.sha256(out.stdout).hexdigest()}),flush=True)
 return code
yes='truth.1(⟨⟩)';no='truth.0(⟨⟩)';none='option.0(⟨⟩)'
folder=root/'examples/06-check-a-double'
for row in json.loads((folder/'answers.json').read_text()):
 b=(folder/row['input']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 run(base,json.loads(b),'shelf-'+row['input'],row['ending']['result'],row['paid'])
pairs=[([0,0],yes,[63,3]),([2,1],yes,[67,4]),([3,1],no,[67,4]),([4,1],no,[64,4]),([4,2],yes,[80,5]),([1,0],no,[63,3]),([2,1,{'case':'truth','number':0,'payload':[]}],yes,[67,4]),(4,none,[24,0]),([],none,[20,0]),([2],none,[21,0]),([{'case':'truth','number':0,'payload':[]},1],none,[42,2])]
for i,(data,e,price) in enumerate(pairs):
 run(base,{'data':data,'grant':dict(zip(('W','C'),price))},'hand-'+str(i),e,price)
cuts=[(13,0,'work',[13,0]),(37,1,'construction',[13,0]),(37,2,'work',[37,2]),(66,4,'work',[66,4]),(67,3,'construction',[38,2])]
for i,(w,c,axis,paid) in enumerate(cuts):
 run(base,{'data':[2,1],'grant':{'W':w,'C':c}},'cut-'+str(i),'stop:'+axis,paid)
for name,site,replacement,_,__,n,q,good,bad in faults:
 x={'data':[n,q],'grant':{'W':1000,'C':1000}}
 run(base,x,'healthy-for-'+name,yes if good=='yes' else no)
 run(mutate_json(base,site,replacement),x,'mutant-'+name,yes if bad=='yes' else no)
