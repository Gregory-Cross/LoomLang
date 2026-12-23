import resource
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
import pathlib,sys,json,io,contextlib,importlib.util
p=pathlib.Path(__file__).resolve().parents[1];d=p/'delivery/examples'
spec=importlib.util.spec_from_file_location('shelf_cli',d/'run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Independent trip-wire: no native or subprocess through either prepare path.
def forbidden(*a,**k):raise AssertionError('PREPARE REACHED NATIVE')
m.acquire=forbidden
m.subprocess.Popen=forbidden
def run(args):
 sys.argv=['run.py']+args
 out=io.StringIO()
 with contextlib.redirect_stdout(out):rc=m.main()
 assert rc==0
 return list(map(json.loads,out.getvalue().splitlines()))
allrows=run(['all','--prepare']);single=run(['01-add-and-budget','--prepare'])
assert len(allrows)==26 and single==allrows[:2]
old={}
for l in (p/'work/desk-R1.log').read_text().splitlines():
 if l.startswith('DESK_INPUT'):
  _,name,inp,digest,*_=l.split(' ');old[name,inp]=digest
assert all(r['status']=='PREPARED_NOT_RUN' and r['start_sha256']==old[r['example'],r['input']] for r in allrows)
custom=p/'work/practice-change.json';custom.write_text('{"data":4,"grant":{"W":32,"C":3}}\n')
edited=run(['01-add-and-budget','--prepare','--input',str(custom)])
assert len(edited)==1 and edited[0]['expected_not_observed'] is None and edited[0]['paid_not_observed'] is None
for r in allrows+edited:print(json.dumps(r,ensure_ascii=False))
print('PREPARE ONLY 26+2+1; NATIVE NOT RUN; exact R1 start digests')
