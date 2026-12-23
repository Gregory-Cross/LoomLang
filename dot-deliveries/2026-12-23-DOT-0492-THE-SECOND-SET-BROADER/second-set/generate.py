import pathlib,sys,json,hashlib,subprocess,importlib.util
here=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('base',here.parent/'base-candidates.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def make(name,pool,sites,root):
 d=m.start(name,pool,sites,root);d['grant']={'W':100000,'C':10000};return d
def cases():
 for n in (9,12):
  yield make('tuple-alias-'+str(n),{'a':2},{**{str(i):['local','d.p'] for i in range(n)},'r':['tuple',[str(i) for i in range(n)]]},'r')
  for i in (n-1,n,2**80):
   yield make('get-'+str(n)+'-'+str(i),{'a':['tuple',['v']*n],'v':2,'i':i},{'a':['local','d.p'],'i':['literal','i'],'r':['get','a','i']},'r')
  yield make('length-'+str(n),{'a':['tuple',['v']*n],'v':2},{'a':['local','d.p'],'r':['length','a']},'r')
 for width in (80,144):
  a=2**(width-1);b=a-1
  for op in ('add','sub','compare'):
   yield make(op+'-'+str(width),{'a':a,'b':b},{'a':['local','d.p'],'b':['literal','b'],'r':['prim',op,['a','b']]},'r')
 d=make('both-deficits-one',{'a':0},{'r':['tuple',[]]},'r');d['grant']={'W':1,'C':0};yield d
 # deeper series of tuple construction, with unique positions
 for n in (8,12):
  sites={'a':['local','d.p']}
  for i in range(n):sites['r'+str(i)]=['tuple',['a' if i==0 else 'r'+str(i-1)]]
  yield make('nested-'+str(n),{'a':0},sites,'r'+str(n-1))
sha=lambda b:hashlib.sha256(b).hexdigest()
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  for d in cases():
   p=here/'documents'/(d['start']+'.json');p.write_text(json.dumps(d,separators=(',',':'))+'\n')
  (here/'selection.json').write_text(json.dumps({p.name:sha(p.read_bytes()) for p in sorted((here/'documents').glob('*.json'))},indent=2)+'\n')
 else:
  sel=json.loads((here/'selection.json').read_text());out=[];log=[]
  for name,h in sel.items():
   b=(here/'documents'/name).read_bytes();assert sha(b)==h;doc=json.loads(b);raw=b[:-1];ans={}
   for o in ('ordinary','linked-exact'):
    p=subprocess.run([sys.argv[1],doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
    ans[o]={'sha256':sha(p.stdout),'exit':p.returncode,'bytes':len(p.stdout)}
    log.append([doc['start'],o,p.returncode,len(p.stdout),bool(p.stderr)])
   if any(v['bytes']>200000 for v in ans.values()):continue
   if not any(row[4] for row in log[-2:]):out.append({'name':doc['start'],'document':h,'answers':ans})
  (here/'expected.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in out));(here/'BASELINE.json').write_text(json.dumps(log,indent=2)+'\n')
